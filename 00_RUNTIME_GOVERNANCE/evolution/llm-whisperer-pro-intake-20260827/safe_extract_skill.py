#!/usr/bin/env python3
"""Extract one reviewed .skill ZIP without links, special files, or path escape."""

from __future__ import annotations

import argparse
import os
import shutil
import stat
import zipfile
from pathlib import Path, PurePosixPath


MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 16 * 1024 * 1024
MAX_ENTRIES = 256


def validate_member(info: zipfile.ZipInfo, expected_root: str) -> PurePosixPath:
    name = info.filename
    if not name or "\\" in name or "\x00" in name:
        raise ValueError(f"invalid member name: {name!r}")
    path = PurePosixPath(name)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise ValueError(f"unsafe member path: {name!r}")
    if path.parts[0] != expected_root:
        raise ValueError(f"unexpected archive root: {name!r}")
    mode = info.external_attr >> 16
    kind = stat.S_IFMT(mode)
    if kind not in {0, stat.S_IFREG, stat.S_IFDIR}:
        raise ValueError(f"links and special files are forbidden: {name!r}")
    if info.file_size > MAX_FILE_BYTES:
        raise ValueError(f"member exceeds size cap: {name!r}")
    return path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--expected-root", required=True)
    args = parser.parse_args()

    destination = args.destination.resolve()
    if destination.exists():
        raise SystemExit(f"destination already exists: {destination}")

    with zipfile.ZipFile(args.archive) as archive:
        infos = archive.infolist()
        if len(infos) > MAX_ENTRIES:
            raise SystemExit("archive entry cap exceeded")
        if sum(info.file_size for info in infos) > MAX_TOTAL_BYTES:
            raise SystemExit("archive total size cap exceeded")
        checked = [(info, validate_member(info, args.expected_root)) for info in infos]

        destination.mkdir(parents=True, mode=0o755)
        try:
            for info, relative in checked:
                target = destination.joinpath(*relative.parts)
                if os.path.commonpath((destination, target.resolve(strict=False))) != str(destination):
                    raise ValueError(f"resolved path escapes destination: {info.filename!r}")
                if info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(info) as source, target.open("xb") as output:
                    shutil.copyfileobj(source, output)
                os.chmod(target, 0o755 if info.filename.startswith(f"{args.expected_root}/scripts/") else 0o644)
        except Exception:
            shutil.rmtree(destination)
            raise

    print(f"SAFE_EXTRACT_OK entries={len(checked)} destination={destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
