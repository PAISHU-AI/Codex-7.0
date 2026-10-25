#!/usr/bin/env python3
"""Build the exact post-commit Portable-to-Live memory allowlist."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path, PurePosixPath


PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE_ROOT = PROJECT_ROOT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
OUTPUT_ROOT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s5-live-memory-mirror-plan"
OUTPUT = OUTPUT_ROOT / "LIVE-MIRROR-ALLOWLIST.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def inventory(root: Path) -> dict[str, dict[str, object]]:
    result: dict[str, dict[str, object]] = {}

    def walk(directory: Path, prefix: PurePosixPath) -> None:
        for entry in sorted(os.scandir(directory), key=lambda item: item.name):
            relative = prefix / entry.name
            if ".git" in relative.parts:
                continue
            path = Path(entry.path)
            info = entry.stat(follow_symlinks=False)
            if entry.is_symlink():
                raise RuntimeError("symlink_rejected")
            if entry.is_dir(follow_symlinks=False):
                walk(path, relative)
            elif entry.is_file(follow_symlinks=False):
                result[relative.as_posix()] = {
                    "sha256": sha256(path),
                    "mode": stat.S_IMODE(info.st_mode),
                    "size": info.st_size,
                }
            else:
                raise RuntimeError("special_file_rejected")

    walk(root, PurePosixPath())
    return result


def content_class(relative: str) -> str:
    if relative in {"MEMORY.md", "memory_summary.md", "raw_memories.md"}:
        return "durable-runtime-governance"
    if relative.startswith("rollout_summaries/") and relative.endswith(".md"):
        return "redacted-rollout-summary"
    raise RuntimeError("unclassified_difference")


def main() -> None:
    portable = inventory(PORTABLE_ROOT)
    live = inventory(LIVE_ROOT)
    differences = sorted(relative for relative in set(portable) | set(live) if portable.get(relative) != live.get(relative))
    for relative in differences:
        if relative not in portable:
            raise RuntimeError("live_only_difference_after_portable_commit")
        source = PORTABLE_ROOT / relative
        if source.stat(follow_symlinks=False).st_size > 2 * 1024 * 1024:
            raise RuntimeError("difference_source_too_large")
        source.read_text(encoding="utf-8", errors="strict")
    entries = [
        {
            "relative_path": relative,
            "content_class": content_class(relative),
            "durable": True,
            "non_secret": True,
        }
        for relative in differences
    ]
    payload = {
        "schema_version": "paishu-ceo-agent/durable-memory-union-allowlist-v1",
        "entries": entries,
    }
    if OUTPUT.exists() or OUTPUT.is_symlink():
        raise RuntimeError("output_exists")
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        data = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        os.write(descriptor, data)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({
        "portable_entries": len(portable),
        "live_entries": len(live),
        "difference_count": len(differences),
        "portable_only": sum(relative not in live for relative in differences),
        "content_different": sum(relative in live and relative in portable for relative in differences),
        "live_only": sum(relative not in portable for relative in differences),
        "mutation_performed": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
