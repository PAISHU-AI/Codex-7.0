#!/usr/bin/env python3
"""Build a redacted global source-date remediation inventory."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_core_wave_source_date_candidates as dates
from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/global-source-date-remediation-v1"
MAX_CANDIDATES_PER_DOCUMENT = 50


class GlobalDateError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise GlobalDateError(message)


def classify(candidates: list[dict]) -> tuple[str, str | None]:
    values = sorted({item["value"] for item in candidates})
    strong_values = sorted({item["value"] for item in candidates
                            if item["confidence"] == "strong"})
    if not values:
        return "source_date_missing", None
    if len(values) == 1 and len(strong_values) == 1:
        return "single_strong_candidate", values[0]
    if len(values) == 1:
        return "single_candidate_review", values[0]
    return "multiple_candidates_review", None


def source_candidates(path: Path) -> list[dict]:
    found = dates.extract_filename_candidates(path.name)
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeError, OSError):
        text = ""
    found.extend(dates.extract_text_candidates(text))
    unique = {(item["value"], item["evidence_type"], item["confidence"]): item
              for item in found}
    return [unique[key] for key in sorted(unique)]


def build(root: Path, catalog_path: Path, output: Path) -> dict:
    require(root.is_dir() and not root.is_symlink(), "root missing or symlinked")
    require(catalog_path.is_file() and not catalog_path.is_symlink(),
            "catalog missing or symlinked")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    require(catalog.get("schema_version") == "paishu/markdown-first-global-catalog-v1"
            and catalog.get("document_count") == 763, "catalog schema or coverage mismatch")
    sources = {row["global_source_key"]: row for row in catalog["sources"]}
    cache: dict[str, list[dict]] = {}
    documents = []
    for row in catalog["documents"]:
        found = []
        for source_id in row["source_ids"]:
            key = row["asset_path"] + "#" + source_id
            source = sources.get(key)
            require(source is not None, "catalog source binding missing")
            path = root / row["asset_path"] / source["relative_path"]
            require(path.is_file() and not path.is_symlink(), "source missing or symlinked")
            require(validator.sha256_file(path) == source["sha256"], "source hash drift")
            if key not in cache:
                cache[key] = source_candidates(path)
            for candidate in cache[key]:
                found.append({"global_source_key": key, "source_basename": path.name, **candidate})
        unique = {(item["global_source_key"], item["value"], item["evidence_type"]): item
                  for item in found}
        all_candidates = [unique[key] for key in sorted(unique)]
        current_source_date = str(row["source_date"])
        if current_source_date.casefold() not in validator.NULLS:
            status, proposed = "source_date_already_set", current_source_date
        else:
            status, proposed = classify(all_candidates)
        documents.append({
            "knowledge_id": row["knowledge_id"],
            "title": row["title"],
            "asset_path": row["asset_path"],
            "document_path": row["document_path"],
            "owner": row["owner"],
            "current_source_date": current_source_date,
            "remediation_status": status,
            "proposed_source_date": proposed,
            "approved_source_date": None,
            "candidate_count": len(all_candidates),
            "candidates_truncated": len(all_candidates) > MAX_CANDIDATES_PER_DOCUMENT,
            "candidates": all_candidates[:MAX_CANDIDATES_PER_DOCUMENT],
            "decision": "pending_owner_date_review",
        })
    counts = Counter(row["remediation_status"] for row in documents)
    result = {
        "schema_version": SCHEMA,
        "document_count": len(documents),
        "source_count": len(sources),
        "source_cache_count": len(cache),
        "status_counts": dict(counts),
        "approved_source_dates": 0,
        "mutation_authority": False,
        "knowledge_mutated": False,
        "matched_source_text_emitted": False,
        "current_action": False,
        "vector_action": False,
        "provider_called": False,
        "documents": documents,
        "boundary": "redacted global date remediation only; no source_date approval or knowledge mutation",
    }
    rows = [{"knowledge_id": row["knowledge_id"], "title": row["title"],
             "status": row["remediation_status"],
             "proposed_source_date": row["proposed_source_date"] or "null",
             "candidate_count": row["candidate_count"],
             "decision": row["decision"]} for row in documents]
    markdown = "\n".join(["# Global Source-Date Remediation", "",
        f"- Documents: `{len(documents)}`", f"- Registered sources checked: `{len(cache)}`",
        f"- Single strong candidate: `{counts.get('single_strong_candidate', 0)}`",
        f"- Single candidate requiring review: `{counts.get('single_candidate_review', 0)}`",
        f"- Multiple candidates requiring review: `{counts.get('multiple_candidates_review', 0)}`",
        f"- No candidate: `{counts.get('source_date_missing', 0)}`",
        f"- Source date already set: `{counts.get('source_date_already_set', 0)}`",
        "- Approved source dates: `0`", "- Knowledge mutation: `none`", "",
        "Candidates are redacted evidence only. A proposed date is never an approved date.", "",
        common.table(("knowledge_id", "title", "status", "proposed_source_date",
                      "candidate_count", "decision"), rows).rstrip(), ""])
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".global-dates-", dir=output.parent))
    try:
        common.write_text(temporary, temporary / "remediation.json",
                          json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        common.write_text(temporary, temporary / "REMEDIATION.md", markdown)
        common.write_text(temporary, temporary / "README.md",
            "# Global Source-Date Remediation\n\n"
            "Read-only candidate inventory. It never approves or writes source dates.\n")
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    return {"ok": True, "output": str(output), "document_count": len(documents),
            "source_count": len(cache), "status_counts": dict(counts),
            "approved_source_dates": 0, "mutation_authority": False,
            "knowledge_mutated": False, "provider_called": False, "vector_action": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        result = build(args.root.resolve(), args.catalog.resolve(), args.output.resolve(strict=False))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (GlobalDateError, common.CandidateError, OSError, UnicodeError,
            ValueError, KeyError, TypeError) as exc:
        print("global source-date remediation refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
