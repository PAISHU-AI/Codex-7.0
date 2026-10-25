#!/usr/bin/env python3
"""Failure-injection checks for the one-shot Live6 executor."""

from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EXECUTOR = ROOT / "live6_queue_executor.py"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def packed(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()


FAKE_ENGINE = '''
import json
from pathlib import Path

def read(path):
    return json.loads(Path(path).read_text())

def write(path, value):
    Path(path).write_text(json.dumps(value))

def load_queue(path):
    return read(path)

def append_event(queue, event, task_id, detail):
    queue.setdefault("events", []).append({"event": event, "task_id": task_id, "detail": detail})

def claim_task(path, task_id, worker, lease_seconds, revision):
    queue = read(path)
    assert queue["revision"] == revision
    task = queue["tasks"][task_id]
    assert task["status"] == "READY"
    task["status"] = "RUNNING"
    task["lease"] = {"token": "test-token", "worker": worker}
    queue["revision"] += 1
    write(path, queue)
    return queue

def complete_task(path, task_id, result_path, revision):
    if (Path(__file__).parent / "force-complete-failure").exists():
        raise RuntimeError("forced_complete_failure")
    queue = read(path)
    assert queue["revision"] == revision
    result = read(result_path)
    task = queue["tasks"][task_id]
    task["status"] = result["outcome"]
    task["result"] = result
    task["lease"] = None
    queue["revision"] += 1
    write(path, queue)
    return queue

def mutate_owned_lease(path, task_id, token, finish):
    queue = read(path)
    task = queue["tasks"][task_id]
    assert task["lease"]["token"] == token
    finish(queue)
    queue["revision"] += 1
    write(path, queue)
    return queue, None
'''


def run_case(force_complete_failure: bool) -> None:
    with tempfile.TemporaryDirectory(prefix="live6-executor-test-") as raw:
        base = Path(raw).resolve()
        engine = base / "engine.py"
        engine.write_text(FAKE_ENGINE)
        if force_complete_failure:
            (base / "force-complete-failure").write_text("1")

        targets = []
        before = {}
        for index in range(6):
            source = base / f"source-{index}.txt"
            target = base / f"target-{index}.txt"
            source.write_bytes(f"post-{index}".encode())
            if index < 4:
                target.write_bytes(f"pre-{index}".encode())
                before[target] = target.read_bytes()
                pre_sha = sha_file(target)
                pre_mode = stat.S_IMODE(target.stat().st_mode)
            else:
                before[target] = None
                pre_sha = "missing"
                pre_mode = None
            targets.append(
                {
                    "label": f"target-{index}",
                    "source": str(source),
                    "target": str(target),
                    "pre_sha256": pre_sha,
                    "pre_mode": pre_mode,
                    "post_sha256": sha_file(source),
                    "post_mode": 0o644,
                }
            )

        task_id = "REMEDIATE-SLICE-live6-test"
        queue_path = base / "queue.json"
        queue = {
            "queue_id": "queue-live6-test",
            "run_id": "run-live6-test",
            "revision": 7,
            "plan_digest": "a" * 64,
            "target_bindings_digest": "b" * 64,
            "phase_slice_bindings_digest": "c" * 64,
            "events": [],
            "tasks": {
                task_id: {
                    "status": "READY",
                    "lease": None,
                    "approval": {"decision": "approved"},
                    "definition": {
                        "action_class": "A4",
                        "phase_slice_binding": {
                            "user_action_class": "A2",
                            "target_realpaths": [row["target"] for row in targets],
                        },
                    },
                }
            },
        }
        queue_path.write_text(json.dumps(queue))

        plan = {
            "targets": targets,
            "target_set_digest": "d" * 64,
        }
        plan["plan_digest"] = sha_bytes(packed(plan))
        plan_path = base / "plan.json"
        plan_path.write_text(json.dumps(plan))

        result_path = base / "result.json"
        authorization = {
            "schema_version": "paishu/live6-executor-authorization-v1",
            "decision": "approved",
            "project_root": str(base),
            "queue_engine_relative_path": "engine.py",
            "executor": {"path": str(EXECUTOR), "sha256": sha_file(EXECUTOR)},
            "queue": {
                "path": str(queue_path),
                "queue_id": queue["queue_id"],
                "run_id": queue["run_id"],
                "revision": queue["revision"],
                "sha256": sha_file(queue_path),
            },
            "task_id": task_id,
            "queue_plan_digest": queue["plan_digest"],
            "queue_target_bindings_digest": queue["target_bindings_digest"],
            "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
            "live6_plan_path": str(plan_path),
            "live6_plan_sha256": sha_file(plan_path),
            "live6_plan_digest": plan["plan_digest"],
            "live6_target_set_digest": plan["target_set_digest"],
            "targets": targets,
            "result_path": str(result_path),
            "platform_permission_required": True,
            "expires_on_drift": True,
        }
        authorization_path = base / "authorization.json"
        authorization_path.write_text(json.dumps(authorization))
        authorization_path.chmod(0o600)

        completed = subprocess.run(
            [
                sys.executable,
                "-B",
                str(EXECUTOR),
                "--queue",
                str(queue_path),
                "--authorization",
                str(authorization_path),
                "--platform-permission-confirmed",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        assert result_path.exists(), (
            f"executor did not create result; returncode={completed.returncode}; "
            f"stderr={completed.stderr.decode('utf-8', 'replace')}"
        )
        final_queue = json.loads(queue_path.read_text())
        final_result = json.loads(result_path.read_text())
        final_task = final_queue["tasks"][task_id]

        if force_complete_failure:
            assert completed.returncode != 0
            assert final_task["status"] == "FAILED"
            assert final_task["lease"] is None
            assert final_result["outcome"] == "FAILED"
            assert final_task["result"] == final_result
            assert final_result["runtime_mutation"] is False
            for target, original in before.items():
                if original is None:
                    assert not target.exists()
                else:
                    assert target.read_bytes() == original
        else:
            assert completed.returncode == 0, completed.stderr.decode()
            assert final_task["status"] == "SUCCEEDED"
            assert final_task["lease"] is None
            assert final_result["outcome"] == "SUCCEEDED"
            for row in targets:
                assert sha_file(Path(row["target"])) == row["post_sha256"]


def main() -> int:
    run_case(False)
    run_case(True)
    print("live6_executor_success_and_failure_injection=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
