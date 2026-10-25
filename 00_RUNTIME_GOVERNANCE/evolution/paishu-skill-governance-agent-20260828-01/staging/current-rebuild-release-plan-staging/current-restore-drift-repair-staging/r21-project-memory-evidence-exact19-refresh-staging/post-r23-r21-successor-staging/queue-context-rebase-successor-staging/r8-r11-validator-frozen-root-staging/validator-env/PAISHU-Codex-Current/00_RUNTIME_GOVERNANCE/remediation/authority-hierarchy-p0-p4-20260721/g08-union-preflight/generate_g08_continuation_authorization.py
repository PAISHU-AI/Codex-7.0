#!/usr/bin/env python3
"""Create the no-mutation authorization for AUDIT to REMEDIATE continuation."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-092700-g08-lossless-union-fresh-audit.json"
POST_AUDIT = ROOT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260721-092701"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-f4f3143d4ab7af3da9f560e8-continue-to-remediate-rev102.json"


def load_engine():
    spec = importlib.util.spec_from_file_location("g08_continuation_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def atomic_create(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir() or POST_AUDIT.exists():
        raise FileExistsError("continuation authorization output or post-audit path is unavailable")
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
    if (
        queue.get("queue_id") != "queue-f4f3143d4ab7af3da9f560e8"
        or queue.get("revision") != 102
        or queue.get("state") != "COMPLETE"
        or queue.get("target_mode") != "AUDIT"
        or queue.get("tasks", {}).get("AUDIT-VALIDATE-ARTIFACTS", {}).get("status") != "SUCCEEDED"
        or queue.get("tasks", {}).get("AUDIT-CLOSEOUT", {}).get("status") != "SUCCEEDED"
    ):
        raise SystemExit("fresh audit source Queue is not ready for continuation")
    bindings = engine.continuation_authorization_bindings(queue, POST_AUDIT, QUEUE_PATH)
    authorization = {
        "schema_version": engine.CONTINUATION_AUTH_SCHEMA,
        "operation": engine.CONTINUATION_OPERATION,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "The fresh G08/G15 audit is validated; continue the same Queue only to ingest findings and construct fresh exact bindings.",
        **bindings,
        "remediation_authority": False,
        "plan_digest": None,
        "target_bindings_digest": None,
        "issued_at": engine.now(),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_continuation_authorization(authorization, queue, POST_AUDIT, QUEUE_PATH)
    atomic_create(OUTPUT, engine.canonical_json(authorization))
    print(json.dumps({"ok": True, "output": str(OUTPUT), "binding_revision": authorization["binding_revision"], "audit_id": authorization["audit_id"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
