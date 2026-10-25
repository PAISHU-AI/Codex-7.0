#!/usr/bin/env python3
"""Create the private A3 gate bundle and a G01-only partial gate approval.

The A3 gate binds immutable Portable source evidence only.  It neither grants
nor performs an A4 Live or Current write; the Queue keeps those as separate
phase-slice tasks.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
from pathlib import Path


G01 = "G01-LIVE-RUNTIME-PARITY-DRIFT"
PORTABLE_RELATIVE_TARGETS = (
    "contracts/status-audit-remediate-queue.md",
    "scripts/task_queue.py",
    "tests/test_task_queue.py",
)


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_queue_engine", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load Queue engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def canonical_sha256(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def write_private_absent(path: Path, value: dict) -> str:
    if not path.is_absolute() or path.exists() or path.is_symlink():
        raise RuntimeError("output must be an absent absolute regular path")
    if not path.parent.is_dir() or path.parent.is_symlink():
        raise RuntimeError("output parent is invalid")
    payload = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return hashlib.sha256(payload).hexdigest()


def regular_hash_and_mode(path: Path) -> tuple[str, int]:
    data = path.read_bytes()
    info = path.lstat()
    if path.is_symlink() or not stat.S_ISREG(info.st_mode):
        raise RuntimeError(f"source target is not a regular file: {path}")
    return hashlib.sha256(data).hexdigest(), stat.S_IMODE(info.st_mode)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--bundle-output", type=Path, required=True)
    parser.add_argument("--approval-output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine.resolve(strict=True))
    queue_path = args.queue.resolve(strict=True)
    queue = engine.load_queue(queue_path)
    if queue["revision"] != args.expected_revision:
        raise RuntimeError("Queue revision drifted")
    gate = queue["tasks"].get("REMEDIATE-APPROVAL-GATE")
    if not isinstance(gate, dict) or gate.get("status") != "WAITING_APPROVAL" or gate.get("approval") is not None:
        raise RuntimeError("remediation gate is not awaiting approval")
    parent = queue["tasks"].get(f"REMEDIATE-FINDING-{G01}")
    if not isinstance(parent, dict) or parent.get("status") != "SKIPPED":
        raise RuntimeError("G01 parent was not phase-sliced")
    g01_binding = next(
        (item for item in queue.get("phase_slice_bindings", []) if item.get("parent_finding_id") == G01),
        None,
    )
    if not isinstance(g01_binding, dict) or g01_binding.get("phase") != "A4":
        raise RuntimeError("G01 A4 slice is unavailable")
    g01_task_id = engine.phase_slice_task_id(G01, g01_binding["slice_id"])
    g01_task = queue["tasks"].get(g01_task_id)
    if not isinstance(g01_task, dict) or g01_task.get("status") != "PENDING":
        raise RuntimeError("G01 A4 task is unavailable")

    project_root = Path(queue["project_root"]).resolve(strict=True)
    portable_root = (project_root / "portable-runtime/.codex/agents/paishu-ceo-agent").resolve(strict=True)
    source_targets = []
    for relative in PORTABLE_RELATIVE_TARGETS:
        source = (portable_root / relative).resolve(strict=True)
        expected = portable_root / relative
        if source != expected:
            raise RuntimeError("Portable source target escapes canonical Agent root")
        digest, mode = regular_hash_and_mode(source)
        source_targets.append({
            "realpath": str(source),
            "pre_sha256": digest,
            "pre_mode": mode,
            "target_parent_directory": None,
        })

    binding = {
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_revision": queue["revision"],
        "queue_sha256": hashlib.sha256(queue_path.read_bytes()).hexdigest(),
        "catalog_sha256": queue["catalog_sha256"],
        "queue_plan_digest": queue["plan_digest"],
        "queue_target_bindings_digest": queue["target_bindings_digest"],
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
    }
    plan = {
        "schema_version": engine.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,
        "operation": "agent-parity-a4-phase-gate",
        "action_class": "A3",
        "plan_digest": queue["plan_digest"],
        "queue_binding": binding,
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
        "targets": source_targets,
        "implementation": [
            "Preserve the three frozen Portable Agent source files byte-for-byte.",
            "Gate only the exact G01 user-facing A2/legacy-A4 Live mirror slice.",
            "Retain the six-target G15 Current slice as conditional and unclaimed.",
        ],
        "verification": [
            "Verify the three Portable source hashes and modes before the gate record is written.",
            "Require a separate platform-authorized A4 claim before any Home Live write.",
        ],
    }
    authorization_basis = {
        "status": "approved",
        "decision": "approved",
        "reason": "Continuous user closure authorization approves only the Portable-source evidence gate for the frozen G01 A4 mirror; it excludes Live execution and conditional Current rebuild.",
        "plan_digest": queue["plan_digest"],
    }
    authorization = {**authorization_basis, "authorization_digest": canonical_sha256(authorization_basis)}
    bundle = {
        "schema_version": engine.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,
        "plan": plan,
        "authorization": authorization,
    }
    bundle_path = args.bundle_output.resolve(strict=False)
    bundle_sha256 = write_private_absent(bundle_path, bundle)

    approval = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": "REMEDIATE-APPROVAL-GATE",
        "decision": "approved",
        "approver": "paishu-owner",
        "rationale": "Continuous user closure authorization approves the G01-only gate. The six Current delivery targets remain conditional and must not be claimed or rebuilt before G01 parity, fresh discovery, memory settlement, and a fresh Current prehash.",
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": queue["target_mode"],
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": engine.now(),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "engine_sha256": engine.engine_sha256(),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "plan_authorization_bundle_path": str(bundle_path),
        "plan_authorization_bundle_sha256": bundle_sha256,
        "partial_remediation_scope": {
            "schema_version": engine.PARTIAL_REMEDIATION_SCOPE_SCHEMA,
            "finding_ids": [G01],
            "phase_slice_task_ids": [g01_task_id],
        },
    }
    approval_path = args.approval_output.resolve(strict=False)
    approval_sha256 = write_private_absent(approval_path, approval)
    print(json.dumps({
        "ok": True,
        "binding_revision": queue["revision"],
        "bundle": str(bundle_path),
        "bundle_sha256": bundle_sha256,
        "approval": str(approval_path),
        "approval_sha256": approval_sha256,
        "g01_phase_task_id": g01_task_id,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
