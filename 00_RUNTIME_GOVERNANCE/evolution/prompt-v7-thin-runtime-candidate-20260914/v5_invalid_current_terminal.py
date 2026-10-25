#!/usr/bin/env python3
"""Reviewable terminal-only recovery for one exact superseded v5 Current ledger."""

from __future__ import annotations

import argparse
import copy
import fcntl
import hashlib
import importlib.util
import json
import os
import re
import stat
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterator


PROJECT = Path(__file__).resolve().parents[3]
QUEUE_ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
V5_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v5.json"
V11_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-rights-selected-current-release-v11.json"
ACTIVE_V7_QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-runtime-manifest-repair-successor.json"

V5_EXPECTED = (164, "9dafc991cf4a875f20b65b5902796d8838b20b2fe7e11cd6bc961905e5fa07ae")
V11_EXPECTED = (184, "a8d0bcceaefc4580046914237aceeabb807fdee7def572eccdeabf5f3b1addd1")
ACTIVE_V7_EXPECTED = (173, "4bc6f3d171bc0d766fe802d967e54acd0166b3b835dedf7ffc5b348c5e5003a1")

PLAN_SCHEMA = "paishu-prompt-v7/v5-invalid-current-terminal-plan-v1"
AUTH_SCHEMA = "paishu-prompt-v7/v5-invalid-current-terminal-authorization-v1"
MARKER_SCHEMA = "paishu-prompt-v7/v5-invalid-current-terminal-marker-v1"
RECEIPT_SCHEMA = "paishu-prompt-v7/v5-invalid-current-terminal-receipt-v1"
OPERATION = "terminate-v5-superseded-current-ledger"
CURRENT_TASK = "VERIFY-BUILD-CURRENT-PACKAGE"
TERMINAL_TASK_STATES = {
    "SUCCEEDED", "FAILED", "MANUAL_CHECK", "BLOCKED",
    "CANCELLED", "SKIPPED",
}
NONTERMINAL_TASK_STATES = {
    "PENDING", "READY", "RUNNING", "WAITING_APPROVAL",
}
SHA256 = re.compile(r"^[0-9a-f]{64}$")
SLUG = re.compile(r"^[a-z0-9][a-z0-9._-]{0,127}$")
FORBIDDEN_ACTIONS = [
    "resume", "successor", "current-write", "portable-write", "live-write",
    "host-memory-write", "provider", "install", "cleanup", "delete", "publish",
]


