#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
PROPOSAL = ROOT / "STATUS-BATCH-PROPOSAL.json"
AUTH = ROOT / "STATUS-BATCH-AUTHORIZATION.json"
RESULT = ROOT / "STATUS-CAPABILITY-SURFACES-RESULT.json"
EXPECTED_QUEUE = "f2fb287a1d118955118688cbeb0474902b030777f7ff6e91056db0f009f09446"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*argv: str) -> dict:
    completed = subprocess.run(
        ["python3", str(ENGINE), *argv, "--summary"], cwd=PROJECT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True,
    )
    if completed.returncode != 0:
        raise RuntimeError("Queue child command failed")
    value = json.loads(completed.stdout)
    if value.get("ok") is not True:
        raise RuntimeError("Queue child receipt failed")
    return value


def main() -> int:
    proposal = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    auth = json.loads(AUTH.read_text(encoding="utf-8"))
    if AUTH.is_symlink() or stat.S_IMODE(AUTH.stat().st_mode) != 0o600:
        raise RuntimeError("authorization mode drift")
    if auth.get("decision") != "approved" or auth.get("proposal_sha256") != sha(PROPOSAL) or auth.get("entry_sha256") != sha(Path(__file__).resolve()):
        raise RuntimeError("authorization binding drift")
    if sha(QUEUE) != EXPECTED_QUEUE or json.loads(QUEUE.read_text())["revision"] != 0:
        raise RuntimeError("Queue drift")
    if sha(RESULT) != proposal["inspection_result_sha256"]:
        raise RuntimeError("inspection result drift")
    revision = 0
    receipts = []
    for task_id in proposal["command_tasks"]:
        receipt = run("execute", "--queue", str(QUEUE), "--task-id", task_id, "--expected-revision", str(revision))
        revision = receipt["revision"]
        receipts.append({"task_id": task_id, "revision": revision, "state": receipt["state"]})
    claim = run("claim", "--queue", str(QUEUE), "--task-id", proposal["inspection_task"], "--worker", "final-closure-v1", "--lease-seconds", "300", "--expected-revision", str(revision))
    revision = claim["revision"]
    complete = run("complete", "--queue", str(QUEUE), "--task-id", proposal["inspection_task"], "--result", str(RESULT), "--expected-revision", str(revision))
    revision = complete["revision"]
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    if revision != 20 or queue["tasks"]["AUDIT-PREFLIGHT"]["status"] != "READY":
        raise RuntimeError("STATUS final state drift")
    print(json.dumps({"ok": True, "revision": revision, "receipts": receipts, "next_task": "AUDIT-PREFLIGHT", "counts": queue["counts"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
