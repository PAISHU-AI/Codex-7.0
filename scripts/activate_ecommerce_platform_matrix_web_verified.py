#!/usr/bin/env python3
"""Activate the two web-verified ecommerce platform-matrix documents."""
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
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import remove_active_candidate_boilerplate as boilerplate
from scripts import validate_markdown_first_knowledge_assets as validator


IDS = {
    "KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120",
    "KB-71-ECOMMERCE-PLATFORM-MATRIX-02-PLATFORM-ROLE-SCORECARD-3CDEAAB232ED",
}
ASSET_REL = "70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix"
NEW_SOURCE_ID = "SRC-20260921-002"
NEW_SOURCE_REL = "00_知识源文件_SOURCE/SRC-20260921-002/official-web-verification.md"


def add_fields_and_source(text: str) -> str:
    lines = text.splitlines(keepends=True)
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    source_line = next(i for i, line in enumerate(lines[1:end], 1)
                       if line.startswith("source_ids:"))
    source_ids = validator.split_values(lines[source_line].split(":", 1)[1])
    if NEW_SOURCE_ID in source_ids:
        raise ValueError("web verification source already linked")
    source_ids.append(NEW_SOURCE_ID)
    lines[source_line] = "source_ids: " + json.dumps(source_ids, ensure_ascii=False) + "\n"
    fields = [
        "known_gaps_preserved: true\n",
        'verification_scope: "official_entry_and_role_model_only"\n',
        'use_policy: "qualified"\n',
        'platform_rules_recheck: "required_at_point_of_use"\n',
    ]
    for field in fields:
        lines.insert(end, field)
        end += 1
    return "".join(lines)


def append_source_index(text: str, sha256: str) -> str:
    if NEW_SOURCE_ID in text:
        raise ValueError("source index already contains web verification source")
    linked = ", ".join(sorted(IDS))
    row = (
        f"| {NEW_SOURCE_ID} | {NEW_SOURCE_REL} | {sha256} | 2026-09-21 | "
        f"2026-09-21 | internal | {linked} | "
        "web_verification; official_entry_and_role_model; qualified_use; known_gaps_preserved |\n"
    )
    return text.rstrip("\n") + "\n" + row


