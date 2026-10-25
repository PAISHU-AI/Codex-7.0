#!/usr/bin/env python3
"""Remove obsolete migration-candidate boilerplate from the accepted active cohort."""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import json
import os
from pathlib import Path
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_global_source_date_candidates as table_tools
from scripts import validate_markdown_first_knowledge_assets as validator


BLOCK = """\n\n## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
"""


def atomic_write(path: Path, value: bytes) -> None:
    fd, name = tempfile.mkstemp(prefix="." + path.name + ".clean-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(value); handle.flush(); os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists(): temporary.unlink()


def set_frontmatter_date(text: str, key: str, value: str) -> str:
    lines = text.splitlines(keepends=True)
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    matches = [i for i, line in enumerate(lines[1:end], 1) if line.startswith(key + ":")]
    if len(matches) != 1: raise ValueError("frontmatter field mismatch: " + key)
    i = matches[0]; newline = "\r\n" if lines[i].endswith("\r\n") else "\n"
    lines[i] = f'{key}: "{value}"{newline}'
    return "".join(lines)


def apply(root: Path, catalog_path: Path, activation_path: Path,
          updated_at: str, receipt_path: Path) -> dict:
    date.fromisoformat(updated_at)
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    activation = json.loads(activation_path.read_text(encoding="utf-8"))
    selected = set(activation["knowledge_ids"])
    if len(selected) != 21: raise ValueError("activation cohort drift")
    documents = {row["knowledge_id"]: row for row in catalog["documents"]}
    replacements: dict[Path, bytes] = {}
    version_updates: dict[Path, dict] = defaultdict(dict)
    source_hashes = {}
    sources = {row["global_source_key"]: row for row in catalog["sources"]}
    for knowledge_id in sorted(selected):
        row = documents[knowledge_id]
        path = root / row["document_path"]
        text = path.read_text(encoding="utf-8")
        if text.count(BLOCK) != 1: raise ValueError("candidate block mismatch: " + knowledge_id)
        rewritten = set_frontmatter_date(text.replace(BLOCK, "\n"), "updated_at", updated_at)
        replacements[path] = rewritten.encode("utf-8")
        asset = root / row["asset_path"]
        version_updates[asset / validator.GOVERNANCE_DIR / "VERSION_INDEX.md"][knowledge_id] = {
            "updated_at": updated_at}
        for source_id in row["source_ids"]:
            source = sources[row["asset_path"] + "#" + source_id]
            source_path = asset / source["relative_path"]
            source_hashes[source_path] = validator.sha256_file(source_path)
    for path, updates in version_updates.items():
        rewritten, count = table_tools.rewrite_table(
            path.read_text(encoding="utf-8"), validator.INDEX_COLUMNS["VERSION_INDEX.md"],
            "knowledge_id", updates)
        if count != len(updates): raise ValueError("version index coverage mismatch")
        replacements[path] = rewritten.encode("utf-8")
    originals = {path: path.read_bytes() for path in replacements}
    written = []
    try:
        for path in sorted(replacements):
            if replacements[path] != originals[path]:
                atomic_write(path, replacements[path]); written.append(path)
        for knowledge_id in selected:
            text = (root / documents[knowledge_id]["document_path"]).read_text(encoding="utf-8")
            if BLOCK in text or "non-current review candidate" in text:
                raise ValueError("candidate text remains: " + knowledge_id)
        if any(validator.sha256_file(path) != digest for path, digest in source_hashes.items()):
            raise ValueError("source bytes changed")
    except Exception:
        for path in reversed(written): atomic_write(path, originals[path])
        raise
    result = {"schema_version": "paishu/active-candidate-boilerplate-removal-v1",
              "ok": True, "documents_cleaned": 21, "files_changed": len(written),
              "updated_at": updated_at, "source_bytes_unchanged": True,
              "removed_text": "migration-candidate boilerplate only",
              "provider_called": False, "vector_changed": False}
    if receipt_path.exists(): raise ValueError("receipt already exists")
    atomic_write(receipt_path, (json.dumps(result, ensure_ascii=False,
                                           sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--activation", type=Path, required=True)
    parser.add_argument("--updated-at", required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.apply: raise SystemExit("--apply is required")
    result = apply(args.root.resolve(), args.catalog.resolve(), args.activation.resolve(),
                   args.updated_at, args.receipt.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
