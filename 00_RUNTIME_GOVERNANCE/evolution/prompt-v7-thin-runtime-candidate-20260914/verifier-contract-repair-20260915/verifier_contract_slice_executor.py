#!/usr/bin/env python3
"""Atomically apply one approved verifier-contract repair phase slice."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import tempfile
from pathlib import Path


class ExecutorError(RuntimeError):
    pass


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ExecutorError("json_object_required")
    return value


def atomic_replace(path: Path, payload: bytes, mode: int) -> None:
    descriptor, temporary = tempfile.mkstemp(
        prefix=f".{path.name}.verifier-contract-", dir=path.parent
    )
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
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


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("verifier_contract_queue", path)
    if spec is None or spec.loader is None:
        raise ExecutorError("queue_engine_unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate(
    queue_path: Path, authorization_path: Path, executor_path: Path
) -> tuple[dict, object, dict, list[tuple[dict, Path, bytes]], dict[Path, tuple[bytes, int]], Path]:
    if authorization_path.is_symlink() or stat.S_IMODE(
        authorization_path.stat().st_mode
    ) != 0o600:
        raise ExecutorError("authorization_mode")
    authorization = load_json(authorization_path)
    root = Path(authorization["project_root"])
    engine = load_engine(root / authorization["queue_engine_relative_path"])
    queue = engine.load_queue(queue_path)
    task_id = authorization["task_id"]
    task = queue.get("tasks", {}).get(task_id)
    queue_binding = authorization["queue"]
    if (
        authorization.get("schema_version")
        != "paishu/verifier-contract-slice-authorization-v1"
        or authorization.get("decision") != "approved"
        or authorization.get("expires_on_drift") is not True
        or authorization.get("platform_permission_required") is not True
    ):
        raise ExecutorError("authorization_contract")
    if (
        executor_path != Path(authorization["executor"]["path"])
        or sha256_file(executor_path) != authorization["executor"]["sha256"]
    ):
        raise ExecutorError("executor_drift")
    if (
        queue_path != Path(queue_binding["path"])
        or queue["queue_id"] != queue_binding["queue_id"]
        or queue["run_id"] != queue_binding["run_id"]
        or queue["revision"] != queue_binding["revision"]
        or sha256_file(queue_path) != queue_binding["sha256"]
    ):
        raise ExecutorError("queue_drift")
    slice_binding = (task or {}).get("definition", {}).get(
        "phase_slice_binding", {}
    )
    if (
        not isinstance(task, dict)
        or task.get("status") != "READY"
        or task.get("lease") is not None
        or task.get("approval", {}).get("decision") != "approved"
        or task.get("definition", {}).get("action_class")
        != authorization["action_class"]
        or slice_binding.get("parent_finding_id")
        != authorization["finding_id"]
        or slice_binding.get("user_action_class")
        != authorization["user_action_class"]
    ):
        raise ExecutorError("slice_state")
    if (
        queue.get("plan_digest") != authorization["queue_plan_digest"]
        or queue.get("target_bindings_digest")
        != authorization["queue_target_bindings_digest"]
        or queue.get("phase_slice_bindings_digest")
        != authorization["phase_slice_bindings_digest"]
    ):
        raise ExecutorError("queue_binding")
    plan_path = Path(authorization["plan_path"]).resolve(strict=True)
    plan = load_json(plan_path)
    if (
        sha256_file(plan_path) != authorization["plan_sha256"]
        or plan.get("schema_version") not in {
            "paishu-verifier-contract-repair/plan-v1",
            "paishu-verifier-contract-repair/phase2-plan-v1",
        }
        or plan.get("plan_digest") != authorization["plan_digest"]
        or plan.get("target_set_digest")
        != authorization["target_set_digest"]
    ):
        raise ExecutorError("plan_drift")
    rows = [
        row
        for row in plan.get("targets", [])
        if row.get("finding_id") == authorization["finding_id"]
    ]
    if (
        rows != authorization.get("targets")
        or [row["target_realpath"] for row in rows]
        != slice_binding.get("target_realpaths")
    ):
        raise ExecutorError("target_set")
    prepared: list[tuple[dict, Path, bytes]] = []
    preimages: dict[Path, tuple[bytes, int]] = {}
    for row in rows:
        source = Path(row["candidate_realpath"])
        target = Path(row["target_realpath"])
        if (
            source.is_symlink()
            or not source.is_file()
            or sha256_file(source) != row["post_sha256"]
            or source.stat().st_size != row["post_size"]
        ):
            raise ExecutorError("candidate_drift")
        if (
            target.is_symlink()
            or not target.is_file()
            or sha256_file(target) != row["pre_sha256"]
            or stat.S_IMODE(target.stat().st_mode) != row["pre_mode"]
            or target.stat().st_size != row["pre_size"]
        ):
            raise ExecutorError("target_drift")
        if target.parent.is_symlink() or not target.parent.is_dir():
            raise ExecutorError("target_parent")
        preimages[target] = (
            target.read_bytes(),
            stat.S_IMODE(target.stat().st_mode),
        )
        prepared.append((row, target, source.read_bytes()))
    result_path = Path(authorization["result_path"])
    if (
        result_path.exists()
        or result_path.is_symlink()
        or not result_path.parent.is_dir()
    ):
        raise ExecutorError("result_path")
    return authorization, engine, queue, prepared, preimages, result_path


def execute(queue_path: Path, authorization_path: Path) -> int:
    executor_path = Path(__file__).resolve(strict=True)
    authorization, engine, queue, rows, preimages, result_path = validate(
        queue_path, authorization_path, executor_path
    )
    task_id = authorization["task_id"]
    touched: list[Path] = []
    token: str | None = None
    queue_completed = False
    try:
        claimed = engine.claim_task(
            queue_path, task_id, "root-v7-verifier-contract-repair", 900,
            queue["revision"]
        )
        token = claimed["tasks"][task_id]["lease"]["token"]
        for row, target, payload in rows:
            atomic_replace(target, payload, row["post_mode"])
            touched.append(target)
        post_hashes: dict[str, str] = {}
        for row, target, _ in rows:
            if (
                sha256_file(target) != row["post_sha256"]
                or stat.S_IMODE(target.stat().st_mode) != row["post_mode"]
                or target.stat().st_size != row["post_size"]
            ):
                raise ExecutorError("poststate")
            post_hashes[str(target)] = sha256_file(target)
        result = {
            "schema_version": "paishu-ceo-agent/task-result-v1",
            "task_id": task_id,
            "outcome": "SUCCEEDED",
            "redacted_summary": (
                "Applied the approved verifier-contract slice atomically; "
                "all post-hashes and modes pass."
            ),
            "evidence_refs": [
                f"plan:{authorization['plan_digest']}",
                f"posthash:{len(rows)}/{len(rows)}",
                "compensation:false",
            ],
            "verification_evidence": [
                "all bound target post-hashes, sizes and modes verified"
            ],
            "runtime_mutation": True,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        if authorization["action_class"] == "A3":
            approval = claimed["tasks"][task_id]["approval"]
            prehashes = {
                row["target_realpath"]: row["pre_sha256"] for row, _, _ in rows
            }
            result["a3_no_overwrite_post_hash_receipt"] = {
                "schema_version": engine.A3_NO_OVERWRITE_POST_HASH_RECEIPT_SCHEMA,
                "queue_id": claimed["queue_id"],
                "task_id": task_id,
                "approval_bundle_sha256": approval[
                    "plan_authorization_bundle_sha256"
                ],
                "prehash_digest": sha256_bytes(
                    engine.canonical_json(prehashes)
                ),
                "lease_token_sha256": sha256_bytes(token.encode("utf-8")),
                "post_hashes": post_hashes,
            }
        atomic_replace(
            result_path,
            (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode(),
            0o600,
        )
        latest = engine.load_queue(queue_path)
        completed = engine.complete_task(
            queue_path, task_id, result_path, latest["revision"]
        )
        queue_completed = True
        final = completed["tasks"][task_id]
        if (
            final.get("status") != "SUCCEEDED"
            or final.get("lease") is not None
            or final.get("result") != result
        ):
            raise ExecutorError("completion_postcondition")
        print(json.dumps({
            "schema_version": "paishu/verifier-contract-slice-receipt-v1",
            "status": "applied",
            "task_id": task_id,
            "target_count": len(rows),
            "post_hashes": post_hashes,
            "compensation_performed": False,
            "queue_revision": completed["revision"],
            "queue_sha256": sha256_file(queue_path),
            "result_sha256": sha256_file(result_path),
        }, sort_keys=True))
        return 0
    except Exception as error:
        if queue_completed:
            raise
        compensation_failures: list[str] = []
        for target in reversed(touched):
            try:
                payload, mode = preimages[target]
                atomic_replace(target, payload, mode)
            except Exception as compensation_error:
                compensation_failures.append(type(compensation_error).__name__)
        if token is not None:
            compensated = not compensation_failures
            failure = {
                "schema_version": "paishu-ceo-agent/task-result-v1",
                "task_id": task_id,
                "outcome": "FAILED",
                "redacted_summary": (
                    "Verifier-contract execution failed and all changes were "
                    "compensated."
                    if compensated
                    else "Verifier-contract execution failed and compensation was incomplete."
                ),
                "evidence_refs": [
                    f"error:{type(error).__name__}",
                    "compensation:performed"
                    if compensated else "compensation:incomplete",
                ],
                "runtime_mutation": not compensated,
                "sensitive_data_included": False,
                "raw_session_content_included": False,
            }
            result_written = True
            try:
                atomic_replace(
                    result_path,
                    (json.dumps(failure, ensure_ascii=False, indent=2) + "\n").encode(),
                    0o600,
                )
            except Exception:
                result_written = False
            latest = engine.load_queue(queue_path)
            current = latest["tasks"][task_id]
            if current["status"] == "RUNNING" and result_written:
                try:
                    engine.complete_task(
                        queue_path, task_id, result_path, latest["revision"]
                    )
                except Exception:
                    pass
            latest = engine.load_queue(queue_path)
            current = latest["tasks"][task_id]
            if current["status"] == "RUNNING":
                def finalize(value: dict) -> None:
                    record = value["tasks"][task_id]
                    record["status"] = "FAILED"
                    record["result"] = failure
                    record["lease"] = None
                    engine.append_event(
                        value,
                        "VERIFIER_CONTRACT_FAILURE_FINALIZED",
                        task_id,
                        "compensation=complete" if compensated
                        else "compensation=incomplete",
                    )
                engine.mutate_owned_lease(
                    queue_path, task_id, token, finalize
                )
        raise


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", required=True, type=Path)
    parser.add_argument("--authorization", required=True, type=Path)
    parser.add_argument("--platform-permission-confirmed", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    queue_path = args.queue.resolve(strict=True)
    authorization_path = args.authorization.resolve(strict=True)
    if args.validate_only:
        validate(
            queue_path, authorization_path, Path(__file__).resolve(strict=True)
        )
        print(json.dumps({"status": "ready", "mutation_authority": False}))
        return 0
    if not args.platform_permission_confirmed:
        raise ExecutorError("host_platform_permission_required")
    return execute(queue_path, authorization_path)


if __name__ == "__main__":
    raise SystemExit(main())