def apply(root: Path, catalog_path: Path, diagnostics_path: Path,
          proposals_path: Path, reviewed_at: str, review_due_at: str,
          receipt_path: Path) -> dict:
    if receipt_path.exists():
        raise ValueError("receipt exists")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    docs = {row["knowledge_id"]: row for row in catalog["documents"]}
    diagnostics = {row["knowledge_id"]: row for row in
                   json.loads(diagnostics_path.read_text(encoding="utf-8"))["documents"]}
    proposals = {row["knowledge_id"]: row for row in
                 json.loads(proposals_path.read_text(encoding="utf-8"))["proposals"]}
    asset = root / ASSET_REL
    source_path = asset / NEW_SOURCE_REL
    if not source_path.is_file() or source_path.is_symlink():
        raise ValueError("web verification source missing")
    source_sha = validator.sha256_file(source_path)

    replacements: dict[Path, bytes] = {}
    knowledge_updates: dict[Path, dict] = defaultdict(dict)
    version_updates: dict[Path, dict] = defaultdict(dict)
    for knowledge_id in sorted(IDS):
        row = docs[knowledge_id]
        if diagnostics[knowledge_id]["diagnostic_class"] != "KQ3":
            raise ValueError("diagnostic drift: " + knowledge_id)
        if set(proposals[knowledge_id]["proposed_actions"]) != {
                "resolve_or_preserve_pending_markers"}:
            raise ValueError("proposal drift: " + knowledge_id)
        if row["owner"] != "PAISHU" or row["access_tier"] != "internal":
            raise ValueError("owner or access drift: " + knowledge_id)
        path = root / row["document_path"]
        text = path.read_text(encoding="utf-8")
        if text.count(boilerplate.BLOCK) != 1:
            raise ValueError("migration block drift: " + knowledge_id)
        rewritten = activation.rewrite_document(text, reviewed_at, review_due_at)
        rewritten = rewritten.replace(boilerplate.BLOCK, "\n", 1)
        rewritten = rewritten.replace(fidelity.HISTORICAL_UNKNOWN_HASH_META, "")
        replacements[path] = add_fields_and_source(rewritten).encode("utf-8")
        source_ids = list(row["source_ids"]) + [NEW_SOURCE_ID]
        knowledge_updates[asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"][knowledge_id] = {
            "status": "active", "freshness_status": "current",
            "source_ids": ", ".join(source_ids),
            "last_verified_at": reviewed_at, "review_due_at": review_due_at,
        }
        version_updates[asset / validator.GOVERNANCE_DIR / "VERSION_INDEX.md"][knowledge_id] = {
            "updated_at": reviewed_at}

    source_index = asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md"
    tag_index = asset / validator.GOVERNANCE_DIR / "TAG_INDEX.md"
    targets = set(replacements) | set(knowledge_updates) | set(version_updates) | {
        source_index, tag_index}
    originals = {path: path.read_bytes() for path in targets}
    for path, updates in knowledge_updates.items():
        text, _ = tables.rewrite_table(originals[path].decode("utf-8"),
                                       validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],
                                       "knowledge_id", updates)
        replacements[path] = text.encode("utf-8")
    for path, updates in version_updates.items():
        text, _ = tables.rewrite_table(originals[path].decode("utf-8"),
                                       validator.INDEX_COLUMNS["VERSION_INDEX.md"],
                                       "knowledge_id", updates)
        replacements[path] = text.encode("utf-8")
    replacements[source_index] = append_source_index(
        originals[source_index].decode("utf-8"), source_sha).encode("utf-8")
    replacements[tag_index] = activation.render_tag_index(asset, IDS, reviewed_at).encode("utf-8")

    old_source_hashes = {}
    for row in catalog["sources"]:
        if row["asset_path"] == ASSET_REL:
            path = asset / row["relative_path"]
            old_source_hashes[path] = validator.sha256_file(path)

    written = []
    try:
        for path in sorted(targets):
            if replacements[path] != originals[path]:
                activation.atomic_write(path, replacements[path])
                written.append(path)
        for knowledge_id in IDS:
            metadata = validator.parse_frontmatter(root / docs[knowledge_id]["document_path"])
            if (metadata.get("status") != "active"
                    or metadata.get("verification_scope") != "official_entry_and_role_model_only"
                    or NEW_SOURCE_ID not in validator.split_values(metadata["source_ids"])):
                raise ValueError("activation incomplete: " + knowledge_id)
        if any(validator.sha256_file(path) != digest
               for path, digest in old_source_hashes.items()):
            raise ValueError("registered old source changed")
    except Exception:
        for path in reversed(written):
            activation.atomic_write(path, originals[path])
        raise

    result = {
        "schema_version": "paishu/ecommerce-platform-matrix-web-activation-v1",
        "ok": True,
        "documents_activated": len(IDS),
        "knowledge_ids": sorted(IDS),
        "new_source_id": NEW_SOURCE_ID,
        "new_source_sha256": source_sha,
        "owner": "PAISHU",
        "access_tier": "internal",
        "verification_scope": "official_entry_and_role_model_only",
        "use_policy": "qualified",
        "known_gaps_preserved": True,
        "reviewed_at": reviewed_at,
        "review_due_at": review_due_at,
        "existing_source_bytes_unchanged": True,
        "provider_called": False,
        "vector_changed": False,
    }
    activation.atomic_write(receipt_path, (json.dumps(
        result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "catalog", "diagnostics", "proposals", "receipt"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--reviewed-at", required=True)
    parser.add_argument("--review-due-at", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply:
        raise SystemExit("--apply is required")
    result = apply(args.root.resolve(), args.catalog.resolve(),
                   args.diagnostics.resolve(), args.proposals.resolve(),
                   args.reviewed_at, args.review_due_at,
                   args.receipt.resolve(strict=False))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
