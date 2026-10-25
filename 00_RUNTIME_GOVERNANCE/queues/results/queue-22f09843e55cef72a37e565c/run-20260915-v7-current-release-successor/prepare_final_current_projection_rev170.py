#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-current-release-successor.json"
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
BUILDER = PROJECT / "scripts/build_current_package.py"
LEGACY_HELPER = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/prompt-v7-thin-runtime-candidate-20260914/prepare_v7_current_a2_2.py"
RIGHTS = PROJECT / "00_RUNTIME_GOVERNANCE/queues/results/queue-22f09843e55cef72a37e565c/run-20260914-v7-runtime-manifest-repair-successor/V7-RIGHTS-SOURCE-SELECTION-POST-LIVE2-v3.json"
V5 = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v5.json"
V8 = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v8.json"
V11 = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v11.json"
PROJECTION = Path("/private/tmp/paishu-v7-current-release-projection-rev170-20260915")
PLAN = HERE / "V7-CURRENT-FINAL-EXACT6-PLAN-CANDIDATE-rev170.json"
AUTH = HERE / "V7-CURRENT-FINAL-A2-AUTHORIZATION-CANDIDATE-rev170.json"
EXECUTION = HERE / "V7-CURRENT-FINAL-EXECUTOR-TEST-PLAN-rev170.json"

