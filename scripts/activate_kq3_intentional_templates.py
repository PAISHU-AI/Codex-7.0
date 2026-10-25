#!/usr/bin/env python3
"""Activate two reviewed template documents while preserving intentional blanks."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as activation
from scripts import apply_global_source_date_candidates as tables
from scripts import remove_active_candidate_boilerplate as boilerplate
from scripts import validate_markdown_first_knowledge_assets as validator


IDS = {
    "KB-51-ECOMMERCE-OPERATING-METHODOLOGY-04-EXPERIMENT-REVIEW-SYSTEM-F7E88724E83D",
    "KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-04-FAILURE-POSTMORTEM-TEMPLATE-9EB67BEBC38D",
}


def insert_intentional_placeholder_field(text: str) -> str:
    lines = text.splitlines(keepends=True)
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    if any(line.startswith("intentional_placeholders:") for line in lines[1:end]):
        raise ValueError("intentional placeholder field already exists")
    lines.insert(end, "intentional_placeholders: true\n")
    return "".join(lines)


def apply(root: Path, catalog_path: Path, diagnostics_path: Path,
          proposals_path: Path, reviewed_at: str, review_due_at: str,
          receipt_path: Path) -> dict:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    diagnostics = {row["knowledge_id"]: row for row in json.loads(
        diagnostics_path.read_text(encoding="utf-8"))["documents"]}
    proposals = {row["knowledge_id"]: row for row in json.loads(
        proposals_path.read_text(encoding="utf-8"))["proposals"]}
    documents = {row["knowledge_id"]: row for row in catalog["documents"]}
    sources = {row["global_source_key"]: row for row in catalog["sources"]}
    replacements = {}
    knowledge_updates = defaultdict(dict); version_updates = defaultdict(dict)
    assets = defaultdict(set); source_hashes = {}
    for knowledge_id in sorted(IDS):
        row = documents[knowledge_id]
        if diagnostics[knowledge_id]["diagnostic_class"] != "KQ3":
            raise ValueError("diagnostic class drift: " + knowledge_id)
        if proposals[knowledge_id]["proposed_actions"] != ["resolve_or_preserve_pending_markers"]:
            raise ValueError("proposal action drift: " + knowledge_id)
        if row["source_date"] != "2026-07-29" or row["owner"] != "PAISHU":
            raise ValueError("source or owner drift: " + knowledge_id)
        path = root / row["document_path"]
        text = path.read_text(encoding="utf-8")
        if text.count(boilerplate.BLOCK) != 1 or "【待补充】" not in text:
            raise ValueError("template boundary drift: " + knowledge_id)
        rewritten = activation.rewrite_document(text, reviewed_at, review_due_at)
        rewritten = rewritten.replace(boilerplate.BLOCK, "\n", 1)
        rewritten = insert_intentional_placeholder_field(rewritten)
        replacements[path] = rewritten.encode()
        asset = root / row["asset_path"]; assets[asset].add(knowledge_id)
        knowledge_updates[asset/validator.GOVERNANCE_DIR/"KNOWLEDGE_INDEX.md"][knowledge_id] = {
            "status":"active", "freshness_status":"current",
            "last_verified_at":reviewed_at, "review_due_at":review_due_at}
        version_updates[asset/validator.GOVERNANCE_DIR/"VERSION_INDEX.md"][knowledge_id] = {
            "updated_at":reviewed_at}
        for source_id in row["source_ids"]:
            source = sources[row["asset_path"]+"#"+source_id]
            source_path = asset/source["relative_path"]
            source_hashes[source_path] = validator.sha256_file(source_path)
    targets=set(replacements)|set(knowledge_updates)|set(version_updates)
    tag_paths={asset/validator.GOVERNANCE_DIR/"TAG_INDEX.md" for asset in assets}; targets|=tag_paths
    originals={path:path.read_bytes() for path in targets}
    for path, updates in knowledge_updates.items():
        text,_=tables.rewrite_table(originals[path].decode(),validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],"knowledge_id",updates); replacements[path]=text.encode()
    for path, updates in version_updates.items():
        text,_=tables.rewrite_table(originals[path].decode(),validator.INDEX_COLUMNS["VERSION_INDEX.md"],"knowledge_id",updates); replacements[path]=text.encode()
    for asset, ids in assets.items():
        replacements[asset/validator.GOVERNANCE_DIR/"TAG_INDEX.md"] = activation.render_tag_index(asset,ids,reviewed_at).encode()
    written=[]
    try:
        for path in sorted(targets):
            if replacements[path] != originals[path]: activation.atomic_write(path,replacements[path]); written.append(path)
        for knowledge_id in IDS:
            path=root/documents[knowledge_id]["document_path"]; metadata=validator.parse_frontmatter(path)
            if metadata.get("intentional_placeholders") != "true" or metadata.get("status") != "active":
                raise ValueError("template activation incomplete")
        if any(validator.sha256_file(path)!=digest for path,digest in source_hashes.items()):
            raise ValueError("source bytes changed")
    except Exception:
        for path in reversed(written): activation.atomic_write(path,originals[path])
        raise
    result={"schema_version":"paishu/kq3-intentional-template-activation-v1","ok":True,
            "documents_activated":2,"knowledge_ids":sorted(IDS),"reviewer":activation.REVIEWER,
            "reviewed_at":reviewed_at,"review_due_at":review_due_at,
            "intentional_placeholders_preserved":True,"source_bytes_unchanged":True,
            "provider_called":False,"vector_changed":False}
    if receipt_path.exists(): raise ValueError("receipt exists")
    activation.atomic_write(receipt_path,(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode())
    return result


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("root","catalog","diagnostics","proposals","receipt"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--reviewed-at",required=True); parser.add_argument("--review-due-at",required=True)
    parser.add_argument("--apply",action="store_true"); args=parser.parse_args()
    if not args.apply: raise SystemExit("--apply is required")
    result=apply(args.root.resolve(),args.catalog.resolve(),args.diagnostics.resolve(),args.proposals.resolve(),args.reviewed_at,args.review_due_at,args.receipt.resolve())
    print(json.dumps(result,ensure_ascii=False,indent=2)); return 0


if __name__=="__main__": raise SystemExit(main())
