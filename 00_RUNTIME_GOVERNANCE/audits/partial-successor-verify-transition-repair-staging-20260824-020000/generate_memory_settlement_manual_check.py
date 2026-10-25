#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import tempfile
from pathlib import Path

QUEUE_PATH = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json")
ENGINE_PATH = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
OUTPUT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/partial-successor-verify-transition-repair-staging-20260824-020000/VERIFY-MEMORY-SETTLEMENT-MANUAL-CHECK-RESULT.json")
TASK_ID = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"


def load_engine():
    spec = importlib.util.spec_from_file_location("memory_settlement_queue", ENGINE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def atomic_write(path: Path, payload: bytes) -> None:
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        try:
            os.unlink(name)
        except FileNotFoundError:
            pass


def main() -> int:
    engine = load_engine()
    queue = engine.load_queue(QUEUE_PATH)
    record = queue["tasks"][TASK_ID]
    if queue["revision"] != 64 or record["status"] != "RUNNING":
        raise RuntimeError("Queue settlement binding drift")
    before = engine.current_fresh_memory_snapshot(queue)
    after = engine.current_fresh_memory_snapshot(queue)
    if before != after:
        raise RuntimeError("memory inventory changed during bounded comparison")
    drift = after["portable_digest"] != after["live_digest"] or after["difference_count"] != 0
    if not drift:
        raise RuntimeError("manual-check path requires current memory drift")
    result = {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": TASK_ID,
        "outcome": "MANUAL_CHECK",
        "redacted_summary": "Direct current inventories prove Portable/Live durable-memory drift; no memory was written, and Current remains blocked pending a fresh governed successor.",
        "evidence_refs": ["memory-audit:before-discovery", "memory-audit:after-discovery"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "memory_settlement": {
            "schema_version": engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,
            "agent_runtime_mutation": False,
            "host_side_effect_observed": False,
            "before": before,
            "after": after,
            "settlement_status": "drift",
            "successor_required": True,
            "durable_memory_union_authorized": False,
            "audit_evidence_refs": [
                "memory-audit:before-discovery",
                "memory-audit:after-discovery",
            ],
        },
    }
    engine.validate_result(result, TASK_ID, record, queue)
    engine.validate_current_settlement_snapshot(queue, result["memory_settlement"], result["outcome"])
    payload = engine.canonical_json(result)
    atomic_write(OUTPUT, payload)
    print(json.dumps({
        "ok": True,
        "output": str(OUTPUT),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "difference_count": after["difference_count"],
        "portable_digest": after["portable_digest"],
        "live_digest": after["live_digest"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
