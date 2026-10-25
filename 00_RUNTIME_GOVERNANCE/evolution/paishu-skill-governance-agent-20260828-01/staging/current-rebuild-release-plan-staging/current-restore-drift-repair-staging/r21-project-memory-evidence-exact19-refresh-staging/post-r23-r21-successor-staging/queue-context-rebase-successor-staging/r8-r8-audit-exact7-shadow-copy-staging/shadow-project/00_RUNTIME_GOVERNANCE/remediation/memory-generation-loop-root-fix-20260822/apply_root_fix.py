#!/usr/bin/env python3
"""Apply the frozen Codex memory-generation root fix to one exact config target."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import tomllib


TARGET = Path("/Users/hinchamtsang/.codex/config.toml")
EXPECTED_DEVICE = 16777232
EXPECTED_INODE = 232215863
EXPECTED_MODE = 0o600
EXPECTED_SIZE = 8110
EXPECTED_PRE_SHA256 = "1d142d868824f2a03d58adde2780b5e036cd74479c323fd5e701092cc2b1bc91"
EXPECTED_POST_SHA256 = "4bad9455c029c77e830a6eb0dd1fae42a96ef8bdeb444d10bd99a081cd5d10da"
ANCHOR = b'[plugins."canva@openai-curated"]'
INSERTION = b"[memories]\ngenerate_memories = false\nuse_memories = true\n\n"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> int:
    before_stat = TARGET.lstat()
    require(stat.S_ISREG(before_stat.st_mode), "target is not a regular file")
    require(not TARGET.is_symlink(), "target is a symlink")
    require(before_stat.st_dev == EXPECTED_DEVICE, "device drift")
    require(before_stat.st_ino == EXPECTED_INODE, "inode drift")
    require(stat.S_IMODE(before_stat.st_mode) == EXPECTED_MODE, "mode drift")
    require(before_stat.st_size == EXPECTED_SIZE, "size drift")

    before = TARGET.read_bytes()
    require(len(before) == EXPECTED_SIZE, "read size drift")
    require(digest(before) == EXPECTED_PRE_SHA256, "pre-hash drift")
    require(before.count(ANCHOR) == 1, "anchor occurrence drift")
    require(b"[memories]" not in before, "memories table already exists")

    candidate = before.replace(ANCHOR, INSERTION + ANCHOR, 1)
    require(digest(candidate) == EXPECTED_POST_SHA256, "candidate hash mismatch")
    parsed = tomllib.loads(candidate.decode("utf-8"))
    require(parsed.get("features", {}).get("memories") is True, "memory feature drift")
    require(parsed.get("memories", {}).get("generate_memories") is False, "generation setting mismatch")
    require(parsed.get("memories", {}).get("use_memories") is True, "memory-read setting mismatch")

    fd, temp_name = tempfile.mkstemp(prefix=".config.toml.paishu-root-fix-", dir=str(TARGET.parent))
    temp_path = Path(temp_name)
    replaced = False
    try:
        os.fchmod(fd, EXPECTED_MODE)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(candidate)
            handle.flush()
            os.fsync(handle.fileno())

        current_stat = TARGET.lstat()
        require(current_stat.st_dev == EXPECTED_DEVICE, "device drift before replace")
        require(current_stat.st_ino == EXPECTED_INODE, "inode drift before replace")
        require(stat.S_IMODE(current_stat.st_mode) == EXPECTED_MODE, "mode drift before replace")
        require(current_stat.st_size == EXPECTED_SIZE, "size drift before replace")
        require(digest(TARGET.read_bytes()) == EXPECTED_PRE_SHA256, "pre-hash drift before replace")

        os.replace(temp_path, TARGET)
        replaced = True
        dir_fd = os.open(TARGET.parent, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    finally:
        if not replaced and temp_path.exists():
            temp_path.unlink()

    after = TARGET.read_bytes()
    after_stat = TARGET.lstat()
    require(digest(after) == EXPECTED_POST_SHA256, "post-hash mismatch")
    require(stat.S_IMODE(after_stat.st_mode) == EXPECTED_MODE, "post-mode mismatch")
    print(json.dumps({
        "ok": True,
        "target": str(TARGET),
        "pre_sha256": EXPECTED_PRE_SHA256,
        "post_sha256": EXPECTED_POST_SHA256,
        "mode": "0600",
        "automatic_memory_generation": False,
        "memory_reads_preserved": True,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
