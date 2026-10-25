#!/usr/bin/env python3
"""Create one exact current-contract approval for a waiting Queue task."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-092700-g08-lossless-union-fresh-audit.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"


def load_engine():
    spec = importlib.util.spec_from_file_location("g08_approval_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_once(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise FileExistsError("approval output is unavailable")
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--rationale", required=True)
    args = parser.parse_args()
    engine = load_engine()
    queue, _ = engine.read_private_json_with_sha(QUEUE_PATH)
    record = queue.get("tasks", {}).get(args.task_id)
    if not isinstance(record, dict) or record.get("status") != "WAITING_APPROVAL":
        raise SystemExit("task is not at an exact approval boundary")
    approval: dict[str, object] = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": args.task_id,
        "decision": "approved",
        "approver": "root-host",
        "rationale": args.rationale,
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": queue["target_mode"],
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": engine.now(),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "engine_sha256": engine.engine_sha256(),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
    }
    phase = record["definition"].get("phase_slice_binding")
    if isinstance(phase, dict):
        for key in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key"):
            approval[key] = phase[key]
        for key in (
            "parent_finding_id", "slice_id", "phase", "parent_binding_digest",
            "slice_plan_digest", "slice_prehash_digest", "target_realpaths", "current_pre_hashes",
        ):
            approval[key] = phase[key]
    engine.validate_approval(approval, queue, args.task_id)
    write_once(args.output.resolve(), engine.canonical_json(approval))
    print(json.dumps({"ok": True, "task_id": args.task_id, "binding_revision": queue["revision"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
