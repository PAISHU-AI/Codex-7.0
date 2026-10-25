#!/usr/bin/env python3
"""Bind a frozen 30-target Durable Memory Union plan to Queue A4 slices.

Only redacted control metadata, exact paths, hashes and modes are read/written.
No memory prose is decoded, emitted, or persisted by this helper.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


APPROVAL_SCHEMA = "paishu-ceo-agent/task-approval-v1"
AUTHORIZATION_SCHEMA = "paishu-ceo-agent/durable-memory-reconciliation-authorization-v2"
PLAN_SCHEMA = "paishu-ceo-agent/durable-memory-reconciliation-plan-v2"


class AuthorizationError(RuntimeError):
    """Raised when queue or durable-plan binding is stale or out of scope."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_regular_json(path: Path, label: str, *, private: bool = False) -> dict[str, Any]:
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise AuthorizationError(f"{label} must be an absolute regular non-symlink file")
    if private and (path.stat().st_mode & 0o777) != 0o600:
        raise AuthorizationError(f"{label} must be mode 0600")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise AuthorizationError(f"{label} cannot be read") from exc
    if not isinstance(value, dict):
        raise AuthorizationError(f"{label} must be an object")
    return value


def _durable_targets(plan: dict[str, Any]) -> tuple[list[str], dict[str, str], dict[str, str]]:
    if (
        plan.get("schema_version") != PLAN_SCHEMA
        or plan.get("strategy") != "mirror-portable-to-live"
        or plan.get("mutation_contract", {}).get("action_class") != "A4"
        or not isinstance(plan.get("roots"), dict)
        or not isinstance(plan.get("entries"), list)
    ):
        raise AuthorizationError("Durable A4 plan schema or action is invalid")
    live_root = plan["roots"].get("live")
    portable_root = plan["roots"].get("portable")
    if not isinstance(live_root, str) or not isinstance(portable_root, str):
        raise AuthorizationError("Durable A4 plan roots are invalid")
    targets: list[str] = []
    expected_prehashes: dict[str, str] = {}
    source_hashes: dict[str, str] = {}
    for row in plan["entries"]:
        if not isinstance(row, dict) or row.get("operation") != "atomic-copy-no-delete":
            raise AuthorizationError("Durable A4 plan has a non-copy entry")
        relative = row.get("relative_path")
        if (
            row.get("source_side") != "portable" or row.get("target_side") != "live"
            or not isinstance(relative, str) or not relative
            or not isinstance(row.get("source_sha256"), str)
            or not isinstance(row.get("target_precondition"), dict)
        ):
            raise AuthorizationError("Durable A4 entry is invalid")
        target = str((Path(live_root) / relative).resolve(strict=False))
        precondition = row["target_precondition"]
        if precondition.get("kind") == "absent":
            prehash = "missing"
        elif precondition.get("kind") == "file" and isinstance(precondition.get("sha256"), str):
            prehash = precondition["sha256"].removeprefix("sha256:")
        else:
            raise AuthorizationError("Durable A4 target precondition is invalid")
        if target in expected_prehashes:
            raise AuthorizationError("Durable A4 target is duplicated")
        targets.append(target)
        expected_prehashes[target] = prehash
        source_hashes[target] = row["source_sha256"].removeprefix("sha256:")
    if not targets or len(targets) != 30:
        raise AuthorizationError("Durable A4 plan does not bind exactly 30 targets")
    return sorted(targets), expected_prehashes, source_hashes


def _validate_queue_slices(queue: dict[str, Any], targets: list[str], prehashes: dict[str, str]) -> None:
    if queue.get("target_mode") != "REMEDIATE" or not isinstance(queue.get("phase_slice_bindings_digest"), str):
        raise AuthorizationError("Queue remediation phase binding is unavailable")
    slices = [
        record["definition"].get("phase_slice_binding")
        for record in (queue.get("tasks") or {}).values()
        if isinstance(record, dict)
        and isinstance(record.get("definition"), dict)
        and record["definition"].get("action_class") == "A4"
        and isinstance(record["definition"].get("phase_slice_binding"), dict)
    ]
    flattened = [path for slice_ in slices for path in slice_["target_realpaths"]]
    if len(flattened) != len(set(flattened)) or set(flattened) != set(targets):
        raise AuthorizationError("Queue A4 slices do not exactly partition the Durable plan")
    for slice_ in slices:
        if slice_.get("phase") != "A4" or slice_.get("user_action_class") != "A2":
            raise AuthorizationError("Queue A4 slice action label is invalid")
        if slice_.get("current_pre_hashes") != {path: prehashes[path] for path in slice_["target_realpaths"]}:
            raise AuthorizationError("Queue A4 slice prehashes do not match the Durable plan")


