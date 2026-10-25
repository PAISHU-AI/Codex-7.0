#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path


SCHEMA = "paishu/a2-exact-live-mirror-authorization-v1"
EXPECTED_TARGETS = [
    "/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/contracts/status-audit-remediate-queue.md",
    "/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py",
    "/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py",
]


class MirrorError(RuntimeError):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_regular(path: Path, mode: int | None = None) -> tuple[bytes, os.stat_result]:
    if not path.is_absolute() or path.is_symlink() or path.resolve(strict=True) != path:
        raise MirrorError("governed path is not an absolute regular realpath")
    info = path.stat(follow_symlinks=False)
    if not stat.S_ISREG(info.st_mode) or (mode is not None and stat.S_IMODE(info.st_mode) != mode):
        raise MirrorError("governed file type or mode drifted")
    return path.read_bytes(), info


def validate(authorization: Path, receipt: Path) -> tuple[dict, list[tuple[dict, bytes, bytes]]]:
    raw, info = read_regular(authorization, 0o600)
    auth = json.loads(raw)
    if auth.get("schema_version") != SCHEMA or auth.get("approved") is not True or auth.get("action_class") != "A2" or auth.get("one_time") is not True:
        raise MirrorError("authorization identity or decision is invalid")
    if auth.get("platform_permission_granted_by_approval") is not False or auth.get("expires_on_any_drift") is not True:
        raise MirrorError("authorization confuses approval with platform permission")
    if auth.get("selected_finding_ids") != ["G01-LIVE-RUNTIME-PARITY-DRIFT"]:
        raise MirrorError("authorization Finding scope drifted")
    excluded = auth.get("excluded_authority")
    if not isinstance(excluded, dict) or any(value is not False for value in excluded.values()):
        raise MirrorError("authorization contains excluded authority")
    plan = Path(auth["plan_realpath"])
    queue = Path(auth["queue_realpath"])
    plan_raw, _ = read_regular(plan)
    queue_raw, _ = read_regular(queue, 0o600)
    if sha(plan_raw) != auth["plan_sha256"] or sha(queue_raw) != auth["queue_sha256"]:
        raise MirrorError("plan or Queue bytes drifted")
    queue_data = json.loads(queue_raw)
    if not (
        queue_data.get("queue_id") == auth["queue_id"]
        and queue_data.get("revision") == auth["queue_revision"]
        and queue_data.get("state") == "RUNNING"
        and queue_data.get("plan_digest") == auth["queue_plan_digest"]
        and queue_data.get("target_bindings_digest") == auth["target_bindings_digest"]
        and (queue_data.get("audit_lineage") or {}).get("audit_id") == auth["audit_id"]
        and (queue_data.get("audit_lineage") or {}).get("artifact_set_sha256") == auth["artifact_set_sha256"]
        and queue_data.get("finding_snapshot_sha256") == auth["finding_snapshot_sha256"]
        and queue_data.get("phase_slice_bindings_digest") == auth["phase_slice_bindings_digest"]
    ):
        raise MirrorError("Queue binding drifted")
    slice_record = queue_data.get("tasks", {}).get(auth["slice_task_id"], {})
    slice_binding = slice_record.get("definition", {}).get("phase_slice_binding", {})
    if not (
        slice_record.get("status") == "READY"
        and slice_record.get("lease") is None
        and (slice_record.get("approval") or {}).get("decision") == "approved"
        and slice_binding.get("slice_id") == auth["slice_id"]
        and slice_binding.get("slice_plan_digest") == auth["slice_plan_digest"]
        and slice_binding.get("slice_prehash_digest") == auth["slice_prehash_digest"]
        and slice_binding.get("target_realpaths") == EXPECTED_TARGETS
    ):
        raise MirrorError("selected A4 slice is not approved and READY")
    if receipt.exists() or receipt.is_symlink() or not receipt.is_absolute():
        raise MirrorError("one-time receipt path is unavailable")
    targets = auth.get("targets")
    if not isinstance(targets, list) or [row.get("target_realpath") for row in targets] != EXPECTED_TARGETS:
        raise MirrorError("exact target set drifted")
    checked = []
    for row in targets:
        source = Path(row["source_realpath"])
        target = Path(row["target_realpath"])
        source_raw, source_info = read_regular(source, row["source_mode"])
        target_raw, target_info = read_regular(target, row["target_pre_mode"])
        if len(source_raw) != row["source_size"] or sha(source_raw) != row["source_sha256"] or row["expected_post_sha256"] != row["source_sha256"]:
            raise MirrorError("source binding drifted")
        if len(target_raw) != row["target_pre_size"] or sha(target_raw) != row["target_pre_sha256"]:
            raise MirrorError("target pre-state drifted")
        checked.append((row, source_raw, target_raw))
    return auth, checked


def atomic_bytes(path: Path, data: bytes, mode: int) -> None:
    descriptor, name = tempfile.mkstemp(prefix=".paishu-live-mirror-", dir=path.parent)
    temp = Path(name)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        parent = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(parent)
        finally:
            os.close(parent)
    finally:
        if temp.exists():
            temp.unlink()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    try:
        auth, checked = validate(args.authorization, args.receipt)
        if args.preflight:
            print(json.dumps({"ok": True, "operation": "preflight", "target_count": 3, "mutation_performed": False, "platform_permission_required": True}, sort_keys=True))
            return 0
        completed = []
        try:
            for row, source_raw, target_raw in checked:
                target = Path(row["target_realpath"])
                atomic_bytes(target, source_raw, row["source_mode"])
                post_raw, post_info = read_regular(target, row["source_mode"])
                if sha(post_raw) != row["expected_post_sha256"] or len(post_raw) != row["source_size"] or post_raw != source_raw:
                    raise MirrorError("post-state verification failed")
                completed.append((row, target_raw))
        except BaseException:
            for row, preimage in reversed(completed):
                atomic_bytes(Path(row["target_realpath"]), preimage, row["target_pre_mode"])
            raise
        receipt_value = {
            "schema_version": "paishu/a2-exact-live-mirror-receipt-v1",
            "approval_id": auth["approval_id"],
            "authorization_sha256": sha(args.authorization.read_bytes()),
            "queue_id": auth["queue_id"],
            "queue_revision": auth["queue_revision"],
            "plan_sha256": auth["plan_sha256"],
            "target_bindings_digest": auth["target_bindings_digest"],
            "targets": [{"target_realpath": row["target_realpath"], "post_sha256": row["expected_post_sha256"], "post_mode": row["source_mode"], "post_size": row["source_size"]} for row, _, _ in checked],
            "live_mutated": True,
            "global_agents_mutated": False,
            "other_agent_files_mutated": False,
            "skills_mutated": False,
            "memory_mutated": False,
            "current_mutated": False,
            "cleanup_mutated": False,
        }
        encoded = json.dumps(receipt_value, sort_keys=True, separators=(",", ":")).encode()
        descriptor = os.open(args.receipt, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        print(json.dumps({"ok": True, "operation": "apply", "target_count": 3, "mutation_performed": True, "receipt": str(args.receipt)}, sort_keys=True))
        return 0
    except (MirrorError, OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(json.dumps({"ok": False, "error": type(error).__name__, "mutation_performed": False}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
