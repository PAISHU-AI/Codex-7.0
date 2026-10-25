#!/usr/bin/env python3
"""Freeze one no-runtime-write supersede authorization for Queue rev175."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260810-191500-g01-agent-parity-audit-successor.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-28961c860b713acf23e6efca-supersede-rev175-fresh-discovery-knowledge-audit.json"
SUCCESSOR_QUEUE = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260810-041640-fresh-discovery-knowledge-audit-successor.json"
SUCCESSOR_AUDIT = ROOT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260810-041640"
EXPECTED_REVISION = 175
EXPECTED_QUEUE_SHA256 = "a71a1ce2a1f6f2cda308d0c1f0e4d4a1d61699c896f23b39dbd352f1f665dc5d"


def load_engine():
    spec = importlib.util.spec_from_file_location("rev175_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_exclusive_0600(path: Path, payload: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir() or path.parent.is_symlink():
        raise FileExistsError("authorization output is unavailable")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.fchmod(fd, 0o600)
        os.write(fd, payload)
        os.fsync(fd)
    finally:
        os.close(fd)


def main() -> int:
    engine = load_engine()
    queue, queue_sha256 = engine.read_private_json_with_sha(QUEUE_PATH)
    if (
        queue.get("revision") != EXPECTED_REVISION
        or queue_sha256 != EXPECTED_QUEUE_SHA256
        or queue.get("state") != "WAITING_APPROVAL"
        or queue.get("current_stage") != "VERIFY"
        or any(record.get("lease") is not None for record in queue.get("tasks", {}).values())
    ):
        raise SystemExit("Queue precondition drifted")
    if any(path.exists() or path.is_symlink() for path in (OUTPUT, SUCCESSOR_QUEUE, SUCCESSOR_AUDIT)):
        raise SystemExit("successor target is not absent")
    bindings = engine.supersede_authorization_bindings(queue, QUEUE_PATH)
    summary = (
        "Preserve the settled memory and CEO-Agent parity evidence. Create a new AUDIT "
        "successor solely to obtain an actual fresh Host-session discovery receipt and "
        "repeat the redacted local knowledge audit; no Runtime, Current, provider, or "
        "network mutation is authorized by this supersede."
    )
    authorization = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "paishu-owner",
        "rationale": "Fresh Host discovery and G10 evidence are required before any new Current package decision.",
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
        "queue_pre_sha256": authorization["queue_pre_sha256"],
        "binding_revision": authorization["binding_revision"],
        "preserved_result_count": len(authorization["preserved_successful_result_hashes"]),
        "runtime_mutation": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
