#!/usr/bin/env python3
"""Normalize the accountable owner of every Markdown-first knowledge asset."""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import validate_markdown_first_knowledge_assets as validator


class OwnerNormalizationError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise OwnerNormalizationError(message)


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def rewrite_frontmatter_owner(text: str, owner: str) -> str:
    lines = text.splitlines(keepends=True)
    require(bool(lines) and lines[0].strip() == "---", "missing frontmatter")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise OwnerNormalizationError("missing frontmatter closing delimiter") from exc
    matches = [index for index, line in enumerate(lines[1:end], 1)
               if line.startswith("owner:")]
    require(len(matches) == 1, "frontmatter must contain exactly one top-level owner")
    newline = "\r\n" if lines[matches[0]].endswith("\r\n") else "\n"
    lines[matches[0]] = f'owner: "{owner}"{newline}'
    return "".join(lines)


def rewrite_knowledge_index_owner(text: str, owner: str) -> tuple[str, int]:
    lines = text.splitlines(keepends=True)
    header_index = -1
    owner_index = -1
    for index, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            continue
        headers = [validator.clean_cell(cell) for cell in line.strip().strip("|").split("|")]
        if set(validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"]).issubset(headers):
            header_index, owner_index = index, headers.index("owner")
            break
    require(header_index >= 0, "knowledge index table not found")
    changed = 0
    for index in range(header_index + 2, len(lines)):
        line = lines[index]
        if not line.lstrip().startswith("|"):
            break
        newline = "\r\n" if line.endswith("\r\n") else "\n"
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        require(len(cells) > owner_index, "knowledge index row is malformed")
        cells[owner_index] = owner
        lines[index] = "| " + " | ".join(cells) + " |" + newline
        changed += 1
    require(changed > 0, "knowledge index has no data rows")
    return "".join(lines), changed


def atomic_write(path: Path, data: bytes) -> None:
    descriptor, temporary_name = tempfile.mkstemp(prefix="." + path.name + ".owner-", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def validation_snapshot(root: Path) -> tuple[list[Path], list[Path], list[str]]:
    assets = validator.discover_assets(root)
    documents = sorted(path for asset in assets
                       for path in (asset / validator.KNOWLEDGE_DIR).rglob("*.md"))
    indexes = [asset / validator.GOVERNANCE_DIR / "KNOWLEDGE_INDEX.md" for asset in assets]
    errors: list[str] = []
    for asset in assets:
        asset_errors, _ = validator.validate_asset(asset, root, date.today())
        errors.extend(asset_errors)
    return documents, indexes, errors


def apply(root: Path, owner: str, receipt: Path | None = None,
          expected_assets: int = 80, expected_documents: int = 763) -> dict:
    require(root.is_dir() and not root.is_symlink(), "root missing or symlinked")
    require(owner == "PAISHU", "this governed migration requires owner PAISHU")
    documents, indexes, errors = validation_snapshot(root)
    require(not errors, "preflight validation failed")
    require(len(indexes) == expected_assets, "unexpected asset count")
    require(len(documents) == expected_documents, "unexpected document count")
    targets = documents + indexes
    require(all(path.is_file() and not path.is_symlink() for path in targets),
            "target missing or symlinked")
    originals = {path: path.read_bytes() for path in targets}
    sources = [path for asset in validator.discover_assets(root)
               for path in validator.relative_files(asset / validator.SOURCE_DIR)]
    source_hashes = {path: validator.sha256_file(path) for path in sources}
    core_hashes = {path: sha256_bytes(fidelity.extract_core(
        originals[path].decode("utf-8")).encode("utf-8")) for path in documents}
    replacements: dict[Path, bytes] = {}
    index_rows = 0
    for path in documents:
        replacements[path] = rewrite_frontmatter_owner(
            originals[path].decode("utf-8"), owner).encode("utf-8")
    for path in indexes:
        rewritten, rows = rewrite_knowledge_index_owner(originals[path].decode("utf-8"), owner)
        replacements[path] = rewritten.encode("utf-8")
        index_rows += rows
    require(index_rows == expected_documents, "knowledge index coverage mismatch")
    written: list[Path] = []
    try:
        for path in targets:
            if replacements[path] != originals[path]:
                atomic_write(path, replacements[path])
                written.append(path)
        post_documents, post_indexes, post_errors = validation_snapshot(root)
        require(not post_errors, "post-write validation failed")
        require(post_documents == documents and post_indexes == indexes, "asset set drift")
        require(all(validator.parse_frontmatter(path)["owner"] == owner for path in documents),
                "document owner normalization incomplete")
        for path in indexes:
            rows = validator.parse_markdown_table(path, validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"])
            require(all(validator.clean_cell(row["owner"]) == owner for row in rows),
                    "knowledge index owner normalization incomplete")
        require(all(validator.sha256_file(path) == digest for path, digest in source_hashes.items()),
                "source evidence changed")
        require(all(sha256_bytes(fidelity.extract_core(path.read_text(encoding="utf-8")).encode("utf-8"))
                    == digest for path, digest in core_hashes.items()), "core knowledge changed")
    except Exception:
        for path in reversed(written):
            atomic_write(path, originals[path])
        raise
    result = {
        "schema_version": "paishu/markdown-first-owner-normalization-receipt-v1",
        "ok": True,
        "knowledge_base_owner": owner,
        "asset_count": len(indexes),
        "document_count": len(documents),
        "knowledge_index_row_count": index_rows,
        "changed_file_count": len(written),
        "source_file_count": len(sources),
        "source_bytes_unchanged": True,
        "core_knowledge_unchanged": True,
        "review_state_changed": False,
        "boundary": "formal knowledge owner metadata and asset knowledge indexes only",
    }
    if receipt:
        require(not receipt.exists(), "receipt output already exists")
        require(receipt.parent.is_dir() and not receipt.parent.is_symlink(), "receipt parent invalid")
        atomic_write(receipt, (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply:
        print("--apply is required")
        return 2
    try:
        result = apply(args.root.resolve(), args.owner,
                       args.receipt.resolve(strict=False) if args.receipt else None)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OwnerNormalizationError, OSError, UnicodeError, ValueError, KeyError) as exc:
        print("owner normalization refused: " + str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
