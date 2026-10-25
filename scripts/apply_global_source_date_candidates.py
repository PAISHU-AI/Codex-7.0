#!/usr/bin/env python3
"""Apply only unambiguous, all-source explicit date candidates transactionally."""
from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/global-source-date-apply-receipt-v1"
SAFE_EVIDENCE_TYPES = {"source_date", "user_instruction", "captured_at", "organized_at"}


class SourceDateApplyError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SourceDateApplyError(message)


def atomic_write(path: Path, data: bytes) -> None:
    descriptor, temporary_name = tempfile.mkstemp(prefix="." + path.name + ".source-date-", dir=path.parent)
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


def rewrite_frontmatter(text: str, source_date: str, updated_at: str) -> str:
    lines = text.splitlines(keepends=True)
    require(lines and lines[0].strip() == "---", "missing frontmatter")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise SourceDateApplyError("missing frontmatter closing delimiter") from exc
    for key, value in (("source_date", f'"{source_date}"'), ("updated_at", f'"{updated_at}"')):
        matches = [index for index, line in enumerate(lines[1:end], 1) if line.startswith(key + ":")]
        require(len(matches) == 1, f"frontmatter requires one {key}")
        index = matches[0]
        if key == "source_date":
            current = lines[index].split(":", 1)[1].strip().strip("'\"").casefold()
            require(current in {"null", "none", "~", ""} or current == source_date,
                    "source_date is already a different value")
        newline = "\r\n" if lines[index].endswith("\r\n") else "\n"
        lines[index] = f"{key}: {value}{newline}"
    return "".join(lines)


def rewrite_table(text: str, required: tuple[str, ...], key_column: str,
                  updates: dict[str, dict[str, str]]) -> tuple[str, int]:
    lines = text.splitlines(keepends=True)
    header_index = -1
    headers: list[str] = []
    for index, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            continue
        candidate = [validator.clean_cell(cell) for cell in line.strip().strip("|").split("|")]
        if set(required).issubset(candidate):
            header_index, headers = index, candidate
            break
    require(header_index >= 0 and key_column in headers, "governance table not found")
    changed = 0
    seen = set()
    for index in range(header_index + 2, len(lines)):
        line = lines[index]
        if not line.lstrip().startswith("|"):
            break
        newline = "\r\n" if line.endswith("\r\n") else "\n"
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        require(len(cells) == len(headers), "governance table row malformed")
        row = dict(zip(headers, cells))
        key = validator.clean_cell(row[key_column])
        if key not in updates:
            continue
        for field, value in updates[key].items():
            require(field in headers, "governance update field missing")
            field_index = headers.index(field)
            if field == "source_date":
                current = validator.clean_cell(cells[field_index]).casefold()
                require(current in validator.NULLS or current == value,
                        "source index already has a different source_date")
            cells[field_index] = value
        lines[index] = "| " + " | ".join(cells) + " |" + newline
        seen.add(key)
        changed += 1
    require(seen == set(updates), "governance update coverage mismatch")
    return "".join(lines), changed


def select(catalog: dict, remediation: dict) -> list[dict]:
    catalog_by_id = {row["knowledge_id"]: row for row in catalog["documents"]}
    selected = []
    for row in remediation["documents"]:
        if row["remediation_status"] != "single_candidate_review":
            continue
        document = catalog_by_id[row["knowledge_id"]]
        types = {item["evidence_type"] for item in row["candidates"]}
        source_keys = {item["global_source_key"] for item in row["candidates"]}
        expected_keys = {document["asset_path"] + "#" + source_id for source_id in document["source_ids"]}
        if types and types.issubset(SAFE_EVIDENCE_TYPES) and source_keys == expected_keys:
            selected.append({**row, "catalog_document": document})
    return sorted(selected, key=lambda row: row["knowledge_id"].encode("utf-8"))


def validate_root(root: Path) -> list[str]:
    errors = []
    for asset in validator.discover_assets(root):
        asset_errors, _ = validator.validate_asset(asset, root, date.today())
        errors.extend(asset_errors)
    return errors


