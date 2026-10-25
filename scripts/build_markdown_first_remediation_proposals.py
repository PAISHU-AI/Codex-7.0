#!/usr/bin/env python3
"""Refine redacted diagnostics into batch-bound remediation proposals."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import audit_markdown_first_pre_review_diagnostics as diagnostics
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import build_markdown_first_refresh_candidate as common


SCHEMA = "paishu/markdown-first-remediation-proposals-v1"
DATE_FIELDS = ("source_date", "publication_date", "publication_year", "year", "date", "last_reviewed")
DATE_VALUE = re.compile(r"^(?:19|20)\d{2}(?:-\d{2}-\d{2})?$")


class ProposalError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ProposalError(message)


def split_embedded_frontmatter(core: str) -> tuple[str, str, dict[str, str]]:
    lines = core.splitlines()
    if not lines or lines[0].strip() != "---":
        return "", core, {}
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        return "", core, {}
    header_lines = lines[1:end]
    values = {}
    for line in header_lines:
        if line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip("'\"")
    return "\n".join(header_lines), "\n".join(lines[end + 1:]).lstrip("\n"), values


def safe_date_candidates(metadata: dict[str, str]) -> list[dict[str, str]]:
    result = []
    for field in DATE_FIELDS:
        value = metadata.get(field, "").strip()
        if DATE_VALUE.fullmatch(value):
            result.append({"field": field, "value": value,
                           "confidence": "strong" if field in {"source_date", "publication_date"} else "candidate"})
    return result


def zone_counts(text: str) -> dict[str, int]:
    patterns = {"absolute_local_path": diagnostics.ABSOLUTE_PATH,
                "email_address": diagnostics.SENSITIVE_PATTERNS["email_address"],
                "mainland_mobile": diagnostics.SENSITIVE_PATTERNS["mainland_mobile"],
                "external_url": diagnostics.URL, "numeric_claim": diagnostics.NUMERIC_CLAIM,
                "rights_terms": diagnostics.RIGHTS_TERMS, "pending_markers": diagnostics.PENDING_TERMS,
                "potential_private_key": diagnostics.SENSITIVE_PATTERNS["potential_private_key"],
                "potential_api_key": diagnostics.SENSITIVE_PATTERNS["potential_api_key"]}
    return {name: len(pattern.findall(text)) for name, pattern in patterns.items()}


def propose(row: dict, root: Path) -> dict:
    text = (root / row["document_path"]).read_text(encoding="utf-8")
    core = fidelity.extract_core(text)
    header, narrative, metadata = split_embedded_frontmatter(core)
    header_counts, narrative_counts = zone_counts(header), zone_counts(narrative)
    actions = []
    if header_counts["potential_private_key"] or header_counts["potential_api_key"] or narrative_counts["potential_private_key"] or narrative_counts["potential_api_key"]:
        actions.append("manual_security_review_before_any_distribution")
    contact_names = ("absolute_local_path", "email_address", "mainland_mobile")
    if any(header_counts[name] for name in contact_names):
        actions.append("review_r02_header_redaction_or_generalization")
    if any(narrative_counts[name] for name in contact_names):
        actions.append("manual_contextual_narrative_redaction_review")
    dates = safe_date_candidates(metadata)
    if dates:
        actions.append("review_source_date_candidate")
    elif "source_date_missing" in row["flags"]:
        actions.append("request_or_confirm_source_date")
    if "normalized_title_duplicate" in row["flags"]:
        actions.append("compare_same_title_distinct_content")
    if ((header_counts["rights_terms"] or narrative_counts["rights_terms"])
            and not row.get("counts", {}).get("operational_consent_markers", 0)
            and not row.get("counts", {}).get("template_rights_markers", 0)
            and not row.get("counts", {}).get("compliance_checklist_rights_markers", 0)
            and not row.get("counts", {}).get("internal_boundary_rights_markers", 0)):
        actions.append("confirm_rights_and_distribution_scope")
    if ((header_counts["numeric_claim"] or narrative_counts["numeric_claim"])
            and not row.get("counts", {}).get("internal_known_gap_numeric_markers", 0)):
        actions.append("verify_quantitative_claims_and_time_scope")
    if ((header_counts["pending_markers"] or narrative_counts["pending_markers"])
            and not row.get("counts", {}).get("intentional_placeholder_markers", 0)):
        if row.get("counts", {}).get("known_gap_pending_markers", 0):
            pass
        else:
            actions.append("resolve_or_preserve_pending_markers")
    if not actions:
        actions.append("ordinary_source_and_applicability_review")
    return {"knowledge_id": row["knowledge_id"], "title": row["title"],
            "document_path": row["document_path"], "review_batch_id": row["review_batch_id"],
            "diagnostic_class": row["diagnostic_class"],
            "header_counts": header_counts, "narrative_counts": narrative_counts,
            "source_date_candidates": dates, "proposed_actions": actions,
            "decision": "pending_reviewer", "mutation_authority": False}


def summarize_location(proposals: list[dict], flag: str) -> dict[str, int]:
    header_only = narrative_only = both = none = 0
    for row in proposals:
        header = row["header_counts"][flag] > 0
        narrative = row["narrative_counts"][flag] > 0
        if header and narrative: both += 1
        elif header: header_only += 1
        elif narrative: narrative_only += 1
        else: none += 1
    return {"header_only": header_only, "narrative_only": narrative_only,
            "both": both, "none": none}


def render_batch(batch_id: str, rows: list[dict]) -> str:
    table_rows = [{"knowledge_id": row["knowledge_id"], "title": row["title"],
                   "diagnostic_class": row["diagnostic_class"],
                   "date_candidates": ", ".join(item["field"] + "=" + item["value"]
                                                  for item in row["source_date_candidates"]) or "none",
                   "proposed_actions": ", ".join(row["proposed_actions"]),
                   "decision": row["decision"]} for row in rows]
    return "# Remediation Proposal " + batch_id + "\n\n" + "\n".join([
        "- Mutation authority: `false`", "- Matched sensitive values: `not included`",
        "- Reviewer decision: `pending`", "", common.table(("knowledge_id", "title",
        "diagnostic_class", "date_candidates", "proposed_actions", "decision"), table_rows).rstrip(), "",
    ])


def build(root: Path, diagnostic_path: Path, output: Path) -> dict:
    source = json.loads(diagnostic_path.read_text(encoding="utf-8"))
    require(source.get("schema_version") == diagnostics.SCHEMA and source.get("mutation_authority") is False,
            "diagnostic contract mismatch")
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    proposals = [propose(row, root) for row in source["documents"]]
    by_batch: dict[str, list[dict]] = defaultdict(list)
    for row in proposals:
        by_batch[row["review_batch_id"]].append(row)
    action_counts = Counter(action for row in proposals for action in row["proposed_actions"])
    date_count = sum(bool(row["source_date_candidates"]) for row in proposals)
    result = {"schema_version": SCHEMA, "mutation_authority": False,
              "document_count": len(proposals), "batch_count": len(by_batch),
              "matched_sensitive_values_emitted": False,
              "location_summary": {name: summarize_location(proposals, name)
                                   for name in ("absolute_local_path", "email_address", "mainland_mobile")},
              "source_date_candidate_documents": date_count,
              "action_counts": dict(sorted(action_counts.items())),
              "normalized_title_duplicate_groups": source["normalized_title_duplicate_groups"],
              "exact_body_duplicate_groups": source["exact_body_duplicate_groups"],
              "proposals": proposals,
              "boundary": "proposal only; reviewer acceptance and any r02 write are separate"}
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".proposal-", dir=output.parent))
    try:
        common.write_text(temporary, temporary / "proposals.json",
                          json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        batches = temporary / "batches"
        batches.mkdir()
        for batch_id, rows in sorted(by_batch.items()):
            common.write_text(temporary, batches / (batch_id + "-REMEDIATION.md"), render_batch(batch_id, rows))
        summary_rows = [{"action": action, "documents": count} for action, count in result["action_counts"].items()]
        location_rows = [{"pattern": name, **counts} for name, counts in result["location_summary"].items()]
        common.write_text(temporary, temporary / "SUMMARY.md", "# Remediation Proposal Summary\n\n"
            "No content is changed and no matched sensitive value is included.\n\n"
            f"- Documents: {len(proposals)}\n- Review batches: {len(by_batch)}\n"
            f"- Documents with date candidates: {date_count}\n"
            f"- Exact-body duplicate groups: {len(result['exact_body_duplicate_groups'])}\n"
            f"- Same-title candidate groups: {len(result['normalized_title_duplicate_groups'])}\n\n"
            "## Match locations\n\n" + common.table(("pattern", "header_only", "narrative_only", "both", "none"), location_rows) +
            "\n## Proposed actions\n\n" + common.table(("action", "documents"), summary_rows))
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists(): shutil.rmtree(temporary)
        raise
    return {"ok": True, "output": str(output), "document_count": len(proposals),
            "batch_count": len(by_batch), "source_date_candidate_documents": date_count,
            "location_summary": result["location_summary"], "action_counts": result["action_counts"],
            "matched_sensitive_values_emitted": False, "mutation_authority": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--diagnostics", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr); return 2
    try:
        print(json.dumps(build(args.root.resolve(), args.diagnostics.resolve(),
              args.output.resolve(strict=False)), ensure_ascii=False, indent=2))
        return 0
    except (ProposalError, common.CandidateError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("remediation proposal refused: " + str(exc), file=sys.stderr); return 1


if __name__ == "__main__":
    raise SystemExit(main())
