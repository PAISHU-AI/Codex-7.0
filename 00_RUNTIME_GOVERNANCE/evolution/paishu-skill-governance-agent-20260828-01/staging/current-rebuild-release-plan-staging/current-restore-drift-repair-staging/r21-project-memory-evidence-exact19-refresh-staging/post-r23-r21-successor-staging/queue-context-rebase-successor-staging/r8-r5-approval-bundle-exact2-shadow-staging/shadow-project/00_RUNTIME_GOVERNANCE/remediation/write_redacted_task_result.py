#!/usr/bin/env python3
"""Write one absent, redacted Queue result only for an already claimed task."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--outcome", choices=("SUCCEEDED", "MANUAL_CHECK", "SKIPPED"), required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--evidence", action="append", required=True)
    args = parser.parse_args()

    queue = json.loads(args.queue.resolve(strict=True).read_text(encoding="utf-8"))
    record = queue.get("tasks", {}).get(args.task_id)
    if (
        queue.get("revision") != args.expected_revision
        or not isinstance(record, dict)
        or record.get("status") != "RUNNING"
    ):
        raise RuntimeError("Queue claim state drifted")
    output = args.output.resolve(strict=False)
    if (
        not output.is_absolute()
        or output.exists()
        or output.is_symlink()
        or not output.parent.is_dir()
        or output.parent.is_symlink()
    ):
        raise RuntimeError("result target is unavailable")
    value = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": args.task_id,
        "outcome": args.outcome,
        "redacted_summary": args.summary,
        "evidence_refs": args.evidence,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }
    payload = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({"ok": True, "output": str(output), "sha256": hashlib.sha256(payload).hexdigest()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
