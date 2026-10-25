#!/usr/bin/env python3
"""Generate a verified success result for one approved project-only slice."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_project_slice_queue", path)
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
    parser.add_argument("--summary", required=True)
    parser.add_argument("--evidence-ref", action="append", required=True)
    parser.add_argument("--verification-evidence", action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine.expanduser().resolve(strict=True))
    queue = engine.load_queue(args.queue.expanduser().resolve(strict=True))
    record = queue["tasks"].get(args.task_id)
    if not isinstance(record, dict) or record.get("status") != "RUNNING":
        raise RuntimeError(f"task is not RUNNING: {args.task_id}")
    binding = record["definition"].get("phase_slice_binding")
    if not isinstance(binding, dict):
        raise RuntimeError("task is not an immutable phase-slice child")
    if binding.get("phase") != "A3" or binding.get("parent_finding_id") not in {
        "G03-CATALOG-DOC-DRIFT",
        "G09-EVOLUTION-EVIDENCE-STALE",
    }:
        raise RuntimeError("helper permits only the two project-only A3 slices")
    project_root = Path(queue["project_root"]).resolve()
    for target in binding["target_realpaths"]:
        Path(target).resolve(strict=True).relative_to(project_root)
    changed = [
        target
        for target, before in binding["current_pre_hashes"].items()
        if engine.sha256_path(Path(target)) != before
    ]
    if not changed:
        raise RuntimeError("a successful project slice must change at least one exact target")
    unchanged = [target for target in binding["target_realpaths"] if target not in changed]

    value = {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": args.task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": args.summary,
        "evidence_refs": args.evidence_ref,
        "verification_evidence": args.verification_evidence,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": True,
    }
    engine.validate_result(value, args.task_id, record)
    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o600)
    os.replace(temporary, output)
    print(json.dumps({"ok": True, "changed_target_count": len(changed), "unchanged_verified_target_count": len(unchanged), "output": str(output), "task_id": args.task_id}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
