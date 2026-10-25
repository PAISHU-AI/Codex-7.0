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
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v7-current-G15-A2-phase-rev109.json"
FINDING_ID = "G15-CURRENT-PACKAGE-FRESHNESS"


def main() -> int:
    spec = importlib.util.spec_from_file_location("current_phase_queue", ENGINE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = module.load_queue(QUEUE)
    if (
        queue["revision"] != 109
        or module.sha256_file(QUEUE) != "9d8ed621e939b48fa3ec243d8e8ca993430c216981998c9e21c018d4f075fa86"
        or OUTPUT.exists()
    ):
        raise SystemExit("phase-slice binding drift")
    parent = queue["tasks"][f"REMEDIATE-FINDING-{FINDING_ID}"]["definition"]["finding_binding"]
    value = {
        "schema_version": module.PHASE_SLICE_REQUEST_SCHEMA,
        "queue_id": queue["queue_id"],
        "parent_finding_id": FINDING_ID,
        "parent_binding_digest": module.parent_finding_binding_digest(parent),
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "binding_revision": queue["revision"],
        "engine_sha256": module.engine_sha256(),
        "creator": "root-host",
        "rationale": "Bind exactly one Current A2/legacy-A4 slice over all six frozen G15 targets. This request grants no remediation or Current mutation authority.",
        "issued_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "remediation_authority": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "slices": [{
            "user_action_class": "A2",
            "target_realpaths": parent["target_realpaths"],
        }],
    }
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
