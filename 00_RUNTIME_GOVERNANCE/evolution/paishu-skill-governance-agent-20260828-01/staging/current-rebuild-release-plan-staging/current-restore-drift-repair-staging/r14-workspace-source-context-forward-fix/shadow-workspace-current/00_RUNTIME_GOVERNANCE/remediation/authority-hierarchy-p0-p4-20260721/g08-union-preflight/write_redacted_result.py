#!/usr/bin/env python3
"""Create one private, redacted result for a non-command Queue assessment."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--outcome", choices=("SUCCEEDED", "MANUAL_CHECK", "SKIPPED"), default="SUCCEEDED")
    parser.add_argument("--evidence-ref", action="append", required=True)
    parser.add_argument("--iteration-route")
    parser.add_argument("--handoff-mode")
    args = parser.parse_args()

    output = args.output.resolve()
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        raise SystemExit("private result output is unavailable")
    result: dict[str, object] = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": args.task_id,
        "outcome": args.outcome,
        "redacted_summary": args.summary,
        "evidence_refs": args.evidence_ref,
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    if args.iteration_route is not None:
        result["iteration_route"] = args.iteration_route
    if args.handoff_mode is not None:
        result["handoff_mode"] = args.handoff_mode
    data = (json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    fd, raw = tempfile.mkstemp(prefix=f".{output.name}.", dir=output.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, output)
        os.chmod(output, 0o600)
    finally:
        temporary.unlink(missing_ok=True)
    print(json.dumps({"ok": True, "output": str(output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
