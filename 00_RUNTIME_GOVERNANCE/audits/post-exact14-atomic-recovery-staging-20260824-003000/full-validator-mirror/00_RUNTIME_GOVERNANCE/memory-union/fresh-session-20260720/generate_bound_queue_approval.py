#!/usr/bin/env python3
"""Generate one exact current-revision Queue approval without broad authority."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_bound_approval_queue", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load Queue engine: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--approver", default="rule-governor")
    parser.add_argument("--rationale", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine.expanduser().resolve(strict=True))
    queue = engine.load_queue(args.queue.expanduser().resolve(strict=True))
    record = queue["tasks"].get(args.task_id)
    if not isinstance(record, dict) or record.get("status") != "WAITING_APPROVAL":
        raise RuntimeError(f"task is not WAITING_APPROVAL: {args.task_id}")
    phase_binding = record["definition"].get("phase_slice_binding")
    if args.task_id != "REMEDIATE-APPROVAL-GATE":
        if not isinstance(phase_binding, dict):
            raise RuntimeError("only the plan gate or an immutable phase-slice child may be approved")
        if phase_binding.get("parent_finding_id") not in {
            "G03-CATALOG-DOC-DRIFT",
            "G09-EVOLUTION-EVIDENCE-STALE",
        }:
            raise RuntimeError("memory and Live phase slices require separate direct authority")

    value: dict[str, object] = {
        "schema_version": engine.APPROVAL_SCHEMA,
        "task_id": args.task_id,
        "decision": "approved",
        "approver": args.approver,
        "rationale": args.rationale,
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": queue["target_mode"],
        "binding_revision": queue["revision"],
        "plan_digest": queue.get("plan_digest"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "issued_at": engine.now(),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "engine_sha256": engine.engine_sha256(),
        "phase_slice_bindings_digest": queue.get("phase_slice_bindings_digest"),
    }
    if isinstance(phase_binding, dict):
        for field in (
            "audit_id",
            "artifact_set_sha256",
            "finding_snapshot_sha256",
            "idempotency_key",
            "parent_finding_id",
            "slice_id",
            "phase",
            "parent_binding_digest",
            "slice_plan_digest",
            "slice_prehash_digest",
            "target_realpaths",
            "current_pre_hashes",
        ):
            value[field] = phase_binding[field]
    engine.validate_approval(value, queue, args.task_id)

    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o600)
    os.replace(temporary, output)
    print(json.dumps({"ok": True, "binding_revision": queue["revision"], "output": str(output), "task_id": args.task_id}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
