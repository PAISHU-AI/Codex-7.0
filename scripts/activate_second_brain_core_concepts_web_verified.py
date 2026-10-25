#!/usr/bin/env python3
"""Activate the source-verified Building a Second Brain core concept card."""
from __future__ import annotations

import argparse
from datetime import date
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


KNOWLEDGE_ID = "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-01-CORE-CONCEPTS-1BCCFF0BF261"
ASSET_REL = "70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology"
NEW_SOURCE_ID = "SRC-20260921-002"
NEW_SOURCE_REL = "00_知识源文件_SOURCE/SRC-20260921-002/forte-labs-concept-verification.md"
EXPECTED_PREHASHES = {
    "10_知识文档_KB/01-core-concepts-1bccff0bf261__20260917.md": "sha256:e12388ab6f9aa44b470f1dc7635d928f5d57fa9ba55b77b26924397e498ba2c3",
    "20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md": "sha256:b236e8c970ff0fcccd570c2198c847d836044a7df28cee3e8f8de41c3331c3dd",
    "20_治理索引_GOVERNANCE/SOURCE_INDEX.md": "sha256:2d705189969ed692562026bf40f4d4c24bc9b424f15321ec8fecd9570d954b04",
    "20_治理索引_GOVERNANCE/VERSION_INDEX.md": "sha256:4a52b8ab2b9526c7bedd858b89b9a22211861c8e45e2e9df82e1efe015718bdc",
    "20_治理索引_GOVERNANCE/TAG_INDEX.md": "sha256:2514c5b3ca1c5db36428e67b03b835b33446f940070b67b4ea75f29247171d4d",
}


def update_frontmatter(text: str, source_ids: list[str], reviewed_at: str) -> str:
    lines = text.splitlines(keepends=True)
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    updates = {
        "source_ids": json.dumps(source_ids, ensure_ascii=False),
        "source_ref": f'"{NEW_SOURCE_REL}"',
        "source_date": f'"{reviewed_at}"',
    }
    for key, value in updates.items():
        matches = [i for i, line in enumerate(lines[1:end], 1) if line.startswith(key + ":")]
        if len(matches) != 1:
            raise ValueError("frontmatter field drift: " + key)
        lines[matches[0]] = f"{key}: {value}\n"
    additions = {
        "known_gaps_preserved": "true",
        "verification_scope": '"forte_official_concepts_plus_paishu_synthesis"',
        "use_policy": '"qualified"',
        "title_collision_scope": '"distinct_semantic_assets_confirmed"',
        "rights_term_scope": '"internal_governance_boundary"',
    }
    for key, value in additions.items():
        if any(line.startswith(key + ":") for line in lines[1:end]):
            raise ValueError("frontmatter addition exists: " + key)
        lines.insert(end, f"{key}: {value}\n")
        end += 1
    return "".join(lines)


def validate_root(root: Path) -> None:
    errors = []
    for asset in validator.discover_assets(root):
        found, _ = validator.validate_asset(asset, root, date.today())
        errors.extend(found)
    if errors:
        raise ValueError("validation failed: " + "; ".join(errors[:3]))


