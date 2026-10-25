#!/usr/bin/env python3
"""Build redacted pre-review recommendations for one bound core review wave."""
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

from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import build_markdown_first_core_review_wave as wave
from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/markdown-first-core-pre-review-v1"
ENHANCED_FLAGS = {"numeric_claim", "rights_terms", "normalized_title_duplicate"}
SENSITIVE_FLAGS = {"potential_private_key", "potential_api_key", "email_address",
                   "mainland_mobile", "absolute_local_path"}


class PreReviewError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PreReviewError(message)


def load(path: Path, schema: str) -> dict:
    require(path.is_file() and not path.is_symlink(), "input missing or symlinked")
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict) and value.get("schema_version") == schema,
            "input schema mismatch")
    return value


def classify(document: dict) -> tuple[str, list[str]]:
    flags = set(document["flags"])
    require(not flags.intersection(SENSITIVE_FLAGS), "sensitive candidate entered core wave")
    blockers = list(document["proposed_actions"])
    if document["diagnostic_class"] == "KQ2" or flags.intersection(ENHANCED_FLAGS):
        lane = "enhanced_claim_rights_review"
    else:
        lane = "standard_source_applicability_review"
    if not document["source_date_candidates"] and "request_or_confirm_source_date" not in blockers:
        blockers.append("request_or_confirm_source_date")
    return lane, sorted(set(blockers))


def render(result: dict) -> str:
    rows = [{
        "knowledge_id": row["knowledge_id"],
        "title": row["title"],
        "category": row["jd_category"],
        "lane": row["review_lane"],
        "fidelity": row["fidelity_status"],
        "date_candidates": len(row["source_date_candidates"]),
        "open_actions": ", ".join(row["open_actions"]),
    } for row in result["documents"]]
    return "\n".join([
        "# Core Knowledge Wave 1 — AI Pre-Review Matrix", "",
        f"- Wave ID: `{result['wave_id']}`",
        f"- Documents: `{result['document_count']}`",
        "- Decision authority: `none`",
        "- Reviewer: `null`",
        "- Status: `pending_human_review`",
        "- CURRENT/vector/provider action: `none`", "",
        "## Boundary", "",
        "This matrix verifies current bindings and routes review work. It does not decide",
        "accept_active, refresh last_verified_at, or replace source/applicability review.", "",
        "## Review lanes", "",
        f"- Standard source/applicability review: `{result['lane_counts'].get('standard_source_applicability_review', 0)}`",
        f"- Enhanced claim/rights review: `{result['lane_counts'].get('enhanced_claim_rights_review', 0)}`", "",
        "## Document matrix", "",
        common.table(("knowledge_id", "title", "category", "lane", "fidelity",
                      "date_candidates", "open_actions"), rows).rstrip(), "",
        "## Human sign-off fields", "",
        "- reviewer: `null`", "- reviewed_at: `null`",
        "- source_verified: `false`", "- applicability_verified: `false`",
        "- decision: `pending`", "",
    ])


def build(root: Path, wave_path: Path, fidelity_path: Path, output: Path) -> dict:
    manifest = load(wave_path, wave.SCHEMA)
    fidelity_report = load(fidelity_path, fidelity.SCHEMA)
    require(manifest.get("document_count") == 25, "wave must contain 25 documents")
    require(manifest.get("mutation_authority") is False
            and manifest.get("current_action") is False
            and manifest.get("vector_action") is False,
            "wave mutation boundary mismatch")
    fidelity_by_id = {row["knowledge_id"]: row for row in fidelity_report["rows"]}
    documents = []
    for item in manifest["documents"]:
        document_path = root / item["document_path"]
        require(document_path.is_file() and not document_path.is_symlink(),
                "bound document missing or symlinked")
        require(validator.sha256_file(document_path) == item["document_sha256"],
                "bound document hash drift")
        metadata = validator.parse_frontmatter(document_path)
        require(metadata.get("owner") == "PAISHU"
                and metadata.get("status") == "review"
                and metadata.get("freshness_status") == "pending_review",
                "bound document governance drift")
        for source in item["sources"]:
            source_path = root / item["asset_path"] / source["relative_path"]
            require(source_path.is_file() and not source_path.is_symlink(),
                    "bound source missing or symlinked")
            require(validator.sha256_file(source_path) == source["sha256"],
                    "bound source hash drift")
        lane, blockers = classify(item)
        fidelity_row = fidelity_by_id.get(item["knowledge_id"])
        fidelity_status = "mapped_core_body_passed" if fidelity_row and fidelity_row.get(
            "core_body_fidelity") is True else "separate_or_unmapped_acceptance_required"
        documents.append({
            "knowledge_id": item["knowledge_id"],
            "title": item["title"],
            "jd_category": item["jd_category"],
            "document_path": item["document_path"],
            "document_sha256": item["document_sha256"],
            "source_bindings": item["sources"],
            "diagnostic_class": item["diagnostic_class"],
            "flags": item["flags"],
            "review_lane": lane,
            "fidelity_status": fidelity_status,
            "source_date_candidates": item["source_date_candidates"],
            "open_actions": blockers,
            "ai_recommendation": "prepare_human_review",
            "decision": "pending",
            "reviewer": None,
            "reviewed_at": None,
            "source_verified": False,
            "applicability_verified": False,
        })
    result = {
        "schema_version": SCHEMA,
        "wave_id": manifest["wave_id"],
        "knowledge_base_owner": "PAISHU",
        "document_count": len(documents),
        "lane_counts": dict(Counter(row["review_lane"] for row in documents)),
        "fidelity_counts": dict(Counter(row["fidelity_status"] for row in documents)),
        "decision_counts": {"pending": len(documents)},
        "reviewer": None,
        "reviewed_at": None,
        "status": "pending_human_review",
        "mutation_authority": False,
        "current_action": False,
        "vector_action": False,
        "provider_called": False,
        "matched_sensitive_values_emitted": False,
        "documents": documents,
        "boundary": "AI pre-review only; no approval or knowledge/current/vector/provider mutation",
    }
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".pre-review-", dir=output.parent))
    try:
        common.write_text(temporary, temporary / "pre_review.json",
                          json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        common.write_text(temporary, temporary / "PRE_REVIEW_MATRIX.md", render(result))
        common.write_text(temporary, temporary / "README.md",
            "# Core Wave 1 AI Pre-Review\n\n"
            "Redacted routing and integrity evidence only. Human source/applicability sign-off remains required.\n")
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    return {"ok": True, "output": str(output), "wave_id": result["wave_id"],
            "document_count": len(documents), "lane_counts": result["lane_counts"],
            "fidelity_counts": result["fidelity_counts"], "status": result["status"],
            "mutation_authority": False, "provider_called": False, "vector_action": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--wave", type=Path, required=True)
    parser.add_argument("--fidelity", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        result = build(args.root.resolve(), args.wave.resolve(), args.fidelity.resolve(),
                       args.output.resolve(strict=False))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (PreReviewError, common.CandidateError, OSError, UnicodeError,
            ValueError, KeyError, TypeError) as exc:
        print("core pre-review build refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
