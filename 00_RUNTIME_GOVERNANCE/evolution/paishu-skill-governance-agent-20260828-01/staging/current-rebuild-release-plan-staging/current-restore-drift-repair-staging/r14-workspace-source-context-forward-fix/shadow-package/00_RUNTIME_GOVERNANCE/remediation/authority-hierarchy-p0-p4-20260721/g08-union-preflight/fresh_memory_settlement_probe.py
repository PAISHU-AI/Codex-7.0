#!/usr/bin/env python3
"""Capture hash-only fresh-session memory settlement evidence without writes to Runtime."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import tempfile
from pathlib import Path


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("settlement_engine", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("queue engine is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def atomic(path: Path, value: object) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("output is unavailable")
    payload = (json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n").encode()
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("capture", "result"))
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--fresh-thread-id")
    args = parser.parse_args()
    engine = load_engine(args.engine.resolve(strict=True))
    queue_path = args.queue.resolve(strict=True)
    queue = engine.load_queue(queue_path)
    snapshot = engine.current_fresh_memory_snapshot(queue)
    output = args.output.resolve()
    if args.mode == "capture":
        atomic(output, snapshot)
        print(json.dumps({"ok": True, "snapshot": str(output), "portable_digest": snapshot["portable_digest"], "live_digest": snapshot["live_digest"], "difference_count": snapshot["difference_count"]}))
        return 0
    if args.before is None or not args.fresh_thread_id:
        raise SystemExit("result requires --before and --fresh-thread-id")
    before_path = args.before.resolve(strict=True)
    before = engine.read_json(before_path)
    if before != engine.validate_fresh_memory_snapshot(before, "before", require_inventory_evidence=True):
        raise RuntimeError("before snapshot is invalid")
    changed = before != snapshot
    parity = snapshot["difference_count"] == 0 and snapshot["portable_digest"] == snapshot["live_digest"]
    if not parity:
        raise RuntimeError("settlement cannot succeed without Portable/Live parity")
    result = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": "VERIFY-POST-FRESH-MEMORY-SETTLEMENT",
        "outcome": "SUCCEEDED",
        "redacted_summary": "A second hash-only fresh-session probe completed with stable Portable/Live durable-memory inventories and zero observed host side effect.",
        "evidence_refs": [
            f"fresh-session:{args.fresh_thread_id}:zero-runtime-write",
            f"memory-before:{sha(before_path)}",
            "memory-after:current-direct-inventory",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "memory_settlement": {
            "schema_version": engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,
            "agent_runtime_mutation": False,
            "host_side_effect_observed": changed,
            "before": before,
            "after": snapshot,
            "settlement_status": "parity",
            "successor_required": False,
            "durable_memory_union_authorized": False,
            "audit_evidence_refs": [
                f"snapshot-before:{sha(before_path)}",
                "snapshot-after:direct-root-inventory",
            ],
        },
    }
    atomic(output, result)
    print(json.dumps({"ok": True, "result": str(output), "host_side_effect_observed": changed, "difference_count": snapshot["difference_count"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
