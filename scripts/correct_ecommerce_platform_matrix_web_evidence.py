#!/usr/bin/env python3
"""Attach corrected web evidence without changing registered source bytes."""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_ecommerce_platform_matrix_web_verified as original
from scripts import activate_markdown_first_kq4_documents as activation
from scripts import apply_global_source_date_candidates as tables
from scripts import validate_markdown_first_knowledge_assets as validator


NEW_SOURCE_ID = "SRC-20260921-003"
NEW_SOURCE_REL = "00_知识源文件_SOURCE/SRC-20260921-003/official-web-verification-correction.md"
EXPECTED_PREHASHES = {
    "00-platform-matrix-8c30f2dcc120__20260917.md": "sha256:be05b7cf6309eae91fcb01031ead822f6f692ebbaa327511093430d7b7da8fdd",
    "02-platform-role-scorecard-3cdeaab232ed__20260917.md": "sha256:32aa9cdd8daf4379258a3c9ae3d383e034361050352bf4dc14682356659f0e2b",
    "KNOWLEDGE_INDEX.md": "sha256:676d6449e4eab9e1983dd267f69001bd85e662cdf8bec5af48d9ac82230a9e12",
    "SOURCE_INDEX.md": "sha256:de38bfb6ab50870f3965bf7be703a47ecd191043db3e356c73d991ccb7014450",
}


def rewrite_document(text: str) -> str:
    lines = text.splitlines(keepends=True)
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    source_line = next(i for i, line in enumerate(lines[1:end], 1)
                       if line.startswith("source_ids:"))
    source_ids = validator.split_values(lines[source_line].split(":", 1)[1])
    if original.NEW_SOURCE_ID not in source_ids or NEW_SOURCE_ID in source_ids:
        raise ValueError("source correction state drift")
    source_ids.append(NEW_SOURCE_ID)
    lines[source_line] = "source_ids: " + json.dumps(source_ids, ensure_ascii=False) + "\n"
    ref_line = next(i for i, line in enumerate(lines[1:end], 1)
                    if line.startswith("source_ref:"))
    lines[ref_line] = f'source_ref: "{NEW_SOURCE_REL}"\n'
    lines.insert(end, f'evidence_correction_source: "{NEW_SOURCE_ID}"\n')
    return "".join(lines)


def append_corrected_source(text: str, sha256: str) -> str:
    if f"| {NEW_SOURCE_ID} |" in text:
        raise ValueError("corrected source already indexed")
    linked = ", ".join(sorted(original.IDS))
    row = (
        f"| {NEW_SOURCE_ID} | {NEW_SOURCE_REL} | {sha256} | 2026-09-21 | "
        f"2026-09-21 | internal | {linked} | corrected_web_verification; "
        "qualified_use; mixed_read_status; supersedes_source_record_SRC-20260921-002 |\n"
    )
    return text.rstrip("\n") + "\n" + row


def validate_root(root: Path) -> None:
    errors = []
    for asset in validator.discover_assets(root):
        found, _ = validator.validate_asset(asset, root, date.today())
        errors.extend(found)
    if errors:
        raise ValueError("knowledge validation failed: " + "; ".join(errors[:3]))


def apply(root: Path, receipt: Path) -> dict:
    if receipt.exists():
        raise ValueError("receipt exists")
    asset = root / original.ASSET_REL
    source_path = asset / NEW_SOURCE_REL
    if not source_path.is_file() or source_path.is_symlink():
        raise ValueError("corrected source missing")
    source_sha = validator.sha256_file(source_path)
    documents = sorted((asset / validator.KNOWLEDGE_DIR).glob("*.md"))
    selected = []
    for path in documents:
        metadata = validator.parse_frontmatter(path)
        if metadata["knowledge_id"] in original.IDS:
            selected.append(path)
    if len(selected) != 2:
        raise ValueError("selected document count drift")
    knowledge_index = asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md"
    source_index = asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md"
    targets = set(selected) | {knowledge_index, source_index}
    for path in targets:
        expected = EXPECTED_PREHASHES.get(path.name)
        if expected is None or validator.sha256_file(path) != expected:
            raise ValueError("prehash drift: " + str(path))

    originals = {path: path.read_bytes() for path in targets}
    replacements = {path: rewrite_document(originals[path].decode("utf-8")).encode("utf-8")
                    for path in selected}
    updates = defaultdict(dict)
    for path in selected:
        metadata = validator.parse_frontmatter(path)
        source_ids = validator.split_values(metadata["source_ids"]) + [NEW_SOURCE_ID]
        updates[metadata["knowledge_id"]] = {"source_ids": ", ".join(source_ids)}
    text, count = tables.rewrite_table(
        originals[knowledge_index].decode("utf-8"),
        validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"], "knowledge_id", updates)
    if count != 2:
        raise ValueError("knowledge index correction coverage drift")
    replacements[knowledge_index] = text.encode("utf-8")
    source_text, count = tables.rewrite_table(
        originals[source_index].decode("utf-8"),
        validator.INDEX_COLUMNS["SOURCE_INDEX.md"], "source_id",
        {original.NEW_SOURCE_ID: {"status":
         "superseded_evidence_record; use_SRC-20260921-003; original_bytes_preserved"}})
    if count != 1:
        raise ValueError("old source status coverage drift")
    replacements[source_index] = append_corrected_source(source_text, source_sha).encode("utf-8")

    old_sources = {}
    source_dir = asset / validator.SOURCE_DIR
    for path in source_dir.rglob("*"):
        if path.is_file() and path != source_path:
            old_sources[path] = validator.sha256_file(path)
    written = []
    try:
        for path in sorted(targets):
            activation.atomic_write(path, replacements[path])
            written.append(path)
        validate_root(root)
        if any(validator.sha256_file(path) != digest
               for path, digest in old_sources.items()):
            raise ValueError("registered old source bytes changed")
        posthashes = {str(path.relative_to(root)): validator.sha256_file(path)
                      for path in sorted(targets)}
        result = {
            "schema_version": "paishu/ecommerce-platform-matrix-evidence-correction-v1",
            "ok": True,
            "knowledge_ids": sorted(original.IDS),
            "superseded_source_record": original.NEW_SOURCE_ID,
            "corrected_source_id": NEW_SOURCE_ID,
            "corrected_source_sha256": source_sha,
            "old_source_bytes_unchanged": True,
            "expected_prehashes": EXPECTED_PREHASHES,
            "posthashes": posthashes,
            "provider_called": False,
            "vector_changed": False,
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
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply:
        raise SystemExit("--apply is required")
    print(json.dumps(apply(args.root.resolve(), args.receipt.resolve(strict=False)),
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
