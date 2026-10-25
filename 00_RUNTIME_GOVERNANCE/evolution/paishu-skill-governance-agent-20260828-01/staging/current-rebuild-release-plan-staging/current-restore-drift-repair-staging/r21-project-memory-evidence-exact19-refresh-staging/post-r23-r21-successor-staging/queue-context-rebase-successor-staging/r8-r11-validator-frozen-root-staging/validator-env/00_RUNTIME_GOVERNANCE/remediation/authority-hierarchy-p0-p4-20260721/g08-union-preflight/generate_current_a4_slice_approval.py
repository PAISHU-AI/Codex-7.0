#!/usr/bin/env python3
"""Emit a mode-0600 exact approval for one immutable A4 remediation slice."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


def load_engine(path: Path):
    resolved = path.resolve(strict=True)
    if path.is_symlink() or not resolved.is_file():
        raise RuntimeError("queue engine is unavailable")
    spec = importlib.util.spec_from_file_location("current_a4_approval_engine", resolved)
    if spec is None or spec.loader is None:
        raise RuntimeError("queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_new(path: Path, data: bytes) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("A4 approval output is unavailable")
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    engine = load_engine(args.engine)
    queue, _ = engine.read_private_json_with_sha(args.queue.resolve())
    record = queue.get("tasks", {}).get(args.task_id)
    binding = record.get("definition", {}).get("phase_slice_binding") if isinstance(record, dict) else None
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("approval_contract_version") != engine.APPROVAL_CONTRACT_CURRENT
        or not isinstance(record, dict)
        or record.get("status") != "WAITING_APPROVAL"
        or not isinstance(binding, dict)
        or binding.get("phase") != "A4"
        or record.get("definition", {}).get("action_class") != "A4"
    ):
        raise SystemExit("Queue is not at an exact A4 slice approval boundary")
    approval = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": args.task_id,
        "decision": "approved",
        "approver": "root-host",
        "rationale": "PAI总已授权完整修复；仅批准当前不可变 A4 slice 的 exact Portable-to-Live no-delete mirror，仍须通过零写入 preclaim、当前 pre-hash 与 Codex 主机平台文件系统权限。",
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
    }
    for field in (
        "audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key",
        "parent_finding_id", "slice_id", "phase", "parent_binding_digest", "slice_plan_digest",
        "slice_prehash_digest", "target_realpaths", "current_pre_hashes",
    ):
        approval[field] = binding[field]
    engine.validate_approval(approval, queue, args.task_id)
    write_new(args.output.resolve(), engine.canonical_json(approval))
    print(json.dumps({"ok": True, "task_id": args.task_id, "finding_id": binding["parent_finding_id"], "target_count": len(binding["target_realpaths"]), "binding_revision": queue["revision"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
