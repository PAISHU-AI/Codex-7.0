#!/usr/bin/env python3
"""Create the no-authority exact A3 phase-slice request for fresh G09 binding."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-082900-g09-selfhash-successor.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
FINDING_ID = "G09-PROJECT-EVIDENCE-HASH-DRIFT"
OUTPUT = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721/PHASE-SLICE-G09-SUCCESSOR-REV95.json"


def atomic_create(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("phase-slice output is unavailable")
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
    spec = importlib.util.spec_from_file_location("g09_successor_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise SystemExit("Queue engine is unavailable")
    engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = engine
    spec.loader.exec_module(engine)
    queue = engine.load_queue(QUEUE_PATH)
    parent_record = queue["tasks"].get(f"REMEDIATE-FINDING-{FINDING_ID}")
    gate = queue["tasks"].get("REMEDIATE-APPROVAL-GATE")
    prehash = queue["tasks"].get("REMEDIATE-PREHASH-CHECK")
    parent = parent_record.get("definition", {}).get("finding_binding") if isinstance(parent_record, dict) else None
    if (
        queue.get("revision") != 95
        or not isinstance(parent, dict)
        or parent.get("targets_bound") is not True
        or parent_record.get("status") != "PENDING"
        or not isinstance(gate, dict)
        or gate.get("status") != "WAITING_APPROVAL"
        or not isinstance(prehash, dict)
        or prehash.get("status") != "PENDING"
    ):
        raise SystemExit("fresh phase-slice preconditions are unavailable")
    targets = parent.get("target_realpaths")
    value = {
        "schema_version": engine.PHASE_SLICE_REQUEST_SCHEMA,
        "queue_id": queue["queue_id"],
        "parent_finding_id": FINDING_ID,
        "parent_binding_digest": engine.parent_finding_binding_digest(parent),
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "binding_revision": queue["revision"],
        "engine_sha256": engine.engine_sha256(),
        "creator": "root-host",
        "rationale": "Partition only the fresh G09 three-target project repair into one immutable A3 slice without granting mutation authority.",
        "issued_at": engine.now(),
        "remediation_authority": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "slices": [{"phase": "A3", "target_realpaths": targets}],
    }
    atomic_create(OUTPUT, (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps({"ok": True, "output": str(OUTPUT), "target_count": len(targets)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