EXPECTED = {
    QUEUE: (170, "4314141e13985e52105f739dc556dce5d25b173a4c389cae6d3ff14e517a3e81"),
    V5: (165, "49eb23223463e8ed2bcee24e60300972b254c0e8c0d64afa9febc45886392b44"),
    V8: (91, "fee5910b05d9c8565c8a379907bb3a53be9f5f5f685eac3044985deb0e3116a1"),
    V11: (184, "a8d0bcceaefc4580046914237aceeabb807fdee7def572eccdeabf5f3b1addd1"),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"module unavailable: {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_new(path: Path, value: object) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def bound_queue(engine, path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    revision, digest = EXPECTED[path]
    if value["revision"] != revision or sha(path) != digest:
        raise RuntimeError(f"Queue drift: {path.name}")
    if any(record.get("lease") is not None for record in value["tasks"].values()):
        raise RuntimeError(f"Queue lease present: {path.name}")
    if path != V5:
        engine.load_queue(path)
    return value


def main() -> int:
    for path in (PROJECTION, PLAN, AUTH, EXECUTION):
        if path.exists() or path.is_symlink():
            raise SystemExit(f"output exists: {path}")
    engine = load("final_current_queue_engine", ENGINE)
    active = bound_queue(engine, QUEUE)
    v5 = bound_queue(engine, V5)
    v8 = bound_queue(engine, V8)
    v11 = bound_queue(engine, V11)
    task = active["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]
    if (
        task["status"] != "WAITING_APPROVAL"
        or task["approval"] is not None
        or task["lease"] is not None
        or v5["state"] != "CANCELLED"
        or v5["termination"]["schema_version"] != "paishu-prompt-v7/v5-invalid-current-terminal-marker-v1"
        or v8["state"] != "CANCELLED"
        or v8["termination"]["schema_version"] != "paishu-ceo-agent/queue-termination-v1"
        or v11["state"] != "COMPLETE"
    ):
        raise RuntimeError("Current writer or task boundary drift")
    delegated_rows = engine._delegated_current_build_records(active)
    if len(delegated_rows) != 1:
        raise RuntimeError("Current release requires exactly one delegated G15 prerequisite")
    delegated_task_id, delegated_record, delegated = delegated_rows[0]
    if (
        delegated_task_id != "REMEDIATE-SLICE-8aa2c8eddcf79a1f9247692f06d86337"
        or delegated_record["status"] != "SUCCEEDED"
        or delegated["finding_closed"] is not False
        or delegated["settlement_state"] != "deferred"
        or delegated["runtime_mutation"] is not False
    ):
        raise RuntimeError("delegated G15 prerequisite drift")
    settlement_result = active["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]
    settlement = settlement_result["memory_settlement"]
    if settlement["schema_version"] != engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:
        raise RuntimeError("v4 settlement missing")
    policy = engine.selected_policy(PROJECT, {"source_selection": settlement["source_selection"]})
    helper = load("final_current_projection_helper", LEGACY_HELPER)
    helper.PROJECTION = PROJECTION
    builder = load("final_current_builder", BUILDER)
    projection = helper.build_projection(builder, policy)
    before = {row["name"]: row for row in projection["current_before"]}
    projected = {row["name"]: row for row in projection["projected"]}
    slice_binding = delegated_record["definition"]["phase_slice_binding"]
    targets = []
    for name in helper.CURRENT_NAMES:
        old = before[name]
        new = projected[name]
        if slice_binding["current_pre_hashes"][old["path"]] != old["sha256"]:
            raise RuntimeError("Current prehash differs from delegated slice")
        targets.append({
            "name": name,
            "target": old["path"],
            "pre_sha256": old["sha256"],
            "pre_mode": old["mode"],
            "candidate_path": new["path"],
            "candidate_post_sha256": new["sha256"],
            "candidate_mode": new["mode"],
            "candidate_bytes": new["bytes"],
        })
    stamp = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    exact_plan = {
        "schema_version": "paishu-prompt-v7/current-final-exact6-plan-candidate-v1",
        "status": "waiting_user_a2_authorization",
        "generated_at": stamp,
        "queue_binding": {
            "path": str(QUEUE), "queue_id": active["queue_id"],
            "run_id": active["run_id"], "revision": active["revision"],
            "sha256": sha(QUEUE), "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
            "task_status": task["status"], "approval_present": False,
            "lease_present": False,
        },
        "writer_terminals": {
            "v5": {"path": str(V5), "revision": v5["revision"], "sha256": sha(V5), "marker_schema": v5["termination"]["schema_version"]},
            "v8": {"path": str(V8), "revision": v8["revision"], "sha256": sha(V8), "marker_schema": v8["termination"]["schema_version"]},
            "v11_prestate": {"path": str(V11), "revision": v11["revision"], "sha256": sha(V11), "state": v11["state"]},
        },
        "delegated_prerequisite": {
            "task_id": delegated_task_id,
            "result_sha256": hashlib.sha256(canonical(delegated_record["result"])).hexdigest(),
            "finding_closed": False,
            "settlement_state": "deferred",
        },
        "post_audit": {
            "audit_id": active["post_audit_lineage"]["audit_id"],
            "artifact_set_sha256": active["post_audit_lineage"]["artifact_set_sha256"],
        },
        "memory_settlement": {
            "result_sha256": hashlib.sha256(canonical(settlement_result)).hexdigest(),
            "schema_version": settlement["schema_version"],
            "raw_memory_parity": settlement["after"]["raw_memory_parity"],
            "raw_difference_count": settlement["after"]["raw_difference_count"],
            "raw_diff_sha256": settlement["after"]["raw_diff_sha256"],
            "profile_binding": settlement["profile_binding"],
            "source_selection": settlement["source_selection"],
        },
        "target_count": 6,
        "targets": targets,
        "target_set_digest": hashlib.sha256(canonical([row["target"] for row in targets])).hexdigest(),
        "current_pre_hashes_digest": hashlib.sha256(canonical({row["target"]: row["pre_sha256"] for row in targets})).hexdigest(),
        "candidate_post_hashes_digest": hashlib.sha256(canonical({row["target"]: row["candidate_post_sha256"] for row in targets})).hexdigest(),
        "projection": {
            "root": str(PROJECTION),
            "archive_validation": projection["archive_validation"],
            "rights_parity": projection["rights_parity"],
            "rights_zip_validation": projection["rights_zip_validation"],
            "current_unchanged": projection["current_before"] == projection["current_after"],
        },
        "compensation": {
            "required": True,
            "preimages_must_be_held_in_process_memory": True,
            "publish": "same-directory temporary file, flush, fsync, atomic replace",
            "failure": "reverse-order atomic restore of every touched target; retain no backup artifact",
        },
        "excluded": ["Portable write", "Live write", "Host memory write", "provider", "install", "cleanup", "delete", "publish outside exact Current6"],
        "mutation_authority": False,
        "execution_performed": False,
    }
    exact_plan["plan_digest"] = hashlib.sha256(canonical(exact_plan)).hexdigest()
    write_new(PLAN, exact_plan)
    current_prehashes = {row["target"]: row["pre_sha256"] for row in targets}
    approval_template = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
        "decision": "pending_user_authorization",
        "approver": "pending",
        "rationale": "pending exact Current A2 authorization",
        "queue_id": active["queue_id"],
        "catalog_sha256": active["catalog_sha256"],
        "target_mode": active["target_mode"],
        "binding_revision": active["revision"],
        "plan_digest": active["plan_digest"],
        "target_bindings_digest": active["target_bindings_digest"],
        "issued_at": "pending",
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "target_realpaths": [row["target"] for row in targets],
        "current_pre_hashes": current_prehashes,
        "engine_sha256": engine.engine_sha256(),
        "phase_slice_bindings_digest": active["phase_slice_bindings_digest"],
    }
    authorization = {
        "schema_version": "paishu-prompt-v7/current-final-a2-authorization-candidate-v1",
        "status": "waiting_user_authorization",
        "authorization_ready": False,
        "exact6_plan": {"path": str(PLAN), "sha256": sha(PLAN), "plan_digest": exact_plan["plan_digest"]},
        "queue_task_approval_template": approval_template,
        "platform_permission_required": True,
        "required_authorization_scope": {
            "action_class": "A2",
            "legacy_queue_phase": "A4",
            "target_count": 6,
            "target_set_digest": exact_plan["target_set_digest"],
            "current_pre_hashes_digest": exact_plan["current_pre_hashes_digest"],
            "candidate_post_hashes_digest": exact_plan["candidate_post_hashes_digest"],
        },
        "writer_terminal_bindings": exact_plan["writer_terminals"],
        "delegated_prerequisite_binding": exact_plan["delegated_prerequisite"],
        "compensation_binding": exact_plan["compensation"],
        "mutation_authority": False,
        "execution_performed": False,
    }
    authorization["candidate_digest"] = hashlib.sha256(canonical(authorization)).hexdigest()
    write_new(AUTH, authorization)
    execution = {
        "schema_version": "paishu-prompt-v7/current-final-executor-test-plan-v1",
        "status": "reviewable_unexecuted",
        "authorization_candidate": {"path": str(AUTH), "sha256": sha(AUTH)},
        "exact6_plan": {"path": str(PLAN), "sha256": sha(PLAN)},
        "ordered_executor_steps": [
            "validate Queue rev/hash, v5/v8 terminal markers, v11 prestate, delegated G15 result, post-audit, v4 settlement, rights policy, exact6 prehashes and projection posthashes",
            "after exact user A2 and independent platform permission, materialize and validate task-approval-v1",
            "approve VERIFY-BUILD-CURRENT-PACKAGE, then revalidate every binding before claim",
            "claim exactly one fixed Current task and retain the lease token",
            "read all six preimages and modes into process memory before the first write",
            "publish six staged files through same-directory temporary files, flush, fsync and atomic replace",
            "verify all six posthashes and the three checksum sidecars",
            "write exact task-result-v1 with current_build_settlement_receipt, then call canonical complete_task",
            "on publish, result-write or complete failure, reverse-restore every touched preimage and force the claimed task FAILED with lease null and no stale success result",
        ],
        "result_contract": {
            "schema_version": engine.RESULT_SCHEMA,
            "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
            "outcome": "SUCCEEDED",
            "runtime_mutation": True,
            "current_build_settlement_receipt": {
                "schema_version": engine.CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA,
                "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
                "target_realpaths": [row["target"] for row in targets],
                "current_pre_hashes": current_prehashes,
                "current_post_hashes": {row["target"]: row["candidate_post_sha256"] for row in targets},
                "mutation_authority": False,
            },
        },
        "required_tests": [
            "validate-only on current bindings with zero Queue and Current writes",
            "success against a temporary canonical delegated Queue and temporary Current6",
            "forced mid-publish failure with reverse rollback and byte/mode equality",
            "forced canonical complete_task failure with rollback, FAILED state and lease null",
            "forced result-write failure with rollback, FAILED state and lease null",
            "drift cases for Queue, terminal writers, settlement, rights, prehashes, projection and approval",
        ],
        "acceptance": {
            "current_unchanged_during_plan_generation": True,
            "queue_unchanged_during_plan_generation": True,
            "approval_materialized": False,
            "execution_performed": False,
        },
        "mutation_authority": False,
    }
    execution["plan_digest"] = hashlib.sha256(canonical(execution)).hexdigest()
    write_new(EXECUTION, execution)
    if sha(QUEUE) != EXPECTED[QUEUE][1] or helper.current_rows(PROJECT / builder.CURRENT_DELIVERY_DIR) != projection["current_before"]:
        raise RuntimeError("Queue or Current changed during candidate generation")
    print(json.dumps({
        "ok": True,
        "projection_root": str(PROJECTION),
        "projection_zip_sha256": projected["PAISHU-Codex-Current.zip"]["sha256"],
        "exact6_plan": {"path": str(PLAN), "sha256": sha(PLAN)},
        "authorization_candidate": {"path": str(AUTH), "sha256": sha(AUTH)},
        "executor_test_plan": {"path": str(EXECUTION), "sha256": sha(EXECUTION)},
        "queue_unchanged": True,
        "current_unchanged": True,
        "mutation_authority": False,
        "execution_performed": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
