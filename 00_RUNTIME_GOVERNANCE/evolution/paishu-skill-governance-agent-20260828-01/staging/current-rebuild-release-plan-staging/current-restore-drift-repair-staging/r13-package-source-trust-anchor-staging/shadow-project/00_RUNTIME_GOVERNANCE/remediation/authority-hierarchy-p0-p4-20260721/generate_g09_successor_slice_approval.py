#!/usr/bin/env python3
"""Create the exact current approval for the fresh G09 A3 phase slice."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-082900-g09-selfhash-successor.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
TASK_ID = "REMEDIATE-SLICE-fe33a7cfa9ae53932d8003c59ee729a1"
MANIFEST = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721/G09-SUCCESSOR-CANDIDATE-REV99.json"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721/A3-G09-SUCCESSOR-SLICE-APPROVAL-REV99.json"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_create(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("slice approval output is unavailable")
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
    if not MANIFEST.is_file() or MANIFEST.is_symlink():
        raise SystemExit("fresh candidate manifest is unavailable")
    spec = importlib.util.spec_from_file_location("g09_successor_slice_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise SystemExit("Queue engine is unavailable")
    engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = engine
    spec.loader.exec_module(engine)
    queue = engine.load_queue(QUEUE_PATH)
    record = queue.get("tasks", {}).get(TASK_ID)
    binding = record.get("definition", {}).get("phase_slice_binding") if isinstance(record, dict) else None
    if queue.get("revision") != 99 or not isinstance(record, dict) or record.get("status") != "WAITING_APPROVAL" or not isinstance(binding, dict):
        raise SystemExit("fresh G09 phase slice is unavailable")
    approval = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": TASK_ID,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "User authorized continued repair. This approval binds only the current fresh G09 three-target A3 slice and candidate manifest sha256:" + sha256_file(MANIFEST) + "; it excludes Live, Current, cleanup, durable-memory union, and all other findings.",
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
        **{name: binding[name] for name in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "parent_finding_id", "slice_id", "phase", "parent_binding_digest", "slice_plan_digest", "slice_prehash_digest", "target_realpaths", "current_pre_hashes")},
    }
    engine.validate_approval(approval, queue, TASK_ID)
    atomic_create(OUTPUT, (json.dumps(approval, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps({"ok": True, "output": str(OUTPUT), "binding_revision": approval["binding_revision"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
