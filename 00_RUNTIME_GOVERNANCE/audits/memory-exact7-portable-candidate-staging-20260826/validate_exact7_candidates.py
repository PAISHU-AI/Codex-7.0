#!/usr/bin/env python3
"""Independent hash-only validation for the isolated exact-seven candidates."""

from __future__ import annotations

import hashlib
import json
import re
import stat
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
MANIFEST = ROOT / "EXACT7-CANDIDATE-MANIFEST.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(root: Path) -> dict[str, tuple[str, int]]:
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink() and ".git" not in path.parts:
            result[path.relative_to(root).as_posix()] = (sha(path), stat.S_IMODE(path.stat().st_mode))
    return result


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["mutation_authority"] is False
    assert manifest["target_count"] == 7
    targets = manifest["targets"]
    assert len(targets) == len({row["relative_path"] for row in targets}) == 7
    for row in targets:
        source = PORTABLE / row["relative_path"]
        live = LIVE / row["relative_path"]
        candidate = Path(row["candidate_path"])
        assert not any(path.is_symlink() for path in (source, live, candidate))
        assert sha(source) == row["portable_pre_sha256"]
        assert sha(live) == row["live_current_sha256"]
        assert sha(candidate) == row["candidate_post_sha256"]
        assert stat.S_IMODE(source.stat().st_mode) == stat.S_IMODE(candidate.stat().st_mode)
        candidate.read_text(encoding="utf-8")
    p = inventory(PORTABLE)
    l = inventory(LIVE)
    assert len(p) == len(l) == 324 and set(p) == set(l)
    after_a1 = dict(p)
    for row in targets:
        after_a1[row["relative_path"]] = (row["candidate_post_sha256"], int(row["mode"], 8))
    assert sorted(key for key in after_a1 if after_a1[key] != l[key]) == [row["relative_path"] for row in targets]
    after_a2b = dict(l)
    for row in targets:
        after_a2b[row["relative_path"]] = after_a1[row["relative_path"]]
    assert after_a1 == after_a2b
    memory = (ROOT / "candidate-memory/MEMORY.md").read_text(encoding="utf-8")
    raw = (ROOT / "candidate-memory/raw_memories.md").read_text(encoding="utf-8")
    assert len(re.findall(r"^# Task Group:", memory, re.MULTILINE)) == 81
    assert len(re.findall(r"^## Thread `", raw, re.MULTILINE)) == 176
    print(json.dumps({"ok": True, "targets": 7, "portable_count": 324, "live_count": 324, "post_a1_differences": 7, "post_a2b_differences": 0}, sort_keys=True))


if __name__ == "__main__":
    main()
