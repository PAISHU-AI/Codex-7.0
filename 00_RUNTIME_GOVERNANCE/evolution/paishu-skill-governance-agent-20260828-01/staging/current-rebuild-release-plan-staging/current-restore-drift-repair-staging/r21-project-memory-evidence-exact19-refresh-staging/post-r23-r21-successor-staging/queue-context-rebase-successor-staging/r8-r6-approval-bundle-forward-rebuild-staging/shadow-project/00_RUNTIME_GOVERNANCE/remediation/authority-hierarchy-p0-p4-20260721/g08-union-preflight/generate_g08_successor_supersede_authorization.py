#!/usr/bin/env python3
"""Freeze the completed G09 queue before a fresh G08 AUDIT to REMEDIATE run."""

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
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-910681effc98fa2ab4226833-supersede-rev106-g08-fresh-audit.json"
EXPECTED_QUEUE_SHA256 = "a8b4ab487482e4ce03f5689829967a5dd2fff91b7e3fcaf2b65f91858333edc6"


def load_engine():
    spec = importlib.util.spec_from_file_location("g08_successor_queue_engine", ENGINE_PATH)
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
    queue, actual_sha = engine.read_private_json_with_sha(QUEUE_PATH)
    if (
        queue.get("queue_id") != "queue-910681effc98fa2ab4226833"
        or queue.get("revision") != 106
        or actual_sha != EXPECTED_QUEUE_SHA256
        or queue.get("state") != "WAITING_APPROVAL"
    ):
        raise SystemExit("source Queue binding drifted")
    if any(record.get("lease") is not None for record in queue.get("tasks", {}).values()):
        raise SystemExit("source Queue carries an active lease")
    if queue["tasks"].get("REMEDIATE-RUNTIME-MEMORY-SYNC", {}).get("status") != "WAITING_APPROVAL":
        raise SystemExit("source Queue is not at the expected unclaimed memory boundary")

    bindings = engine.supersede_authorization_bindings(queue, QUEUE_PATH)
    summary = (
        "User authorized continued full repair. G09 is now proven by the canonical project-evidence "
        "audit, while the old generic memory-sync boundary has no exact G08 lossless candidate binding. "
        "Retire this lease-free Queue and create one fresh STATUS to AUDIT to REMEDIATE successor using "
        "the current G08 read-only preflight and candidate; this authorization grants no Portable, Live, "
        "Current, cleanup, or durable-memory mutation."
    )
    authorization = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "The next mutation requires fresh G08 audit lineage and exact immutable target bindings; the completed G09 Queue cannot be repurposed.",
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
        "preserved_result_count": len(authorization["preserved_successful_result_hashes"]),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