def apply(root: Path, catalog_path: Path, diagnostics_path: Path,
          proposals_path: Path, reviewed_at: str, review_due_at: str,
          receipt: Path) -> dict:
    if receipt.exists():
        raise ValueError("receipt exists")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    docs = {row["knowledge_id"]: row for row in catalog["documents"]}
    diagnostics = {row["knowledge_id"]: row for row in
                   json.loads(diagnostics_path.read_text(encoding="utf-8"))["documents"]}
    proposals = {row["knowledge_id"]: row for row in
                 json.loads(proposals_path.read_text(encoding="utf-8"))["proposals"]}
    row = docs[KNOWLEDGE_ID]
    if diagnostics[KNOWLEDGE_ID]["diagnostic_class"] != "KQ3":
        raise ValueError("diagnostic drift")
    if set(proposals[KNOWLEDGE_ID]["proposed_actions"]) != {
            "request_or_confirm_source_date", "compare_same_title_distinct_content",
            "resolve_or_preserve_pending_markers"}:
        raise ValueError("proposal drift")
    asset = root / ASSET_REL
    targets = {asset / relative for relative in EXPECTED_PREHASHES}
    for path in targets:
        relative = path.relative_to(asset).as_posix()
        if validator.sha256_file(path) != EXPECTED_PREHASHES[relative]:
            raise ValueError("prehash drift: " + relative)
    source_path = asset / NEW_SOURCE_REL
    if not source_path.is_file() or source_path.is_symlink():
        raise ValueError("verification source missing")
    source_sha = validator.sha256_file(source_path)
    originals = {path: path.read_bytes() for path in targets}
    document = root / row["document_path"]
    text = document.read_text(encoding="utf-8")
    if text.count(boilerplate.BLOCK) != 1:
        raise ValueError("migration block drift")
    rewritten = activation.rewrite_document(text, reviewed_at, review_due_at)
    rewritten = rewritten.replace(boilerplate.BLOCK, "\n", 1)
    rewritten = rewritten.replace(fidelity.HISTORICAL_UNKNOWN_HASH_META, "")
    source_ids = list(row["source_ids"]) + [NEW_SOURCE_ID]
    rewritten = update_frontmatter(rewritten, source_ids, reviewed_at)
    replacements = {document: rewritten.encode("utf-8")}
    knowledge_index = asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"
    version_index = asset / validator.GOVERNANCE_DIR / "VERSION_INDEX.md"
    tag_index = asset / validator.GOVERNANCE_DIR / "TAG_INDEX.md"
    source_index = asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md"
    knowledge_text, count = tables.rewrite_table(
        originals[knowledge_index].decode("utf-8"),
        validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"], "knowledge_id",
        {KNOWLEDGE_ID: {"status": "active", "freshness_status": "current",
         "source_ids": ", ".join(source_ids), "last_verified_at": reviewed_at,
         "review_due_at": review_due_at}})
    if count != 1:
        raise ValueError("knowledge index coverage drift")
    replacements[knowledge_index] = knowledge_text.encode("utf-8")
    version_text, count = tables.rewrite_table(
        originals[version_index].decode("utf-8"),
        validator.INDEX_COLUMNS["VERSION_INDEX.md"], "knowledge_id",
        {KNOWLEDGE_ID: {"updated_at": reviewed_at}})
    if count != 1:
        raise ValueError("version index coverage drift")
    replacements[version_index] = version_text.encode("utf-8")
    replacements[tag_index] = activation.render_tag_index(
        asset, {KNOWLEDGE_ID}, reviewed_at).encode("utf-8")
    source_text = originals[source_index].decode("utf-8")
    if f"| {NEW_SOURCE_ID} |" in source_text:
        raise ValueError("new source already indexed")
    source_text = source_text.rstrip("\n") + "\n" + (
        f"| {NEW_SOURCE_ID} | {NEW_SOURCE_REL} | {source_sha} | 2026-09-21 | "
        f"2026-09-21 | internal | {KNOWLEDGE_ID} | official_method_sources; "
        "paishu_synthesis_boundary; distinct_title_scope; qualified_use |\n")
    replacements[source_index] = source_text.encode("utf-8")
    source_catalog = {item["global_source_key"]: item for item in catalog["sources"]}
    old_source_hashes = {}
    for source_id in row["source_ids"]:
        source = source_catalog[row["asset_path"] + "#" + source_id]
        path = asset / source["relative_path"]
        old_source_hashes[path] = validator.sha256_file(path)

    written = []
    try:
        for path in sorted(targets):
            if replacements[path] != originals[path]:
                activation.atomic_write(path, replacements[path])
                written.append(path)
        validate_root(root)
        if any(validator.sha256_file(path) != digest
               for path, digest in old_source_hashes.items()):
            raise ValueError("registered old source bytes changed")
        metadata = validator.parse_frontmatter(document)
        if (metadata.get("status") != "active" or metadata.get("source_date") != reviewed_at
                or metadata.get("title_collision_scope") != "distinct_semantic_assets_confirmed"):
            raise ValueError("activation incomplete")
        result = {
            "schema_version": "paishu/second-brain-core-concepts-web-activation-v1",
            "ok": True, "documents_activated": 1, "knowledge_id": KNOWLEDGE_ID,
            "new_source_id": NEW_SOURCE_ID, "new_source_sha256": source_sha,
            "reviewed_at": reviewed_at, "review_due_at": review_due_at,
            "use_policy": "qualified", "title_collision_resolved": True,
            "old_source_bytes_unchanged": True,
            "expected_prehashes": EXPECTED_PREHASHES,
            "posthashes": {str(path.relative_to(asset)): validator.sha256_file(path)
                           for path in sorted(targets)},
            "provider_called": False, "vector_changed": False,
        }
        activation.atomic_write(receipt, (json.dumps(
            result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
        return result
    except Exception:
        if receipt.exists():
            receipt.unlink()
        for path in reversed(written):
            activation.atomic_write(path, originals[path])
        raise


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
    result = apply(args.root.resolve(), args.catalog.resolve(), args.diagnostics.resolve(),
                   args.proposals.resolve(), args.reviewed_at, args.review_due_at,
                   args.receipt.resolve(strict=False))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
