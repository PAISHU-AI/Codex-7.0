#!/usr/bin/env python3
"""Authorize a fresh successor after the one-shot isolated audit validator failed."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-092100-g08-lossless-union-successor.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-828f98142987fef4116ba5f6-supersede-rev90-audit-plan-contract.json"


def engine_module():
    spec = importlib.util.spec_from_file_location("g08_audit_retry_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_once(path: Path, data: bytes) -> None:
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
    engine = engine_module()
    queue, _ = engine.read_private_json_with_sha(QUEUE_PATH)
    if (
        queue.get("queue_id") != "queue-828f98142987fef4116ba5f6"
        or queue.get("revision") != 90
        or queue.get("state") != "PARTIAL"
        or queue.get("tasks", {}).get("AUDIT-VALIDATE-ARTIFACTS", {}).get("status") != "FAILED"
        or any(record.get("lease") is not None for record in queue.get("tasks", {}).values())
    ):
        raise SystemExit("failed audit Queue is not the expected lease-free source")
    bindings = engine.supersede_authorization_bindings(queue, QUEUE_PATH)
    summary = (
        "User authorized continued repair. The isolated audit validator correctly rejected an omitted "
        "active Finding ID from the first remediation-plan text. The generator and unattached output "
        "now pass standalone validation, but the one-shot Queue task cannot be retried. Supersede only "
        "this lease-free Queue and run one new fresh STATUS to AUDIT transaction; grant no Runtime, Live, "
        "Current, cleanup, or durable-memory mutation."
    )
    authorization = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "The audit validator exhausted its one-shot retry budget before lineage acceptance, so a fresh audit is required.",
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
    write_once(OUTPUT, engine.canonical_json(authorization))
    print(json.dumps({"ok": True, "output": str(OUTPUT), "binding_revision": authorization["binding_revision"], "queue_pre_sha256": authorization["queue_pre_sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
