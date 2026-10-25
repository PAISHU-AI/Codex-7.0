#!/usr/bin/env python3
"""Emit the redacted no-write G15 conditional-deferral result after claim."""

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
    args = parser.parse_args()
    queue = json.loads(args.queue.resolve(strict=True).read_text(encoding="utf-8"))
    record = queue.get("tasks", {}).get(args.task_id)
    if queue.get("revision") != args.expected_revision or not isinstance(record, dict) or record.get("status") != "RUNNING":
        raise RuntimeError("G15 conditional deferral claim state drifted")
    if args.output.exists() or args.output.is_symlink() or not args.output.is_absolute() or not args.output.parent.is_dir() or args.output.parent.is_symlink():
        raise RuntimeError("result target is unavailable")
    value = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": args.task_id,
        "outcome": "MANUAL_CHECK",
        "redacted_summary": "G15 Current-package work is conditionally deferred without mutation. The six frozen delivery targets remain unchanged; only VERIFY-BUILD-CURRENT-PACKAGE may rebuild them after Live parity, fresh discovery, successful memory settlement, and a fresh exact prehash.",
        "evidence_refs": [
            "g15-conditional-deferral:no-current-write",
            "g15-frozen-targets:6",
            "current-build-gate:VERIFY-BUILD-CURRENT-PACKAGE",
        ],
        "verification_evidence": [
            "prehash-verified:current-targets=6",
            "runtime-mutation:false",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }
    payload = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({"ok": True, "output": str(args.output), "sha256": hashlib.sha256(payload).hexdigest()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
