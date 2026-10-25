#!/usr/bin/env python3
"""Build the exact private supersede authorization for the V2 successor."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


PROJECT = Path(__file__).resolve().parents[3]
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-successor.json"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-supersede-rev108-v3-replan.json"
EXPECTED_SHA = "72d1d35bd78872c2dc48dd88b2923dc2318c5fc77cd16d69aa11d6152c11f9c3"


def main() -> int:
    if OUTPUT.exists() or OUTPUT.is_symlink():
        raise SystemExit("authorization output must be absent")
    spec = importlib.util.spec_from_file_location("v2_supersede_engine", ENGINE)
    if spec is None or spec.loader is None:
        raise SystemExit("cannot load canonical Queue engine")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    queue = engine.load_queue(QUEUE)
    if queue["revision"] != 108 or engine.sha256_file(QUEUE) != EXPECTED_SHA:
        raise SystemExit("V2 Queue revision or SHA-256 drift")
    bindings = engine.supersede_authorization_bindings(queue, QUEUE)
    summary = (
        "User explicitly authorized native supersede of only V2 successor Queue "
        "queue-22f09843e55cef72a37e565c at revision 108 and SHA-256 "
        "72d1d35bd78872c2dc48dd88b2923dc2318c5fc77cd16d69aa11d6152c11f9c3, "
        "preserving the complete V2 audit, payload, plan and Root acceptance failure receipt "
        "7aa6ac81eb7a5f051699e86e8e7ce0b40dfe06b54735e02d400f2e952c5524f8. "
        "This grants only terminal supersede and one fresh successor creation; it grants no "
        "STATUS execution, V3 payload work, target apply, Portable, Live, Current, Host memory, "
        "Skill install/delete, permission, provider, cleanup or deletion authority."
    )
    packet = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "user",
        "rationale": "Retire the V2 plan as immutable terminal evidence before the Root-owned V3 repair successor.",
        **bindings,
        "approval_evidence_summary": summary,
        "approval_evidence_sha256": hashlib.sha256(summary.encode("utf-8")).hexdigest(),
        "issued_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "expires_on_drift": True,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_supersede_authorization(packet, queue, QUEUE)
    body = json.dumps(packet, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, body)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