class TerminalError(RuntimeError):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_path(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def require(condition: bool, message: str) -> None:
    if not condition:
        raise TerminalError(message)


def load_engine():
    spec = importlib.util.spec_from_file_location("v5_terminal_queue_engine", QUEUE_ENGINE)
    require(spec is not None and spec.loader is not None, "Queue engine unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def checked_json(path: Path, *, private: bool = False) -> tuple[dict[str, Any], str]:
    require(path.is_absolute() and path.resolve() == path, "path must be absolute and canonical")
    before = os.lstat(path)
    require(stat.S_ISREG(before.st_mode) and not stat.S_ISLNK(before.st_mode), "input must be a regular non-symlink file")
    if private:
        require(stat.S_IMODE(before.st_mode) == 0o600, "authorization must use mode 0600")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(descriptor)
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            raw = stream.read()
        after = os.fstat(descriptor)
        require(
            (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns)
            == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns),
            "input changed during checked read",
        )
    finally:
        os.close(descriptor)
    value = json.loads(raw)
    require(isinstance(value, dict), "JSON root must be an object")
    return value, sha_bytes(raw)


def task_result_hash(record: dict[str, Any]) -> str:
    result = record.get("result")
    require(isinstance(result, dict), "successful task result is missing")
    return sha_bytes(canonical(result))


def successful_result_hashes(queue: dict[str, Any]) -> list[dict[str, str]]:
    rows = []
    for task_id in sorted(queue["tasks"]):
        record = queue["tasks"][task_id]
        if record.get("status") == "SUCCEEDED" and record.get("result") is not None:
            rows.append({"task_id": task_id, "result_sha256": task_result_hash(record)})
    return rows


def lease_count(queue: dict[str, Any]) -> int:
    return sum(record.get("lease") is not None for record in queue["tasks"].values())


def exact_six_from_v11(queue: dict[str, Any]) -> dict[str, str]:
    task = queue["tasks"].get(CURRENT_TASK, {})
    require(task.get("status") == "SUCCEEDED", "v11 Current task must be SUCCEEDED")
    result = task.get("result") or {}
    receipt = result.get("current_build_settlement_receipt") or {}
    values = receipt.get("current_post_hashes")
    require(isinstance(values, dict) and len(values) == 6, "v11 must bind exact-six Current posthashes")
    for path, digest in values.items():
        require(Path(path).is_absolute() and SHA256.fullmatch(digest or "") is not None, "v11 Current posthash map is invalid")
    return dict(sorted(values.items()))


def current_hashes(expected: dict[str, str]) -> dict[str, str]:
    observed: dict[str, str] = {}
    for raw_path in expected:
        path = Path(raw_path)
        require(path.is_file() and not path.is_symlink(), "Current exact-six target is unavailable")
        observed[raw_path] = sha_path(path)
    return observed


def current_record_hashes(queue: dict[str, Any]) -> dict[str, str]:
    record = queue["tasks"].get(CURRENT_TASK, {})
    require(isinstance(record.get("result"), dict), "Current result is missing")
    require(isinstance(record.get("approval"), dict), "Current approval is missing")
    return {
        "result_sha256": sha_bytes(canonical(record["result"])),
        "approval_sha256": sha_bytes(canonical(record["approval"])),
    }


def canonical_validation(engine, path: Path) -> str:
    try:
        engine.load_queue(path)
    except Exception as exc:
        return str(exc)
    return "PASS"


def build_plan(
    *,
    v5_path: Path = V5_QUEUE,
    v11_path: Path = V11_QUEUE,
    active_path: Path = ACTIVE_V7_QUEUE,
    enforce_production: bool = True,
) -> dict[str, Any]:
    engine = load_engine()
    v5, v5_sha = checked_json(v5_path)
    v11, v11_sha = checked_json(v11_path)
    active, active_sha = checked_json(active_path)
    if enforce_production:
        require((v5["revision"], v5_sha) == V5_EXPECTED and v5_path == V5_QUEUE, "v5 exact binding drift")
        require((v11["revision"], v11_sha) == V11_EXPECTED and v11_path == V11_QUEUE, "v11 exact binding drift")
        require((active["revision"], active_sha) == ACTIVE_V7_EXPECTED and active_path == ACTIVE_V7_QUEUE, "active V7 exact binding drift")
    engine.load_queue(v11_path)
    engine.load_queue(active_path)
    require(v11.get("state") == "COMPLETE" and v11.get("current_stage") == "CLOSEOUT", "v11 is not valid COMPLETE/CLOSEOUT")
    require(active.get("state") == "WAITING_APPROVAL", "active V7 must remain at the approval gate")
    active_current = active["tasks"].get(CURRENT_TASK, {})
    require(
        active_current.get("status") == "WAITING_APPROVAL"
        and active_current.get("approval") is None
        and active_current.get("lease") is None,
        "active V7 Current gate is not cleanly unapproved",
    )
    require(lease_count(v5) == lease_count(v11) == lease_count(active) == 0, "all three Queue bindings require zero leases")
    v5_validation = canonical_validation(engine, v5_path)
    require(v5_validation == "REMEDIATE approval engine identity drifted", "v5 invalid-ledger signature drift")
    v11_current = exact_six_from_v11(v11)
    observed_current = current_hashes(v11_current)
    require(observed_current == v11_current, "v11 stored Current posthash does not equal current exact-six")
    v5_record = v5["tasks"].get(CURRENT_TASK, {})
    v5_post = (
        (v5_record.get("result") or {})
        .get("current_build_settlement_receipt", {})
        .get("current_post_hashes")
    )
    require(isinstance(v5_post, dict) and set(v5_post) == set(v11_current), "v5 Current result does not bind the same exact-six set")
    require(v5_post != observed_current, "v5 Current poststate is not superseded")
    pending = sorted(
        task_id for task_id, record in v5["tasks"].items()
        if record.get("status") in NONTERMINAL_TASK_STATES
    )
    require(pending and all(v5["tasks"][task_id].get("lease") is None for task_id in pending), "v5 nonterminal set is not safely lease-free")
    success = successful_result_hashes(v5)
    successful_without_result = sorted(
        task_id for task_id, record in v5["tasks"].items()
        if record.get("status") == "SUCCEEDED" and record.get("result") is None
    )
    stamp = datetime.now(timezone.utc).isoformat()
    plan = {
        "schema_version": PLAN_SCHEMA,
        "operation": OPERATION,
        "status": "waiting_user_authorization",
        "created_at": stamp,
        "updated_at": stamp,
        "last_verified_at": stamp,
        "authority_scope": "project-evolution-candidate",
        "freshness_status": "current",
        "source_hash": "sha256:" + v5_sha,
        "supersedes": "none",
        "superseded_by": "none",
        "bindings": {
            "v5": {
                "path": str(v5_path), "queue_id": v5["queue_id"],
                "run_id": v5["run_id"], "revision": v5["revision"],
                "sha256": v5_sha, "state": v5["state"],
                "current_stage": v5["current_stage"], "lease_count": 0,
                "current_record_hashes": current_record_hashes(v5),
                "successful_task_count": sum(
                    record.get("status") == "SUCCEEDED"
                    for record in v5["tasks"].values()
                ),
                "successful_result_count": len(success),
                "successful_without_result": successful_without_result,
                "successful_result_hashes": success,
                "successful_result_set_digest": sha_bytes(canonical(success)),
            },
            "v11": {
                "path": str(v11_path), "queue_id": v11["queue_id"],
                "run_id": v11["run_id"], "revision": v11["revision"],
                "sha256": v11_sha, "state": "COMPLETE",
                "current_stage": "CLOSEOUT", "lease_count": 0,
                "current_record_hashes": current_record_hashes(v11),
            },
            "active_v7": {
                "path": str(active_path), "queue_id": active["queue_id"],
                "run_id": active["run_id"], "revision": active["revision"],
                "sha256": active_sha, "state": active["state"],
                "current_stage": active["current_stage"], "lease_count": 0,
                "current_task_status": active_current["status"],
                "current_task_approval_present": False,
                "current_task_lease_present": False,
            },
            "current_exact6": {
                "hashes": observed_current,
                "digest": sha_bytes(canonical(observed_current)),
                "replacement_queue_id": v11["queue_id"],
                "replacement_queue_revision": v11["revision"],
            },
        },
        "source_validation": {
            "v5_canonical_error": v5_validation,
            "v11_canonical_validation": "PASS",
            "active_v7_canonical_validation": "PASS",
            "v11_current_replacement_verified": True,
        },
        "terminal_effect": {
            "cancel_task_ids": pending,
            "cancel_source_statuses": {task_id: v5["tasks"][task_id]["status"] for task_id in pending},
            "target_state": "CANCELLED",
            "target_stage": "CLOSEOUT",
            "revision_increment": 1,
            "preserve_all_terminal_tasks": True,
            "preserve_all_successful_results": True,
            "successor_required": False,
        },
        "forbidden_actions": FORBIDDEN_ACTIONS,
        "runtime_write_count": 0,
        "mutation_authority": False,
        "execution_performed": False,
    }
    plan["plan_digest"] = sha_bytes(canonical(plan))
    return plan


def validate_plan(
    plan: dict[str, Any],
    *,
    plan_path: Path,
    enforce_production: bool = True,
) -> dict[str, Any]:
    require(plan.get("schema_version") == PLAN_SCHEMA and plan.get("operation") == OPERATION, "plan schema or operation mismatch")
    require(plan.get("status") == "waiting_user_authorization", "plan is not awaiting authorization")
    require(plan.get("mutation_authority") is False and plan.get("execution_performed") is False, "plan cannot carry authority or execution")
    require(plan.get("runtime_write_count") == 0, "plan must prohibit Runtime writes")
    require(plan.get("forbidden_actions") == FORBIDDEN_ACTIONS, "forbidden action set drift")
    supplied_digest = plan.get("plan_digest")
    unsigned = dict(plan)
    unsigned.pop("plan_digest", None)
    require(supplied_digest == sha_bytes(canonical(unsigned)), "plan digest drift")
    bindings = plan.get("bindings") or {}
    v5_path = Path((bindings.get("v5") or {}).get("path", ""))
    v11_path = Path((bindings.get("v11") or {}).get("path", ""))
    active_path = Path((bindings.get("active_v7") or {}).get("path", ""))
    rebuilt = build_plan(
        v5_path=v5_path, v11_path=v11_path, active_path=active_path,
        enforce_production=enforce_production,
    )
    for key in ("bindings", "source_validation", "terminal_effect", "forbidden_actions", "runtime_write_count"):
        require(plan.get(key) == rebuilt.get(key), f"plan current binding drift: {key}")
    require(plan_path.is_absolute() and plan_path.resolve() == plan_path, "plan path must be canonical")
    return rebuilt


AUTH_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "plan_path", "plan_sha256", "plan_digest", "v5_queue_path",
    "v5_queue_revision", "v5_queue_sha256", "v11_queue_path",
    "v11_queue_revision", "v11_queue_sha256", "active_v7_queue_path",
    "active_v7_queue_revision", "active_v7_queue_sha256",
    "approval_evidence_summary", "approval_evidence_sha256", "issued_at",
    "expires_on_drift", "terminal_queue_mutation_authority",
    "runtime_mutation_authority", "external_side_effect", "data_leaves_device",
    "sensitive_data_included", "raw_session_content_included",
}


