#!/usr/bin/env python3
"""Assess fail-closed CURRENT and projection readiness without activating either."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_refresh_candidate as common


SCHEMA = "paishu/markdown-first-current-readiness-v1"


class ReadinessError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ReadinessError(message)


def load(path: Path, schema: str) -> dict:
    require(path.is_file() and not path.is_symlink(), "input missing or symlinked: " + str(path))
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict) and value.get("schema_version") == schema,
            "input schema mismatch: " + str(path))
    return value


def is_null(value: object) -> bool:
    return str(value or "").strip().casefold() in {"", "null", "none", "~"}


def assess_document(document: dict, diagnostic: dict, proposal: dict,
                    fidelity_ids: set[str], pilot_ids: set[str], reviewer_state: str) -> dict:
    blockers = []
    mechanical = document["knowledge_id"] in fidelity_ids or document["knowledge_id"] in pilot_ids
    if not mechanical:
        blockers.append("mechanical_fidelity_missing")
    if document.get("status") != "active":
        blockers.append("status_not_active")
    if is_null(document.get("last_verified_at")):
        blockers.append("last_verified_at_missing")
    if reviewer_state != "accepted":
        blockers.append("reviewer_receipt_missing")
    if is_null(document.get("source_date")):
        blockers.append("source_date_unconfirmed")
    if diagnostic.get("diagnostic_class") in {"KQ0", "KQ1", "KQ2", "KQ3"}:
        blockers.append("diagnostic_review_open")
    actions = set(proposal.get("proposed_actions", []))
    if "confirm_rights_and_distribution_scope" in actions:
        blockers.append("rights_scope_unconfirmed")
    if "manual_contextual_narrative_redaction_review" in actions or "review_r02_header_redaction_or_generalization" in actions:
        blockers.append("privacy_redaction_review_open")
    if "verify_quantitative_claims_and_time_scope" in actions:
        blockers.append("quantitative_claim_review_open")
    if "compare_same_title_distinct_content" in actions:
        blockers.append("same_title_comparison_open")
    return {"knowledge_id": document["knowledge_id"], "title": document["title"],
            "document_path": document["document_path"], "review_batch_id": diagnostic["review_batch_id"],
            "access_tier": document["access_tier"], "mechanical_fidelity": mechanical,
            "reviewer_state": reviewer_state, "current_eligible": not blockers,
            "projection_eligible": not blockers and document["access_tier"] in {"public", "internal", "confidential"},
            "blockers": sorted(set(blockers))}


def assess(root: Path, catalog: dict, diagnostics: dict, proposals: dict,
           review_manifest: dict, fidelity: dict,
           accepted_review_ids: set[str] | None = None) -> dict:
    docs = {row["knowledge_id"]: row for row in catalog["documents"]}
    diag = {row["knowledge_id"]: row for row in diagnostics["documents"]}
    props = {row["knowledge_id"]: row for row in proposals["proposals"]}
    require(len(docs) == len(diag) == len(props) == 763 and set(docs) == set(diag) == set(props),
            "document sets do not reconcile")
    batch_states = {batch["batch_id"]: batch["status"] for batch in review_manifest["batches"]}
    fidelity_ids = {row["knowledge_id"] for row in fidelity["rows"] if row["core_body_fidelity"]}
    pilot_ids = set(fidelity.get("pilot_knowledge_ids", []))
    # Older fidelity receipts store only the pilot count; these four stable IDs
    # are already frozen in the migration contract.
    if not pilot_ids and fidelity.get("pilot_documents_separately_accepted") == 4:
        pilot_ids = {"KB-65-AGENT-PROMPT-INTAKE-SOP", "KB-51-AI-PROJECT-PROPOSAL-REVIEW-SOP",
                     "KB-51-AI-PROJECT-REVIEW-CARDS", "KB-53-ECOMMERCE-OPERATIONS-FAQ"}
    accepted_review_ids = accepted_review_ids or set()
    rows = [assess_document(docs[kid], diag[kid], props[kid], fidelity_ids, pilot_ids,
                            "accepted" if (kid in accepted_review_ids or
                            batch_states[diag[kid]["review_batch_id"]] == "accepted") else "pending")
            for kid in sorted(docs)]
    current_files = list(root.rglob("CURRENT_SELECTION.md"))
    blockers = Counter(blocker for row in rows for blocker in row["blockers"])
    eligible_current = sum(row["current_eligible"] for row in rows)
    eligible_projection = sum(row["projection_eligible"] for row in rows)
    safe_closed = eligible_current == 0 and not current_files
    readiness_ok = not current_files and (safe_closed or eligible_current > 0)
    return {"schema_version": SCHEMA, "ok": readiness_ok, "mutation_authority": False,
            "document_count": len(rows), "current_eligible": eligible_current,
            "projection_eligible": eligible_projection, "current_selection_files": [str(p) for p in current_files],
            "safe_closed": safe_closed, "blocker_counts": dict(sorted(blockers.items())),
            "documents": rows, "provider_called": False, "vector_changed": False,
            "boundary": "readiness only; no status, verification, current, provider, vector or runtime action"}


def render_summary(result: dict) -> str:
    blocker_rows = [{"blocker": key, "documents": value} for key, value in result["blocker_counts"].items()]
    return "# CURRENT And Projection Readiness\n\n" + "\n".join([
        f"- Documents assessed: {result['document_count']}",
        f"- CURRENT eligible: {result['current_eligible']}",
        f"- Projection eligible: {result['projection_eligible']}",
        f"- CURRENT_SELECTION files: {len(result['current_selection_files'])}",
        f"- Safe fail-closed state: `{str(result['safe_closed']).lower()}`",
        "- Provider called: `false`", "- Vector changed: `false`", "",
        "## Blockers", "", common.table(("blocker", "documents"), blocker_rows).rstrip(), "",
        "No item may enter CURRENT or default retrieval until its reviewer receipt, status, source/applicability verification and open diagnostics are resolved.", "",
    ])


def build(root: Path, catalog_path: Path, diagnostics_path: Path, proposals_path: Path,
          review_manifest_path: Path, fidelity_path: Path, output: Path,
          review_receipts_path: Path | None = None) -> dict:
    catalog = load(catalog_path, "paishu/markdown-first-global-catalog-v1")
    diag = load(diagnostics_path, "paishu/markdown-first-pre-review-diagnostics-v1")
    props = load(proposals_path, "paishu/markdown-first-remediation-proposals-v1")
    review = load(review_manifest_path, "paishu/markdown-first-review-batches-v1")
    fid = load(fidelity_path, "paishu/markdown-first-refresh-fidelity-v1")
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    accepted_review_ids: set[str] = set()
    if review_receipts_path is not None:
        receipt_manifest = load(review_receipts_path / "manifest.json",
                                "paishu/markdown-first-review-receipt-template-manifest-v1")
        for item in receipt_manifest["templates"]:
            receipt = load(review_receipts_path / item["file"],
                           "paishu/markdown-first-review-receipt-batch-v1")
            accepted_review_ids.update(row["knowledge_id"] for row in receipt["documents"]
                                       if row.get("decision") == "accept_active")
    result = assess(root, catalog, diag, props, review, fid, accepted_review_ids)
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".readiness-", dir=output.parent))
    try:
        common.write_text(temporary, temporary / "readiness.json",
                          json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        common.write_text(temporary, temporary / "SUMMARY.md", render_summary(result))
        by_batch: dict[str, list[dict]] = defaultdict(list)
        for row in result["documents"]: by_batch[row["review_batch_id"]].append(row)
        batch_rows = [{"batch_id": batch, "documents": len(rows),
                       "current_eligible": sum(row["current_eligible"] for row in rows),
                       "projection_eligible": sum(row["projection_eligible"] for row in rows),
                       "open_blockers": len({b for row in rows for b in row["blockers"]})}
                      for batch, rows in sorted(by_batch.items())]
        common.write_text(temporary, temporary / "BATCH_READINESS.md", "# Batch Readiness\n\n" +
                          common.table(("batch_id", "documents", "current_eligible",
                                        "projection_eligible", "open_blockers"), batch_rows))
        common.atomic_commit_no_replace(temporary, output)
    except Exception:
        if temporary.exists(): shutil.rmtree(temporary)
        raise
    return {key: result[key] for key in ("ok", "document_count", "current_eligible",
            "projection_eligible", "safe_closed", "blocker_counts", "provider_called", "vector_changed")}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "catalog", "diagnostics", "proposals", "review-manifest", "fidelity", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--review-receipts", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr); return 2
    try:
        result = build(args.root.resolve(), args.catalog.resolve(), args.diagnostics.resolve(),
                       args.proposals.resolve(), getattr(args, "review_manifest").resolve(),
                       args.fidelity.resolve(), args.output.resolve(strict=False),
                       args.review_receipts.resolve() if args.review_receipts else None)
        print(json.dumps(result, ensure_ascii=False, indent=2)); return 0 if result["ok"] else 1
    except (ReadinessError, common.CandidateError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("readiness assessment refused: " + str(exc), file=sys.stderr); return 2


if __name__ == "__main__":
    raise SystemExit(main())
