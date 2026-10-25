#!/usr/bin/env python3
"""Create one hash-bound approval only for a current WAITING_APPROVAL task."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


def load_engine(path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if path.is_symlink() or not resolved.is_file():
        raise RuntimeError("queue engine is unavailable")
    spec = importlib.util.spec_from_file_location("fresh_queue_approval_engine", resolved)
    if spec is None or spec.loader is None:
        raise RuntimeError("queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_new(path: Path, data: bytes) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("approval output is unavailable")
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--decision", choices=("approved", "not_applicable", "accepted_risk"), default="approved")
    parser.add_argument("--rationale", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine)
    queue, _ = engine.read_private_json_with_sha(args.queue.resolve(strict=True))
    record = queue.get("tasks", {}).get(args.task_id)
    if not isinstance(record, dict) or record.get("status") != "WAITING_APPROVAL":
        raise SystemExit("task is not at an exact current approval boundary")
    approval: dict[str, object] = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": args.task_id,
        "decision": args.decision,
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
    phase = record.get("definition", {}).get("phase_slice_binding")
    if isinstance(phase, dict):
        for key in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key"):
            approval[key] = phase[key]
        for key in (
            "parent_finding_id", "slice_id", "phase", "parent_binding_digest",
            "slice_plan_digest", "slice_prehash_digest", "target_realpaths", "current_pre_hashes",
        ):
            approval[key] = phase[key]
    engine.validate_approval(approval, queue, args.task_id)
    write_new(args.output.resolve(), engine.canonical_json(approval))
    print(json.dumps({
        "ok": True,
        "task_id": args.task_id,
        "binding_revision": queue["revision"],
        "phase": phase.get("phase") if isinstance(phase, dict) else None,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
