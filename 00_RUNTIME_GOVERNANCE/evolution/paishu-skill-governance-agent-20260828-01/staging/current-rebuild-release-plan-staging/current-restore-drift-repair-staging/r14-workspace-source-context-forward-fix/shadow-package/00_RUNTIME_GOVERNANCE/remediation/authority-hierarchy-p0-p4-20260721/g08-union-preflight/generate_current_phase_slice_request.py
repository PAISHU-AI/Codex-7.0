#!/usr/bin/env python3
"""Emit one immutable no-authority A3/A4 phase-slice request from a frozen Finding."""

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
    spec = importlib.util.spec_from_file_location("current_phase_slice_engine", resolved)
    if spec is None or spec.loader is None:
        raise RuntimeError("queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_new(path: Path, data: bytes) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("phase-slice output is unavailable")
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
    parser.add_argument("--finding-id", required=True)
    parser.add_argument("--phase", choices=("A3", "A4"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    engine = load_engine(args.engine)
    queue, _ = engine.read_private_json_with_sha(args.queue.resolve())
    gate = queue.get("tasks", {}).get("REMEDIATE-APPROVAL-GATE")
    prehash = queue.get("tasks", {}).get("REMEDIATE-PREHASH-CHECK")
    parent_task_id = f"REMEDIATE-FINDING-{args.finding_id}"
    parent_record = queue.get("tasks", {}).get(parent_task_id)
    parent = parent_record.get("definition", {}).get("finding_binding") if isinstance(parent_record, dict) else None
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("approval_contract_version") != engine.APPROVAL_CONTRACT_CURRENT
        or not isinstance(gate, dict)
        or gate.get("status") != "WAITING_APPROVAL"
        or gate.get("approval") is not None
        or not isinstance(prehash, dict)
        or prehash.get("status") != "PENDING"
        or not isinstance(parent, dict)
        or parent_record.get("status") != "PENDING"
        or parent.get("finding_id") != args.finding_id
        or parent.get("finding_action") != "approval_required"
        or parent.get("targets_bound") is not True
        or any(row.get("parent_finding_id") == args.finding_id for row in queue.get("phase_slice_bindings", []))
    ):
        raise SystemExit("Queue is not at a fresh immutable phase-slice binding boundary")
    targets = parent.get("target_realpaths")
    if not isinstance(targets, list) or not targets:
        raise SystemExit("Frozen Finding targets are unavailable")
    request = {
        "schema_version": engine.PHASE_SLICE_REQUEST_SCHEMA,
        "queue_id": queue["queue_id"],
        "parent_finding_id": args.finding_id,
        "parent_binding_digest": engine.parent_finding_binding_digest(parent),
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "binding_revision": queue["revision"],
        "engine_sha256": engine.engine_sha256(),
        "creator": "root-host",
        "rationale": "Partition only the frozen exact Finding target set into its approved action class without granting mutation authority.",
        "issued_at": engine.now(),
        "remediation_authority": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "slices": [{"phase": args.phase, "target_realpaths": targets}],
    }
    write_new(args.output.resolve(), engine.canonical_json(request))
    print(json.dumps({
        "ok": True,
        "finding_id": args.finding_id,
        "phase": args.phase,
        "target_count": len(targets),
        "binding_revision": queue["revision"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
