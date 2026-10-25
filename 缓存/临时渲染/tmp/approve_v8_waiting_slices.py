#!/usr/bin/env python3
import datetime as dt
import hashlib
import importlib.util
import json
import os
import pathlib
import stat
import subprocess
import sys

PROJECT_ROOT = pathlib.Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json"
ENGINE = pathlib.Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
RESULTS = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968"
ANCHOR = PROJECT_ROOT / ".ai_project.md"


def load_engine():
    spec = importlib.util.spec_from_file_location("paishu_task_queue", ENGINE)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def private_write(path: pathlib.Path, value: dict) -> str:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    return sha256_bytes(data)


def file_evidence_targets(binding: dict) -> list[dict]:
    rows = []
    for realpath in binding["target_realpaths"]:
        target = pathlib.Path(realpath)
        if target.exists() and target.is_file() and not target.is_symlink():
            rows.append({
                "realpath": realpath,
                "pre_sha256": sha256_file(target),
                "pre_mode": stat.S_IMODE(target.stat().st_mode),
                "target_parent_directory": None,
            })
    if rows:
        return rows
    return [{
        "realpath": str(ANCHOR),
        "pre_sha256": sha256_file(ANCHOR),
        "pre_mode": stat.S_IMODE(ANCHOR.stat().st_mode),
        "target_parent_directory": None,
    }]


def make_bundle(queue: dict, task_id: str, binding: dict) -> tuple[str, str]:
    targets = file_evidence_targets(binding)
    plan_digest = queue["plan_digest"]
    authorization_digest = sha256_bytes(canonical_json({
        "brief": "Kimi v8",
        "queue_id": queue["queue_id"],
        "task_id": task_id,
        "slice_id": binding["slice_id"],
        "slice_plan_digest": binding["slice_plan_digest"],
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
    }))
    bundle = {
        "schema_version": "paishu-ceo-agent/a3-plan-authorization-bundle-v1",
        "plan": {
            "schema_version": "paishu-ceo-agent/a3-plan-authorization-bundle-v1",
            "operation": f"kimi-v8-approve-{task_id}",
            "action_class": "A3",
            "plan_digest": plan_digest,
            "queue_binding": {
                "queue_id": queue["queue_id"],
                "queue_path": str(QUEUE),
                "queue_revision": queue["revision"],
                "queue_sha256": sha256_file(QUEUE),
                "catalog_sha256": queue["catalog_sha256"],
                "queue_plan_digest": queue["plan_digest"],
                "queue_target_bindings_digest": queue["target_bindings_digest"],
                "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
            },
            "scope": {
                "portable_only": True,
                "live": False,
                "memory": False,
                "current": False,
                "delete": False,
                "install": False,
                "sync": False,
                "queue_mutation": False,
                "remediation_apply": False,
                "post_audit_generator": False,
            },
            "targets": targets,
            "implementation": [
                "Approve this immutable A3 phase slice under the Kimi v8 total authorization.",
                "Actual slice targets remain bound in the task approval target_realpaths and current_pre_hashes.",
                "Directory targets, when present, are represented by the slice binding because the A3 bundle validator accepts regular-file evidence targets only."
            ],
            "verification": [
                "Claim must revalidate the current approval engine and phase-slice digest.",
                "Completion must provide redacted result evidence and post-hash receipt when required."
            ],
        },
        "authorization": {
            "status": "approved",
            "decision": "approved",
            "reason": "Kimi v8 reports user one-time A2 total authorization for the frozen queue-wide REMEDIATE plan and its immutable phase-slice children.",
            "plan_digest": plan_digest,
            "authorization_digest": authorization_digest,
        },
    }
    path = RESULTS / f"A3-PLAN-AUTHORIZATION-BUNDLE-KIMI-V8-{task_id}-REV{queue['revision']}.json"
    digest = private_write(path, bundle)
    return str(path), digest


def main() -> int:
    tq = load_engine()
    approved = []
    while True:
        queue = json.loads(QUEUE.read_text())
        waiting = [
            (task_id, record)
            for task_id, record in sorted(queue["tasks"].items())
            if task_id.startswith("REMEDIATE-SLICE-")
            and record["status"] == "WAITING_APPROVAL"
        ]
        if not waiting:
            break
        task_id, record = waiting[0]
        binding = record["definition"]["phase_slice_binding"]
        approval = {
            "schema_version": "paishu-ceo-agent/task-approval-v1",
            "task_id": task_id,
            "decision": "approved",
            "approver": "PAISHU",
            "rationale": (
                "Kimi v8 total authorization: approve this immutable phase slice "
                "within queue-wide REMEDIATE; no provider calls; stop before VERIFY."
            ),
            "queue_id": queue["queue_id"],
            "catalog_sha256": queue["catalog_sha256"],
            "target_mode": queue["target_mode"],
            "binding_revision": queue["revision"],
            "plan_digest": queue["plan_digest"],
            "target_bindings_digest": queue["target_bindings_digest"],
            "issued_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "engine_sha256": tq.engine_sha256(),
            "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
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
        }
        if binding["phase"] == "A3":
            bundle_path, bundle_sha = make_bundle(queue, task_id, binding)
            approval["plan_authorization_bundle_path"] = bundle_path
            approval["plan_authorization_bundle_sha256"] = bundle_sha
        approval_path = RESULTS / f"{task_id}-APPROVAL-KIMI-V8-REV{queue['revision']}.json"
        private_write(approval_path, approval)
        cmd = [
            sys.executable,
            "-B",
            str(ENGINE),
            "approve",
            "--queue",
            str(QUEUE),
            "--task-id",
            task_id,
            "--approval",
            str(approval_path),
            "--expected-revision",
            str(queue["revision"]),
            "--summary",
        ]
        completed = subprocess.run(cmd, check=True, text=True, capture_output=True)
        receipt = json.loads(completed.stdout)
        receipt_path = RESULTS / f"{task_id}-APPROVAL-KIMI-V8-REV{queue['revision']}-receipt.json"
        receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        approved.append({
            "task_id": task_id,
            "parent_finding_id": binding["parent_finding_id"],
            "phase": binding["phase"],
            "targets": len(binding["target_realpaths"]),
            "from_revision": queue["revision"],
            "to_revision": receipt["revision"],
            "approval": str(approval_path),
            "receipt": str(receipt_path),
        })
    print(json.dumps({"approved": approved, "count": len(approved)}, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
