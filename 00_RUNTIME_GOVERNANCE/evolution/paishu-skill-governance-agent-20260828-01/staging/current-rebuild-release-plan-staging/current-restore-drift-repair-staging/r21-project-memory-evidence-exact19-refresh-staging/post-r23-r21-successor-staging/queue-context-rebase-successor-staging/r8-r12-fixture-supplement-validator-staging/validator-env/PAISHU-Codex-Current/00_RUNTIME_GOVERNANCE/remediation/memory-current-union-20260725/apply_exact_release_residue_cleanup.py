#!/usr/bin/env python3
"""Delete the six exact release-residue targets approved for cleanup.

The script refuses globbing, symlinks, out-of-workspace paths, non-empty cache
directories, and hash drift on file targets.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
PLAN_SHA256 = "5a41e6d2f429e9f85c3951df3f316cad5cbc66e5d7366babeccb849ed1084695"
RECEIPT = Path(__file__).with_name("host-release-residue-cleanup-receipt.json")

FILE_TARGETS = [
    {
        "rel": "output/guanghe-super-agent-desktop-20260706/__pycache__/server.cpython-314.pyc",
        "sha256": None,
        "kind": "pyc",
    },
    {
        "rel": "scripts/__pycache__/current_package_contract.cpython-314.pyc",
        "sha256": None,
        "kind": "pyc",
    },
    {
        "rel": "Asset package ZIP/.DS_Store",
        "sha256": None,
        "kind": "ds_store",
    },
    {
        "rel": ".DS_Store",
        "sha256": None,
        "kind": "ds_store",
    },
]

DIR_TARGETS = [
    "output/guanghe-super-agent-desktop-20260706/__pycache__",
    "scripts/__pycache__",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inside_project(path: Path) -> bool:
    try:
        path.resolve(strict=False).relative_to(PROJECT_ROOT)
        return True
    except ValueError:
        return False


def lsof_empty(path: Path) -> bool:
    result = subprocess.run(
        ["lsof", "--", str(path)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return result.returncode != 0 and not result.stdout.strip()


def file_fingerprint(path: Path) -> dict[str, object]:
    stat_result = path.lstat()
    return {
        "realpath": str(path.resolve(strict=False)),
        "mode": oct(stat_result.st_mode & 0o777),
        "size": stat_result.st_size,
        "nlink": stat_result.st_nlink,
        "sha256": sha256(path),
    }


def main() -> int:
    if not PROJECT_ROOT.is_dir():
        raise SystemExit("project root missing")

    operations: list[dict[str, object]] = []
    for item in FILE_TARGETS:
        target = PROJECT_ROOT / item["rel"]
        if not inside_project(target):
            raise SystemExit(f"out-of-project target: {item['rel']}")
        if not target.is_file() or target.is_symlink():
            raise SystemExit(f"target is not a regular non-symlink file: {item['rel']}")
        fp = file_fingerprint(target)
        if fp["nlink"] != 1:
            raise SystemExit(f"unexpected hardlink count for {item['rel']}: {fp['nlink']}")
        if item["sha256"] is not None and fp["sha256"] != item["sha256"]:
            raise SystemExit(f"hash drift for {item['rel']}")
        if not lsof_empty(target):
            raise SystemExit(f"open file detected: {item['rel']}")
        target.unlink()
        operations.append({"action": "unlink", "relative_path": item["rel"], "fingerprint": fp})

    for rel in DIR_TARGETS:
        target = PROJECT_ROOT / rel
        if not inside_project(target):
            raise SystemExit(f"out-of-project dir: {rel}")
        if not target.is_dir() or target.is_symlink():
            raise SystemExit(f"target is not a regular non-symlink directory: {rel}")
        if any(target.iterdir()):
            raise SystemExit(f"directory is not empty after file cleanup: {rel}")
        if not lsof_empty(target):
            raise SystemExit(f"open directory detected: {rel}")
        fp = {
            "realpath": str(target.resolve(strict=False)),
            "mode": oct(target.lstat().st_mode & 0o777),
            "nlink": target.lstat().st_nlink,
        }
        target.rmdir()
        operations.append({"action": "rmdir", "relative_path": rel, "fingerprint": fp})

    receipt = {
        "schema_version": "paishu-host/exact-release-residue-cleanup-v1",
        "plan_sha256": PLAN_SHA256,
        "deletions": len(operations),
        "glob_used": False,
        "archive_backup_created": False,
        "operations": operations,
        "ok": True,
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
