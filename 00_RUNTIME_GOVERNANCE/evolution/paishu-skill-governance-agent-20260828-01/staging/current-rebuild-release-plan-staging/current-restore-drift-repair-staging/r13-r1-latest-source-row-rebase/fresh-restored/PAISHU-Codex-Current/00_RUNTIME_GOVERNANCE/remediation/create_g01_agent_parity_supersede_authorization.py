#!/usr/bin/env python3
"""Create one exact, no-runtime-write supersede authorization for the settled memory Queue."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260810-010500-g01-memory-union-fresh-audit.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
# Keep earlier pre-repair packets as immutable evidence.  This one-time packet
# binds the final narrowed historical-validation engine to the same Queue.
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-28961c860b713acf23e6efca-supersede-rev137-agent-parity-audit-v3.json"
EXPECTED_REVISION = 137
EXPECTED_QUEUE_SHA256 = "b61a8ddeff7c86770c403feebcfda76ebec27a8cdd2a6d2e625044d97393b10d"


def load_engine():
    spec = importlib.util.spec_from_file_location("g01_agent_parity_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_exclusive_0600(path: Path, payload: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir() or path.parent.is_symlink():
        raise FileExistsError("authorization output is unavailable")
    fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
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


def main() -> int:
    engine = load_engine()
    queue, queue_sha256 = engine.read_private_json_with_sha(QUEUE_PATH)
    if (
        queue.get("revision") != EXPECTED_REVISION
        or queue_sha256 != EXPECTED_QUEUE_SHA256
        or queue.get("state") != "RUNNING"
        or queue.get("current_stage") != "VERIFY"
        or any(record.get("lease") is not None for record in queue.get("tasks", {}).values())
    ):
        raise SystemExit("Queue precondition drifted")
    if queue["tasks"].get("REMEDIATE-RUNTIME-MEMORY-SYNC", {}).get("status") != "SKIPPED":
        raise SystemExit("memory-sync no-op has not settled")
    if queue["tasks"].get("REMEDIATE-SYNC-LIVE", {}).get("status") != "SKIPPED":
        raise SystemExit("live-sync no-op has not settled")
    bindings = engine.supersede_authorization_bindings(queue, QUEUE_PATH)
    summary = (
        "The durable-memory union is settled in preserved immutable A3/A4 slices. "
        "A new three-file Portable-to-Live CEO Agent parity drift needs a fresh G01 audit, "
        "finding, plan and phase-bound A4 slice; this supersede writes no Runtime asset."
    )
    authorization = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "paishu-owner",
        "rationale": "Separate the completed memory remediation lineage from a newly observed CEO Agent parity finding.",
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
    write_exclusive_0600(OUTPUT, engine.canonical_json(authorization))
    print(json.dumps({
        "ok": True,
        "output": str(OUTPUT),
        "output_sha256": engine.sha256_file(OUTPUT),
        "binding_revision": authorization["binding_revision"],
        "queue_pre_sha256": authorization["queue_pre_sha256"],
        "preserved_result_count": len(authorization["preserved_successful_result_hashes"]),
        "runtime_mutation": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
