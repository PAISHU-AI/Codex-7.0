#!/usr/bin/env python3
"""Write a redacted result for one claimed G01-G15 domain assessment."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    queue = json.loads(args.queue.resolve(strict=True).read_text(encoding="utf-8"))
    task = queue.get("tasks", {}).get(args.task_id)
    definition = task.get("definition") if isinstance(task, dict) else None
    if (
        queue.get("revision") != args.expected_revision
        or not isinstance(definition, dict)
        or task.get("status") != "RUNNING"
        or definition.get("kind") != "domain-assessment"
        or not args.task_id.startswith("AUDIT-G")
    ):
        raise RuntimeError("claimed domain assessment state drifted")
    dependencies = definition.get("depends_on", [])
    states = {
        task_id: queue["tasks"][task_id].get("status")
        for task_id in dependencies
    }
    if any(state not in {"SUCCEEDED", "MANUAL_CHECK", "SKIPPED"} for state in states.values()):
        raise RuntimeError("domain dependencies are not terminal")
    manual = sorted(task_id for task_id, state in states.items() if state != "SUCCEEDED")
    outcome = "MANUAL_CHECK" if manual else "SUCCEEDED"
    summary = (
        "Domain assessment completed from current redacted dependency states."
        if not manual
        else "Domain assessment retains unresolved dependency evidence as manual_check."
    )
    result = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": args.task_id,
        "outcome": outcome,
        "redacted_summary": summary,
        "evidence_refs": [f"dependency:{task_id}:{states[task_id]}" for task_id in sorted(states)],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }
    output = args.output.resolve(strict=False)
    if (
        not output.is_absolute()
        or output.exists()
        or output.is_symlink()
        or not output.parent.is_dir()
        or output.parent.is_symlink()
    ):
        raise RuntimeError("result target is unavailable")
    payload = (json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({"ok": True, "outcome": outcome, "output": str(output), "sha256": hashlib.sha256(payload).hexdigest()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
