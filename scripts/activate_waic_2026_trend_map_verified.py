#!/usr/bin/env python3
"""Activate the bounded WAIC 2026 speech-synthesis trend map."""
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


KNOWLEDGE_ID = "KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-01-TREND-MAP-B1BF3C531F67"
ASSET_REL = "70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends"
NEW_SOURCE_ID = "SRC-20260921-002"
NEW_SOURCE_REL = "00_知识源文件_SOURCE/SRC-20260921-002/waic-2026-trend-verification.md"
EXPECTED_PREHASHES = {
    "10_知识文档_KB/01-trend-map-b1bf3c531f67__20260917.md": "sha256:325536ef9040c1f39f07da1bf08cf8dac8789697900bc3763da0acea294c70ac",
    "20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md": "sha256:7980caf5ed1fdb2dbeb148f0ef31d87abf28dd438a92dc9669b1fcc3b11e4249",
    "20_治理索引_GOVERNANCE/SOURCE_INDEX.md": "sha256:af1af145ad37cca37d048bfcbe6d1b349ffd8d4b6fe7f353c05b17c5c5db1efc",
    "20_治理索引_GOVERNANCE/VERSION_INDEX.md": "sha256:66828790f3fb2bef08db6c5b3e06094bd4f1f84073a39b505b839f3dc1ffa686",
    "20_治理索引_GOVERNANCE/TAG_INDEX.md": "sha256:d0082d9477ce1fe1b0df07086b47180de27a7374f7e67dbc942a35a64a8ed878",
}


def validate_root(root: Path) -> None:
    errors = []
    for asset in validator.discover_assets(root):
        found, _ = validator.validate_asset(asset, root, date.today())
        errors.extend(found)
    if errors:
        raise ValueError("validation failed: " + "; ".join(errors[:3]))


def rewrite_metadata(text: str, source_ids: list[str], reviewed_at: str) -> str:
    lines = text.splitlines(keepends=True)
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    values = {
        "source_ids": json.dumps(source_ids, ensure_ascii=False),
        "source_ref": f'"{NEW_SOURCE_REL}"',
        "source_date": f'"{reviewed_at}"',
    }
    for key, value in values.items():
        indexes = [i for i, line in enumerate(lines[1:end], 1) if line.startswith(key + ":")]
        if len(indexes) != 1:
            raise ValueError("frontmatter drift: " + key)
        lines[indexes[0]] = f"{key}: {value}\n"
    additions = {
        "known_gaps_preserved": "true",
        "verification_scope": '"waic_2026_speech_synthesis_snapshot"',
        "use_policy": '"qualified"',
        "high_stakes_use": '"hold_for_independent_review"',
        "rights_term_scope": '"internal_governance_boundary"',
    }
    for key, value in additions.items():
        lines.insert(end, f"{key}: {value}\n")
        end += 1
    return "".join(lines)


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
    if proposals[KNOWLEDGE_ID]["proposed_actions"] != ["request_or_confirm_source_date"]:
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
    rewritten = rewrite_metadata(rewritten, source_ids, reviewed_at)
    replacements = {document: rewritten.encode("utf-8")}
    knowledge_index = asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"
    version_index = asset / validator.GOVERNANCE_DIR / "VERSION_INDEX.md"
    tag_index = asset / validator.GOVERNANCE_DIR / "TAG_INDEX.md"
    source_index = asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md"
    knowledge_text, count = tables.rewrite_table(
        originals[knowledge_index].decode("utf-8"), validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],
        "knowledge_id", {KNOWLEDGE_ID: {"status": "active", "freshness_status": "current",
        "source_ids": ", ".join(source_ids), "last_verified_at": reviewed_at,
        "review_due_at": review_due_at}})
    if count != 1:
        raise ValueError("knowledge index coverage drift")
    replacements[knowledge_index] = knowledge_text.encode("utf-8")
    version_text, count = tables.rewrite_table(
        originals[version_index].decode("utf-8"), validator.INDEX_COLUMNS["VERSION_INDEX.md"],
        "knowledge_id", {KNOWLEDGE_ID: {"updated_at": reviewed_at}})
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
        f"2026-09-21 | internal | {KNOWLEDGE_ID} | pdf_page_verification; "
        "official_cross_check; speech_snapshot; qualified_use |\n")
    replacements[source_index] = source_text.encode("utf-8")
    source_catalog = {item["global_source_key"]: item for item in catalog["sources"]}
    old_hashes = {}
    for source_id in row["source_ids"]:
        source = source_catalog[row["asset_path"] + "#" + source_id]
        path = asset / source["relative_path"]
        old_hashes[path] = validator.sha256_file(path)
    written = []
    try:
        for path in sorted(targets):
            if replacements[path] != originals[path]:
                activation.atomic_write(path, replacements[path])
                written.append(path)
        validate_root(root)
        if any(validator.sha256_file(path) != digest for path, digest in old_hashes.items()):
            raise ValueError("registered old source bytes changed")
        result = {
            "schema_version": "paishu/waic-2026-trend-map-activation-v1", "ok": True,
            "documents_activated": 1, "knowledge_id": KNOWLEDGE_ID,
            "new_source_id": NEW_SOURCE_ID, "new_source_sha256": source_sha,
            "reviewed_at": reviewed_at, "review_due_at": review_due_at,
            "verification_scope": "waic_2026_speech_synthesis_snapshot",
            "use_policy": "qualified", "high_stakes_use": "hold_for_independent_review",
            "old_source_bytes_unchanged": True, "expected_prehashes": EXPECTED_PREHASHES,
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
