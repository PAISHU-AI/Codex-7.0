#!/usr/bin/env python3
"""Create redacted pre-review diagnostics; never approve or rewrite knowledge."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unicodedata

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/markdown-first-pre-review-diagnostics-v1"
SENSITIVE_PATTERNS = {
    "potential_private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "potential_api_key": re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16})\b"),
    "email_address": re.compile(r"(?<![\w.+-])[\w.+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![\w.-])"),
    "mainland_mobile": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
}
ABSOLUTE_PATH = re.compile(r"(?:/Users/[^\s`\"']+|/home/[^\s`\"']+|[A-Za-z]:\\[^\r\n`\"']+)")
URL = re.compile(r"https?://[^\s<>()`\"']+")
NUMERIC_CLAIM = re.compile(r"(?<![A-Za-z0-9_-])(?:\d+(?:\.\d+)?\s*(?:%|％|元|万元|亿元|美元|年|月|天|小时|倍|人|家|页))")
RIGHTS_TERMS = re.compile(r"版权|许可|授权|商业使用|commercial|license|rights", re.IGNORECASE)
PENDING_TERMS = re.compile(r"待补充|待审核|待复核|需核实|pending|unknown|unverified", re.IGNORECASE)


class DiagnosticError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise DiagnosticError(message)


def normalize_title(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    return re.sub(r"[^0-9a-z\u3400-\u9fff]+", "", value)


def sha_text(value: str) -> str:
    return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()


def risk_class(flags: list[str], priority: str) -> tuple[str, str]:
    if any(flag in flags for flag in ("potential_private_key", "potential_api_key")):
        return "KQ0", "potential secret pattern; inspect source under restricted handling"
    if any(flag in flags for flag in ("email_address", "mainland_mobile", "absolute_local_path")):
        return "KQ1", "possible personal/contact/local-path exposure; review before wider use"
    if priority == "KR1" or any(flag in flags for flag in ("rights_terms", "numeric_claim")):
        return "KQ2", "high-risk, rights, or quantitative claims need source/applicability review"
    if any(flag in flags for flag in ("source_date_missing", "pending_markers", "exact_body_duplicate",
                                      "normalized_title_duplicate")):
        return "KQ3", "metadata gap, pending marker, or duplicate candidate"
    return "KQ4", "no deterministic pre-review flag beyond ordinary owner review"


def scan_document(root: Path, row: dict) -> dict:
    path = root / row["document_path"]
    require(path.is_file() and not path.is_symlink(), "knowledge document missing")
    text = path.read_text(encoding="utf-8")
    metadata = validator.parse_frontmatter(path)
    reviewed_high_risk_scopes = {
        "current_regulatory_checklist_only",
        "official_rule_entry_only",
    }
    reviewed_high_risk_scope = (
        metadata.get("status") == "active"
        and metadata.get("freshness_status") == "current"
        and metadata.get("verification_scope") in reviewed_high_risk_scopes
        and metadata.get("platform_rules_recheck") == "required_at_point_of_use"
        and metadata.get("use_policy") in {"qualified", "qualified_professional_review_required"}
    )
    core = fidelity.extract_core(text)
    flags = []
    counts = {}
    for name, pattern in SENSITIVE_PATTERNS.items():
        count = len(pattern.findall(core))
        counts[name] = count
        if count:
            flags.append(name)
    absolute_count = len(ABSOLUTE_PATH.findall(core))
    url_count = len(URL.findall(core))
    numeric_count = len(NUMERIC_CLAIM.findall(core))
    rights_count = len(RIGHTS_TERMS.findall(core))
    rights_term_scope = metadata.get("rights_term_scope")
    operational_consent = rights_term_scope == "operational_consent"
    template_rights = rights_term_scope == "template_fields"
    compliance_topics = rights_term_scope == "compliance_checklist_topics"
    known_gaps = metadata.get("known_gaps_preserved", "").casefold() == "true"
    internal_boundary = rights_term_scope == "internal_governance_boundary"
    numeric_internal = metadata.get("numeric_term_scope") == "user_confirmed_internal_with_known_gaps"
    if known_gaps:
        require(metadata.get("status") == "active" and metadata.get("freshness_status") == "current"
                and metadata.get("access_tier") == "internal",
                "known-gap scope requires active/current internal knowledge")
    if operational_consent:
        require(metadata.get("status") == "active" and metadata.get("freshness_status") == "current",
                "operational-consent scope requires active/current reviewed knowledge")
        distribution_check = core.replace("触达许可", "")
        require(not re.search(r"版权|许可|商业使用|commercial|license|rights", distribution_check, re.IGNORECASE),
                "operational-consent scope cannot suppress distribution-rights language")
    if template_rights:
        require(metadata.get("status") == "active" and metadata.get("freshness_status") == "current"
                and metadata.get("intentional_placeholders", "").casefold() == "true",
                "template-rights scope requires active/current reviewed template knowledge")
    if compliance_topics:
        require(metadata.get("status") == "active" and metadata.get("freshness_status") == "current"
                and metadata.get("intentional_placeholders", "").casefold() == "true",
                "compliance-checklist scope requires active/current reviewed template knowledge")
    raw_pending_count = len(PENDING_TERMS.findall(core))
    intentional_placeholders = metadata.get("intentional_placeholders", "").casefold() == "true"
    if intentional_placeholders:
        require(metadata.get("status") == "active" and metadata.get("freshness_status") == "current",
                "intentional placeholders require active/current reviewed knowledge")
    pending_count = 0 if (intentional_placeholders or known_gaps) else raw_pending_count
    counts.update(absolute_local_path=absolute_count, external_url=url_count,
                  numeric_claim=0 if numeric_internal else numeric_count,
                  rights_terms=0 if (operational_consent or template_rights or compliance_topics or internal_boundary) else rights_count,
                  operational_consent_markers=rights_count if operational_consent else 0,
                  template_rights_markers=rights_count if template_rights else 0,
                  compliance_checklist_rights_markers=rights_count if compliance_topics else 0,
                  internal_boundary_rights_markers=rights_count if internal_boundary else 0,
                  internal_known_gap_numeric_markers=numeric_count if numeric_internal else 0,
                  known_gap_pending_markers=raw_pending_count if known_gaps else 0,
                  pending_markers=pending_count,
                  intentional_placeholder_markers=raw_pending_count if intentional_placeholders else 0)
    for name, count in (("absolute_local_path", absolute_count), ("external_url", url_count),
                        ("numeric_claim", 0 if numeric_internal else numeric_count),
                        ("rights_terms", 0 if (operational_consent or template_rights or compliance_topics or internal_boundary) else rights_count),
                        ("pending_markers", pending_count)):
        if count:
            flags.append(name)
    if str(row.get("source_date", "")).casefold() in {"", "null", "none", "~"}:
        flags.append("source_date_missing")
    if str(row.get("effective_until", "")).casefold() in {"", "null", "none", "~"}:
        flags.append("effective_until_missing")
    title_collision_confirmed = (
        metadata.get("title_collision_scope") == "distinct_semantic_assets_confirmed")
    return {"knowledge_id": row["knowledge_id"], "title": row["title"],
            "asset_path": row["asset_path"], "document_path": row["document_path"],
            "source_ref": row["source_ref"], "access_tier": row["access_tier"],
            "review_priority": row["review_priority"], "body_sha256": sha_text(core),
            "reviewed_high_risk_scope": reviewed_high_risk_scope,
            "normalized_title": normalize_title(row["title"]), "characters": len(core),
            "title_collision_confirmed": title_collision_confirmed,
            "flags": sorted(set(flags)), "counts": counts}


def diagnose(root: Path, catalog_path: Path, review_manifest_path: Path) -> dict:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    manifest = json.loads(review_manifest_path.read_text(encoding="utf-8"))
    require(catalog.get("schema_version") == "paishu/markdown-first-global-catalog-v1",
            "catalog schema mismatch")
    require(manifest.get("schema_version") == "paishu/markdown-first-review-batches-v1",
            "review manifest schema mismatch")
    documents = [scan_document(root, row) for row in catalog["documents"]]
    by_body: dict[str, list[dict]] = defaultdict(list)
    by_title: dict[str, list[dict]] = defaultdict(list)
    for row in documents:
        by_body[row["body_sha256"]].append(row)
        if row["normalized_title"]:
            by_title[row["normalized_title"]].append(row)
    exact_groups = [rows for rows in by_body.values() if len(rows) > 1]
    title_groups = [rows for rows in by_title.values() if len(rows) > 1]
    exact_ids = {row["knowledge_id"] for rows in exact_groups for row in rows}
    title_ids = {row["knowledge_id"] for rows in title_groups for row in rows}
    for row in documents:
        if row["knowledge_id"] in exact_ids:
            row["flags"].append("exact_body_duplicate")
        if row["knowledge_id"] in title_ids and not row["title_collision_confirmed"]:
            row["flags"].append("normalized_title_duplicate")
        row["flags"] = sorted(set(row["flags"]))
        risk_priority = "KR4" if row["reviewed_high_risk_scope"] else row["review_priority"]
        row["diagnostic_class"], row["diagnostic_reason"] = risk_class(
            row["flags"], risk_priority)
        del row["normalized_title"]
    id_to_batch = {kid: batch["batch_id"] for batch in manifest["batches"]
                   for kid in batch["knowledge_ids"]}
    require(len(id_to_batch) == len(documents), "review manifest does not cover all documents")
    for row in documents:
        row["review_batch_id"] = id_to_batch[row["knowledge_id"]]
    flag_counts = Counter(flag for row in documents for flag in row["flags"])
    class_counts = Counter(row["diagnostic_class"] for row in documents)
    batch_flags: dict[str, Counter] = defaultdict(Counter)
    for row in documents:
        batch_flags[row["review_batch_id"]].update(row["flags"])
    return {"schema_version": SCHEMA, "ok": True, "mutation_authority": False,
            "document_count": len(documents), "flag_counts": dict(sorted(flag_counts.items())),
            "diagnostic_class_counts": dict(class_counts),
            "exact_body_duplicate_groups": [[row["knowledge_id"] for row in rows] for rows in exact_groups],
            "normalized_title_duplicate_groups": [[row["knowledge_id"] for row in rows] for rows in title_groups],
            "batch_flag_counts": {key: dict(value) for key, value in sorted(batch_flags.items())},
            "documents": documents,
            "boundary": "redacted deterministic flags only; no secret values, no approval, no content mutation"}


def summary_markdown(result: dict) -> str:
    classes = result["diagnostic_class_counts"]
    rows = [{"flag": key, "documents": value} for key, value in result["flag_counts"].items()]
    batch_rows = [{"batch_id": batch, "flagged_conditions": sum(flags.values()),
                   "flag_types": ", ".join(f"{key}:{value}" for key, value in sorted(flags.items()))}
                  for batch, flags in result["batch_flag_counts"].items()]
    return "# Pre-Review Diagnostics\n\n" + "\n".join([
        "This report exposes counts and knowledge IDs only; matched sensitive values are never written.",
        "It is a reviewer aid, not an approval, deprecation or desensitization action.", "",
        "## Diagnostic classes", "",
        f"- KQ0 potential secret pattern: {classes.get('KQ0', 0)}",
        f"- KQ1 possible personal/contact/local-path exposure: {classes.get('KQ1', 0)}",
        f"- KQ2 high-risk/rights/quantitative review: {classes.get('KQ2', 0)}",
        f"- KQ3 metadata/pending/duplicate review: {classes.get('KQ3', 0)}",
        f"- KQ4 ordinary review only: {classes.get('KQ4', 0)}", "",
        "## Flag counts", "", common.table(("flag", "documents"), rows).rstrip(), "",
        "## Review batch flags", "", common.table(("batch_id", "flagged_conditions", "flag_types"), batch_rows).rstrip(), "",
    ])


def build(root: Path, catalog: Path, review_manifest: Path, output: Path) -> dict:
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    result = diagnose(root, catalog, review_manifest)
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".diagnostics-", dir=output.parent))
    try:
        common.write_text(temporary, temporary / "diagnostics.json",
                          json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        common.write_text(temporary, temporary / "SUMMARY.md", summary_markdown(result))
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    return {"ok": True, "output": str(output), "document_count": result["document_count"],
            "diagnostic_class_counts": result["diagnostic_class_counts"],
            "flag_counts": result["flag_counts"],
            "exact_body_duplicate_groups": len(result["exact_body_duplicate_groups"]),
            "normalized_title_duplicate_groups": len(result["normalized_title_duplicate_groups"]),
            "mutation_authority": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--review-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        print(json.dumps(build(args.root.resolve(), args.catalog.resolve(),
              args.review_manifest.resolve(), args.output.resolve(strict=False)), ensure_ascii=False, indent=2))
        return 0
    except (DiagnosticError, common.CandidateError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("pre-review diagnostics refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
