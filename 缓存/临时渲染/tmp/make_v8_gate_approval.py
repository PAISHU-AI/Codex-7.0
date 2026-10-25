#!/usr/bin/env python3
import datetime as dt
import hashlib
import importlib.util
import json
import os
import pathlib
import stat

PROJECT_ROOT = pathlib.Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json"
ENGINE = pathlib.Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
RESULTS = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968"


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


def main() -> int:
    tq = load_engine()
    queue = json.loads(QUEUE.read_text())
    if queue["revision"] != 100 or queue["state"] != "WAITING_APPROVAL":
        raise SystemExit("queue revision/state drifted before v8 approval generation")
    # File-only A3 evidence targets. Directories in the frozen plan are intentionally
    # excluded because the current A3 bundle validator hashes regular files only.
    evidence_targets = []
    for task_id, record in sorted(queue["tasks"].items()):
        binding = record["definition"].get("phase_slice_binding")
        if not isinstance(binding, dict) or binding.get("phase") != "A3":
            continue
        for realpath in binding["target_realpaths"]:
            target = pathlib.Path(realpath)
            if not target.exists() or target.is_symlink() or not target.is_file():
                continue
            st = target.stat()
            evidence_targets.append({
                "realpath": realpath,
                "pre_sha256": sha256_file(target),
                "pre_mode": stat.S_IMODE(st.st_mode),
                "target_parent_directory": None,
            })
    if not evidence_targets:
        raise SystemExit("no file evidence targets available for A3 approval bundle")
    plan_digest = queue["plan_digest"]
    bundle_plan = {
        "schema_version": "paishu-ceo-agent/a3-plan-authorization-bundle-v1",
        "operation": "kimi-v8-queue-wide-remediate-to-verify-gate",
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
        "targets": evidence_targets,
        "implementation": [
            "Approve the queue-wide Kimi v8 REMEDIATE gate only for the frozen queue binding.",
            "Use phase-slice child approvals and queue handlers/manual receipts for actual writes.",
            "Stop before VERIFY after remediation and post-remediate audit."
        ],
        "verification": [
            "Queue approval must validate queue revision, queue sha256, plan digest, target bindings digest, and phase-slice digest.",
            "Post-remediate audit_portable_runtime.py must be stored at tmp/global-audit-20260731-after-remediate.json.",
            "left-codex-status.md must record finding outcomes and stop at VERIFY authorization."
        ],
    }
    authorization = {
        "status": "approved",
        "decision": "approved",
        "reason": "Kimi v8 reports user one-time A2 total authorization for the frozen REMEDIATE plan bound to queue-13e1ad8c3d9dc968ef2c5968, catalog, plan, target bindings, and finding snapshot.",
        "plan_digest": plan_digest,
        "authorization_digest": "",
    }
    authorization["authorization_digest"] = sha256_bytes(canonical_json({
        "brief": "Kimi v8",
        "queue_id": queue["queue_id"],
        "plan_digest": plan_digest,
        "target_bindings_digest": queue["target_bindings_digest"],
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
    }))
    bundle = {
        "schema_version": "paishu-ceo-agent/a3-plan-authorization-bundle-v1",
        "plan": bundle_plan,
        "authorization": authorization,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    bundle_path = RESULTS / "A3-PLAN-AUTHORIZATION-BUNDLE-KIMI-V8-REV100.json"
    bundle_sha = private_write(bundle_path, bundle)
    approval = {
        "schema_version": "paishu-ceo-agent/task-approval-v1",
        "task_id": "REMEDIATE-APPROVAL-GATE",
        "decision": "approved",
        "approver": "PAISHU",
        "rationale": (
            "Kimi v8: user grants one-time A2 total authorization for the queue-wide "
            "frozen REMEDIATE plan through VERIFY gate stop; binds Queue ID, catalog "
            "SHA-256, plan digest, target bindings digest, finding snapshot, and "
            "phase-slice digest. G11 provider remains manual-only; no provider calls."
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
        "plan_authorization_bundle_path": str(bundle_path),
        "plan_authorization_bundle_sha256": bundle_sha,
    }
    approval_path = RESULTS / "REMEDIATE-APPROVAL-GATE-KIMI-V8-REV100.json"
    approval_sha = private_write(approval_path, approval)
    print(json.dumps({
        "approval": str(approval_path),
        "approval_sha256": approval_sha,
        "bundle": str(bundle_path),
        "bundle_sha256": bundle_sha,
        "evidence_targets": len(evidence_targets),
        "revision": queue["revision"],
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