def authorization_payload(
    plan: dict[str, Any],
    plan_path: Path,
    *,
    approver: str,
    rationale: str,
    summary: str,
    issued_at: str,
) -> dict[str, Any]:
    bindings = plan["bindings"]
    return {
        "schema_version": AUTH_SCHEMA,
        "operation": OPERATION,
        "decision": "approved",
        "approver": approver,
        "rationale": rationale,
        "plan_path": str(plan_path),
        "plan_sha256": sha_path(plan_path),
        "plan_digest": plan["plan_digest"],
        "v5_queue_path": bindings["v5"]["path"],
        "v5_queue_revision": bindings["v5"]["revision"],
        "v5_queue_sha256": bindings["v5"]["sha256"],
        "v11_queue_path": bindings["v11"]["path"],
        "v11_queue_revision": bindings["v11"]["revision"],
        "v11_queue_sha256": bindings["v11"]["sha256"],
        "active_v7_queue_path": bindings["active_v7"]["path"],
        "active_v7_queue_revision": bindings["active_v7"]["revision"],
        "active_v7_queue_sha256": bindings["active_v7"]["sha256"],
        "approval_evidence_summary": summary,
        "approval_evidence_sha256": sha_bytes(summary.encode("utf-8")),
        "issued_at": issued_at,
        "expires_on_drift": True,
        "terminal_queue_mutation_authority": True,
        "runtime_mutation_authority": False,
        "external_side_effect": False,
        "data_leaves_device": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def validate_authorization(
    value: dict[str, Any],
    *,
    authorization_sha256: str,
    plan: dict[str, Any],
    plan_path: Path,
) -> None:
    require(set(value) == AUTH_FIELDS, "authorization fields mismatch")
    require(value.get("schema_version") == AUTH_SCHEMA and value.get("operation") == OPERATION, "authorization schema or operation mismatch")
    require(value.get("decision") == "approved", "authorization decision is not approved")
    require(isinstance(value.get("approver"), str) and SLUG.fullmatch(value["approver"]) is not None, "authorization approver is invalid")
    require(isinstance(value.get("rationale"), str) and value["rationale"], "authorization rationale is missing")
    summary = value.get("approval_evidence_summary")
    require(isinstance(summary, str) and summary, "authorization evidence summary is missing")
    require(value.get("approval_evidence_sha256") == sha_bytes(summary.encode("utf-8")), "authorization evidence hash drift")
    issued = datetime.fromisoformat(value.get("issued_at", ""))
    require(issued.tzinfo is not None, "authorization issued_at must be timezone-aware")
    require(value.get("expires_on_drift") is True, "authorization must expire on drift")
    require(value.get("terminal_queue_mutation_authority") is True, "terminal Queue authority is missing")
    for field in (
        "runtime_mutation_authority", "external_side_effect", "data_leaves_device",
        "sensitive_data_included", "raw_session_content_included",
    ):
        require(value.get(field) is False, f"authorization forbids {field}")
    expected = authorization_payload(
        plan, plan_path, approver=value["approver"], rationale=value["rationale"],
        summary=summary, issued_at=value["issued_at"],
    )
    require(value == expected, "authorization exact binding drift")
    require(SHA256.fullmatch(authorization_sha256) is not None, "authorization SHA-256 is invalid")


def recompute_counts(queue: dict[str, Any]) -> dict[str, int]:
    states = TERMINAL_TASK_STATES | NONTERMINAL_TASK_STATES
    return {
        state: sum(record.get("status") == state for record in queue["tasks"].values())
        for state in sorted(states)
    }


def build_terminal_candidate(
    source: dict[str, Any],
    plan: dict[str, Any],
    *,
    plan_sha256: str,
    authorization_sha256: str,
    stamp: str,
) -> dict[str, Any]:
    candidate = copy.deepcopy(source)
    effect = plan["terminal_effect"]
    for task_id in effect["cancel_task_ids"]:
        record = candidate["tasks"][task_id]
        require(record["status"] == effect["cancel_source_statuses"][task_id], "nonterminal task status drift")
        require(record.get("lease") is None, "terminalization cannot clear an active lease")
        record["status"] = "CANCELLED"
    candidate["cancel_requested"] = True
    candidate["state"] = "CANCELLED"
    candidate["current_stage"] = "CLOSEOUT"
    candidate["revision"] = source["revision"] + 1
    candidate["updated_at"] = stamp
    candidate["stage_history"].append({
        "stage": "CLOSEOUT", "revision": candidate["revision"], "entered_at": stamp,
    })
    candidate["events"].append({
        "seq": len(candidate["events"]) + 1,
        "timestamp": stamp,
        "event": "QUEUE_SPECIALIZED_TERMINATED",
        "task_id": None,
        "detail": "reason=historical-current-superseded-by-v11; successor_required=false",
    })
    candidate["counts"] = recompute_counts(candidate)
    marker = {
        "schema_version": MARKER_SCHEMA,
        "operation": OPERATION,
        "disposition": "superseded",
        "reason_code": "historical-current-poststate-superseded-by-v11",
        "source_queue_path": plan["bindings"]["v5"]["path"],
        "source_revision": source["revision"],
        "source_queue_sha256": plan["bindings"]["v5"]["sha256"],
        "terminal_revision": candidate["revision"],
        "plan_sha256": plan_sha256,
        "plan_digest": plan["plan_digest"],
        "authorization_sha256": authorization_sha256,
        "v11_replacement": plan["bindings"]["v11"],
        "active_v7_boundary": plan["bindings"]["active_v7"],
        "current_exact6": plan["bindings"]["current_exact6"],
        "current_record_hashes": plan["bindings"]["v5"]["current_record_hashes"],
        "preserved_successful_result_hashes": plan["bindings"]["v5"]["successful_result_hashes"],
        "successful_task_count": plan["bindings"]["v5"]["successful_task_count"],
        "successful_without_result": plan["bindings"]["v5"]["successful_without_result"],
        "cancelled_task_ids": effect["cancel_task_ids"],
        "verification_completed": False,
        "closeout_completed": False,
        "successor_required": False,
        "continuation_allowed": False,
        "runtime_mutation": False,
        "forbidden_actions": FORBIDDEN_ACTIONS,
        "terminated_at": stamp,
    }
    candidate["termination"] = marker
    return candidate


def validate_terminal_candidate(
    source: dict[str, Any],
    candidate: dict[str, Any],
    plan: dict[str, Any],
) -> None:
    effect = plan["terminal_effect"]
    require(candidate["revision"] == source["revision"] + 1, "terminal revision mismatch")
    require(candidate["state"] == "CANCELLED" and candidate["current_stage"] == "CLOSEOUT", "terminal state mismatch")
    require(candidate.get("cancel_requested") is True, "terminal cancel marker missing")
    require(lease_count(candidate) == 0, "terminal Queue contains a lease")
    require(candidate["counts"] == recompute_counts(candidate), "terminal counts mismatch")
    require(candidate["stage_history"][:-1] == source["stage_history"], "stage prefix drift")
    require(candidate["events"][:-1] == source["events"], "event prefix drift")
    for task_id, source_record in source["tasks"].items():
        target_record = candidate["tasks"][task_id]
        if task_id in effect["cancel_task_ids"]:
            expected = copy.deepcopy(source_record)
            expected["status"] = "CANCELLED"
            require(target_record == expected, f"cancelled task drift: {task_id}")
        else:
            require(target_record == source_record, f"preserved task drift: {task_id}")
    require(successful_result_hashes(candidate) == plan["bindings"]["v5"]["successful_result_hashes"], "successful result set drift")
    require(current_record_hashes(candidate) == plan["bindings"]["v5"]["current_record_hashes"], "stored Current record drift")
    marker = candidate.get("termination") or {}
    require(marker.get("schema_version") == MARKER_SCHEMA and marker.get("operation") == OPERATION, "specialized marker mismatch")
    require(marker.get("runtime_mutation") is False, "marker cannot claim Runtime mutation")
    require(
        marker.get("successful_task_count") == plan["bindings"]["v5"]["successful_task_count"]
        and marker.get("successful_without_result") == plan["bindings"]["v5"]["successful_without_result"],
        "marker successful-task accounting drift",
    )
    require(marker.get("successor_required") is False and marker.get("continuation_allowed") is False, "marker cannot permit successor or continuation")
    require(marker.get("forbidden_actions") == FORBIDDEN_ACTIONS, "marker forbidden action drift")


@contextmanager
def queue_lock(queue_path: Path) -> Iterator[None]:
    lock_path = queue_path.with_name(queue_path.name + ".lock")
    descriptor = os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


def atomic_publish(path: Path, value: dict[str, Any], *, failpoint: str | None = None) -> None:
    body = canonical(value)
    descriptor, raw_temp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    temporary = Path(raw_temp)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if failpoint == "before_replace":
            raise TerminalError("injected failure before atomic replace")
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if temporary.exists():
            temporary.unlink()


def apply_transaction(
    *,
    plan_path: Path,
    authorization_path: Path,
    enforce_production: bool = True,
    failpoint: str | None = None,
) -> dict[str, Any]:
    plan, plan_sha = checked_json(plan_path)
    validate_plan(plan, plan_path=plan_path, enforce_production=enforce_production)
    authorization, authorization_sha = checked_json(authorization_path, private=True)
    validate_authorization(
        authorization, authorization_sha256=authorization_sha,
        plan=plan, plan_path=plan_path,
    )
    v5_path = Path(plan["bindings"]["v5"]["path"])
    before_current = current_hashes(plan["bindings"]["current_exact6"]["hashes"])
    with queue_lock(v5_path):
        source, source_sha = checked_json(v5_path)
        require(source_sha == plan["bindings"]["v5"]["sha256"], "v5 Queue prehash drift")
        require(source["revision"] == plan["bindings"]["v5"]["revision"], "v5 Queue revision drift")
        validate_plan(plan, plan_path=plan_path, enforce_production=enforce_production)
        stamp = datetime.now(timezone.utc).isoformat()
        candidate = build_terminal_candidate(
            source, plan, plan_sha256=plan_sha,
            authorization_sha256=authorization_sha, stamp=stamp,
        )
        validate_terminal_candidate(source, candidate, plan)
        require(current_hashes(plan["bindings"]["current_exact6"]["hashes"]) == before_current, "Current changed before publication")
        atomic_publish(v5_path, candidate, failpoint=failpoint)
    published, post_sha = checked_json(v5_path)
    validate_terminal_candidate(source, published, plan)
    require(current_hashes(plan["bindings"]["current_exact6"]["hashes"]) == before_current, "Current changed after publication")
    return {
        "schema_version": RECEIPT_SCHEMA,
        "status": "terminalized",
        "queue_path": str(v5_path),
        "source_revision": source["revision"],
        "terminal_revision": published["revision"],
        "source_queue_sha256": source_sha,
        "terminal_queue_sha256": post_sha,
        "plan_sha256": plan_sha,
        "authorization_sha256": authorization_sha,
        "cancelled_task_ids": plan["terminal_effect"]["cancel_task_ids"],
        "preserved_successful_result_set_digest": plan["bindings"]["v5"]["successful_result_set_digest"],
        "runtime_mutation": False,
        "current_write": False,
        "live_write": False,
        "host_memory_write": False,
        "provider_action": False,
        "delete_action": False,
        "successor_created": False,
    }


def write_plan(path: Path) -> dict[str, Any]:
    require(not path.exists() and not path.is_symlink(), "plan output must be absent")
    plan = build_plan()
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        body = json.dumps(plan, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
        os.write(descriptor, body)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return plan


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("plan")
    plan.add_argument("--output", type=Path, required=True)
    validate = sub.add_parser("validate-only")
    validate.add_argument("--plan", type=Path, required=True)
    authorize = sub.add_parser("authorize")
    authorize.add_argument("--plan", type=Path, required=True)
    authorize.add_argument("--output", type=Path, required=True)
    authorize.add_argument("--approver", required=True)
    authorize.add_argument("--rationale", required=True)
    authorize.add_argument("--summary", required=True)
    apply = sub.add_parser("apply")
    apply.add_argument("--plan", type=Path, required=True)
    apply.add_argument("--authorization", type=Path, required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "plan":
        value = write_plan(args.output.resolve())
        output = {
            "ok": True, "operation": "plan",
            "plan_path": str(args.output.resolve()),
            "plan_sha256": sha_path(args.output.resolve()),
            "plan_digest": value["plan_digest"],
            "mutation_authority": False, "execution_performed": False,
        }
    elif args.command == "validate-only":
        plan_path = args.plan.resolve()
        value, digest = checked_json(plan_path)
        validate_plan(value, plan_path=plan_path)
        output = {
            "ok": True, "operation": "validate-only",
            "plan_sha256": digest, "v5_revision": value["bindings"]["v5"]["revision"],
            "v11_revision": value["bindings"]["v11"]["revision"],
            "active_v7_revision": value["bindings"]["active_v7"]["revision"],
            "successful_result_count": len(value["bindings"]["v5"]["successful_result_hashes"]),
            "current_exact6_verified": True, "zero_leases": True,
            "mutation_authority": False, "execution_performed": False,
        }
    elif args.command == "authorize":
        plan_path = args.plan.resolve()
        value, _ = checked_json(plan_path)
        validate_plan(value, plan_path=plan_path)
        output_path = args.output
        require(output_path.is_absolute(), "authorization output must be absolute")
        require(not output_path.exists() and not output_path.is_symlink(), "authorization output must be absent")
        authorization = authorization_payload(
            value,
            plan_path,
            approver=args.approver,
            rationale=args.rationale,
            summary=args.summary,
            issued_at=datetime.now(timezone.utc).isoformat(),
        )
        descriptor = os.open(
            output_path,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
        )
        try:
            body = json.dumps(authorization, ensure_ascii=False, indent=2).encode() + b"\n"
            os.write(descriptor, body)
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        output = {
            "ok": True,
            "operation": "authorize",
            "authorization_path": str(output_path),
            "authorization_sha256": sha_path(output_path),
            "terminal_queue_mutation_authority": True,
            "runtime_mutation_authority": False,
        }
    else:
        output = apply_transaction(
            plan_path=args.plan.resolve(),
            authorization_path=args.authorization.resolve(),
        )
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
