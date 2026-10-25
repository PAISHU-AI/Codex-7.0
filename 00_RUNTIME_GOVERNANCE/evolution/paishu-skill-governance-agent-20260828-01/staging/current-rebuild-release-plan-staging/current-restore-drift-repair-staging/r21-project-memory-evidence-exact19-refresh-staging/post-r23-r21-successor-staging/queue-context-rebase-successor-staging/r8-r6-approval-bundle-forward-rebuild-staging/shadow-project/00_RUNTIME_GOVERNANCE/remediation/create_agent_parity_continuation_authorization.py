#!/usr/bin/env python3
"""Create one immutable, no-apply continuation packet for the agent-parity audit."""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260810-191500-g01-agent-parity-audit-successor.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
POST_AUDIT = ROOT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260810-192500"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-28961c860b713acf23e6efca-continue-rev102-agent-parity.json"
EXPECTED_REVISION = 102
EXPECTED_QUEUE_SHA256 = "d913ace51331d1bd357ab03cb6920e5f5f93573f70b2f942b2a17e11951674ee"


def engine():
    spec = importlib.util.spec_from_file_location("agent_parity_continuation_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("queue engine unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_exclusive_0600(path: Path, payload: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir() or path.parent.is_symlink():
        raise FileExistsError("continuation authorization output is unavailable")
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    queue_engine = engine()
    queue, digest = queue_engine.read_private_json_with_sha(QUEUE_PATH)
    if (
        queue.get("revision") != EXPECTED_REVISION
        or digest != EXPECTED_QUEUE_SHA256
        or queue.get("state") != "COMPLETE"
        or queue.get("target_mode") != "AUDIT"
        or queue.get("current_stage") != "CLOSEOUT"
        or POST_AUDIT.exists()
        or POST_AUDIT.is_symlink()
    ):
        raise SystemExit("continuation precondition drifted")
    bindings = queue_engine.continuation_authorization_bindings(queue, POST_AUDIT, QUEUE_PATH)
    packet = {
        "schema_version": queue_engine.CONTINUATION_AUTH_SCHEMA,
        "operation": queue_engine.CONTINUATION_OPERATION,
        "decision": "approved",
        "approver": "paishu-owner",
        "rationale": "Continue the sealed agent-parity audit solely to plan and bind its exact G01 remediation targets.",
        "issued_at": queue_engine.now(),
        "expires_on_drift": True,
        "remediation_authority": False,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "plan_digest": None,
        "target_bindings_digest": None,
        **bindings,
    }
    queue_engine.validate_continuation_authorization(packet, queue, POST_AUDIT, QUEUE_PATH)
    write_exclusive_0600(OUTPUT, queue_engine.canonical_json(packet))
    print(queue_engine.sha256_file(OUTPUT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
