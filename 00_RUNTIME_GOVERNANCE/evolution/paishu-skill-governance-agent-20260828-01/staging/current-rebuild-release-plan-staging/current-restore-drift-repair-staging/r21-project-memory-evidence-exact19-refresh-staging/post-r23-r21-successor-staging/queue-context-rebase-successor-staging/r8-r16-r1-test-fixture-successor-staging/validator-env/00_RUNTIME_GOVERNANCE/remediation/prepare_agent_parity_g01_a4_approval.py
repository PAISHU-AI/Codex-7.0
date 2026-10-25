#!/usr/bin/env python3
"""Create the exact user-facing A2/legacy-A4 approval for G01 only."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path


G01 = "G01-LIVE-RUNTIME-PARITY-DRIFT"
G15 = "G15-CURRENT-PACKAGE-FRESHNESS"


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_queue_engine", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load Queue engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_private_absent(path: Path, value: dict) -> str:
    if not path.is_absolute() or path.exists() or path.is_symlink():
        raise RuntimeError("approval target must be absent and absolute")
    if not path.parent.is_dir() or path.parent.is_symlink():
        raise RuntimeError("approval parent is invalid")
    payload = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    import hashlib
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
    bindings = queue.get("phase_slice_bindings", [])
    g01 = next((item for item in bindings if item.get("parent_finding_id") == G01), None)
    g15 = next((item for item in bindings if item.get("parent_finding_id") == G15), None)
    if not isinstance(g01, dict) or not isinstance(g15, dict):
        raise RuntimeError("both frozen G01 and G15 bindings are required")
    task_id = engine.phase_slice_task_id(G01, g01["slice_id"])
    g01_record = queue["tasks"].get(task_id)
    g15_task_id = engine.phase_slice_task_id(G15, g15["slice_id"])
    g15_record = queue["tasks"].get(g15_task_id)
    if (
        not isinstance(g01_record, dict)
        or g01_record.get("status") != "WAITING_APPROVAL"
        or g01_record.get("approval") is not None
        or not isinstance(g15_record, dict)
        or g15_record.get("status") != "WAITING_APPROVAL"
        or g15_record.get("approval") is not None
    ):
        raise RuntimeError("G01 approval boundary or conditional G15 hold drifted")
    approval = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": task_id,
        "decision": "approved",
        "approver": "paishu-owner",
        "rationale": "Continuous user closure authorization approves only this exact three-file G01 Home mirror. Platform permission and all-or-nothing Live prehash checks remain required. The six G15 Current delivery targets remain conditional, unapproved, and unclaimed.",
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": queue["target_mode"],
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": engine.now(),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "audit_id": g01["audit_id"],
        "artifact_set_sha256": g01["artifact_set_sha256"],
        "finding_snapshot_sha256": g01["finding_snapshot_sha256"],
        "idempotency_key": g01["idempotency_key"],
        "engine_sha256": engine.engine_sha256(),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "parent_finding_id": G01,
        "slice_id": g01["slice_id"],
        "phase": g01["phase"],
        "user_action_class": g01["user_action_class"],
        "parent_binding_digest": g01["parent_binding_digest"],
        "slice_plan_digest": g01["slice_plan_digest"],
        "slice_prehash_digest": g01["slice_prehash_digest"],
        "target_realpaths": g01["target_realpaths"],
        "current_pre_hashes": g01["current_pre_hashes"],
    }
    output = args.output.resolve(strict=False)
    digest = write_private_absent(output, approval)
    print(json.dumps({"ok": True, "task_id": task_id, "output": str(output), "sha256": digest}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
