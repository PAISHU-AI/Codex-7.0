#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


QUEUE = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json")
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
PROJECT_ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")


def run(args: list[str]) -> dict:
    proc = subprocess.run(
        ["python3", "-B", str(ENGINE), *args],
        cwd=str(PROJECT_ROOT),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if proc.returncode != 0:
        print(proc.stdout, end="")
        print(proc.stderr, file=sys.stderr, end="")
        raise SystemExit(proc.returncode)
    return json.loads(proc.stdout)


def main() -> None:
    executed: list[str] = []
    while True:
        nxt = run(["next", "--queue", str(QUEUE)])
        ledger = json.loads(QUEUE.read_text(encoding="utf-8"))
        current_stage = ledger["current_stage"]
        tasks = nxt.get("tasks", [])
        ready = [
            task for task in tasks
            if task.get("status") == "READY"
            and task.get("action_class") == "A1"
            and task.get("stage") == current_stage
            and ledger["tasks"][task["task_id"]]["definition"].get("kind") == "command"
            and ledger["tasks"][task["task_id"]]["definition"].get("handler") is not None
            and task.get("platform_permission_required", False) is False
        ]
        if not ready:
            print(json.dumps({
                "executed": executed,
                "stopped": "no_ready_a1_without_platform_permission",
                "next": nxt,
            }, ensure_ascii=False, indent=2))
            return
        task = ready[0]
        receipt = run([
            "execute",
            "--queue", str(QUEUE),
            "--task-id", task["task_id"],
            "--expected-revision", str(nxt["revision"]),
        ])
        executed.append(task["task_id"])
        if receipt.get("state") in {"WAITING_APPROVAL", "BLOCKED", "COMPLETE", "CANCELLED"}:
            print(json.dumps({
                "executed": executed,
                "stopped": f"queue_state_{receipt.get('state')}",
                "receipt": receipt,
            }, ensure_ascii=False, indent=2))
            return


if __name__ == "__main__":
    main()
