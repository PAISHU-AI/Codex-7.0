#!/usr/bin/env python3
"""Advance only fixed A1 read-only command tasks in one bound Queue."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path


ALLOWED_PREFLIGHT_PROFILES = {"project-readonly", "agent-readonly"}


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_readonly_queue", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load Queue engine: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    args = parser.parse_args()
    engine = load_engine(args.engine.expanduser().resolve(strict=True))
    queue_path = args.queue.expanduser().resolve(strict=True)
    executed: list[dict[str, object]] = []

    while True:
        queue = engine.load_queue(queue_path)
        candidates: list[str] = []
        for task in engine.next_tasks(queue):
            record = queue["tasks"][task["task_id"]]
            definition = record["definition"]
            handler = definition.get("handler")
            profile = engine.HANDLER_PREFLIGHTS.get(handler)
            if (
                definition.get("kind") == "command"
                and definition.get("action_class") == "A1"
                and profile in ALLOWED_PREFLIGHT_PROFILES
            ):
                candidates.append(task["task_id"])
        if not candidates:
            break
        for task_id in candidates:
            queue = engine.load_queue(queue_path)
            if queue["tasks"][task_id]["status"] != "READY":
                continue
            queue = engine.execute_task(queue_path, task_id, queue["revision"])
            record = queue["tasks"][task_id]
            executed.append(
                {
                    "task_id": task_id,
                    "status": record["status"],
                    "attempts": record["attempts"],
                    "revision": queue["revision"],
                    "error_class": (record.get("command_evidence") or {}).get("error_class"),
                    "error_code": (record.get("command_evidence") or {}).get("error_code"),
                }
            )

    queue = engine.load_queue(queue_path)
    print(
        json.dumps(
            {
                "ok": True,
                "queue_id": queue["queue_id"],
                "revision": queue["revision"],
                "state": queue["state"],
                "executed": executed,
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
