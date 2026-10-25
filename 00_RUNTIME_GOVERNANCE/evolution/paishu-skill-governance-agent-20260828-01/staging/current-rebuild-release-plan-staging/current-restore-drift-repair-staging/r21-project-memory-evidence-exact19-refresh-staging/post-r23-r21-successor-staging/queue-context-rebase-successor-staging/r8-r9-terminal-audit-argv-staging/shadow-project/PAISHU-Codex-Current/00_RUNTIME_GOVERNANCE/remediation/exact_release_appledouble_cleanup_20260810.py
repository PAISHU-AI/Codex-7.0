#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[2]
RECEIPT = PROJECT / "00_RUNTIME_GOVERNANCE/remediation/exact-release-appledouble-cleanup-20260810-receipt.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_under_git(path: Path) -> bool:
    try:
        rel = path.relative_to(PROJECT)
    except ValueError:
        return True
    return ".git" in rel.parts


def is_inside_macosx(path: Path) -> bool:
    try:
        rel = path.relative_to(PROJECT)
    except ValueError:
        return False
    return "__MACOSX" in rel.parts


def collect_targets() -> list[Path]:
    macosx_dirs: list[Path] = []
    appledouble_files: list[Path] = []
    for path in PROJECT.rglob("*"):
        if is_under_git(path) or path.is_symlink():
            continue
        if path.is_dir() and path.name == "__MACOSX":
            macosx_dirs.append(path)
            continue
        if path.is_file() and path.name.startswith("._") and not is_inside_macosx(path):
            appledouble_files.append(path)
    # Delete standalone files first; each __MACOSX directory is then removed as a unit.
    return sorted(appledouble_files, key=str, reverse=True) + sorted(macosx_dirs, key=lambda p: (len(p.parts), str(p)), reverse=True)


def validate_target(path: Path) -> dict:
    resolved = path.resolve()
    if not resolved.is_relative_to(PROJECT):
        raise SystemExit(f"target escapes project: {path}")
    if is_under_git(path):
        raise SystemExit(f"git target refused: {path}")
    if path.is_symlink():
        raise SystemExit(f"symlink target refused: {path}")
    rel = path.relative_to(PROJECT).as_posix()
    if path.is_file():
        if not path.name.startswith("._"):
            raise SystemExit(f"unsafe non-AppleDouble file target: {rel}")
        return {
            "relative_path": rel,
            "kind": "appledouble_file",
            "size": path.stat().st_size,
            "sha256": sha256_file(path),
        }
    if path.is_dir():
        if path.name != "__MACOSX":
            raise SystemExit(f"unsafe directory target: {rel}")
        file_records: list[dict] = []
        dir_count = 0
        for child in path.rglob("*"):
            if child.is_symlink():
                raise SystemExit(f"symlink inside __MACOSX refused: {child}")
            if child.is_dir():
                dir_count += 1
                continue
            if not child.is_file():
                raise SystemExit(f"unsupported entry inside __MACOSX: {child}")
            if not child.name.startswith("._"):
                raise SystemExit(f"non-AppleDouble file inside __MACOSX: {child.relative_to(PROJECT)}")
            file_records.append(
                {
                    "relative_path": child.relative_to(PROJECT).as_posix(),
                    "size": child.stat().st_size,
                    "sha256": sha256_file(child),
                }
            )
        return {
            "relative_path": rel,
            "kind": "macosx_directory",
            "directory_count": dir_count,
            "file_count": len(file_records),
            "files": file_records,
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
        print(
            json.dumps(
                {
                    "apply": False,
                    "target_count": len(records),
                    "macosx_directories": sum(1 for row in records if row["kind"] == "macosx_directory"),
                    "standalone_appledouble_files": sum(1 for row in records if row["kind"] == "appledouble_file"),
                },
                sort_keys=True,
            )
        )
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
        "schema_version": "paishu/release-appledouble-cleanup-receipt-v1",
        "target_count": len(records),
        "deleted_count": len(deleted),
        "remaining_count": len(remaining),
        "deleted": deleted,
        "preimage": records,
        "destructive_scope": "project-local AppleDouble publishing residue only: __MACOSX directories and standalone ._* files",
        "source_zip_payload_touched": False,
        "portable_runtime_source_files_touched": False,
        "current_package_payload_files_touched": False,
        "provider_or_network_used": False,
    }
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    RECEIPT.chmod(0o600)
    print(
        json.dumps(
            {
                "deleted_count": len(deleted),
                "remaining_count": len(remaining),
                "receipt": str(RECEIPT),
            },
            sort_keys=True,
        )
    )
    return 0 if not remaining else 1


if __name__ == "__main__":
    raise SystemExit(main())
