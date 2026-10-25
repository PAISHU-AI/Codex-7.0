#!/usr/bin/env python3
"""Complete only explicitly mapped fixed A1/A2 non-handler Queue tasks."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_mapped_queue", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load Queue engine: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    parser.add_argument("--results-dir", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine.expanduser().resolve(strict=True))
    queue_path = args.queue.expanduser().resolve(strict=True)
    mapping = json.loads(args.mapping.expanduser().resolve(strict=True).read_text(encoding="utf-8"))
    results_dir = args.results_dir.expanduser().resolve()
    if not isinstance(mapping, dict):
        raise RuntimeError("mapping must be an object keyed by task_id")
    completed: list[dict[str, object]] = []

    while True:
        queue = engine.load_queue(queue_path)
        selected: str | None = None
        for task in engine.next_tasks(queue):
            task_id = task["task_id"]
            if task_id in mapping:
                selected = task_id
                break
        if selected is None:
            break
        record = queue["tasks"][selected]
        definition = record["definition"]
        if (
            definition.get("handler") is not None
            or definition.get("action_class") not in {"A1", "A2"}
            or definition.get("dynamic") is True
        ):
            raise RuntimeError(f"mapped task is not a fixed read-only assessment: {selected}")
        spec = mapping[selected]
        value = {
            "schema_version": engine.RESULT_SCHEMA,
            "task_id": selected,
            "outcome": spec["outcome"],
            "redacted_summary": spec["summary"],
            "evidence_refs": spec["evidence_refs"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        engine.validate_result(value, selected, record)
        results_dir.mkdir(parents=True, exist_ok=True)
        result_path = results_dir / f"{selected}.json"
        temporary = result_path.with_name(f".{result_path.name}.tmp-{os.getpid()}")
        temporary.write_text(
            json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        os.chmod(temporary, 0o600)
        os.replace(temporary, result_path)
        queue = engine.claim_task(
            queue_path, selected, "paishu-ceo-agent", 180, queue["revision"],
        )
        queue = engine.complete_task(
            queue_path, selected, result_path, queue["revision"],
        )
        completed.append(
            {"task_id": selected, "revision": queue["revision"], "status": queue["tasks"][selected]["status"]}
        )

    queue = engine.load_queue(queue_path)
    print(
        json.dumps(
            {
                "ok": True,
                "queue_id": queue["queue_id"],
                "revision": queue["revision"],
                "completed": completed,
                "next_tasks": engine.next_tasks(queue),
            },
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
