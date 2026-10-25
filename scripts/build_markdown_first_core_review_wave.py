#!/usr/bin/env python3
"""Build one deterministic, review-only core knowledge wave."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/markdown-first-core-review-wave-v1"
OWNER = "PAISHU"
DEFAULT_QUOTAS = {
    "11": 2,
    "12": 1,
    "21": 3,
    "31": 3,
    "51": 8,
    "52": 2,
    "61": 2,
    "62": 1,
    "65": 3,
}
CLASS_RANK = {"KQ4": 0, "KQ3": 1, "KQ2": 2}
ACCESS_RANK = {"internal": 0, "confidential": 1, "public": 2}


class CoreWaveError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CoreWaveError(message)


def load(path: Path, schema: str) -> dict:
    require(path.is_file() and not path.is_symlink(), "input missing or symlinked")
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict) and value.get("schema_version") == schema,
            "input schema mismatch")
    return value


def jd_category(asset_path: str) -> str | None:
    numbered = [part.split("-", 1)[0] for part in asset_path.split("/")
                if len(part) >= 3 and part[:2].isdigit() and part[2] == "-"]
    return numbered[1] if len(numbered) > 1 else None


def candidate_rank(row: dict) -> tuple:
    return (
        CLASS_RANK[row["diagnostic_class"]],
        ACCESS_RANK.get(row["access_tier"], 9),
        len(row["proposed_actions"]),
        row["characters"],
        row["asset_path"].encode("utf-8"),
        row["knowledge_id"].encode("utf-8"),
    )


def select(rows: list[dict], quotas: dict[str, int]) -> list[dict]:
    selected: list[dict] = []
    for category, quota in quotas.items():
        candidates = [row for row in rows
                      if row["jd_category"] == category
                      and row["diagnostic_class"] in CLASS_RANK
                      and row["owner"] == OWNER
                      and row["status"] == "review"
                      and row["freshness_status"] == "pending_review"
                      and row["decision"] in {"pending", "pending_reviewer"}]
        candidates.sort(key=candidate_rank)
        require(len(candidates) >= quota,
                f"category {category} has {len(candidates)} safe candidates; needs {quota}")
        selected.extend(candidates[:quota])
    require(len(selected) == sum(quotas.values()), "selected wave size mismatch")
    require(len({row["knowledge_id"] for row in selected}) == len(selected),
            "duplicate selected knowledge ID")
    return selected


def render_packet(wave_id: str, selected: list[dict]) -> str:
    rows = [{
        "knowledge_id": row["knowledge_id"],
        "title": row["title"],
        "category": row["jd_category"],
        "class": row["diagnostic_class"],
        "access": row["access_tier"],
        "source_ref": row["source_ref"],
        "review_actions": ", ".join(row["proposed_actions"]),
    } for row in selected]
    return "\n".join([
        "# Core Knowledge Review Wave 1", "",
        f"- Wave ID: `{wave_id}`",
        f"- Knowledge-base owner: `{OWNER}`",
        "- Reviewer: `null`",
        "- Status: `pending_reviewer`",
        "- Mutation authority: `false`",
        "- CURRENT/vector/provider action: `none`", "",
        "## Acceptance boundary", "",
        "This packet prepares source and applicability review only. It does not approve, activate,",
        "rewrite, publish, project, or change last_verified_at for any knowledge document.", "",
        "## Reviewer checklist", "",
        "- Open the governed document and every bound source file.",
        "- Confirm source date, present applicability, scope, rights, quantitative claims and pending markers.",
        "- Record the actual reviewer and review date only after source and applicability checks.",
        "- Decide per document: keep_review / accept_active / deprecate / request_source.",
        "- Do not activate a document with an unresolved required action.", "",
        "## Selected documents", "",
        common.table(("knowledge_id", "title", "category", "class", "access", "source_ref",
                      "review_actions"), rows).rstrip(), "",
        "## Wave receipt", "",
        "- reviewer: `null`", "- reviewed_at: `null`", "- decision: `pending`",
        "- evidence_notes: `pending`", "",
    ])


def build(root: Path, catalog_path: Path, diagnostics_path: Path,
          proposals_path: Path, output: Path, business_date: str,
          quotas: dict[str, int] | None = None) -> dict:
    quotas = dict(DEFAULT_QUOTAS if quotas is None else quotas)
    require(sum(quotas.values()) == 25, "core wave must contain exactly 25 documents")
    require(root.is_dir() and not root.is_symlink(), "root missing or symlinked")
    catalog = load(catalog_path, "paishu/markdown-first-global-catalog-v1")
    diagnostics = load(diagnostics_path, "paishu/markdown-first-pre-review-diagnostics-v1")
    proposals = load(proposals_path, "paishu/markdown-first-remediation-proposals-v1")
    require(catalog.get("document_count") == diagnostics.get("document_count")
            == proposals.get("document_count") == 763, "input coverage mismatch")
    diagnostic_by_id = {row["knowledge_id"]: row for row in diagnostics["documents"]}
    proposal_by_id = {row["knowledge_id"]: row for row in proposals["proposals"]}
    source_by_key = {row["global_source_key"]: row for row in catalog["sources"]}
    rows = []
    for document in catalog["documents"]:
        knowledge_id = document["knowledge_id"]
        require(knowledge_id in diagnostic_by_id and knowledge_id in proposal_by_id,
                "diagnostic/proposal coverage mismatch")
        diagnostic = diagnostic_by_id[knowledge_id]
        proposal = proposal_by_id[knowledge_id]
        rows.append({**document,
                     "jd_category": jd_category(document["asset_path"]),
                     "diagnostic_class": diagnostic["diagnostic_class"],
                     "diagnostic_reason": diagnostic["diagnostic_reason"],
                     "flags": diagnostic["flags"],
                     "characters": diagnostic["characters"],
                     "decision": proposal["decision"],
                     "proposed_actions": proposal["proposed_actions"],
                     "source_date_candidates": proposal["source_date_candidates"]})
    selected = select(rows, quotas)
    bindings = []
    for row in selected:
        document_path = root / row["document_path"]
        require(document_path.is_file() and not document_path.is_symlink(),
                "selected document missing")
        require(validator.parse_frontmatter(document_path).get("owner") == OWNER,
                "selected document owner drift")
        sources = []
        for source_id in row["source_ids"]:
            source = source_by_key.get(row["asset_path"] + "#" + source_id)
            require(source is not None, "selected source binding missing")
            source_path = root / row["asset_path"] / source["relative_path"]
            require(source_path.is_file() and not source_path.is_symlink(),
                    "selected source missing or symlinked")
            require(validator.sha256_file(source_path) == source["sha256"],
                    "selected source hash drift")
            sources.append({"global_source_key": source["global_source_key"],
                            "relative_path": source["relative_path"],
                            "sha256": source["sha256"]})
        bindings.append({
            "knowledge_id": row["knowledge_id"],
            "title": row["title"],
            "jd_category": row["jd_category"],
            "asset_path": row["asset_path"],
            "document_path": row["document_path"],
            "document_sha256": validator.sha256_file(document_path),
            "owner": OWNER,
            "access_tier": row["access_tier"],
            "diagnostic_class": row["diagnostic_class"],
            "diagnostic_reason": row["diagnostic_reason"],
            "flags": row["flags"],
            "proposed_actions": row["proposed_actions"],
            "source_date_candidates": row["source_date_candidates"],
            "sources": sources,
            "decision": "pending",
            "reviewer": None,
            "reviewed_at": None,
            "source_verified": False,
            "applicability_verified": False,
        })
    wave_id = f"KCORE-{business_date.replace('-', '')}-001"
    manifest = {
        "schema_version": SCHEMA,
        "wave_id": wave_id,
        "business_date": business_date,
        "knowledge_base_owner": OWNER,
        "reviewer": None,
        "reviewed_at": None,
        "status": "pending_reviewer",
        "mutation_authority": False,
        "current_action": False,
        "vector_action": False,
        "provider_called": False,
        "catalog_sha256": validator.sha256_file(catalog_path),
        "diagnostics_sha256": validator.sha256_file(diagnostics_path),
        "proposals_sha256": validator.sha256_file(proposals_path),
        "document_count": len(bindings),
        "category_quotas": quotas,
        "diagnostic_class_counts": dict(Counter(row["diagnostic_class"] for row in bindings)),
        "documents": bindings,
        "boundary": "review preparation only; no knowledge/current/vector/provider mutation",
    }
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".core-wave-", dir=output.parent))
    try:
        common.write_text(temporary, temporary / "manifest.json",
                          json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        common.write_text(temporary, temporary / "REVIEW_PACKET.md",
                          render_packet(wave_id, selected))
        common.write_text(temporary, temporary / "README.md",
            "# Core Review Wave 1\n\n"
            "This is a deterministic 25-document reviewer workset. It never changes knowledge status, "
            "verification dates, CURRENT selection, vectors, providers, Portable, Live, or Runtime.\n")
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    return {"ok": True, "output": str(output), "wave_id": wave_id,
            "document_count": len(bindings), "category_quotas": quotas,
            "diagnostic_class_counts": manifest["diagnostic_class_counts"],
            "status": "pending_reviewer", "mutation_authority": False,
            "provider_called": False, "vector_action": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--diagnostics", type=Path, required=True)
    parser.add_argument("--proposals", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--business-date", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        result = build(args.root.resolve(), args.catalog.resolve(),
                       args.diagnostics.resolve(), args.proposals.resolve(),
                       args.output.resolve(strict=False), args.business_date)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (CoreWaveError, common.CandidateError, OSError, UnicodeError,
            ValueError, KeyError, TypeError) as exc:
        print("core review wave build refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
