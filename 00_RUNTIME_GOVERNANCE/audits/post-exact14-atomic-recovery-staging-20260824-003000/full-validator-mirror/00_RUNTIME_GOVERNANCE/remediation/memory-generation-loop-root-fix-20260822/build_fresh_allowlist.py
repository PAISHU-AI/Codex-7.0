#!/usr/bin/env python3
from __future__ import annotations

import json
import os
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
PORTABLE = (PROJECT / "portable-runtime/.codex/memories").resolve()
LIVE = Path("/Users/hinchamtsang/.codex/memories").resolve()
OUTPUT = Path(__file__).resolve().parent / "FRESH-MEMORY-MIRROR-ALLOWLIST.json"


def inventory(root: Path) -> dict[str, Path]:
    result: dict[str, Path] = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and ".git" not in path.parts:
            result[path.relative_to(root).as_posix()] = path
    return result


portable = inventory(PORTABLE)
live = inventory(LIVE)
portable_only = set(portable) - set(live)
live_only = set(live) - set(portable)
conflicts = {
    relative
    for relative in set(portable) & set(live)
    if portable[relative].read_bytes() != live[relative].read_bytes()
    or portable[relative].stat().st_mode != live[relative].stat().st_mode
}
if (len(portable), len(live), len(portable_only), len(live_only), len(conflicts)) != (
    317,
    270,
    47,
    0,
    3,
):
    raise SystemExit("fresh memory inventory drifted; no allowlist written")
if conflicts != {"MEMORY.md", "memory_summary.md", "raw_memories.md"}:
    raise SystemExit("fresh aggregate conflict set drifted; no allowlist written")

entries = []
for relative in sorted(portable_only | conflicts):
    if relative.startswith("rollout_summaries/"):
        content_class = "redacted-rollout-summary"
    elif relative == "memory_summary.md":
        content_class = "redacted-user-preference"
    else:
        content_class = "durable-runtime-governance"
    entries.append(
        {
            "relative_path": relative,
            "content_class": content_class,
            "durable": True,
            "non_secret": True,
        }
    )

payload = (
    json.dumps(
        {
            "schema_version": "paishu-ceo-agent/durable-memory-union-allowlist-v1",
            "entries": entries,
        },
        ensure_ascii=False,
        indent=2,
    )
    + "\n"
).encode()
descriptor = os.open(OUTPUT, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
with os.fdopen(descriptor, "wb") as handle:
    handle.write(payload)
    handle.flush()
    os.fsync(handle.fileno())
print(OUTPUT)
