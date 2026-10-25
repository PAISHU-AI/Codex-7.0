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
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-current-release-successor.json"
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
SENTINEL = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
BUNDLE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v7-current-A1-plan-gate-bundle-rev110.json"
APPROVAL = PROJECT / "00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-v7-current-REMEDIATE-APPROVAL-GATE-rev110.json"


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_new(path: Path, value: object) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def main() -> int:
    spec = importlib.util.spec_from_file_location("current_gate_queue", ENGINE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    queue = module.load_queue(QUEUE)
    if (
        queue["revision"] != 110
        or module.sha256_file(QUEUE) != "372d0d28362e4a3a84ab69642f7d6d4b636c1f0b1850084e5d05e5551c0675eb"
        or BUNDLE.exists()
        or APPROVAL.exists()
    ):
        raise SystemExit("gate binding drift")
    plan = {
        "schema_version": module.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,
        "operation": "approve-current-release-ledger-no-current-write",
        "action_class": "A3",
        "plan_digest": queue["plan_digest"],
        "queue_binding": {
            "queue_id": queue["queue_id"],
            "queue_path": str(QUEUE),
            "queue_revision": queue["revision"],
            "queue_sha256": module.sha256_file(QUEUE),
            "catalog_sha256": queue["catalog_sha256"],
            "queue_plan_digest": queue["plan_digest"],
            "queue_target_bindings_digest": queue["target_bindings_digest"],
            "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        },
        "scope": {
            "portable_only": True, "live": False, "current": False,
            "memory": False, "delete": False, "install": False,
            "sync": False, "queue_mutation": False,
            "remediation_apply": False, "post_audit_generator": False,
        },
        "targets": [{
            "realpath": str(SENTINEL),
            "pre_sha256": sha(SENTINEL),
            "pre_mode": 0o644,
            "target_parent_directory": None,
        }],
        "implementation": ["Approve only the Queue plan and A4 phase partition; perform no Portable, Live, Current, or memory mutation."],
        "verification": ["Queue engine sentinel remains unchanged; Current A4 slice remains unapproved."],
    }
    reason = "The handoff authorizes only A1 prerequisites and explicitly stops before Current approval or write."
    core = {
        "status": "approved", "decision": "approved", "reason": reason,
        "plan_digest": queue["plan_digest"],
    }
    bundle = {
        "schema_version": module.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,
        "plan": plan,
        "authorization": {
            **core,
            "authorization_digest": hashlib.sha256(canonical(core)).hexdigest(),
        },
    }
    write_new(BUNDLE, bundle)
    module.validate_persisted_plan_bundle(BUNDLE, sha(BUNDLE), queue, QUEUE)
    approval = {
        "schema_version": module.APPROVAL_SCHEMA,
        "task_id": "REMEDIATE-APPROVAL-GATE",
        "decision": "approved",
        "approver": "root-host",
        "rationale": "Approve only the A1 plan gate and retain the Current A4 slice unapproved.",
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": "REMEDIATE",
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "engine_sha256": module.engine_sha256(),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "plan_authorization_bundle_path": str(BUNDLE),
        "plan_authorization_bundle_sha256": sha(BUNDLE),
    }
    write_new(APPROVAL, approval)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
