#!/usr/bin/env python3
"""Compatibility entrypoint for the Agent-owned knowledge-governance gate."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys


PROJECT = Path(__file__).resolve().parents[1]
AGENT_AUDIT = (
    PROJECT
    / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"
)


def main() -> int:
    if not AGENT_AUDIT.is_file() or AGENT_AUDIT.is_symlink():
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "PAISHU CEO knowledge-governance entrypoint is unavailable",
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 1
    passthrough = list(sys.argv[1:])
    argv = [
        sys.executable,
        "-B",
        str(AGENT_AUDIT),
        "audit",
        "--project-root",
        str(PROJECT),
    ]
    if "--service-mode" not in passthrough:
        argv.extend(["--service-mode", "auto"])
    argv.extend(passthrough)
    os.execv(sys.executable, argv)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