def apply(root: Path, catalog_path: Path, remediation_path: Path,
          business_date: str, receipt: Path | None) -> dict:
    date.fromisoformat(business_date)
    require(root.is_dir() and not root.is_symlink(), "root missing or symlinked")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    remediation = json.loads(remediation_path.read_text(encoding="utf-8"))
    require(catalog.get("schema_version") == "paishu/markdown-first-global-catalog-v1",
            "catalog schema mismatch")
    require(remediation.get("schema_version") == "paishu/global-source-date-remediation-v1",
            "remediation schema mismatch")
    require(not validate_root(root), "preflight validation failed")
    selected = select(catalog, remediation)
    require(len(selected) == 42, "strict source-date candidate count drift")
    sources = {row["global_source_key"]: row for row in catalog["sources"]}
    target_documents: dict[Path, tuple[str, str]] = {}
    source_updates: dict[Path, dict[str, dict[str, str]]] = {}
    version_updates: dict[Path, dict[str, dict[str, str]]] = {}
    source_hashes = {}
    core_hashes = {}
    for row in selected:
        document = row["catalog_document"]
        path = root / document["document_path"]
        require(path.is_file() and not path.is_symlink(), "selected document missing")
        metadata = validator.parse_frontmatter(path)
        require(metadata.get("owner") == "PAISHU"
                and metadata.get("status") == "review"
                and metadata.get("freshness_status") == "pending_review",
                "selected document governance drift")
        target_documents[path] = (row["proposed_source_date"], business_date)
        core_hashes[path] = common.sha256_file(path), fidelity.extract_core(path.read_text(encoding="utf-8"))
        asset = root / document["asset_path"]
        source_index = asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md"
        version_index = asset / validator.GOVERNANCE_DIR / "VERSION_INDEX.md"
        for source_id in document["source_ids"]:
            key = document["asset_path"] + "#" + source_id
            source = sources[key]
            source_path = asset / source["relative_path"]
            source_hashes[source_path] = validator.sha256_file(source_path)
            source_updates.setdefault(source_index, {})[source_id] = {
                "source_date": row["proposed_source_date"]}
        version_updates.setdefault(version_index, {})[document["knowledge_id"]] = {
            "updated_at": business_date}
    targets = sorted(set(target_documents) | set(source_updates) | set(version_updates))
    require(all(path.is_file() and not path.is_symlink() for path in targets),
            "target missing or symlinked")
    originals = {path: path.read_bytes() for path in targets}
    replacements: dict[Path, bytes] = {}
    for path, (source_date, updated_at) in target_documents.items():
        replacements[path] = rewrite_frontmatter(
            originals[path].decode("utf-8"), source_date, updated_at).encode("utf-8")
    source_rows_changed = 0
    for path, updates in source_updates.items():
        text, changed = rewrite_table(originals[path].decode("utf-8"),
                                      validator.INDEX_COLUMNS["SOURCE_INDEX.md"],
                                      "source_id", updates)
        replacements[path] = text.encode("utf-8")
        source_rows_changed += changed
    version_rows_changed = 0
    for path, updates in version_updates.items():
        text, changed = rewrite_table(originals[path].decode("utf-8"),
                                      validator.INDEX_COLUMNS["VERSION_INDEX.md"],
                                      "knowledge_id", updates)
        replacements[path] = text.encode("utf-8")
        version_rows_changed += changed
    written = []
    try:
        for path in targets:
            if replacements[path] != originals[path]:
                atomic_write(path, replacements[path])
                written.append(path)
        require(not validate_root(root), "post-write validation failed")
        for path, (source_date, updated_at) in target_documents.items():
            metadata = validator.parse_frontmatter(path)
            require(metadata["source_date"] == source_date and metadata["updated_at"] == updated_at,
                    "document date application incomplete")
            require(metadata["last_verified_at"].casefold() in validator.NULLS,
                    "last_verified_at changed unexpectedly")
            require(fidelity.extract_core(path.read_text(encoding="utf-8")) == core_hashes[path][1],
                    "core knowledge changed")
        require(all(validator.sha256_file(path) == digest for path, digest in source_hashes.items()),
                "source bytes changed")
    except Exception:
        for path in reversed(written):
            atomic_write(path, originals[path])
        raise
    result = {"schema_version": SCHEMA, "ok": True, "business_date": business_date,
              "documents_updated": len(target_documents),
              "source_index_rows_updated": source_rows_changed,
              "version_index_rows_updated": version_rows_changed,
              "files_changed": len(written), "knowledge_base_owner": "PAISHU",
              "source_bytes_unchanged": True, "core_knowledge_unchanged": True,
              "last_verified_at_changed": False, "status_changed": False,
              "current_action": False, "vector_action": False, "provider_called": False,
              "boundary": "source_date and updated_at metadata only for all-source explicit candidates"}
    if receipt:
        require(not receipt.exists(), "receipt already exists")
        atomic_write(receipt, (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--remediation", type=Path, required=True)
    parser.add_argument("--business-date", required=True)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if not args.apply:
        print("--apply is required", file=sys.stderr)
        return 2
    try:
        result = apply(args.root.resolve(), args.catalog.resolve(), args.remediation.resolve(),
                       args.business_date, args.receipt.resolve(strict=False) if args.receipt else None)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (SourceDateApplyError, common.CandidateError, OSError, UnicodeError,
            ValueError, KeyError, TypeError) as exc:
        print("source-date apply refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
