#!/usr/bin/env python3
"""Activate the single evidence-complete KQ3 market-method document."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as activation
from scripts import apply_global_source_date_candidates as tables
from scripts import remove_active_candidate_boilerplate as boilerplate
from scripts import validate_markdown_first_knowledge_assets as validator


KNOWLEDGE_ID = "KB-51-ECOMMERCE-OPERATING-METHODOLOGY-01-MARKET-AND-PRODUCT-METHODS-2CFA903DE693"
HISTORICAL_META = "\n<!-- PAISHU_META updated_at=2026-08-05T23:04:36+08:00 last_verified_at=2026-08-05T23:04:36+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->\n"


def apply(root: Path, catalog_path: Path, diagnostics_path: Path,
          proposals_path: Path, reviewed_at: str, review_due_at: str,
          receipt_path: Path) -> dict:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    diagnostics = {row["knowledge_id"]: row for row in json.loads(
        diagnostics_path.read_text(encoding="utf-8"))["documents"]}
    proposals = {row["knowledge_id"]: row for row in json.loads(
        proposals_path.read_text(encoding="utf-8"))["proposals"]}
    documents = {row["knowledge_id"]: row for row in catalog["documents"]}
    row = documents[KNOWLEDGE_ID]
    if diagnostics[KNOWLEDGE_ID]["diagnostic_class"] != "KQ3":
        raise ValueError("diagnostic class drift")
    if proposals[KNOWLEDGE_ID]["proposed_actions"] != ["resolve_or_preserve_pending_markers"]:
        raise ValueError("proposal action drift")
    if row["source_date"] != "2026-07-29" or row["owner"] != "PAISHU":
        raise ValueError("source date or owner drift")
    path = root / row["document_path"]
    source_hashes = {}
    sources = {item["global_source_key"]: item for item in catalog["sources"]}
    for source_id in row["source_ids"]:
        source = sources[row["asset_path"] + "#" + source_id]
        source_path = root / row["asset_path"] / source["relative_path"]
        source_hashes[source_path] = validator.sha256_file(source_path)
    text = path.read_text(encoding="utf-8")
    if text.count(HISTORICAL_META) != 1 or text.count(boilerplate.BLOCK) != 1:
        raise ValueError("migration boilerplate drift")
    rewritten = activation.rewrite_document(text, reviewed_at, review_due_at)
    rewritten = rewritten.replace(HISTORICAL_META, "\n", 1)
    rewritten = rewritten.replace(boilerplate.BLOCK, "\n", 1)
    asset = root / row["asset_path"]
    knowledge_index = asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"
    version_index = asset / validator.GOVERNANCE_DIR / "VERSION_INDEX.md"
    tag_index = asset / validator.GOVERNANCE_DIR / "TAG_INDEX.md"
    originals = {target: target.read_bytes() for target in
                 (path, knowledge_index, version_index, tag_index)}
    knowledge_text, _ = tables.rewrite_table(
        originals[knowledge_index].decode(), validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],
        "knowledge_id", {KNOWLEDGE_ID: {"status": "active", "freshness_status": "current",
        "last_verified_at": reviewed_at, "review_due_at": review_due_at}})
    version_text, _ = tables.rewrite_table(
        originals[version_index].decode(), validator.INDEX_COLUMNS["VERSION_INDEX.md"],
        "knowledge_id", {KNOWLEDGE_ID: {"updated_at": reviewed_at}})
    replacements = {path: rewritten.encode(), knowledge_index: knowledge_text.encode(),
                    version_index: version_text.encode(),
                    tag_index: activation.render_tag_index(asset, {KNOWLEDGE_ID}, reviewed_at).encode()}
    written = []
    try:
        for target, value in replacements.items():
            if value != originals[target]:
                activation.atomic_write(target, value); written.append(target)
        metadata = validator.parse_frontmatter(path)
        if metadata["status"] != "active" or metadata["last_verified_at"] != reviewed_at:
            raise ValueError("activation incomplete")
        current = path.read_text(encoding="utf-8")
        if "non-current review candidate" in current or "source_hash=unknown" in current:
            raise ValueError("migration marker remains")
        if any(validator.sha256_file(p) != digest for p, digest in source_hashes.items()):
            raise ValueError("source bytes changed")
    except Exception:
        for target in reversed(written): activation.atomic_write(target, originals[target])
        raise
    result = {"schema_version": "paishu/kq3-market-method-activation-v1", "ok": True,
              "knowledge_id": KNOWLEDGE_ID, "documents_activated": 1,
              "reviewer": activation.REVIEWER, "reviewed_at": reviewed_at,
              "review_due_at": review_due_at, "source_bytes_unchanged": True,
              "migration_boilerplate_removed": True, "provider_called": False,
              "vector_changed": False}
    if receipt_path.exists(): raise ValueError("receipt exists")
    activation.atomic_write(receipt_path, (json.dumps(result, ensure_ascii=False,
        sort_keys=True, indent=2) + "\n").encode())
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "catalog", "diagnostics", "proposals", "receipt"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--reviewed-at", required=True)
    parser.add_argument("--review-due-at", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply: raise SystemExit("--apply is required")
    result = apply(args.root.resolve(), args.catalog.resolve(), args.diagnostics.resolve(),
                   args.proposals.resolve(), args.reviewed_at, args.review_due_at,
                   args.receipt.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
