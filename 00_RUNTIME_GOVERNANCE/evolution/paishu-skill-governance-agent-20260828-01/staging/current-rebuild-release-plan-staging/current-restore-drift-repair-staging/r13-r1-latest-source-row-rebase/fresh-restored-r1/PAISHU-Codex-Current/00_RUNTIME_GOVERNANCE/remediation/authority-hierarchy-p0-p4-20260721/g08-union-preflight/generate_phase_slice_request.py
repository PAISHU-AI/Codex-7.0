#!/usr/bin/env python3
"""Create one immutable phase-slice request from a freshly bound Finding."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-092700-g08-lossless-union-fresh-audit.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"


def load_engine():
    spec = importlib.util.spec_from_file_location("g08_phase_slice_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_once(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise FileExistsError("phase-slice request output is unavailable")
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--finding-id", required=True)
    parser.add_argument("--phase", choices=("A3", "A4"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    engine = load_engine()
    queue, _ = engine.read_private_json_with_sha(QUEUE_PATH)
    gate = queue.get("tasks", {}).get("REMEDIATE-APPROVAL-GATE", {})
    task_id = f"REMEDIATE-FINDING-{args.finding_id}"
    record = queue.get("tasks", {}).get(task_id, {})
    binding = record.get("definition", {}).get("finding_binding")
    if (
        queue.get("queue_id") != "queue-f4f3143d4ab7af3da9f560e8"
        or queue.get("target_mode") != "REMEDIATE"
        or gate.get("status") != "WAITING_APPROVAL"
        or gate.get("approval") is not None
        or not isinstance(binding, dict)
        or binding.get("finding_id") != args.finding_id
        or binding.get("finding_action") != "approval_required"
        or binding.get("targets_bound") is not True
        or record.get("status") != "PENDING"
    ):
        raise SystemExit("Queue is not at a bindable immutable Finding boundary")
    targets = binding.get("target_realpaths")
    if not isinstance(targets, list) or not targets:
        raise SystemExit("Finding target set is unavailable")
    request = {
        "schema_version": engine.PHASE_SLICE_REQUEST_SCHEMA,
        "queue_id": queue["queue_id"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "binding_revision": queue["revision"],
        "engine_sha256": engine.engine_sha256(),
        "creator": "root-host",
        "rationale": "Partition the exact fresh Finding target set into its single authorized action class without granting mutation authority.",
        "issued_at": engine.now(),
        "remediation_authority": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "parent_finding_id": args.finding_id,
        "parent_binding_digest": engine.parent_finding_binding_digest(binding),
        "slices": [{"phase": args.phase, "target_realpaths": targets}],
    }
    write_once(args.output.resolve(), engine.canonical_json(request))
    print(json.dumps({"ok": True, "finding_id": args.finding_id, "phase": args.phase, "target_count": len(targets), "binding_revision": queue["revision"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
