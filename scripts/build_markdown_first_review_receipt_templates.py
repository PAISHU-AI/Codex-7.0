#!/usr/bin/env python3
"""Build hash-bound machine review-receipt templates; never approve documents."""
from __future__ import annotations

import argparse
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


SCHEMA = "paishu/markdown-first-review-receipt-batch-v1"
KNOWLEDGE_BASE_OWNER = "PAISHU"


class ReceiptTemplateError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ReceiptTemplateError(message)


def load(path: Path, schema: str) -> dict:
    require(path.is_file() and not path.is_symlink(), "input missing or symlinked")
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict) and value.get("schema_version") == schema,
            "input schema mismatch")
    return value


def required_resolutions(actions: list[str]) -> dict[str, object]:
    action_set = set(actions)
    return {
        "privacy_review": False if any("redaction" in item for item in action_set) else "not_required",
        "rights_review": False if "confirm_rights_and_distribution_scope" in action_set else "not_required",
        "quantitative_claim_review": False if "verify_quantitative_claims_and_time_scope" in action_set else "not_required",
        "same_title_review": False if "compare_same_title_distinct_content" in action_set else "not_required",
        "pending_marker_review": False if "resolve_or_preserve_pending_markers" in action_set else "not_required",
    }


def build(root: Path, catalog_path: Path, review_manifest_path: Path,
          proposals_path: Path, review_packets: Path, output: Path) -> dict:
    catalog = load(catalog_path, "paishu/markdown-first-global-catalog-v1")
    review = load(review_manifest_path, "paishu/markdown-first-review-batches-v1")
    proposals = load(proposals_path, "paishu/markdown-first-remediation-proposals-v1")
    proposal_rows = {row["knowledge_id"]: row for row in proposals["proposals"]}
    docs = {row["knowledge_id"]: row for row in catalog["documents"]}
    sources = {(row["asset_path"], row["source_id"]): row for row in catalog["sources"]}
    require(len(docs) == len(proposal_rows) == 763 and set(docs) == set(proposal_rows),
            "catalog/proposal document mismatch")
    output = output.resolve(strict=False)
    require(not output.exists() and output.parent.is_dir() and not output.parent.is_symlink(),
            "output must be new under an existing non-symlink parent")
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".receipts-", dir=output.parent))
    try:
        templates, covered = [], set()
        catalog_hash = validator.sha256_file(catalog_path)
        for batch in review["batches"]:
            batch_id = batch["batch_id"]
            packet_path = review_packets / batch["packet"]
            require(packet_path.is_file() and not packet_path.is_symlink(), "review packet missing")
            rows = []
            for knowledge_id in batch["knowledge_ids"]:
                require(knowledge_id not in covered, "duplicate receipt knowledge ID")
                covered.add(knowledge_id)
                doc = docs[knowledge_id]
                proposal = proposal_rows[knowledge_id]
                document_path = root / doc["document_path"]
                require(document_path.is_file() and not document_path.is_symlink(), "knowledge document missing")
                require(doc.get("owner") == KNOWLEDGE_BASE_OWNER,
                        "knowledge document owner is not PAISHU")
                source_bindings = []
                for source_id in doc["source_ids"]:
                    source = sources.get((doc["asset_path"], source_id))
                    require(source is not None, "catalog source binding missing")
                    source_path = root / doc["asset_path"] / source["relative_path"]
                    require(source_path.is_file() and validator.sha256_file(source_path) == source["sha256"],
                            "source hash drift")
                    source_bindings.append({"global_source_key": source["global_source_key"],
                                            "expected_sha256": source["sha256"]})
                rows.append({"knowledge_id": knowledge_id, "document_path": doc["document_path"],
                             "required_owner": KNOWLEDGE_BASE_OWNER,
                             "expected_document_sha256": validator.sha256_file(document_path),
                             "expected_sources": source_bindings,
                             "review_priority": doc["review_priority"],
                             "required_resolutions": required_resolutions(proposal["proposed_actions"]),
                             "source_date_candidates": proposal["source_date_candidates"],
                             "decision": "pending", "reviewer": None, "reviewed_at": None,
                             "source_verified": False, "applicability_verified": False,
                             "approved_source_date": None, "review_notes": None})
            template = {"schema_version": SCHEMA, "mutation_authority": False,
                        "batch_id": batch_id, "expected_catalog_sha256": catalog_hash,
                        "expected_review_packet_sha256": validator.sha256_file(packet_path),
                        "status": "pending_reviewer", "documents": rows}
            filename = batch_id + "-REVIEW-RECEIPT.json"
            common.write_text(temporary, temporary / filename,
                              json.dumps(template, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
            templates.append({"batch_id": batch_id, "file": filename,
                              "document_count": len(rows), "status": "pending_reviewer",
                              "sha256": validator.sha256_file(temporary / filename)})
        require(covered == set(docs), "review receipt templates do not cover all documents")
        manifest = {"schema_version": "paishu/markdown-first-review-receipt-template-manifest-v1",
                    "mutation_authority": False, "document_count": len(covered),
                    "batch_count": len(templates), "status": "pending_reviewer",
                    "templates": templates}
        common.write_text(temporary, temporary / "manifest.json",
                          json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        common.write_text(temporary, temporary / "README.md", "# Machine Review Receipt Templates\n\n"
            "Every document is bound to its current document and source hashes.\n"
            "Templates begin pending and mutation_authority=false. Filling a template does not itself mutate knowledge.\n")
        common.atomic_commit_no_replace(temporary, output)
        return {"ok": True, "output": str(output), "document_count": len(covered),
                "batch_count": len(templates), "status": "pending_reviewer",
                "mutation_authority": False}
    except Exception:
        if temporary.exists(): shutil.rmtree(temporary)
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "catalog", "review-manifest", "proposals", "review-packets", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr); return 2
    try:
        result = build(args.root.resolve(), args.catalog.resolve(), args.review_manifest.resolve(),
                       args.proposals.resolve(), args.review_packets.resolve(),
                       args.output.resolve(strict=False))
        print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
    except (ReceiptTemplateError, common.CandidateError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("review receipt template build refused: " + str(exc), file=sys.stderr); return 1


if __name__ == "__main__":
    raise SystemExit(main())
