#!/usr/bin/env python3
"""Close every Markdown-first review template conservatively with reason codes."""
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

from scripts import build_markdown_first_refresh_candidate as common
from scripts import build_markdown_first_review_receipt_templates as templates
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/markdown-first-global-review-closeout-v1"
REVIEWER = "Codex evidence reviewer"


class GlobalReviewCloseoutError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise GlobalReviewCloseoutError(message)


def reason_codes(document: dict, diagnostic: dict, proposal: dict, receipt_row: dict) -> list[str]:
    reasons = []
    if str(document.get("source_date", "")).casefold() in validator.NULLS:
        reasons.append("source_date_missing")
    if diagnostic["diagnostic_class"] in {"KQ0", "KQ1", "KQ2", "KQ3"}:
        reasons.append("diagnostic_review_open")
    reasons.extend(proposal["proposed_actions"])
    for key, value in receipt_row["required_resolutions"].items():
        if value is False:
            reasons.append(key + "_unresolved")
    if document.get("status") != "active":
        reasons.append("status_review")
    if str(document.get("last_verified_at", "")).casefold() in validator.NULLS:
        reasons.append("applicability_not_verified")
    return sorted(set(reasons))


def is_evidence_review_accepted(document: dict, diagnostic: dict, proposal: dict,
                                receipt_row: dict) -> bool:
    """Accept only the narrow KQ4 cohort activated by the evidence review."""
    resolutions = receipt_row.get("required_resolutions", {})
    return (
        document.get("status") == "active"
        and document.get("freshness_status") == "current"
        and str(document.get("source_date", "")).casefold() not in validator.NULLS
        and str(document.get("last_verified_at", "")).casefold() not in validator.NULLS
        and diagnostic.get("diagnostic_class") == "KQ4"
        and proposal.get("proposed_actions") == ["ordinary_source_and_applicability_review"]
        and all(value in {True, "not_required"} for value in resolutions.values())
    )


def build(root: Path, templates_root: Path, catalog_path: Path,
          diagnostics_path: Path, proposals_path: Path, output: Path,
          reviewed_at: str) -> dict:
    manifest_path = templates_root / "manifest.json"
    require(manifest_path.is_file() and not manifest_path.is_symlink(), "template manifest missing")
    template_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(template_manifest.get("schema_version") ==
            "paishu/markdown-first-review-receipt-template-manifest-v1", "template schema mismatch")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    diagnostics = json.loads(diagnostics_path.read_text(encoding="utf-8"))
    proposals = json.loads(proposals_path.read_text(encoding="utf-8"))
    require(catalog.get("document_count") == diagnostics.get("document_count")
            == proposals.get("document_count") == template_manifest.get("document_count") == 763,
            "input coverage mismatch")
    docs = {row["knowledge_id"]: row for row in catalog["documents"]}
    diag = {row["knowledge_id"]: row for row in diagnostics["documents"]}
    props = {row["knowledge_id"]: row for row in proposals["proposals"]}
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".global-closeout-", dir=output.parent))
    try:
        items, decision_counts, reason_counts = [], Counter(), Counter()
        covered = set()
        for item in template_manifest["templates"]:
            source_path = templates_root / item["file"]
            receipt = json.loads(source_path.read_text(encoding="utf-8"))
            require(receipt.get("schema_version") == templates.SCHEMA
                    and receipt.get("mutation_authority") is False, "receipt boundary mismatch")
            for row in receipt["documents"]:
                knowledge_id = row["knowledge_id"]
                require(knowledge_id not in covered, "duplicate knowledge ID")
                covered.add(knowledge_id)
                row["reviewer"] = REVIEWER
                row["reviewed_at"] = reviewed_at
                if is_evidence_review_accepted(docs[knowledge_id], diag[knowledge_id],
                                               props[knowledge_id], row):
                    row["decision"] = "accept_active"
                    row["source_verified"] = True
                    row["applicability_verified"] = True
                    row["approved_source_date"] = docs[knowledge_id]["source_date"]
                    row["review_notes"] = "kq4_source_and_applicability_review_complete"
                    decision_counts["accept_active"] += 1
                else:
                    reasons = reason_codes(docs[knowledge_id], diag[knowledge_id], props[knowledge_id], row)
                    require(reasons, "automatic closeout refuses a document without unresolved reasons")
                    row["decision"] = "keep_review"
                    row["source_verified"] = False
                    row["applicability_verified"] = False
                    row["approved_source_date"] = None
                    row["review_notes"] = ",".join(reasons)
                    decision_counts["keep_review"] += 1
                    reason_counts.update(reasons)
            receipt["status"] = "closed_mixed" if any(
                row["decision"] == "accept_active" for row in receipt["documents"]
            ) else "closed_keep_review"
            destination = temporary / item["file"]
            common.write_text(temporary, destination,
                              json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
            items.append({**item, "status": receipt["status"],
                          "sha256": validator.sha256_file(destination)})
        require(covered == set(docs), "global closeout coverage mismatch")
        output_manifest = {"schema_version": template_manifest["schema_version"],
                           "mutation_authority": False,
                           "document_count": len(covered),
                           "batch_count": len(items),
                           "status": "closed_mixed" if decision_counts["accept_active"] else "closed_keep_review",
                           "reviewer": REVIEWER,
                           "reviewed_at": reviewed_at,
                           "decision_counts": dict(decision_counts),
                           "reason_counts": dict(sorted(reason_counts.items())),
                           "templates": items}
        common.write_text(temporary, temporary / "manifest.json",
                          json.dumps(output_manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        reason_rows = [{"reason": key, "documents": value}
                       for key, value in sorted(reason_counts.items())]
        common.write_text(temporary, temporary / "SUMMARY.md", "\n".join([
            "# Global Knowledge Review Conservative Closeout", "",
            f"- Batches: `{len(items)}`", f"- Documents: `{len(covered)}`",
            f"- Decisions: `accept_active={decision_counts['accept_active']}`, `keep_review={decision_counts['keep_review']}`",
            f"- Reviewer: `{REVIEWER}`",
            f"- Reviewed at: `{reviewed_at}`", "- Knowledge mutation: `none`",
            "- CURRENT/vector/provider action: `none`", "",
            "Only the evidence-reviewed KQ4 cohort is accepted; every other item keeps explicit unresolved reasons.",
            "This is an evidence-review closeout, not PAISHU human sign-off.", "",
            "## Reason counts", "", common.table(("reason", "documents"), reason_rows).rstrip(), ""]))
        common.write_text(temporary, temporary / "README.md",
            "# Global Review Closeout\n\nAll 763 records are closed. Evidence-reviewed KQ4 records are accepted; all others remain keep_review with reason codes.\n")
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    return {"ok": True, "output": str(output), "batch_count": len(items),
            "document_count": len(covered), "decision_counts": dict(decision_counts),
            "reason_counts": dict(sorted(reason_counts.items())),
            "status": output_manifest["status"], "mutation_authority": False,
            "knowledge_mutated": False, "provider_called": False, "vector_action": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--templates", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--diagnostics", type=Path, required=True)
    parser.add_argument("--proposals", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reviewed-at", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        result = build(args.root.resolve(), args.templates.resolve(), args.catalog.resolve(),
                       args.diagnostics.resolve(), args.proposals.resolve(),
                       args.output.resolve(strict=False), args.reviewed_at)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (GlobalReviewCloseoutError, common.CandidateError, OSError, UnicodeError,
            ValueError, KeyError, TypeError) as exc:
        print("global review closeout refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
