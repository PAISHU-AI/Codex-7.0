#!/usr/bin/env python3
"""Exact-six Current publisher. Reviewable now; executable only with exact A2 authority."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import stat
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable


PROJECT = Path(__file__).resolve().parents[3]
RESULT_ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/queues/results/queue-22f09843e55cef72a37e565c/run-20260915-v7-verifier-repair-current-successor"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-verifier-repair-current-successor.json"
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
EXACT6_PLAN = RESULT_ROOT / "V7-VERIFIER-REPAIR-CURRENT-EXACT6-PLAN-rev170.json"
AUTH_CANDIDATE = RESULT_ROOT / "V7-VERIFIER-REPAIR-CURRENT-A2-AUTHORIZATION-CANDIDATE-rev170.json"
EXECUTION_PLAN = RESULT_ROOT / "V7-VERIFIER-REPAIR-CURRENT-EXECUTOR-ADAPTATION-NEEDS-rev170.json"
RIGHTS = PROJECT / "00_RUNTIME_GOVERNANCE/queues/results/queue-22f09843e55cef72a37e565c/run-20260914-v7-runtime-manifest-repair-successor/V7-RIGHTS-SOURCE-SELECTION-POST-LIVE2-v3.json"
V5 = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v5.json"
V8 = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v8.json"
V11 = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v11.json"

EXPECTED = {
    QUEUE: (170, "9e20db2c11933fe217ea3753b46b81cebe7bf5f8fb45c785621f63a81eb303a8"),
    EXACT6_PLAN: (None, "4d52298be4d4bd2809f23464755bb18c383732d704d0d010521081fd3f7f5d23"),
    AUTH_CANDIDATE: (None, "8f3298ef443f54c2459a27f58f0eac8087fbdfa5dffaca6cc45bdab7cb3ac14b"),
    EXECUTION_PLAN: (None, "e2da200ff069364e1bf68c2ca2953b579d9ca7ee1f1ce0d224302a48fbbe1341"),
    RIGHTS: (None, "428518b5bf114115db191001ae6b133d32b2712a92eab3247e091db51c9bf1df"),
    V5: (165, "49eb23223463e8ed2bcee24e60300972b254c0e8c0d64afa9febc45886392b44"),
    V8: (91, "fee5910b05d9c8565c8a379907bb3a53be9f5f5f685eac3044985deb0e3116a1"),
    V11: (184, "a8d0bcceaefc4580046914237aceeabb807fdee7def572eccdeabf5f3b1addd1"),
}
TASK_ID = "VERIFY-BUILD-CURRENT-PACKAGE"
DELEGATED_TASK_ID = "REMEDIATE-SLICE-908f1164e2d277baeb7cd6af053838ae"
AUTH_SCHEMA = "paishu-prompt-v7/verifier-repair-current-exact6-execution-authorization-v1"
PERMISSION_SCHEMA = "paishu-host/verifier-repair-current-exact6-platform-permission-v1"
OPERATION = "publish-current-exact6"
SHA256 = re.compile(r"^[0-9a-f]{64}$")
SLUG = re.compile(r"^[a-z0-9][a-z0-9._-]{0,127}$")


class CurrentExecutionError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CurrentExecutionError(message)


def canonical(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_path(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def load_engine():
    spec = importlib.util.spec_from_file_location("current_exact6_queue_engine", ENGINE)
    require(spec is not None and spec.loader is not None, "Queue engine unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def checked_json(path: Path, *, private: bool = False) -> tuple[dict[str, Any], str]:
    require(path.is_absolute() and path.resolve() == path, "path must be absolute and canonical")
    metadata = os.lstat(path)
    require(stat.S_ISREG(metadata.st_mode) and not stat.S_ISLNK(metadata.st_mode), "JSON input must be regular and non-symlink")
    if private:
        require(stat.S_IMODE(metadata.st_mode) == 0o600, "private input must use mode 0600")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(descriptor)
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            raw = stream.read()
        closed = os.fstat(descriptor)
        require(
            (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns)
            == (closed.st_dev, closed.st_ino, closed.st_size, closed.st_mtime_ns),
            "JSON input changed during read",
        )
    finally:
        os.close(descriptor)
    value = json.loads(raw)
    require(isinstance(value, dict), "JSON input must be an object")
    return value, sha_bytes(raw)


def bound_json(path: Path) -> dict[str, Any]:
    value, digest = checked_json(path)
    revision, expected = EXPECTED[path]
    require(digest == expected, f"bound file drift: {path.name}")
    if revision is not None:
        require(value.get("revision") == revision, f"bound revision drift: {path.name}")
    return value


def verify_terminal_writers(engine) -> dict[str, Any]:
    v5 = bound_json(V5)
    v8 = bound_json(V8)
    v11 = bound_json(V11)
    engine.load_queue(V8)
    require(
        v5.get("state") == "CANCELLED"
        and v5.get("current_stage") == "CLOSEOUT"
        and v5.get("cancel_requested") is True
        and (v5.get("termination") or {}).get("schema_version")
        == "paishu-prompt-v7/v5-invalid-current-terminal-marker-v1"
        and (v5["termination"]).get("terminal_revision") == 165
        and (v5["termination"]).get("source_queue_sha256")
        == "9dafc991cf4a875f20b65b5902796d8838b20b2fe7e11cd6bc961905e5fa07ae",
        "v5 specialized terminal marker drift",
    )
    require(
        v8.get("state") == "CANCELLED"
        and v8.get("current_stage") == "CLOSEOUT"
        and v8.get("cancel_requested") is True
        and (v8.get("termination") or {}).get("schema_version")
        == "paishu-ceo-agent/queue-termination-v1"
        and (v8["termination"]).get("source_revision") == 90
        and (v8["termination"]).get("source_queue_pre_sha256")
        == "476827a63f5763e6cb56e532ad6d20c6bf6ab722d00e5f5c0791228dccce7b09",
        "v8 native terminal marker drift",
    )
    require(
        v11.get("state") == "COMPLETE" and v11.get("current_stage") == "CLOSEOUT",
        "v11 historical Current lineage is not COMPLETE",
    )
    require(
        all(
            record.get("lease") is None
            for queue in (v5, v8, v11)
            for record in queue["tasks"].values()
        ),
        "terminal writer evidence contains a lease",
    )
    return {"v5": v5, "v8": v8, "v11": v11}


def target_rows(plan: dict[str, Any]) -> list[dict[str, Any]]:
    rows = plan.get("targets")
    require(isinstance(rows, list) and len(rows) == 6, "exact6 plan must contain six targets")
    expected_fields = {
        "name", "target", "pre_sha256", "pre_mode", "candidate_path",
        "candidate_post_sha256", "candidate_mode", "candidate_bytes",
    }
    seen: set[str] = set()
    for row in rows:
        require(isinstance(row, dict) and set(row) == expected_fields, "exact6 target fields drift")
        require(row["target"] not in seen, "duplicate Current target")
        require(Path(row["target"]).is_absolute() and Path(row["candidate_path"]).is_absolute(), "target paths must be absolute")
        require(SHA256.fullmatch(row["pre_sha256"]) is not None, "target prehash is invalid")
        require(SHA256.fullmatch(row["candidate_post_sha256"]) is not None, "candidate posthash is invalid")
        seen.add(row["target"])
    return rows


def verify_targets(rows: list[dict[str, Any]]) -> None:
    for row in rows:
        target = Path(row["target"])
        candidate = Path(row["candidate_path"])
        require(target.is_file() and not target.is_symlink(), f"Current target unavailable: {row['name']}")
        require(candidate.is_file() and not candidate.is_symlink(), f"candidate unavailable: {row['name']}")
        require(sha_path(target) == row["pre_sha256"], f"Current prehash drift: {row['name']}")
        require(stat.S_IMODE(target.stat().st_mode) == row["pre_mode"], f"Current mode drift: {row['name']}")
        require(sha_path(candidate) == row["candidate_post_sha256"], f"candidate posthash drift: {row['name']}")
        require(stat.S_IMODE(candidate.stat().st_mode) == row["candidate_mode"], f"candidate mode drift: {row['name']}")
        require(candidate.stat().st_size == row["candidate_bytes"], f"candidate size drift: {row['name']}")


def validate_only() -> dict[str, Any]:
    engine = load_engine()
    queue = bound_json(QUEUE)
    plan = bound_json(EXACT6_PLAN)
    bound_json(AUTH_CANDIDATE)
    bound_json(EXECUTION_PLAN)
    bound_json(RIGHTS)
    writers = verify_terminal_writers(engine)
    engine.load_queue(QUEUE)
    task = queue["tasks"][TASK_ID]
    require(
        queue.get("state") == "WAITING_APPROVAL"
        and task.get("status") == "WAITING_APPROVAL"
        and task.get("approval") is None
        and task.get("lease") is None,
        "Current task is not cleanly waiting for approval",
    )
    delegated_rows = engine._delegated_current_build_records(queue)
    require(len(delegated_rows) == 1, "exactly one delegated G15 prerequisite is required")
    delegated_id, delegated_record, delegated = delegated_rows[0]
    require(
        delegated_id == DELEGATED_TASK_ID
        and delegated_record.get("status") == "SUCCEEDED"
        and delegated.get("finding_closed") is False
        and delegated.get("settlement_state") == "deferred"
        and delegated.get("runtime_mutation") is False
        and delegated.get("mutation_authority") is False
        and delegated.get("settlement_receipt_sha256") is None
        and delegated.get("poststate_digest") is None,
        "delegated prerequisite is not canonical deferred state",
    )
    require(
        queue.get("post_audit_lineage", {}).get("audit_id") == "audit-20260915-034500"
        and queue["post_audit_lineage"]["artifact_set_sha256"]
        == "9808e7089942e84dbca3da31d68f02924ef26283a46cc3f85fddebc2421d212d",
        "post-audit lineage drift",
    )
    settlement_result = queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]
    settlement = settlement_result["memory_settlement"]
    require(settlement.get("schema_version") == engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4, "v4 settlement missing")
    engine.validate_current_profile_live_binding(queue, settlement)
    policy = engine.selected_policy(PROJECT, {"source_selection": settlement["source_selection"]})
    require(policy.digest == EXPECTED[RIGHTS][1], "rights policy binding drift")
    rows = target_rows(plan)
    verify_targets(rows)
    require(
        plan.get("queue", {}).get("sha256") == EXPECTED[QUEUE][1]
        and plan.get("rights", {}).get("sha256") == EXPECTED[RIGHTS][1]
        and plan.get("delegated", {}).get("task_id") == DELEGATED_TASK_ID
        and plan.get("post_audit", {}).get("artifact_set_sha256")
        == "9808e7089942e84dbca3da31d68f02924ef26283a46cc3f85fddebc2421d212d",
        "exact6 plan authority binding drift",
    )
    return {
        "queue": queue, "plan": plan, "rows": rows,
        "delegated_task_id": delegated_id,
        "delegated_result_sha256": sha_bytes(canonical(delegated_record["result"])),
        "settlement_result_sha256": sha_bytes(canonical(settlement_result)),
        "writers": writers,
    }


AUTH_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "approval_evidence_summary", "approval_evidence_sha256", "issued_at",
    "exact6_plan_path", "exact6_plan_sha256", "authorization_candidate_sha256",
    "execution_plan_sha256", "queue_path", "queue_revision", "queue_sha256",
    "v5_terminal_sha256", "v8_terminal_sha256", "v11_prestate_sha256",
    "delegated_result_sha256", "settlement_result_sha256",
    "target_set_digest", "current_pre_hashes_digest",
    "candidate_post_hashes_digest", "queue_task_approval",
    "platform_permission_path", "platform_permission_sha256",
    "compensation_required", "expires_on_drift", "external_side_effect",
    "data_leaves_device", "sensitive_data_included",
    "raw_session_content_included",
}
PERMISSION_FIELDS = {
    "schema_version", "operation", "decision", "queue_path", "queue_revision",
    "queue_sha256", "target_realpaths", "target_set_digest",
    "current_pre_hashes_digest", "candidate_post_hashes_digest",
    "granted_by", "issued_at", "expires_on_drift",
}


def validate_authorization(
    path: Path, context: dict[str, Any], engine,
) -> dict[str, Any]:
    value, _ = checked_json(path, private=True)
    require(set(value) == AUTH_FIELDS, "execution authorization fields mismatch")
    require(
        value.get("schema_version") == AUTH_SCHEMA
        and value.get("operation") == OPERATION
        and value.get("decision") == "approved",
        "execution authorization is not approved",
    )
    require(isinstance(value.get("approver"), str) and SLUG.fullmatch(value["approver"]) is not None, "authorization approver invalid")
    require(isinstance(value.get("rationale"), str) and value["rationale"], "authorization rationale missing")
    summary = value.get("approval_evidence_summary")
    require(isinstance(summary, str) and summary, "authorization evidence summary missing")
    require(value.get("approval_evidence_sha256") == sha_bytes(summary.encode("utf-8")), "authorization evidence hash drift")
    datetime.fromisoformat(value.get("issued_at", ""))
    plan = context["plan"]
    exact = {
        "exact6_plan_path": str(EXACT6_PLAN),
        "exact6_plan_sha256": EXPECTED[EXACT6_PLAN][1],
        "authorization_candidate_sha256": EXPECTED[AUTH_CANDIDATE][1],
        "execution_plan_sha256": EXPECTED[EXECUTION_PLAN][1],
        "queue_path": str(QUEUE), "queue_revision": 170,
        "queue_sha256": EXPECTED[QUEUE][1],
        "v5_terminal_sha256": EXPECTED[V5][1],
        "v8_terminal_sha256": EXPECTED[V8][1],
        "v11_prestate_sha256": EXPECTED[V11][1],
        "delegated_result_sha256": context["delegated_result_sha256"],
        "settlement_result_sha256": context["settlement_result_sha256"],
        "target_set_digest": plan["target_set_digest"],
        "current_pre_hashes_digest": plan["prehash_digest"],
        "candidate_post_hashes_digest": plan["posthash_digest"],
    }
    for field, expected in exact.items():
        require(value.get(field) == expected, f"authorization binding drift: {field}")
    require(
        value.get("compensation_required") is True
        and value.get("expires_on_drift") is True
        and value.get("external_side_effect") is False
        and value.get("data_leaves_device") is False
        and value.get("sensitive_data_included") is False
        and value.get("raw_session_content_included") is False,
        "authorization safety boundary drift",
    )
    approval = value.get("queue_task_approval")
    require(isinstance(approval, dict), "queue task approval missing")
    engine.validate_approval(approval, context["queue"], TASK_ID, queue_path=QUEUE)
    permission_path = Path(value.get("platform_permission_path", ""))
    permission, permission_sha = checked_json(permission_path, private=True)
    require(permission_sha == value.get("platform_permission_sha256"), "platform permission hash drift")
    require(set(permission) == PERMISSION_FIELDS, "platform permission fields mismatch")
    require(
        permission.get("schema_version") == PERMISSION_SCHEMA
        and permission.get("operation") == OPERATION
        and permission.get("decision") == "granted"
        and permission.get("queue_path") == str(QUEUE)
        and permission.get("queue_revision") == 170
        and permission.get("queue_sha256") == EXPECTED[QUEUE][1]
        and permission.get("target_realpaths") == [row["target"] for row in context["rows"]]
        and permission.get("target_set_digest") == plan["target_set_digest"]
        and permission.get("current_pre_hashes_digest") == plan["prehash_digest"]
        and permission.get("candidate_post_hashes_digest") == plan["posthash_digest"]
        and permission.get("expires_on_drift") is True,
        "platform permission binding drift",
    )
    require(isinstance(permission.get("granted_by"), str) and permission["granted_by"], "platform permission grantor missing")
    datetime.fromisoformat(permission.get("issued_at", ""))
    return value


def revalidate_after_approval(engine, context: dict[str, Any], approved: dict[str, Any]) -> None:
    require(approved.get("revision") == 171, "post-approval Queue revision drift")
    task = approved["tasks"][TASK_ID]
    require(
        task.get("status") == "READY"
        and task.get("approval") is not None
        and task.get("lease") is None,
        "post-approval Current task state drift",
    )
    source = context["queue"]
    for field in (
        "queue_id", "run_id", "catalog_sha256", "audit_lineage",
        "post_audit_lineage", "finding_snapshot_sha256", "plan_digest",
        "target_bindings_digest", "phase_slice_bindings_digest",
    ):
        require(approved.get(field) == source.get(field), f"post-approval immutable drift: {field}")
    delegated = approved["tasks"][DELEGATED_TASK_ID]
    require(
        delegated.get("status") == "SUCCEEDED"
        and sha_bytes(canonical(delegated.get("result")))
        == context["delegated_result_sha256"],
        "post-approval delegated prerequisite drift",
    )
    settlement_result = approved["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]
    require(
        sha_bytes(canonical(settlement_result)) == context["settlement_result_sha256"],
        "post-approval v4 settlement drift",
    )
    settlement = settlement_result["memory_settlement"]
    engine.validate_current_profile_live_binding(approved, settlement)
    policy = engine.selected_policy(PROJECT, {"source_selection": settlement["source_selection"]})
    require(policy.digest == EXPECTED[RIGHTS][1], "post-approval rights drift")
    for path in (EXACT6_PLAN, AUTH_CANDIDATE, EXECUTION_PLAN, RIGHTS):
        bound_json(path)
    verify_terminal_writers(engine)
    verify_targets(context["rows"])


@dataclass
class Preimage:
    path: Path
    data: bytes
    mode: int


def atomic_replace(path: Path, data: bytes, mode: int) -> None:
    descriptor, raw_temp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    temporary = Path(raw_temp)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb", closefd=True) as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if temporary.exists():
            temporary.unlink()


def failure_result(engine, code: str) -> dict[str, Any]:
    return {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": TASK_ID,
        "outcome": "FAILED",
        "redacted_summary": "Current exact-six publication failed and all touched targets were restored.",
        "evidence_refs": [f"error-code:{code}", "rollback:complete", "stale-success:none"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }


def force_failed(engine, queue_path: Path, lease_token: str, code: str) -> None:
    result = failure_result(engine, code)
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"][TASK_ID]
        engine.validate_result(result, TASK_ID, record, queue)
        record["status"] = "FAILED"
        record["lease"] = None
        record["result"] = result
        record["command_evidence"] = None
        engine.append_event(queue, "TASK_COMPLETED", TASK_ID, "outcome=FAILED; rollback=complete")
    engine.mutate_owned_lease(queue_path, TASK_ID, lease_token, operation)


def exact_success_result(engine, rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": TASK_ID,
        "outcome": "SUCCEEDED",
        "redacted_summary": "Published and verified the exact-six Current derivative from the approved rights-selected projection.",
        "evidence_refs": [
            "current-target-count:6",
            "projection:verified",
            "checksum-sidecars:3",
            "compensation:armed",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": True,
        "current_build_settlement_receipt": {
            "schema_version": engine.CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA,
            "task_id": TASK_ID,
            "target_realpaths": [row["target"] for row in rows],
            "current_pre_hashes": {row["target"]: row["pre_sha256"] for row in rows},
            "current_post_hashes": {row["target"]: row["candidate_post_sha256"] for row in rows},
            "mutation_authority": False,
        },
    }


def execute_after_claim(
    *,
    engine,
    queue_path: Path,
    result_directory: Path,
    rows: list[dict[str, Any]],
    lease_token: str,
    claimed_revision: int,
    fail_after_publish: int | None = None,
    fail_result_write: bool = False,
    fail_complete: bool = False,
) -> dict[str, Any]:
    preimages = [
        Preimage(Path(row["target"]), Path(row["target"]).read_bytes(), row["pre_mode"])
        for row in rows
    ]
    for preimage, row in zip(preimages, rows):
        require(sha_bytes(preimage.data) == row["pre_sha256"], f"preimage drift: {row['name']}")
    touched: list[Preimage] = []
    result_path: Path | None = None
    try:
        for index, (preimage, row) in enumerate(zip(preimages, rows), 1):
            candidate = Path(row["candidate_path"]).read_bytes()
            require(sha_bytes(candidate) == row["candidate_post_sha256"], f"candidate drift: {row['name']}")
            atomic_replace(preimage.path, candidate, row["candidate_mode"])
            touched.append(preimage)
            if fail_after_publish == index:
                raise CurrentExecutionError("injected mid-publish failure")
        for row in rows:
            require(sha_path(Path(row["target"])) == row["candidate_post_sha256"], f"posthash drift: {row['name']}")
        result = exact_success_result(engine, rows)
        if fail_result_write:
            raise CurrentExecutionError("injected result-write failure")
        descriptor, raw_result = tempfile.mkstemp(
            prefix="current-exact6-result-", suffix=".json", dir=result_directory,
        )
        result_path = Path(raw_result)
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as stream:
            stream.write(json.dumps(result, ensure_ascii=False).encode("utf-8") + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        if fail_complete:
            raise CurrentExecutionError("injected complete_task failure")
        finished = engine.complete_task(queue_path, TASK_ID, result_path, claimed_revision)
        return finished
    except BaseException:
        rollback_error: BaseException | None = None
        for preimage in reversed(touched):
            try:
                atomic_replace(preimage.path, preimage.data, preimage.mode)
            except BaseException as exc:
                rollback_error = rollback_error or exc
        for preimage in preimages:
            require(
                sha_path(preimage.path) == sha_bytes(preimage.data)
                and stat.S_IMODE(preimage.path.stat().st_mode) == preimage.mode,
                "rollback verification failed",
            )
        force_failed(engine, queue_path, lease_token, "CURRENT_EXACT6_TRANSACTION_FAILED")
        if rollback_error is not None:
            raise CurrentExecutionError("rollback encountered an error") from rollback_error
        raise
    finally:
        if result_path is not None and result_path.exists():
            result_path.unlink()


def write_private_temp(directory: Path, value: dict[str, Any], prefix: str) -> Path:
    descriptor, raw_path = tempfile.mkstemp(prefix=prefix, suffix=".json", dir=directory)
    path = Path(raw_path)
    os.fchmod(descriptor, 0o600)
    with os.fdopen(descriptor, "wb", closefd=True) as stream:
        stream.write(json.dumps(value, ensure_ascii=False).encode("utf-8") + b"\n")
        stream.flush()
        os.fsync(stream.fileno())
    return path


def apply(authorization_path: Path) -> dict[str, Any]:
    engine = load_engine()
    context = validate_only()
    authorization = validate_authorization(authorization_path, context, engine)
    approval_path = write_private_temp(RESULT_ROOT, authorization["queue_task_approval"], "current-task-approval-")
    try:
        approved = engine.approve_task(QUEUE, TASK_ID, approval_path, 170)
    finally:
        approval_path.unlink(missing_ok=True)
    require(approved["revision"] == 171, "Current approval revision drift")
    # Terminal writers, Current prehashes, rights, settlement, and candidate
    # bytes are rechecked after approval and before claim.
    revalidate_after_approval(engine, context, approved)
    claimed = engine.claim_task(QUEUE, TASK_ID, "current-exact6-executor", 600, 171)
    record = claimed["tasks"][TASK_ID]
    require(claimed["revision"] == 172 and record["status"] == "RUNNING", "Current claim drift")
    token = record["lease"]["token"]
    finished = execute_after_claim(
        engine=engine,
        queue_path=QUEUE,
        result_directory=RESULT_ROOT,
        rows=context["rows"],
        lease_token=token,
        claimed_revision=172,
    )
    require(finished["tasks"][TASK_ID]["status"] == "SUCCEEDED", "Current task did not finish successfully")
    delegated = finished["tasks"][DELEGATED_TASK_ID]["result"]["delegated_current_build_prerequisite"]
    require(delegated["finding_closed"] is True and delegated["settlement_state"] == "settled", "delegated prerequisite did not settle")
    return finished


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)
    sub.add_parser("validate-only")
    apply_parser = sub.add_parser("apply")
    apply_parser.add_argument("--authorization", type=Path, required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "validate-only":
        context = validate_only()
        output = {
            "ok": True,
            "operation": "validate-only",
            "queue_revision": context["queue"]["revision"],
            "queue_sha256": EXPECTED[QUEUE][1],
            "target_count": len(context["rows"]),
            "delegated_prerequisite": "deferred",
            "post_audit": "pass",
            "v4_settlement": "pass",
            "candidate_bytes": "pass",
            "mutation_authority": False,
            "execution_performed": False,
        }
    else:
        output = {
            "ok": True,
            "operation": "apply",
            "revision": apply(args.authorization.resolve())["revision"],
        }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
