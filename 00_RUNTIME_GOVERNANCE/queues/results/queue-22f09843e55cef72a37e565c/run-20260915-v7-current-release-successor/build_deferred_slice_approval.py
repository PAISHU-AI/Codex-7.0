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
TASK_ID = "REMEDIATE-SLICE-8aa2c8eddcf79a1f9247692f06d86337"
CANDIDATE = Path(__file__).with_name(TASK_ID + "-DELEGATED-CURRENT-PREREQUISITE-CANDIDATE.json")
OUTPUT = PROJECT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v7-current-deferred-G15-A2-slice-rev113.json"


def main() -> int:
    spec = importlib.util.spec_from_file_location("deferred_slice_queue", ENGINE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = module.load_queue(QUEUE)
    record = queue["tasks"][TASK_ID]
    binding = record["definition"]["phase_slice_binding"]
    if (
        queue["revision"] != 113
        or module.sha256_file(QUEUE) != "504d5e224d225be574734fd354c1333284e8c82e506f11c62ce7bf0102fc1aa6"
        or queue["plan_digest"] != "f496386dabc7ee2a5ea3f71ab378bb56d35fc28a84bbb53e7f2ac878c355c427"
        or queue["target_bindings_digest"] != "2f8fe4e1913e8c8aeb8b0aa4d9998438d0433747762bd5e6c6e9258bdd408187"
        or queue["phase_slice_bindings_digest"] != "7b56f414546ab9a2220376842c9f0479f8b024a19c9f4c807f6dc0fd2f3a9722"
        or binding["slice_plan_digest"] != "fbdee1156a6a2e951d676895de02fcb5502647da8a10f99b6871fbc5dbe7cb87"
        or binding["slice_prehash_digest"] != "b665c1eb4a8dfb7b07dcf527bce8f40ac5e565b7afccbffb3e0d4da705cc62c7"
        or module.sha256_file(CANDIDATE) != "c8866eb4033a356aad55a74e84fdd559066c3a7e78f5cd5e2e9890a1491fb83c"
        or record["status"] != "WAITING_APPROVAL"
        or record["approval"] is not None
        or record["lease"] is not None
        or OUTPUT.exists()
    ):
        raise SystemExit("deferred slice authorization binding drift")
    approval = {
        "schema_version": module.APPROVAL_SCHEMA,
        "task_id": TASK_ID,
        "decision": "approved",
        "approver": "user-deferred-current-20260915",
        "rationale": "Authorize only the deferred G15 delegation result with finding_closed=false, settlement_state=deferred, and runtime_mutation=false. No Current write is authorized.",
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": queue["target_mode"],
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "audit_id": binding["audit_id"],
        "artifact_set_sha256": binding["artifact_set_sha256"],
        "finding_snapshot_sha256": binding["finding_snapshot_sha256"],
        "idempotency_key": binding["idempotency_key"],
        "parent_finding_id": binding["parent_finding_id"],
        "slice_id": binding["slice_id"],
        "phase": binding["phase"],
        "user_action_class": binding["user_action_class"],
        "parent_binding_digest": binding["parent_binding_digest"],
        "slice_plan_digest": binding["slice_plan_digest"],
        "slice_prehash_digest": binding["slice_prehash_digest"],
        "target_realpaths": binding["target_realpaths"],
        "current_pre_hashes": binding["current_pre_hashes"],
        "engine_sha256": module.engine_sha256(),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
    }
    module.validate_approval(approval, queue, TASK_ID, queue_path=QUEUE)
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, (json.dumps(approval, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
