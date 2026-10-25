#!/usr/bin/env python3
"""Record hash-only, double-sampled Portable/Live memory settlement evidence."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path


TASK_ID = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_settlement_engine", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_absent_private(path: Path, value: dict) -> str:
    if (
        not path.is_absolute()
        or path.exists()
        or path.is_symlink()
        or not path.parent.is_dir()
        or path.parent.is_symlink()
    ):
        raise RuntimeError("result target is unavailable")
    payload = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine.resolve(strict=True))
    queue_path = args.queue.resolve(strict=True)
    queue = engine.load_queue(queue_path)
    record = queue.get("tasks", {}).get(TASK_ID)
    if (
        queue.get("revision") != args.expected_revision
        or not isinstance(record, dict)
        or record.get("status") != "RUNNING"
        or record.get("result") is not None
    ):
        raise RuntimeError("settlement claim state drifted")
    before = engine.current_fresh_memory_snapshot(queue)
    after = engine.current_fresh_memory_snapshot(queue)
    host_effect = before != after
    parity = (
        after["portable_digest"] == after["live_digest"]
        and after["difference_count"] == 0
    )
    outcome = "SUCCEEDED" if parity else "MANUAL_CHECK"
    status = "parity" if parity else "drift"
    value = {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": TASK_ID,
        "outcome": outcome,
        "redacted_summary": (
            "Two hash-only direct-root memory inventories were stable and Portable/Live parity is proven; no Runtime memory was changed."
            if parity
            else "Hash-only direct-root memory inventory found Portable/Live drift; no Runtime memory was changed."
        ),
        "evidence_refs": [
            "post-discovery-memory:direct-root-before",
            "post-discovery-memory:direct-root-after",
            "raw-memory-content:false",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "memory_settlement": {
            "schema_version": engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,
            "agent_runtime_mutation": False,
            "host_side_effect_observed": host_effect,
            "before": before,
            "after": after,
            "settlement_status": status,
            "successor_required": not parity,
            "durable_memory_union_authorized": False,
            "audit_evidence_refs": [
                "direct-root-before",
                "direct-root-after",
            ],
        },
    }
    digest = write_absent_private(args.output.resolve(strict=False), value)
    print(json.dumps({
        "ok": True,
        "outcome": outcome,
        "difference_count": after["difference_count"],
        "portable_digest": after["portable_digest"],
        "live_digest": after["live_digest"],
        "sha256": digest,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
