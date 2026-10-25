#!/usr/bin/env python3
"""Execute one exact Queue-bound A4 Durable Memory Union transaction.

This helper is intentionally project-owned.  It first validates all frozen
Queue/plan/authorization bindings, claims the three pre-approved A4 slices,
then invokes the canonical Portable durable-memory executor.  It never prints
or persists memory prose.  On a preflight/apply failure it records only
redacted FAILED results so no Queue lease remains RUNNING.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QUEUE_SOURCE = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
UNION_SOURCE = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py"
A4_AUTH_SOURCE = HERE / "create_a4_memory_mirror_authorization.py"
RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"
EXPECTED_A4_TASKS = (
    "REMEDIATE-SLICE-34f7b67e062a993fed2118041dcd0645",
    "REMEDIATE-SLICE-6a73382afeb648830717f0ff1239c103",
    "REMEDIATE-SLICE-90e2070e0af3fa694d75986cc01cda41",
)


class TransactionError(RuntimeError):
    """Raised for a stale or failed A4 mirror transaction."""


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise TransactionError("required governed module cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


QUEUE = load_module("paishu_queue", QUEUE_SOURCE)
UNION = load_module("paishu_union", UNION_SOURCE)
A4AUTH = load_module("paishu_a4_auth", A4_AUTH_SOURCE)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_exclusive(value: dict[str, Any], output: Path) -> str:
    if not output.is_absolute() or output.exists() or output.is_symlink():
        raise TransactionError("Queue result target must be an absent absolute path")
    if not output.parent.is_dir() or output.parent.is_symlink():
        raise TransactionError("Queue result directory is unavailable")
    payload = json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return hashlib.sha256(payload).hexdigest()


def validate_preclaim(queue_path: Path, plan_path: Path, authorization_path: Path, expected_revision: int, result_directory: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, int]]:
    queue = QUEUE.load_queue(queue_path)
    if queue.get("revision") != expected_revision:
        raise TransactionError("Queue revision drifted before A4 transaction")
    if not result_directory.is_absolute() or not result_directory.is_dir() or result_directory.is_symlink():
        raise TransactionError("Queue result directory is unavailable")
    plan = UNION._validate_plan(UNION.load_json(plan_path))
    # Both helpers validate the same partition independently: the A4 plan is
    # complete and the Queue's three A4 phase slices cover it exactly.
    durable = A4AUTH.build_durable_authorization(queue_path, plan_path, expected_revision)
    authorization = A4AUTH.load_regular_json(authorization_path, "Durable A4 authorization", private=True)
    if authorization != durable:
        raise TransactionError("Durable A4 authorization drifted")
    preview = UNION.preview(plan_path)
    if preview.get("state") != "ready" or preview.get("write_count") != 30:
        raise TransactionError("Durable A4 plan is no longer ready")
    _, prehashes, _ = A4AUTH._durable_targets(plan)
    counts: dict[str, int] = {}
    for task_id in EXPECTED_A4_TASKS:
        record = queue["tasks"].get(task_id)
        if not isinstance(record, dict) or record.get("status") != "READY" or record.get("lease") is not None:
            raise TransactionError("A4 Queue slice is not READY")
        definition = record.get("definition")
        binding = definition.get("phase_slice_binding") if isinstance(definition, dict) else None
        if (
            not isinstance(binding, dict)
            or definition.get("action_class") != "A4"
            or binding.get("phase") != "A4"
            or binding.get("current_pre_hashes") != {path: prehashes[path] for path in binding["target_realpaths"]}
            or not isinstance(record.get("approval"), dict)
        ):
            raise TransactionError("A4 Queue slice binding or approval drifted")
        result = result_directory / f"{task_id}.json"
        if result.exists() or result.is_symlink():
            raise TransactionError("A4 Queue result target already exists")
        counts[task_id] = len(binding["target_realpaths"])
    if sum(counts.values()) != 30:
        raise TransactionError("A4 Queue slice count is not exactly 30")
    return queue, plan, counts


def task_result(task_id: str, count: int, plan: dict[str, Any], *, succeeded: bool) -> dict[str, Any]:
    outcome = "SUCCEEDED" if succeeded else "FAILED"
    summary = (
        f"Applied {count} exact Portable-to-Live memory mirror targets through the frozen Durable A4 plan."
        if succeeded else
        "Durable A4 mirror preflight or apply did not succeed; no successful A4 parity state is claimed."
    )
    value: dict[str, Any] = {
        "schema_version": RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": outcome,
        "redacted_summary": summary,
        "evidence_refs": [f"durable-a4-plan:{plan['plan_sha256']}", f"slice-target-count:{count}"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": succeeded,
    }
    if succeeded:
        value["verification_evidence"] = [
            f"durable-a4-plan:{plan['plan_sha256']}",
            "full-inventory-posthash-verified",
        ]
    return value


def settle(queue_path: Path, result_directory: Path, plan: dict[str, Any], counts: dict[str, int], *, succeeded: bool) -> dict[str, Any]:
    current = QUEUE.load_queue(queue_path)
    for task_id in EXPECTED_A4_TASKS:
        result_path = result_directory / f"{task_id}.json"
        write_exclusive(task_result(task_id, counts[task_id], plan, succeeded=succeeded), result_path)
        current = QUEUE.complete_task(queue_path, task_id, result_path, current["revision"])
    return current


def run(queue_path: Path, plan_path: Path, authorization_path: Path, expected_revision: int, result_directory: Path) -> dict[str, Any]:
    _, plan, counts = validate_preclaim(queue_path, plan_path, authorization_path, expected_revision, result_directory)
    current = QUEUE.load_queue(queue_path)
    try:
        for task_id in EXPECTED_A4_TASKS:
            current = QUEUE.claim_task(
                queue_path, task_id, "paishu-ceo-a4-home-transaction", 180, current["revision"],
            )
        applied = UNION.apply(plan_path, authorization_path)
        if applied.get("state") != "applied" or applied.get("write_count") != 30 or applied.get("mutation_performed") is not True:
            raise TransactionError("Durable A4 apply did not return a successful 30-target mutation")
    except Exception as exc:
        # The canonical union engine rolls back its own touched Live targets.
        # Always clear any claimed Queue leases through redacted failures.
        try:
            settle(queue_path, result_directory, plan, counts, succeeded=False)
        except Exception as settle_error:
            raise TransactionError("A4 transaction failed and Queue settlement could not complete") from settle_error
        raise TransactionError("A4 transaction failed before a successful parity state") from exc
    finished = settle(queue_path, result_directory, plan, counts, succeeded=True)
    return {
        "ok": True,
        "queue_revision": finished["revision"],
        "queue_sha256": sha256_file(queue_path),
        "a4_target_count": 30,
        "memory_prose_output": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--expected-revision", type=int, required=True)
    parser.add_argument("--result-directory", type=Path, required=True)
    args = parser.parse_args()
    try:
        receipt = run(
            args.queue.resolve(strict=True), args.plan.resolve(strict=True),
            args.authorization.resolve(strict=True), args.expected_revision,
            args.result_directory.resolve(strict=True),
        )
    except (OSError, ValueError, KeyError, TransactionError, QUEUE.QueueError, UNION.UnionError):
        print(json.dumps({"ok": False, "error": "A4 mirror transaction failed without raw memory output"}), file=sys.stderr)
        return 2
    print(json.dumps(receipt, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
