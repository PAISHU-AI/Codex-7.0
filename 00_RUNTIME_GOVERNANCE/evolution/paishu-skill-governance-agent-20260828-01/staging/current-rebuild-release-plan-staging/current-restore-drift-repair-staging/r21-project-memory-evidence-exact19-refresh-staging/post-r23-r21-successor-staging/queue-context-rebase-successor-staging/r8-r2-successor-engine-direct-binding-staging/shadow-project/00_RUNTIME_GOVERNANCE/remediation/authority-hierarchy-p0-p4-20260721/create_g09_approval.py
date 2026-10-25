#!/usr/bin/env python3
"""Create one exact Queue approval for the already-confirmed G09 scope."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
BUNDLE = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721"
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-032819-authority-hierarchy-p0-p4-successor.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
TASK_ID = "REMEDIATE-SLICE-0e2a3df4d4aaa62ba3681fa77b38a812"
MANIFEST = BUNDLE / "G09-CANDIDATE-MANIFEST-REV107.json"
OUTPUT = BUNDLE / "A3-G09-APPROVAL-REV107.json"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_json(value: dict[str, object]) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def import_engine():
    spec = importlib.util.spec_from_file_location("g09_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load Queue engine")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def atomic_create(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise FileExistsError("approval output cannot be created safely")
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
    if not MANIFEST.is_file() or MANIFEST.is_symlink():
        raise SystemExit("G09 candidate manifest is unavailable")
    engine = import_engine()
    queue = engine.load_queue(QUEUE_PATH)
    record = queue["tasks"].get(TASK_ID)
    if not isinstance(record, dict) or record.get("status") != "WAITING_APPROVAL":
        raise SystemExit("G09 task is not waiting for approval")
    binding = record.get("definition", {}).get("phase_slice_binding")
    if not isinstance(binding, dict) or binding.get("parent_finding_id") != "G09-PROJECT-EVIDENCE-HASH-DRIFT":
        raise SystemExit("G09 immutable phase slice is unavailable")
    issued_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    approval = {
        "schema_version": "paishu-ceo-agent/task-approval-v1",
        "task_id": TASK_ID,
        "decision": "approved",
        "approver": "user",
        "rationale": (
            "User selected the bounded G09 repair: exact three project evidence/graph "
            f"targets only; candidate manifest sha256:{sha256_file(MANIFEST)}; "
            "no Live, Current, cleanup, or global-memory authority."
        ),
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": "REMEDIATE",
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": issued_at,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "audit_id": binding["audit_id"],
        "artifact_set_sha256": binding["artifact_set_sha256"],
        "finding_snapshot_sha256": binding["finding_snapshot_sha256"],
        "idempotency_key": binding["idempotency_key"],
        "parent_finding_id": binding["parent_finding_id"],
        "slice_id": binding["slice_id"],
        "phase": binding["phase"],
        "parent_binding_digest": binding["parent_binding_digest"],
        "slice_plan_digest": binding["slice_plan_digest"],
        "slice_prehash_digest": binding["slice_prehash_digest"],
        "target_realpaths": binding["target_realpaths"],
        "current_pre_hashes": binding["current_pre_hashes"],
        "engine_sha256": engine.engine_sha256(),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
    }
    engine.validate_approval(approval, queue, TASK_ID)
    atomic_create(OUTPUT, canonical_json(approval))
    print(
        json.dumps(
            {
                "ok": True,
                "approval": str(OUTPUT),
                "approval_sha256": sha256_file(OUTPUT),
                "binding_revision": queue["revision"],
                "target_count": len(binding["target_realpaths"]),
                "mutation_performed": False,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
