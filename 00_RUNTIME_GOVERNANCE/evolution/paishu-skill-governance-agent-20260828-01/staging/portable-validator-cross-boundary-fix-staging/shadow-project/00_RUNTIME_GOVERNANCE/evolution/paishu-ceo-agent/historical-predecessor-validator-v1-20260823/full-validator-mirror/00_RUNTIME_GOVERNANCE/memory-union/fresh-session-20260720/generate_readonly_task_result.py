#!/usr/bin/env python3
"""Generate a validated redacted result for one non-mutating Queue task."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_result_queue", path)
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
    parser.add_argument("--outcome", choices=("SUCCEEDED", "FAILED", "MANUAL_CHECK"), required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--evidence-ref", action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine.expanduser().resolve(strict=True))
    queue_path = args.queue.expanduser().resolve(strict=True)
    output = args.output.expanduser().resolve()
    queue = engine.load_queue(queue_path)
    record = queue["tasks"].get(args.task_id)
    if not isinstance(record, dict):
        raise RuntimeError(f"unknown task: {args.task_id}")
    definition = record["definition"]
    if (
        definition.get("handler") is not None
        or definition.get("action_class") not in {"A1", "A2"}
        or definition.get("dynamic") is True
    ):
        raise RuntimeError("helper accepts only fixed non-handler A1/A2 tasks")
    value = {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": args.task_id,
        "outcome": args.outcome,
        "redacted_summary": args.summary,
        "evidence_refs": args.evidence_ref,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }
    engine.validate_result(value, args.task_id, record)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    temporary.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    os.chmod(temporary, 0o600)
    os.replace(temporary, output)
    print(json.dumps({"ok": True, "task_id": args.task_id, "output": str(output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
