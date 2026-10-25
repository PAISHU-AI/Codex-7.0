#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[5]
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-current-release-successor.json"
OUTPUT = Path(__file__).with_name("REMEDIATE-SLICE-8aa2c8eddcf79a1f9247692f06d86337-DELEGATED-CURRENT-PREREQUISITE-CANDIDATE.json")
TASK_ID = "REMEDIATE-SLICE-8aa2c8eddcf79a1f9247692f06d86337"
CURRENT_PLAN = PROJECT / "00_RUNTIME_GOVERNANCE/queues/results/queue-22f09843e55cef72a37e565c/run-20260914-v7-runtime-manifest-repair-successor/V7-CURRENT-EXACT6-PLAN-CANDIDATE-rev173.json"
RIGHTS = PROJECT / "00_RUNTIME_GOVERNANCE/queues/results/queue-22f09843e55cef72a37e565c/run-20260914-v7-runtime-manifest-repair-successor/V7-RIGHTS-SOURCE-SELECTION-POST-LIVE2-v3.json"


def main() -> int:
    spec = importlib.util.spec_from_file_location("delegated_current_queue", ENGINE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = module.load_queue(QUEUE)
    record = queue["tasks"][TASK_ID]
    if (
        queue["revision"] != 113
        or module.sha256_file(QUEUE) != "504d5e224d225be574734fd354c1333284e8c82e506f11c62ce7bf0102fc1aa6"
        or record["status"] != "WAITING_APPROVAL"
        or record["approval"] is not None
        or record["lease"] is not None
        or module.sha256_file(CURRENT_PLAN) != "8c0fb5d18bddf1d55beefbfe1167927c35794fca57da4e8734da419655deeb08"
        or module.sha256_file(RIGHTS) != "428518b5bf114115db191001ae6b133d32b2712a92eab3247e091db51c9bf1df"
        or OUTPUT.exists()
    ):
        raise SystemExit("delegated prerequisite binding drift")
    binding = record["definition"]["phase_slice_binding"]
    targets = module._current_exact_six(queue)
    delegated = {
        "schema_version": module.DELEGATED_CURRENT_BUILD_PREREQUISITE_SCHEMA,
        "fixed_task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
        "queue_id": queue["queue_id"],
        "audit_id": queue["audit_lineage"]["audit_id"],
        "artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
        "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "target_set_digest": module.sha256_bytes(module.canonical_json(targets)),
        "current_pre_hashes_digest": module.sha256_bytes(module.canonical_json(binding["current_pre_hashes"])),
        "preflight_evidence": [
            "exact-six-prehash-match",
            "projection-posthash-match",
            "rights-v3-source-parity",
            "terminal-v5-v8-writers",
        ],
        "runtime_mutation": False,
        "finding_closed": False,
        "settlement_state": "deferred",
        "mutation_authority": False,
        "settlement_receipt_sha256": None,
        "poststate_digest": None,
    }
    result = {
        "schema_version": module.RESULT_SCHEMA,
        "task_id": TASK_ID,
        "outcome": "SUCCEEDED",
        "redacted_summary": "Delegate the exact-six G15 mutation to the fixed Current build task after a separate Current A2 approval; this slice result is deferred and performs no mutation.",
        "evidence_refs": [
            "delegated-current-build-prerequisite",
            "current-plan:8c0fb5d1",
            "rights-v3:428518b5",
            "current-write:none",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "delegated_current_build_prerequisite": delegated,
    }
    module.validate_result(result, TASK_ID, record, queue)
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({
        "ok": True,
        "task_id": TASK_ID,
        "candidate_path": str(OUTPUT),
        "candidate_sha256": module.sha256_file(OUTPUT),
        "finding_closed": False,
        "settlement_state": "deferred",
        "mutation_authority": False,
        "execution_performed": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
