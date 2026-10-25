#!/usr/bin/env python3
"""Create one exact, redacted A3 authorization bundle for memory promotion.

This project-owned helper reads only Queue and restricted plan metadata.  It
never opens a memory source for prose and writes mode-0600 JSON packets only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BUNDLE_SCHEMA = "paishu-ceo-agent/a3-plan-authorization-bundle-v1"
APPROVAL_SCHEMA = "paishu-ceo-agent/task-approval-v1"
PLAN_SCHEMA = "paishu-governance/exact-memory-remediation-plan-v1"
SCOPE_FIELDS = (
    "portable_only", "live", "memory", "current", "delete", "install",
    "sync", "queue_mutation", "remediation_apply", "post_audit_generator",
)


class AuthorizationError(RuntimeError):
    """Raised for a stale, malformed, or out-of-scope authorization input."""


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_regular_json(path: Path, label: str) -> dict[str, Any]:
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise AuthorizationError(f"{label} must be an absolute regular non-symlink file")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise AuthorizationError(f"{label} cannot be read") from exc
    if not isinstance(value, dict):
        raise AuthorizationError(f"{label} must be an object")
    return value


def _target_prehash(path: Path, expected_hash: str, expected_mode: str) -> str | None:
    if expected_hash == "missing":
        if expected_mode != "missing" or path.exists() or path.is_symlink():
            raise AuthorizationError("Portable target missing prehash drifted")
        if path.parent.exists():
            if not path.parent.is_dir() or path.parent.is_symlink():
                raise AuthorizationError("Portable target parent is unavailable")
            return None
        # The Queue allows one absent immediate parent only when its own parent
        # is already a canonical directory.  The A3 executor later creates it
        # mode 0755 under its active lease; no path above it is created.
        if (
            path.parent.is_symlink()
            or not path.parent.parent.is_dir()
            or path.parent.parent.is_symlink()
        ):
            raise AuthorizationError("Portable target parent is unavailable")
        return str(path.parent)
    if (
        not path.is_file()
        or path.is_symlink()
        or f"{stat.S_IMODE(path.stat().st_mode):04o}" != expected_mode
        or sha256_file(path) != expected_hash
    ):
        raise AuthorizationError("Portable target prehash or mode drifted")
    return None


def _a3_rows(plan: dict[str, Any]) -> dict[str, dict[str, Any]]:
    if plan.get("schema") != PLAN_SCHEMA or not isinstance(plan.get("targets"), list):
        raise AuthorizationError("exact remediation plan schema mismatch")
    rows: dict[str, dict[str, Any]] = {}
    for row in plan["targets"]:
        target = row.get("target") if isinstance(row, dict) else None
        if (
            not isinstance(target, dict)
            or row.get("action_class") != "A3"
            or row.get("operation") != "PROMOTE_LIVE_CANDIDATE_TO_PORTABLE"
            or target.get("root") != "portable"
            or not isinstance(target.get("realpath"), str)
            or not Path(target["realpath"]).is_absolute()
            or not isinstance(target.get("pre_hash"), str)
            or not isinstance(target.get("pre_mode"), str)
        ):
            continue
        realpath = target["realpath"]
        if realpath in rows:
            raise AuthorizationError("duplicate A3 Portable target")
        rows[realpath] = row
    if not rows:
        raise AuthorizationError("exact plan has no A3 Portable targets")
    return rows


def selected_targets(queue: dict[str, Any], plan: dict[str, Any], task_id: str) -> list[dict[str, Any]]:
    rows = _a3_rows(plan)
    task = (queue.get("tasks") or {}).get(task_id)
    if not isinstance(task, dict) or not isinstance(task.get("definition"), dict):
        raise AuthorizationError("Queue task is unavailable")
    definition = task["definition"]
    if task_id == "REMEDIATE-APPROVAL-GATE":
        if task.get("status") != "WAITING_APPROVAL" or definition.get("kind") != "approval-gate":
            raise AuthorizationError("remediation approval gate is not waiting")
        realpaths = sorted(rows)
    else:
        slice_ = definition.get("phase_slice_binding")
        if (
            task.get("status") != "WAITING_APPROVAL"
            or definition.get("action_class") != "A3"
            or not isinstance(slice_, dict)
            or slice_.get("phase") != "A3"
            or not isinstance(slice_.get("target_realpaths"), list)
        ):
            raise AuthorizationError("A3 phase slice is not waiting for approval")
        realpaths = list(slice_["target_realpaths"])
        if len(realpaths) != len(set(realpaths)) or set(realpaths) - set(rows):
            raise AuthorizationError("A3 phase slice does not match the exact plan")
    return [
        {
            "realpath": realpath,
            "pre_sha256": rows[realpath]["target"]["pre_hash"],
            "pre_mode": None if rows[realpath]["target"]["pre_mode"] == "missing" else int(rows[realpath]["target"]["pre_mode"], 8),
            "target_parent_directory": _target_prehash(
                Path(realpath),
                rows[realpath]["target"]["pre_hash"],
                rows[realpath]["target"]["pre_mode"],
            ),
        }
        for realpath in realpaths
    ]


def build_documents(queue_path: Path, plan_path: Path, task_id: str, expected_revision: int) -> tuple[dict[str, Any], dict[str, Any]]:
    queue = load_regular_json(queue_path, "Queue")
    plan = load_regular_json(plan_path, "exact remediation plan")
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("revision") != expected_revision
        or not isinstance(queue.get("queue_id"), str)
        or not isinstance(queue.get("catalog_sha256"), str)
        or not isinstance(queue.get("plan_digest"), str)
        or not isinstance(queue.get("target_bindings_digest"), str)
        or not isinstance(queue.get("phase_slice_bindings_digest"), str)
    ):
        raise AuthorizationError("Queue remediation bindings are unavailable or stale")
    targets = selected_targets(queue, plan, task_id)
    binding = {
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_revision": queue["revision"],
        "queue_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"],
        "queue_plan_digest": queue["plan_digest"],
        "queue_target_bindings_digest": queue["target_bindings_digest"],
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
    }
    scope = {field: False for field in SCOPE_FIELDS}
    scope["portable_only"] = True
    plan_document = {
        "schema_version": BUNDLE_SCHEMA,
        "operation": "g01-live-to-portable-memory-promotion",
        "action_class": "A3",
        "plan_digest": queue["plan_digest"],
        "queue_binding": binding,
        "scope": scope,
        "targets": targets,
        "implementation": [
            "Apply only the frozen Live-to-Portable promotion slice after Queue claim and prehash verification.",
        ],
        "verification": [
            "Validate exact target pre-hashes, modes, Queue lineage, and post-copy SHA-256 values without persisting memory prose.",
        ],
    }
    reason = "Continuous user closure authorization approves the frozen Portable-only A3 memory promotion scope; no Live, Current, deletion, installation, sync, or external action is authorized."
    authorization = {
        "status": "approved",
        "decision": "approved",
        "reason": reason,
        "plan_digest": queue["plan_digest"],
        "authorization_digest": sha256_bytes(canonical({"status": "approved", "decision": "approved", "reason": reason, "plan_digest": queue["plan_digest"]})),
    }
    bundle = {"schema_version": BUNDLE_SCHEMA, "plan": plan_document, "authorization": authorization}
    approval = {
        "schema_version": APPROVAL_SCHEMA,
        "task_id": task_id,
        "decision": "approved",
        "approver": "paishu-owner",
        "rationale": "Continuous user closure authorization for this frozen, Portable-only A3 memory-promotion scope. No Home Live or Current target is authorized by this packet.",
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": "REMEDIATE",
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": now(),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "engine_sha256": sha256_file(Path(__file__).parents[2] / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
    }
    if task_id != "REMEDIATE-APPROVAL-GATE":
        phase = queue["tasks"][task_id]["definition"]["phase_slice_binding"]
        for field in (
            "audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key",
            "parent_finding_id", "slice_id", "phase", "parent_binding_digest",
            "slice_plan_digest", "slice_prehash_digest", "target_realpaths", "current_pre_hashes",
        ):
            approval[field] = phase[field]
        approval["user_action_class"] = phase["user_action_class"]
    return bundle, approval


def write_exclusive(value: dict[str, Any], output: Path) -> str:
    if not output.is_absolute() or output.exists() or output.is_symlink():
        raise AuthorizationError("authorization output must be an absent absolute path")
    if not output.parent.is_dir() or output.parent.is_symlink():
        raise AuthorizationError("authorization output parent must be an existing non-symlink directory")
    payload = json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return sha256_bytes(payload)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--bundle-output", type=Path, required=True)
    parser.add_argument("--approval-output", type=Path, required=True)
    args = parser.parse_args()
    try:
        queue_path, plan_path = args.queue.resolve(strict=True), args.plan.resolve(strict=True)
        bundle, approval = build_documents(queue_path, plan_path, args.task_id, args.expected_revision)
        bundle_sha = write_exclusive(bundle, args.bundle_output.resolve(strict=False))
        approval["plan_authorization_bundle_path"] = str(args.bundle_output.resolve(strict=True))
        approval["plan_authorization_bundle_sha256"] = bundle_sha
        approval_sha = write_exclusive(approval, args.approval_output.resolve(strict=False))
    except (OSError, ValueError, AuthorizationError, KeyError) as exc:
        print(json.dumps({"ok": False, "error": "A3 authorization packet preflight failed"}), file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, "task_id": args.task_id, "target_count": len(bundle["plan"]["targets"]), "bundle_sha256": bundle_sha, "approval_sha256": approval_sha, "memory_prose_output": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
