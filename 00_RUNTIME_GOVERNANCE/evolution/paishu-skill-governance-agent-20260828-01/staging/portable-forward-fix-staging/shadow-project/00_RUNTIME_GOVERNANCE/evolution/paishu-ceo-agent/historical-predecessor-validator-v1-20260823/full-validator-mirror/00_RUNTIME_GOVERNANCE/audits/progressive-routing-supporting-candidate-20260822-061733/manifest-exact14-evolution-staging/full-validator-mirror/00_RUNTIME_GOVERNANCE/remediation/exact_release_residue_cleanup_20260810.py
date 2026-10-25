#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import stat
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
RECEIPT = PROJECT / "00_RUNTIME_GOVERNANCE/remediation/exact-release-residue-cleanup-20260810-receipt.json"
SAFE_FILE_NAMES = {".DS_Store"}
SAFE_DIR_NAMES = {"__pycache__", ".pytest_cache"}
SAFE_SUFFIXES = {".pyc", ".pyo"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_targets() -> list[Path]:
    targets: list[Path] = []
    for path in PROJECT.rglob("*"):
        rel = path.relative_to(PROJECT)
        if rel.parts and rel.parts[0] == ".git":
            continue
        if any(part == ".git" for part in rel.parts):
            continue
        if path.is_symlink():
            continue
        if path.is_dir() and path.name in SAFE_DIR_NAMES:
            targets.append(path)
        elif path.is_file() and (path.name in SAFE_FILE_NAMES or path.suffix in SAFE_SUFFIXES):
            targets.append(path)
    return sorted(set(targets), key=lambda p: (len(p.parts), str(p)), reverse=True)


def validate_target(path: Path) -> dict:
    resolved = path.resolve()
    if not (resolved == path.absolute().resolve()):
        raise SystemExit(f"non-canonical target: {path}")
    if not resolved.is_relative_to(PROJECT):
        raise SystemExit(f"target escapes project: {path}")
    if path.is_symlink():
        raise SystemExit(f"symlink target refused: {path}")
    rel = path.relative_to(PROJECT).as_posix()
    if path.is_file():
        if path.name not in SAFE_FILE_NAMES and path.suffix not in SAFE_SUFFIXES:
            raise SystemExit(f"unsafe file target: {rel}")
        return {
            "relative_path": rel,
            "kind": "file",
            "size": path.stat().st_size,
            "sha256": sha256_file(path),
        }
    if path.is_dir():
        if path.name not in SAFE_DIR_NAMES:
            raise SystemExit(f"unsafe directory target: {rel}")
        children = []
        for child in path.rglob("*"):
            if child.is_symlink():
                raise SystemExit(f"symlink inside safe directory refused: {child}")
            if child.is_file() and child.suffix not in SAFE_SUFFIXES:
                raise SystemExit(f"unsafe file inside safe directory: {child.relative_to(PROJECT)}")
            if child.is_dir() and child.name not in SAFE_DIR_NAMES:
                raise SystemExit(f"unsafe directory inside safe directory: {child.relative_to(PROJECT)}")
            children.append(child)
        return {
            "relative_path": rel,
            "kind": "directory",
            "child_count": len(children),
        }
    raise SystemExit(f"target disappeared or unsupported: {path}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--expected-count", type=int, required=True)
    args = parser.parse_args()

    targets = collect_targets()
    if len(targets) != args.expected_count:
        raise SystemExit(f"target count drift: expected {args.expected_count}, got {len(targets)}")
    records = [validate_target(path) for path in targets]
    if not args.apply:
        print(json.dumps({"target_count": len(records), "apply": False}, sort_keys=True))
        return 0

    deleted: list[str] = []
    for path in targets:
        if not path.exists():
            continue
        validate_target(path)
        if path.is_file():
            path.unlink()
            deleted.append(path.relative_to(PROJECT).as_posix())
        elif path.is_dir():
            shutil.rmtree(path)
            deleted.append(path.relative_to(PROJECT).as_posix())
    remaining = collect_targets()
    receipt = {
        "schema_version": "paishu/release-residue-cleanup-receipt-v1",
        "target_count": len(records),
        "deleted_count": len(deleted),
        "remaining_count": len(remaining),
        "deleted": deleted,
        "preimage": records,
        "destructive_scope": "project-local safe residue only: .DS_Store, __pycache__, .pytest_cache, .pyc, .pyo",
        "portable_runtime_source_files_touched": False,
        "current_package_payload_files_touched": False,
        "provider_or_network_used": False,
    }
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    RECEIPT.chmod(0o600)
    print(json.dumps({"deleted_count": len(deleted), "remaining_count": len(remaining), "receipt": str(RECEIPT)}, sort_keys=True))
    return 0 if not remaining else 1


if __name__ == "__main__":
    raise SystemExit(main())
