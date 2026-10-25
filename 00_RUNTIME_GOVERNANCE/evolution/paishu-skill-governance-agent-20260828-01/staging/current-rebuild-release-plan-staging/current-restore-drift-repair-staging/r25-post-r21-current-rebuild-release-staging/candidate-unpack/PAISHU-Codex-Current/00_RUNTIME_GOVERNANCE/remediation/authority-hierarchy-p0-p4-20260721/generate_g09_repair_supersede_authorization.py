#!/usr/bin/env python3
"""Freeze one user-authorized successor transition after G09 post-apply drift."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-032819-authority-hierarchy-p0-p4-successor.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-cd120f45851f4501f853e46e-supersede-rev110-g09-self-hash.json"


def load_engine():
    spec = importlib.util.spec_from_file_location("g09_repair_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def atomic_create(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise FileExistsError("supersede authorization output is unavailable")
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
    engine = load_engine()
    queue, _ = engine.read_private_json_with_sha(QUEUE_PATH)
    if queue.get("revision") != 110 or queue.get("queue_id") != "queue-cd120f45851f4501f853e46e":
        raise SystemExit("G09 supersede source Queue drifted")
    task = queue.get("tasks", {}).get("REMEDIATE-SLICE-0e2a3df4d4aaa62ba3681fa77b38a812")
    if not isinstance(task, dict) or task.get("status") != "SUCCEEDED" or task.get("lease") is not None:
        raise SystemExit("G09 completed task state is unavailable")
    bindings = engine.supersede_authorization_bindings(queue, QUEUE_PATH)
    summary = (
        "User authorized continuing the full repair. Post-apply G09 verification found one active "
        "project-graph evidence record bound to pre-write bytes, so immutable rev110 slices cannot "
        "be truthfully reused. Supersede only this lease-free Queue and create one fresh successor for "
        "AUDIT and exact rebind; do not authorize Live, Current, cleanup, or global-memory mutation."
    )
    authorization = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "G09 candidate self-hash verification failed after apply; a fresh successor is required by immutable phase-slice binding.",
        **bindings,
        "approval_evidence_summary": summary,
        "approval_evidence_sha256": hashlib.sha256(summary.encode("utf-8")).hexdigest(),
        "issued_at": engine.now(),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_supersede_authorization(authorization, queue, QUEUE_PATH)
    atomic_create(OUTPUT, engine.canonical_json(authorization))
    print(json.dumps({
        "ok": True,
        "output": str(OUTPUT),
        "binding_revision": authorization["binding_revision"],
        "queue_pre_sha256": authorization["queue_pre_sha256"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
