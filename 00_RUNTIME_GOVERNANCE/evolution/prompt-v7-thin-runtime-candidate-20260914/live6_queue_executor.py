#!/usr/bin/env python3
"""Execute one approved exact-six Live activation under Host sandbox escalation."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import tempfile
from pathlib import Path


class Live6Error(RuntimeError):
    pass


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> str:
    return digest(path.read_bytes())


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise Live6Error("json_object_required")
    return value


def atomic_write(path: Path, data: bytes, mode: int) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.live6-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def load_queue_engine(path: Path):
    spec = importlib.util.spec_from_file_location("live6_queue_engine", path)
    if spec is None or spec.loader is None:
        raise Live6Error("queue_engine_unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--platform-permission-confirmed", action="store_true")
    args = parser.parse_args()
    if not args.platform_permission_confirmed:
        raise Live6Error("host_platform_permission_required")

    authorization_path = args.authorization.resolve(strict=True)
    authorization = load_json(authorization_path)
    executor_path = Path(__file__).resolve(strict=True)
    queue_path = args.queue.resolve(strict=True)
    if stat.S_IMODE(authorization_path.stat().st_mode) != 0o600:
        raise Live6Error("authorization_mode")
    project_root = Path(authorization["project_root"])
    engine = load_queue_engine(project_root / authorization["queue_engine_relative_path"])
    queue = engine.load_queue(queue_path)
    queue_sha256 = file_digest(queue_path)

    expected_queue = authorization["queue"]
    expected_executor = authorization["executor"]
    task_id = authorization["task_id"]
    task = queue["tasks"].get(task_id)
    if (
        authorization.get("schema_version") != "paishu/live6-executor-authorization-v1"
        or authorization.get("decision") != "approved"
        or authorization.get("platform_permission_required") is not True
        or authorization.get("expires_on_drift") is not True
        or executor_path != Path(expected_executor["path"])
        or file_digest(executor_path) != expected_executor["sha256"]
        or queue_path != Path(expected_queue["path"])
        or queue["queue_id"] != expected_queue["queue_id"]
        or queue["run_id"] != expected_queue["run_id"]
        or queue["revision"] != expected_queue["revision"]
        or queue_sha256 != expected_queue["sha256"]
        or not isinstance(task, dict)
        or task.get("status") != "READY"
        or task.get("lease") is not None
        or task.get("definition", {}).get("action_class") != "A4"
        or task.get("definition", {}).get("phase_slice_binding", {}).get("user_action_class") != "A2"
        or task.get("approval", {}).get("decision") != "approved"
    ):
        raise Live6Error("queue_or_slice_binding_drift")
    if queue.get("plan_digest") != authorization["queue_plan_digest"]:
        raise Live6Error("queue_plan_drift")
    if queue.get("target_bindings_digest") != authorization["queue_target_bindings_digest"]:
        raise Live6Error("queue_target_binding_drift")
    if queue.get("phase_slice_bindings_digest") != authorization["phase_slice_bindings_digest"]:
        raise Live6Error("queue_phase_binding_drift")

    live6_plan_path = Path(authorization["live6_plan_path"]).resolve(strict=True)
    live6_plan = load_json(live6_plan_path)
    if (
        file_digest(live6_plan_path) != authorization["live6_plan_sha256"]
        or live6_plan.get("plan_digest") != authorization["live6_plan_digest"]
        or live6_plan.get("target_set_digest")
        != authorization["live6_target_set_digest"]
        or live6_plan.get("targets") != authorization.get("targets")
    ):
        raise Live6Error("live6_plan_binding_drift")

    targets = authorization.get("targets")
    if not isinstance(targets, list) or len(targets) != 6:
        raise Live6Error("target_set")
    slice_targets = task["definition"]["phase_slice_binding"]["target_realpaths"]
    if [row.get("target") for row in targets] != slice_targets:
        raise Live6Error("slice_target_order")

    rows: list[tuple[dict, Path, bytes]] = []
    preimages: dict[Path, tuple[bytes, int] | None] = {}
    for row in targets:
        source = Path(row["source"])
        target = Path(row["target"])
        current = "missing" if not target.exists() else file_digest(target)
        if current != row["pre_sha256"] or file_digest(source) != row["post_sha256"]:
            raise Live6Error("target_or_source_hash_drift")
        if target.exists() and (target.is_symlink() or not target.is_file()):
            raise Live6Error("target_identity")
        if target.parent.is_symlink() or not target.parent.is_dir():
            raise Live6Error("target_parent")
        preimages[target] = None if current == "missing" else (
            target.read_bytes(), stat.S_IMODE(target.stat().st_mode)
        )
        rows.append((row, target, source.read_bytes()))

    result_path = Path(authorization["result_path"])
    if result_path.exists() or result_path.is_symlink():
        raise Live6Error("result_path_exists")
    changed: list[Path] = []
    claimed = False
    lease_token: str | None = None
    try:
        claimed_queue = engine.claim_task(
            queue_path, task_id, "paishu-ceo-agent", 900, queue["revision"]
        )
        claimed = True
        lease_token = claimed_queue["tasks"][task_id]["lease"]["token"]
        for row, target, data in rows:
            atomic_write(target, data, row["post_mode"])
            changed.append(target)
        post_hashes = {}
        for row, target, _ in rows:
            current = file_digest(target)
            if current != row["post_sha256"] or stat.S_IMODE(target.stat().st_mode) != row["post_mode"]:
                raise Live6Error("poststate")
            post_hashes[str(target)] = current
        result = {
            "schema_version": "paishu-ceo-agent/task-result-v1",
            "task_id": task_id,
            "outcome": "SUCCEEDED",
            "redacted_summary": "Applied the approved exact-six Live activation atomically; all post-hashes and modes pass and Current/Host-memory remained untouched.",
            "evidence_refs": [
                f"live6-plan:{authorization['live6_plan_digest']}",
                "posthash:6/6",
                "compensation:false",
                "platform-permission:host-escalation",
            ],
            "verification_evidence": ["six Live post-hashes and modes verified"],
            "runtime_mutation": True,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        result_path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write(result_path, (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode(), 0o600)
        current_queue = engine.load_queue(queue_path)
        completed = engine.complete_task(queue_path, task_id, result_path, current_queue["revision"])
        receipt = {
            "schema_version": "paishu/live6-executor-receipt-v1",
            "status": "applied",
            "task_id": task_id,
            "target_count": 6,
            "post_hashes": post_hashes,
            "compensation_performed": False,
            "queue_revision": completed["revision"],
            "queue_sha256": file_digest(queue_path),
            "result_sha256": file_digest(result_path),
        }
        print(json.dumps(receipt, ensure_ascii=False, sort_keys=True))
        return 0
    except Exception as error:
        compensation_errors: list[str] = []
        for target in reversed(changed):
            before = preimages[target]
            try:
                if before is None:
                    target.unlink()
                else:
                    atomic_write(target, before[0], before[1])
            except FileNotFoundError:
                if before is not None:
                    compensation_errors.append("missing_restore_target")
            except Exception as compensation_error:
                compensation_errors.append(type(compensation_error).__name__)
        if claimed:
            compensated = not compensation_errors
            failure = {
                "schema_version": "paishu-ceo-agent/task-result-v1",
                "task_id": task_id,
                "outcome": "FAILED",
                "redacted_summary": (
                    "Live6 execution failed and all transaction changes were compensated."
                    if compensated
                    else "Live6 execution failed and compensation was incomplete."
                ),
                "evidence_refs": [
                    f"error:{type(error).__name__}",
                    "compensation:performed" if compensated else "compensation:incomplete",
                ],
                "runtime_mutation": not compensated,
                "sensitive_data_included": False,
                "raw_session_content_included": False,
            }
            # This path is owned by the transaction because it had to be absent
            # before the claim. Always replace a previously staged success result
            # before attempting failure finalization.
            atomic_write(
                result_path,
                (json.dumps(failure, ensure_ascii=False, indent=2) + "\n").encode(),
                0o600,
            )
            current_queue = engine.load_queue(queue_path)
            current_task = current_queue["tasks"][task_id]
            if current_task["status"] == "RUNNING":
                try:
                    engine.complete_task(
                        queue_path, task_id, result_path, current_queue["revision"]
                    )
                except Exception:
                    current_queue = engine.load_queue(queue_path)
                    current_task = current_queue["tasks"][task_id]
                    if current_task["status"] == "RUNNING" and lease_token is not None:
                        def fail_closed(candidate: dict) -> None:
                            record = candidate["tasks"][task_id]
                            record["status"] = "FAILED"
                            record["result"] = failure
                            record["lease"] = None
                            engine.append_event(
                                candidate,
                                "LIVE6_FAILURE_FINALIZED",
                                task_id,
                                "compensation=complete"
                                if compensated
                                else "compensation=incomplete",
                            )

                        engine.mutate_owned_lease(
                            queue_path, task_id, lease_token, fail_closed
                        )
        raise


if __name__ == "__main__":
    raise SystemExit(main())
