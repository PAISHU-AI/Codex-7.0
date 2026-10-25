#!/usr/bin/env python3
"""Close a core review wave conservatively when activation evidence is incomplete."""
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

from scripts import build_markdown_first_core_pre_review as pre
from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/markdown-first-core-review-wave-closeout-v1"
REVIEWER = "Codex evidence reviewer"


class CloseoutError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CloseoutError(message)


def decide(row: dict) -> tuple[str, list[str]]:
    reasons = []
    if not row["source_date_candidates"]:
        reasons.append("approved_source_date_missing")
    if row["open_actions"]:
        reasons.extend(row["open_actions"])
    reasons = sorted(set(reasons))
    require(reasons, "automatic closeout refuses a document with no unresolved reason")
    return "keep_review", reasons


def render(result: dict) -> str:
    rows = [{
        "knowledge_id": row["knowledge_id"],
        "title": row["title"],
        "decision": row["decision"],
        "source_verified": str(row["source_verified"]).lower(),
        "applicability_verified": str(row["applicability_verified"]).lower(),
        "reasons": ", ".join(row["reasons"]),
    } for row in result["documents"]]
    return "\n".join([
        "# Core Knowledge Wave 1 — Conservative Closeout", "",
        f"- Wave ID: `{result['wave_id']}`",
        f"- Reviewer: `{result['reviewer']}`",
        f"- Reviewed at: `{result['reviewed_at']}`",
        "- Result: `keep_review=25`",
        "- Knowledge mutation: `none`",
        "- CURRENT/vector/provider action: `none`", "",
        "## Decision boundary", "",
        "Every document remains review/pending_review because activation evidence is incomplete.",
        "This closeout records a conservative evidence-review decision; it does not impersonate",
        "PAISHU sign-off or refresh last_verified_at.", "",
        "## Decisions", "",
        common.table(("knowledge_id", "title", "decision", "source_verified",
                      "applicability_verified", "reasons"), rows).rstrip(), "",
    ])


def build(root: Path, pre_review_path: Path, output: Path, reviewed_at: str) -> dict:
    require(pre_review_path.is_file() and not pre_review_path.is_symlink(),
            "pre-review result missing or symlinked")
    source = json.loads(pre_review_path.read_text(encoding="utf-8"))
    require(source.get("schema_version") == pre.SCHEMA, "pre-review schema mismatch")
    require(source.get("document_count") == 25 and source.get("status") == "pending_human_review",
            "pre-review coverage or state mismatch")
    require(source.get("mutation_authority") is False
            and source.get("current_action") is False
            and source.get("vector_action") is False,
            "pre-review mutation boundary mismatch")
    decisions = []
    for row in source["documents"]:
        path = root / row["document_path"]
        require(path.is_file() and not path.is_symlink(), "document missing or symlinked")
        require(validator.sha256_file(path) == row["document_sha256"], "document hash drift")
        metadata = validator.parse_frontmatter(path)
        require(metadata.get("status") == "review"
                and metadata.get("freshness_status") == "pending_review"
                and metadata.get("owner") == "PAISHU", "document governance drift")
        decision, reasons = decide(row)
        decisions.append({
            "knowledge_id": row["knowledge_id"],
            "title": row["title"],
            "document_path": row["document_path"],
            "document_sha256": row["document_sha256"],
            "decision": decision,
            "reviewer": REVIEWER,
            "reviewed_at": reviewed_at,
            "source_verified": False,
            "applicability_verified": False,
            "approved_source_date": None,
            "reasons": reasons,
            "knowledge_mutated": False,
        })
    result = {
        "schema_version": SCHEMA,
        "wave_id": source["wave_id"],
        "knowledge_base_owner": "PAISHU",
        "reviewer": REVIEWER,
        "reviewed_at": reviewed_at,
        "document_count": len(decisions),
        "decision_counts": dict(Counter(row["decision"] for row in decisions)),
        "status": "closed_keep_review",
        "mutation_authority": False,
        "knowledge_mutated": False,
        "current_action": False,
        "vector_action": False,
        "provider_called": False,
        "documents": decisions,
        "boundary": "conservative evidence review; incomplete items remain review/pending_review",
    }
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".closeout-", dir=output.parent))
    try:
        common.write_text(temporary, temporary / "decision.json",
                          json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        common.write_text(temporary, temporary / "DECISIONS.md", render(result))
        common.write_text(temporary, temporary / "README.md",
            "# Core Wave 1 Conservative Closeout\n\n"
            "All 25 documents remain review/pending_review. No knowledge, CURRENT, vector, provider, or runtime mutation occurred.\n")
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    return {"ok": True, "output": str(output), "wave_id": result["wave_id"],
            "document_count": len(decisions), "decision_counts": result["decision_counts"],
            "status": result["status"], "knowledge_mutated": False,
            "mutation_authority": False, "provider_called": False, "vector_action": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--pre-review", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reviewed-at", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        result = build(args.root.resolve(), args.pre_review.resolve(),
                       args.output.resolve(strict=False), args.reviewed_at)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (CloseoutError, common.CandidateError, OSError, UnicodeError,
            ValueError, KeyError, TypeError) as exc:
        print("core review closeout refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
