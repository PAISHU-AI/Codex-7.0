#!/usr/bin/env python3
"""Validate and build a single-root ZIP without overwriting existing files.

For reviewed, stable local directories only. Never executes target skill code.
Python 3.10+ and the adjacent validate_skill.py (with PyYAML 6.x) are required.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import tempfile
from typing import Any
import zipfile

from validate_skill import validate_skill


def package_skill(directory: str | Path, output: str | Path) -> dict[str, Any]:
    validation = validate_skill(directory)
    if not validation["ok"]:
        raise ValueError("Validation failed:\n" + "\n".join(validation["errors"]))
    root = Path(directory).expanduser().resolve()
    proposed = Path(output).expanduser()
    if proposed.exists() or proposed.is_symlink():
        raise FileExistsError(f"Refusing to overwrite: {proposed}")
    destination = proposed.resolve()
    if destination.suffix.lower() != ".zip":
        raise ValueError("Output filename must end in .zip")
    if destination.is_relative_to(root):
        raise ValueError("ZIP output must be outside the source skill directory")
    destination.parent.mkdir(parents=True, exist_ok=True)
    hashes: dict[str, str] = {}
    total_bytes = 0
    created = False
    try:
        # Exclusive creation: even an existing empty file will not be overwritten.
        with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            created = True
            for relative in sorted(validation["files"]):
                source = root / relative
                if source.is_symlink() or not source.resolve().is_relative_to(root) or not source.is_file():
                    raise ValueError(f"Source changed or became unsafe after validation: {relative}")
                member = (PurePosixPath(root.name) / PurePosixPath(relative)).as_posix()
                if PurePosixPath(member).is_absolute() or ".." in PurePosixPath(member).parts or "\\" in member:
                    raise ValueError(f"Unsafe archive member: {member}")
                content = source.read_bytes()
                total_bytes += len(content)
                hashes[member] = hashlib.sha256(content).hexdigest()
                # A fixed timestamp and permissions give repeatable bytes in the same runtime.
                info = zipfile.ZipInfo(member, date_time=(2020, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        with zipfile.ZipFile(destination, "r") as archive:
            members = archive.namelist()
            if len(set(members)) != len(members) or set(members) != set(hashes):
                raise ValueError("Archive member list does not match source files")
            if archive.testzip() is not None:
                raise ValueError("Archive CRC check failed")
            if f"{root.name}/SKILL.md" not in members:
                raise ValueError("Required root/SKILL.md missing from ZIP")
            for info in archive.infolist():
                path = PurePosixPath(info.filename)
                if path.is_absolute() or ".." in path.parts or "\\" in info.filename or path.parts[0] != root.name:
                    raise ValueError("Archive contains an unsafe member path")
                if stat.S_ISLNK(info.external_attr >> 16):
                    raise ValueError("Archive contains a symbolic link")
            # Extract only this newly constructed, bounded and inspected archive.
            with tempfile.TemporaryDirectory(prefix="skill-package-check-") as temporary:
                check_root = Path(temporary)
                archive.extractall(check_root)
                for member, expected_hash in hashes.items():
                    actual_hash = hashlib.sha256((check_root / member).read_bytes()).hexdigest()
                    if actual_hash != expected_hash:
                        raise ValueError(f"Extracted content differs: {member}")
                extracted_validation = validate_skill(check_root / root.name)
                if not extracted_validation["ok"]:
                    raise ValueError("Extracted skill failed revalidation")
        return {
            "ok": True,
            "archive": str(destination),
            "skill_name": root.name,
            "file_count": len(hashes),
            "uncompressed_bytes": total_bytes,
            "zip_size_bytes": destination.stat().st_size,
            "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
            "checks": {"static_validation": "passed", "crc": "passed", "single_root": "passed", "safe_paths": "passed", "extraction_hashes": "passed", "extracted_revalidation": "passed"},
            "excluded": validation["excluded"],
            "warnings": validation["warnings"],
            "not_checked": ["LLM behavior", "host import", "complete security audit"],
            "members": sorted(hashes),
        }
    except Exception:
        if created:
            destination.unlink(missing_ok=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir", type=Path)
    parser.add_argument("--output", type=Path, required=True, help="New .zip path outside the skill directory")
    args = parser.parse_args()
    try:
        result = package_skill(args.skill_dir, args.output)
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
