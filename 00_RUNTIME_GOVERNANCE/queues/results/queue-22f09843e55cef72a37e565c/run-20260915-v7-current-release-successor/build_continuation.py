#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT = Path(__file__).resolve().parents[5]
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-current-release-successor.json"
POST_AUDIT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260915-004500"
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v7-current-release-continuation-rev102.json"


def main() -> int:
    spec = importlib.util.spec_from_file_location("current_release_queue", ENGINE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = module.load_queue(QUEUE)
    if (
        queue["revision"] != 102
        or module.sha256_file(QUEUE) != "80bc5a6f016adbe520ec3116e5e365144c2facc5904c3969502a58d285d2dc10"
        or OUTPUT.exists()
        or POST_AUDIT.exists()
    ):
        raise SystemExit("continuation binding drift")
    bindings = module.continuation_authorization_bindings(queue, POST_AUDIT, QUEUE)
    value = {
        "schema_version": module.CONTINUATION_AUTH_SCHEMA,
        "operation": module.CONTINUATION_OPERATION,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "Continue this unique Current-release Queue only to select G15, bind exact-six A4/A2 targets and the delegated Current prerequisite, and stop before Current mutation.",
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
    module.validate_continuation_authorization(value, queue, POST_AUDIT, QUEUE)
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
