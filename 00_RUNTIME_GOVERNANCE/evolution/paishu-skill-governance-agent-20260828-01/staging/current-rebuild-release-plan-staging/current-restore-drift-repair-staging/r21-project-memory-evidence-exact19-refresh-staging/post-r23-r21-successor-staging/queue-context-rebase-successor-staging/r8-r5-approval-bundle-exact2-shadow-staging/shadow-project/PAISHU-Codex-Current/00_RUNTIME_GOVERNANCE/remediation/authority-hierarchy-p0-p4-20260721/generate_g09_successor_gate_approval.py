#!/usr/bin/env python3
"""Create the exact current approval for the fresh G09-only remediation gate."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-082900-g09-selfhash-successor.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721/A3-G09-SUCCESSOR-GATE-APPROVAL-REV96.json"
TASK_ID = "REMEDIATE-APPROVAL-GATE"


def atomic_create(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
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
    spec = importlib.util.spec_from_file_location("g09_successor_approval_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise SystemExit("Queue engine is unavailable")
    engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = engine
    spec.loader.exec_module(engine)
    queue = engine.load_queue(QUEUE_PATH)
    record = queue.get("tasks", {}).get(TASK_ID)
    if queue.get("revision") != 96 or not isinstance(record, dict) or record.get("status") != "WAITING_APPROVAL":
        raise SystemExit("fresh G09 approval gate is unavailable")
    approval = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": TASK_ID,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "User authorized continued full repair; this current approval covers only the fresh immutable G09 three-target A3 plan and excludes G08/G15, Live, Current, cleanup, and global-memory mutation.",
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
    engine.validate_approval(approval, queue, TASK_ID)
    atomic_create(OUTPUT, (json.dumps(approval, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps({"ok": True, "output": str(OUTPUT), "binding_revision": approval["binding_revision"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
