#!/usr/bin/env python3
"""Build one exact private supersede authorization for the rev95 V7 Queue."""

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
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration.json"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-supersede-rev95-v7-replan.json"
EXPECTED_QUEUE_SHA256 = "2bf05a559d6543dc2324278af6276c14a80f5dbd59cc7dd90d38e777b8c13ea0"


def load_engine():
    spec = importlib.util.spec_from_file_location("paishu_v7_queue_engine", ENGINE)
    if spec is None or spec.loader is None:
        raise SystemExit("cannot load canonical Queue engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    if OUTPUT.exists() or OUTPUT.is_symlink():
        raise SystemExit("authorization output must be absent")
    engine = load_engine()
    queue = engine.load_queue(QUEUE)
    if queue["revision"] != 95 or engine.sha256_file(QUEUE) != EXPECTED_QUEUE_SHA256:
        raise SystemExit("Queue revision or SHA-256 drift")
    bindings = engine.supersede_authorization_bindings(queue, QUEUE)
    summary = (
        "User explicitly authorized native supersede of only Queue "
        "queue-22f09843e55cef72a37e565c at revision 95 and SHA-256 "
        "2bf05a559d6543dc2324278af6276c14a80f5dbd59cc7dd90d38e777b8c13ea0, "
        "preserving the complete successful history and the two external blocked receipts "
        "73caa5dcac2d7fc915479938193bbeceb3d56aaa3eb104b277555e65e0511f22 and "
        "558208abb925832315de531c724ef914bccc470f551292223c7686b547131517. "
        "This grants no target apply, Live, Current, Host memory, Skill install/delete, "
        "permission, provider, cleanup, or deletion authority."
    )
    packet = {
        "schema_version": engine.SUPERSEDE_AUTH_SCHEMA,
        "operation": engine.SUPERSEDE_OPERATION,
        "decision": "approved",
        "approver": "user",
        "rationale": "Terminate the unsafe overlapping V7 plan as immutable Queue history before creating one fresh non-overlapping successor lineage.",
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