def build_durable_authorization(queue_path: Path, plan_path: Path, expected_revision: int) -> dict[str, Any]:
    queue = load_regular_json(queue_path, "Queue")
    plan = load_regular_json(plan_path, "Durable A4 plan", private=True)
    if queue.get("revision") != expected_revision:
        raise AuthorizationError("Queue revision drifted")
    targets, prehashes, _ = _durable_targets(plan)
    _validate_queue_slices(queue, targets, prehashes)
    if not isinstance(plan.get("plan_id"), str) or not isinstance(plan.get("plan_sha256"), str):
        raise AuthorizationError("Durable A4 plan identity is invalid")
    return {
        "schema_version": AUTHORIZATION_SCHEMA,
        "approved": True,
        "action_class": "A4",
        "plan_id": plan["plan_id"],
        "plan_sha256": plan["plan_sha256"],
        "target_realpaths": targets,
    }


def build_slice_approval(queue_path: Path, plan_path: Path, task_id: str, expected_revision: int) -> dict[str, Any]:
    queue = load_regular_json(queue_path, "Queue")
    plan = load_regular_json(plan_path, "Durable A4 plan", private=True)
    if queue.get("revision") != expected_revision:
        raise AuthorizationError("Queue revision drifted")
    targets, prehashes, _ = _durable_targets(plan)
    _validate_queue_slices(queue, targets, prehashes)
    task = (queue.get("tasks") or {}).get(task_id)
    if not isinstance(task, dict) or task.get("status") != "WAITING_APPROVAL":
        raise AuthorizationError("A4 phase slice is not waiting for approval")
    definition = task.get("definition")
    phase = definition.get("phase_slice_binding") if isinstance(definition, dict) else None
    if not isinstance(phase, dict) or definition.get("action_class") != "A4" or phase.get("phase") != "A4":
        raise AuthorizationError("A4 phase slice binding is invalid")
    expected_slice = {path: prehashes[path] for path in phase["target_realpaths"]}
    if phase.get("current_pre_hashes") != expected_slice:
        raise AuthorizationError("A4 phase slice prehash drifted")
    approval = {
        "schema_version": APPROVAL_SCHEMA,
        "task_id": task_id,
        "decision": "approved",
        "approver": "paishu-owner",
        "rationale": "Continuous user closure authorization for the frozen Portable-to-Live A4 memory mirror slice. This packet excludes Portable promotion, Current, deletion, installation, provider and network actions.",
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": "REMEDIATE",
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "engine_sha256": sha256_file(Path(__file__).parents[2] / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "user_action_class": phase["user_action_class"],
    }
    for field in (
        "audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key",
        "parent_finding_id", "slice_id", "phase", "parent_binding_digest",
        "slice_plan_digest", "slice_prehash_digest", "target_realpaths", "current_pre_hashes",
    ):
        approval[field] = phase[field]
    return approval


def write_exclusive(value: dict[str, Any], output: Path) -> str:
    if not output.is_absolute() or output.exists() or output.is_symlink():
        raise AuthorizationError("authorization output must be an absent absolute path")
    if not output.parent.is_dir() or output.parent.is_symlink():
        raise AuthorizationError("authorization output parent is unavailable")
    payload = json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return sha256_file(output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    output = parser.add_mutually_exclusive_group(required=True)
    output.add_argument("--durable-authorization-output", type=Path)
    output.add_argument("--slice-approval-output", type=Path)
    parser.add_argument("--task-id")
    args = parser.parse_args()
    try:
        queue_path, plan_path = args.queue.resolve(strict=True), args.plan.resolve(strict=True)
        if args.durable_authorization_output and args.task_id is None:
            value = build_durable_authorization(queue_path, plan_path, args.expected_revision)
            output_path = args.durable_authorization_output.resolve(strict=False)
            kind = "durable-a4-authorization"
        elif args.slice_approval_output and isinstance(args.task_id, str):
            value = build_slice_approval(queue_path, plan_path, args.task_id, args.expected_revision)
            output_path = args.slice_approval_output.resolve(strict=False)
            kind = "queue-a4-slice-approval"
        else:
            raise AuthorizationError("supply one supported A4 authorization operation")
        digest = write_exclusive(value, output_path)
    except (OSError, ValueError, KeyError, AuthorizationError) as exc:
        print(json.dumps({"ok": False, "error": "A4 authorization preflight failed"}), file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, "operation": kind, "output_sha256": digest, "memory_prose_output": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
