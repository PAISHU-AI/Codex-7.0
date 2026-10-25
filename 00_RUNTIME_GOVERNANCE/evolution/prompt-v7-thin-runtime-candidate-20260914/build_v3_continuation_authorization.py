#!/usr/bin/env python3
"""Create the private V3 AUDIT-to-REMEDIATE continuation packet."""

from __future__ import annotations

import importlib.util
import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


PROJECT = Path(__file__).resolve().parents[3]
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v3-successor.json"
POST_AUDIT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260914-061501"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v3-continuation.json"


def main() -> int:
    if OUTPUT.exists() or OUTPUT.is_symlink() or POST_AUDIT.exists():
        raise SystemExit("continuation output or post-audit path already exists")
    spec = importlib.util.spec_from_file_location("paishu_v7_v3_continuation", ENGINE)
    if spec is None or spec.loader is None:
        raise SystemExit("cannot load canonical Queue engine")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    queue = engine.load_queue(QUEUE)
    bindings = engine.continuation_authorization_bindings(queue, POST_AUDIT, QUEUE)
    packet = {
        "schema_version": engine.CONTINUATION_AUTH_SCHEMA,
        "operation": engine.CONTINUATION_OPERATION,
        "decision": "approved",
        "approver": "user",
        "rationale": "Continue the completed root-reviewed V3 AUDIT only to bind one atomic candidate plan; no target apply authority is granted.",
        **bindings,
        "remediation_authority": False,
        "plan_digest": None,
        "target_bindings_digest": None,
        "issued_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_continuation_authorization(packet, queue, POST_AUDIT, QUEUE)
    payload = json.dumps(packet, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
