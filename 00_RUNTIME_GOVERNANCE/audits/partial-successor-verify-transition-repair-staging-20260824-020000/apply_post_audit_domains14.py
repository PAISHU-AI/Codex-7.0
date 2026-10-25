#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
from pathlib import Path

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGE = PROJECT / "00_RUNTIME_GOVERNANCE/audits/partial-successor-verify-transition-repair-staging-20260824-020000"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260823-partial-closeout-remediation-successor.json"
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
PROPOSAL = STAGE / "POST-AUDIT-DOMAINS14-BATCH-PROPOSAL.json"
AUTH = STAGE / "POST-AUDIT-DOMAINS14-BATCH-AUTHORIZATION.json"
EXPECTED_PROPOSAL = "055b3b4ba107178716dcda379432eb0ccde62bd52a47f5ae5558399352e43fc9"
EXPECTED_QUEUE = "caea6b9039633444e284afbee13bfa2c4f8f3569a6a8edfd125181a7dd11d462"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise RuntimeError("JSON root mismatch")
    return value


def run(*argv: str) -> dict:
    completed = subprocess.run(
        ["python3", str(ENGINE), *argv, "--summary"],
        cwd=PROJECT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise RuntimeError("Queue child command failed")
    value = json.loads(completed.stdout)
    if value.get("ok") is not True:
        raise RuntimeError("Queue child receipt failed")
    return value


def main() -> int:
    proposal = load(PROPOSAL)
    auth = load(AUTH)
    if sha(PROPOSAL) != EXPECTED_PROPOSAL or stat.S_IMODE(AUTH.stat().st_mode) != 0o600:
        raise RuntimeError("proposal or authorization drift")
    if auth.get("decision") != "approved" or auth.get("proposal_sha256") != EXPECTED_PROPOSAL:
        raise RuntimeError("authorization decision drift")
    if auth.get("entry_sha256") != sha(Path(__file__).resolve()):
        raise RuntimeError("authorization entry drift")
    if sha(QUEUE) != EXPECTED_QUEUE or load(QUEUE).get("revision") != 25:
        raise RuntimeError("Queue drift")
    tasks = proposal["ordered_task_ids"]
    results = proposal["result_sha256"]
    revision = 25
    receipts = []
    for task_id in tasks:
        result_path = STAGE / f"{task_id}-RESULT.json"
        if sha(result_path) != results[task_id]:
            raise RuntimeError("result drift")
        claim = run(
            "claim", "--queue", str(QUEUE), "--task-id", task_id,
            "--worker", "closure-envelope-v2", "--lease-seconds", "300",
            "--expected-revision", str(revision),
        )
        revision = claim["revision"]
        complete = run(
            "complete", "--queue", str(QUEUE), "--task-id", task_id,
            "--result", str(result_path), "--expected-revision", str(revision),
        )
        revision = complete["revision"]
        receipts.append({"task_id": task_id, "revision": revision})
    if revision != 53:
        raise RuntimeError("final revision drift")
    queue = load(QUEUE)
    if queue["tasks"]["VERIFY-POST-AUDIT-G10"]["status"] != "READY":
        raise RuntimeError("G10 did not become READY")
    print(json.dumps({"ok": True, "revision": revision, "task_count": len(tasks), "receipts": receipts}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
