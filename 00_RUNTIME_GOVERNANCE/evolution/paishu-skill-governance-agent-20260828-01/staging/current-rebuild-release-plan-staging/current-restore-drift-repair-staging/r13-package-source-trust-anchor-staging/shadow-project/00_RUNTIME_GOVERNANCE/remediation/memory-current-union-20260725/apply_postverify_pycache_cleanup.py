#!/usr/bin/env python3
"""Delete the exact pycache residue produced during post-verification inspection."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
TARGET_FILE = PROJECT_ROOT / "scripts/__pycache__/current_package_contract.cpython-314.pyc"
TARGET_DIR = PROJECT_ROOT / "scripts/__pycache__"
RECEIPT = Path(__file__).with_name("host-postverify-pycache-cleanup-receipt.json")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def lsof_empty(path: Path) -> bool:
    result = subprocess.run(
        ["lsof", "--", str(path)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return result.returncode != 0 and not result.stdout.strip()


def main() -> int:
    for target in (TARGET_FILE, TARGET_DIR):
        target.resolve(strict=False).relative_to(PROJECT_ROOT)
        if target.is_symlink():
            raise SystemExit(f"symlink refused: {target}")
        if not lsof_empty(target):
            raise SystemExit(f"open target refused: {target}")

    if not TARGET_FILE.is_file():
        raise SystemExit(f"missing file target: {TARGET_FILE}")
    file_fp = {
        "relative_path": TARGET_FILE.relative_to(PROJECT_ROOT).as_posix(),
        "size": TARGET_FILE.stat().st_size,
        "nlink": TARGET_FILE.stat().st_nlink,
        "sha256": sha256(TARGET_FILE),
    }
    if file_fp["nlink"] != 1:
        raise SystemExit("unexpected hardlink count")
    TARGET_FILE.unlink()

    if not TARGET_DIR.is_dir() or any(TARGET_DIR.iterdir()):
        raise SystemExit(f"directory is not empty: {TARGET_DIR}")
    dir_fp = {
        "relative_path": TARGET_DIR.relative_to(PROJECT_ROOT).as_posix(),
        "nlink": TARGET_DIR.stat().st_nlink,
    }
    TARGET_DIR.rmdir()

    receipt = {
        "schema_version": "paishu-host/exact-postverify-pycache-cleanup-v1",
        "deletions": 2,
        "glob_used": False,
        "archive_backup_created": False,
        "operations": [
            {"action": "unlink", "fingerprint": file_fp},
            {"action": "rmdir", "fingerprint": dir_fp},
        ],
        "ok": True,
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
