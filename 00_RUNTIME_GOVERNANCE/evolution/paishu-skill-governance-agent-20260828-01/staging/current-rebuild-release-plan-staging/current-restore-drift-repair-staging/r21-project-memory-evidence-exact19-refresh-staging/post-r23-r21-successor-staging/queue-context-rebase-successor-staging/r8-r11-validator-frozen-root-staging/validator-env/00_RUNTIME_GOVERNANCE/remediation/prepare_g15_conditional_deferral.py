#!/usr/bin/env python3
"""Create a no-write conditional deferral approval for the frozen G15 slice."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
from pathlib import Path


G15 = "G15-CURRENT-PACKAGE-FRESHNESS"


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_queue_engine", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load Queue engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_private_absent(path: Path, value: dict) -> str:
    if not path.is_absolute() or path.exists() or path.is_symlink():
        raise RuntimeError("approval path must be absolute and absent")
    if not path.parent.is_dir() or path.parent.is_symlink():
        raise RuntimeError("approval parent is invalid")
    payload = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    engine = load_engine(args.engine.resolve(strict=True))
    queue_path = args.queue.resolve(strict=True)
    queue = engine.load_queue(queue_path)
    if queue["revision"] != args.expected_revision:
        raise RuntimeError("Queue revision drifted")
    binding = next(
        (item for item in queue.get("phase_slice_bindings", []) if item.get("parent_finding_id") == G15),
        None,
    )
    if not isinstance(binding, dict):
        raise RuntimeError("G15 phase slice binding is unavailable")
    task_id = engine.phase_slice_task_id(G15, binding["slice_id"])
    record = queue["tasks"].get(task_id)
    if not isinstance(record, dict) or record.get("status") != "WAITING_APPROVAL" or record.get("approval") is not None:
        raise RuntimeError("G15 slice is not awaiting a conditional deferral")
    if queue["tasks"].get("REMEDIATE-SLICE-9bf545c271cbad6fdb4c26864e58f3c5", {}).get("status") != "SUCCEEDED":
        raise RuntimeError("G01 mirror is not settled")
    hashes = binding.get("current_pre_hashes")
    targets = binding.get("target_realpaths")
    if not isinstance(hashes, dict) or not isinstance(targets, list) or len(targets) != 6 or set(hashes) != set(targets):
        raise RuntimeError("G15 target binding is invalid")
    for raw in targets:
        target = Path(raw)
        if not target.is_absolute() or target.is_symlink() or target.resolve(strict=True) != target:
            raise RuntimeError("G15 target is noncanonical")
        data = target.read_bytes()
        info = target.lstat()
        if not stat.S_ISREG(info.st_mode) or hashlib.sha256(data).hexdigest() != hashes[raw]:
            raise RuntimeError("G15 current target prehash drifted")
    approval = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": task_id,
        "decision": "approved",
        "approver": "paishu-owner",
        "rationale": "Continuous closure authorization approves only a zero-write conditional G15 deferral. This slice records MANUAL_CHECK and preserves all six Current targets; any rebuild remains exclusively the later VERIFY-BUILD-CURRENT-PACKAGE A4 after Live parity, fresh discovery, successful memory settlement, and a fresh six-target prehash.",
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": queue["target_mode"],
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": engine.now(),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "audit_id": binding["audit_id"],
        "artifact_set_sha256": binding["artifact_set_sha256"],
        "finding_snapshot_sha256": binding["finding_snapshot_sha256"],
        "idempotency_key": binding["idempotency_key"],
        "engine_sha256": engine.engine_sha256(),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "parent_finding_id": G15,
        "slice_id": binding["slice_id"],
        "phase": binding["phase"],
        "user_action_class": binding["user_action_class"],
        "parent_binding_digest": binding["parent_binding_digest"],
        "slice_plan_digest": binding["slice_plan_digest"],
        "slice_prehash_digest": binding["slice_prehash_digest"],
        "target_realpaths": targets,
        "current_pre_hashes": hashes,
    }
    output = args.output.resolve(strict=False)
    digest = write_private_absent(output, approval)
    print(json.dumps({"ok": True, "task_id": task_id, "output": str(output), "sha256": digest, "targets": len(targets)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
