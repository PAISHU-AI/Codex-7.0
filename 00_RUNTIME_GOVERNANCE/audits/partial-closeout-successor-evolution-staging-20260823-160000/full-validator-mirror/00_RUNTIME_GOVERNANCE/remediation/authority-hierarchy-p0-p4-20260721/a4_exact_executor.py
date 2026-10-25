#!/usr/bin/env python3
"""Fail-closed exact A4 Portable-to-Live mirror executor.

The executor is intentionally external to the queue engine.  It never grants
approval or changes a Queue.  ``preclaim`` is read-only; ``apply`` requires an
already approved and claimed immutable A4 slice plus host-provided filesystem
permission.  Each target is re-hashed immediately before atomic publish and
the whole slice compensates in reverse order on a post-write failure.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import shutil
import stat
import sys
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any


sys.dont_write_bytecode = True

PRECLAIM_SCHEMA = "paishu-ceo-agent/a4-exact-preclaim-v1"
TARGET_RECEIPT_SCHEMA = "paishu-ceo-agent/a4-exact-target-receipt-v1"
BATCH_RECEIPT_SCHEMA = "paishu-ceo-agent/a4-exact-execution-receipt-v1"
RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"
SHA256_LENGTH = 64
SAFE_MODES = {0o600, 0o640, 0o644, 0o700, 0o750, 0o755}


class ExecutorError(RuntimeError):
    """A stable, redacted error code suitable for durable evidence."""


@dataclass(frozen=True)
class RootPair:
    group: str
    portable: Path
    live: Path


@dataclass(frozen=True)
class TargetPlan:
    group: str
    source: Path
    target: Path
    source_sha256: str
    source_mode: int
    target_pre_sha256: str
    target_pre_mode: int | None


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_path(path: Path) -> str:
    if not path.exists():
        return "missing"
    if path.is_symlink() or not path.is_file():
        raise ExecutorError("TARGET_UNSAFE")
    return sha256_file(path)


def canonical_root(path: Path, code: str) -> Path:
    try:
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise ExecutorError(code) from exc
    if (
        not path.is_absolute()
        or path.is_symlink()
        or not resolved.is_dir()
        or resolved.is_symlink()
        or resolved != path
    ):
        raise ExecutorError(code)
    return resolved


def production_pairs(project: Path) -> tuple[RootPair, ...]:
    home = Path.home()
    return (
        RootPair("memory", project / "portable-runtime/.codex/memories", home / ".codex/memories"),
        RootPair("codex_skills", project / "portable-runtime/.codex/skills", home / ".codex/skills"),
        RootPair("agents", project / "portable-runtime/.codex/agents", home / ".codex/agents"),
        RootPair("agent_skills", project / "portable-runtime/.agents/skills", home / ".agents/skills"),
    )


def load_engine(path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if path.is_symlink() or not resolved.is_file():
        raise ExecutorError("ENGINE_UNSAFE")
    spec = importlib.util.spec_from_file_location("a4_exact_queue_engine", resolved)
    if spec is None or spec.loader is None:
        raise ExecutorError("ENGINE_LOAD_FAILED")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_private_json(path: Path, code: str) -> tuple[dict[str, Any], bytes]:
    try:
        info = path.stat(follow_symlinks=False)
        if path.is_symlink() or not path.is_file() or stat.S_IMODE(info.st_mode) != 0o600:
            raise ExecutorError(code)
        data = path.read_bytes()
        value = json.loads(data.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExecutorError(code) from exc
    if not isinstance(value, dict):
        raise ExecutorError(code)
    return value, data


def write_new(path: Path, data: bytes, mode: int = 0o600) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir() or path.parent.is_symlink():
        raise ExecutorError("OUTPUT_UNSAFE")
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, mode)
        fsync_dir(path.parent)
    finally:
        temporary.unlink(missing_ok=True)


def fsync_dir(path: Path) -> None:
    try:
        descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise ExecutorError("FSYNC_FAILED") from exc


def require_sha(value: Any, code: str, *, allow_missing: bool = False) -> str:
    if allow_missing and value == "missing":
        return value
    if not isinstance(value, str) or len(value) != SHA256_LENGTH or any(char not in "0123456789abcdef" for char in value):
        raise ExecutorError(code)
    return value


def relative_under(path: Path, root: Path, code: str) -> Path:
    try:
        relative = path.relative_to(root)
    except ValueError as exc:
        raise ExecutorError(code) from exc
    if not relative.parts or any(part in {"", ".", ".."} for part in relative.parts):
        raise ExecutorError(code)
    return relative


def safe_target(pair: RootPair, target_value: str) -> tuple[Path, Path]:
    target = Path(target_value)
    if not target.is_absolute() or os.path.realpath(target) != str(target):
        raise ExecutorError("TARGET_PATH_INVALID")
    relative = relative_under(target, pair.live, "TARGET_OUTSIDE_LIVE_ROOT")
    source = Path(os.path.realpath(pair.portable / relative))
    if source != pair.portable and pair.portable not in source.parents:
        raise ExecutorError("SOURCE_PATH_ESCAPED")
    if target != pair.live and pair.live not in target.parents:
        raise ExecutorError("TARGET_PATH_ESCAPED")
    if source.is_symlink() or not source.is_file():
        raise ExecutorError("SOURCE_UNSAFE")
    if target.exists() and (target.is_symlink() or not target.is_file()):
        raise ExecutorError("TARGET_UNSAFE")
    if not target.parent.exists() or target.parent.is_symlink() or not target.parent.is_dir():
        raise ExecutorError("TARGET_PARENT_UNSAFE")
    return source, target


def binding_for_task(engine: Any, queue: dict[str, Any], task_id: str, approval: dict[str, Any]) -> dict[str, Any]:
    record = queue.get("tasks", {}).get(task_id)
    binding = record.get("definition", {}).get("phase_slice_binding") if isinstance(record, dict) else None
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("approval_contract_version") != engine.APPROVAL_CONTRACT_CURRENT
        or not isinstance(record, dict)
        or not isinstance(binding, dict)
        or record.get("approval") != approval
        or binding.get("phase") != "A4"
        or record.get("definition", {}).get("action_class") != "A4"
        or approval.get("task_id") != task_id
        or approval.get("phase") != "A4"
        or approval.get("target_realpaths") != binding.get("target_realpaths")
        or approval.get("current_pre_hashes") != binding.get("current_pre_hashes")
    ):
        raise ExecutorError("APPROVAL_OR_BINDING_INVALID")
    engine.validate_current_lineage(queue)
    engine.validate_phase_slice_state(queue)
    return binding


def target_plans(
    engine: Any,
    binding: dict[str, Any],
    pairs: tuple[RootPair, ...],
) -> list[TargetPlan]:
    canonical_pairs = tuple(
        RootPair(pair.group, canonical_root(pair.portable, "PORTABLE_ROOT_UNSAFE"), canonical_root(pair.live, "LIVE_ROOT_UNSAFE"))
        for pair in pairs
    )
    plans: list[TargetPlan] = []
    prehashes = binding.get("current_pre_hashes")
    targets = binding.get("target_realpaths")
    if not isinstance(prehashes, dict) or not isinstance(targets, list) or not targets:
        raise ExecutorError("TARGET_BINDING_INVALID")
    for raw_target in targets:
        if not isinstance(raw_target, str) or raw_target not in prehashes:
            raise ExecutorError("TARGET_BINDING_INVALID")
        matched: tuple[RootPair, Path, Path] | None = None
        for pair in canonical_pairs:
            try:
                source, target = safe_target(pair, raw_target)
            except ExecutorError as exc:
                if exc.args and exc.args[0] == "TARGET_OUTSIDE_LIVE_ROOT":
                    continue
                raise
            matched = (pair, source, target)
            break
        if matched is None:
            raise ExecutorError("TARGET_OUTSIDE_APPROVED_LIVE_ROOTS")
        pair, source, target = matched
        expected = require_sha(prehashes[raw_target], "TARGET_PREHASH_INVALID", allow_missing=True)
        actual = engine.sha256_path(target)
        if actual != expected:
            raise ExecutorError("TARGET_PREHASH_DRIFT")
        source_mode = stat.S_IMODE(source.stat(follow_symlinks=False).st_mode)
        target_mode = None if actual == "missing" else stat.S_IMODE(target.stat(follow_symlinks=False).st_mode)
        if source_mode not in SAFE_MODES or (target_mode is not None and target_mode not in SAFE_MODES):
            raise ExecutorError("TARGET_MODE_UNSAFE")
        plans.append(TargetPlan(pair.group, source, target, sha256_file(source), source_mode, actual, target_mode))
    if len({plan.target for plan in plans}) != len(plans):
        raise ExecutorError("TARGET_BINDING_DUPLICATE")
    return plans


def preclaim_payload(engine: Any, queue_path: Path, task_id: str, approval_path: Path) -> dict[str, Any]:
    queue, queue_sha256 = engine.read_private_json_with_sha(queue_path)
    approval, approval_data = load_private_json(approval_path, "APPROVAL_UNSAFE")
    record = queue.get("tasks", {}).get(task_id)
    if not isinstance(record, dict) or record.get("status") != "READY":
        raise ExecutorError("TASK_NOT_READY")
    binding = binding_for_task(engine, queue, task_id, approval)
    plans = target_plans(engine, binding, production_pairs(Path(queue["project_root"])))
    return {
        "schema_version": PRECLAIM_SCHEMA,
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_sha256": queue_sha256,
        "queue_revision": queue["revision"],
        "run_id": queue["run_id"],
        "task_id": task_id,
        "finding_id": binding["parent_finding_id"],
        "slice_id": binding["slice_id"],
        "phase": "A4",
        "approval_path": str(approval_path),
        "approval_sha256": sha256_bytes(approval_data),
        "approval_payload_sha256": sha256_bytes(canonical_json(approval)),
        "engine_sha256": engine.engine_sha256(),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "targets": [
            {
                "group": plan.group,
                "source_realpath": str(plan.source),
                "source_sha256": plan.source_sha256,
                "source_mode": plan.source_mode,
                "target_realpath": str(plan.target),
                "target_pre_sha256": plan.target_pre_sha256,
                "target_pre_mode": plan.target_pre_mode,
            }
            for plan in plans
        ],
        "mutation_authority": False,
        "platform_permission_required": True,
        "delete_allowed": False,
        "current_written": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def validate_preclaim(value: dict[str, Any], engine: Any, queue: dict[str, Any], task_id: str, approval_path: Path) -> list[TargetPlan]:
    required = {
        "schema_version", "queue_id", "queue_path", "queue_sha256", "queue_revision", "run_id", "task_id", "finding_id", "slice_id", "phase",
        "approval_path", "approval_sha256", "approval_payload_sha256", "engine_sha256", "phase_slice_bindings_digest", "targets",
        "mutation_authority", "platform_permission_required", "delete_allowed", "current_written", "sensitive_data_included", "raw_session_content_included",
    }
    if set(value) != required or value.get("schema_version") != PRECLAIM_SCHEMA:
        raise ExecutorError("PRECLAIM_SCHEMA_INVALID")
    if (
        value.get("queue_id") != queue.get("queue_id")
        or value.get("queue_path") != str(Path(value.get("queue_path", "")))
        or value.get("task_id") != task_id
        or value.get("phase") != "A4"
        or value.get("engine_sha256") != engine.engine_sha256()
        or value.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest")
        or value.get("mutation_authority") is not False
        or value.get("platform_permission_required") is not True
        or value.get("delete_allowed") is not False
        or value.get("current_written") is not False
        or value.get("sensitive_data_included") is not False
        or value.get("raw_session_content_included") is not False
    ):
        raise ExecutorError("PRECLAIM_BINDING_INVALID")
    approval, approval_data = load_private_json(approval_path, "APPROVAL_UNSAFE")
    if (
        value.get("approval_path") != str(approval_path)
        or value.get("approval_sha256") != sha256_bytes(approval_data)
        or value.get("approval_payload_sha256") != sha256_bytes(canonical_json(approval))
    ):
        raise ExecutorError("PRECLAIM_APPROVAL_DRIFT")
    binding = binding_for_task(engine, queue, task_id, approval)
    plans = target_plans(engine, binding, production_pairs(Path(queue["project_root"])))
    rows = value.get("targets")
    if not isinstance(rows, list) or len(rows) != len(plans):
        raise ExecutorError("PRECLAIM_TARGETS_INVALID")
    expected_rows = [
        {
            "group": plan.group, "source_realpath": str(plan.source), "source_sha256": plan.source_sha256,
            "source_mode": plan.source_mode, "target_realpath": str(plan.target),
            "target_pre_sha256": plan.target_pre_sha256, "target_pre_mode": plan.target_pre_mode,
        }
        for plan in plans
    ]
    if rows != expected_rows:
        raise ExecutorError("PRECLAIM_TARGET_DRIFT")
    return plans


def atomic_publish(target: TargetPlan, data: bytes) -> None:
    current = sha256_path(target.target)
    current_mode = None if current == "missing" else stat.S_IMODE(target.target.stat(follow_symlinks=False).st_mode)
    if current != target.target_pre_sha256 or current_mode != target.target_pre_mode:
        raise ExecutorError("TARGET_PREHASH_DRIFT")
    descriptor, raw = tempfile.mkstemp(prefix=f".{target.target.name}.a4-", dir=target.target.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, target.source_mode)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if target.target_pre_sha256 == "missing":
            try:
                os.link(temporary, target.target, follow_symlinks=False)
            except FileExistsError as exc:
                raise ExecutorError("TARGET_CREATE_COLLISION") from exc
            temporary.unlink()
        else:
            os.replace(temporary, target.target)
        fsync_dir(target.target.parent)
    except ExecutorError:
        raise
    except OSError as exc:
        raise ExecutorError("TARGET_ATOMIC_PUBLISH_FAILED") from exc
    finally:
        temporary.unlink(missing_ok=True)
    if sha256_path(target.target) != target.source_sha256:
        raise ExecutorError("TARGET_POSTWRITE_MISMATCH")


def compensate(applied: list[tuple[TargetPlan, bytes | None]]) -> None:
    for target, preimage in reversed(applied):
        current = sha256_path(target.target)
        if current != target.source_sha256:
            raise ExecutorError("COMPENSATION_TARGET_DRIFT")
        if preimage is None:
            try:
                target.target.unlink()
                fsync_dir(target.target.parent)
            except OSError as exc:
                raise ExecutorError("COMPENSATION_REMOVE_FAILED") from exc
            continue
        if target.target_pre_mode is None:
            raise ExecutorError("COMPENSATION_STATE_INVALID")
        descriptor, raw = tempfile.mkstemp(prefix=f".{target.target.name}.restore-", dir=target.target.parent)
        temporary = Path(raw)
        try:
            os.fchmod(descriptor, target.target_pre_mode)
            with os.fdopen(descriptor, "wb", closefd=True) as handle:
                handle.write(preimage)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, target.target)
            fsync_dir(target.target.parent)
        except OSError as exc:
            raise ExecutorError("COMPENSATION_RESTORE_FAILED") from exc
        finally:
            temporary.unlink(missing_ok=True)
        if sha256_path(target.target) != target.target_pre_sha256:
            raise ExecutorError("COMPENSATION_POSTCHECK_FAILED")


def staged_receipts(
    receipt_dir: Path,
    queue: dict[str, Any],
    task_id: str,
    binding: dict[str, Any],
    plans: list[TargetPlan],
    preclaim_path: Path,
    preclaim_data: bytes,
    engine: Any,
) -> tuple[dict[str, Any], Path]:
    if receipt_dir.exists() or receipt_dir.is_symlink() or not receipt_dir.parent.is_dir():
        raise ExecutorError("RECEIPT_OUTPUT_UNSAFE")
    staging = Path(tempfile.mkdtemp(prefix=f".{receipt_dir.name}.", dir=receipt_dir.parent))
    os.chmod(staging, 0o700)
    target_refs: list[dict[str, Any]] = []
    try:
        record = queue["tasks"][task_id]
        lease = record.get("lease")
        if not isinstance(lease, dict):
            raise ExecutorError("LEASE_INVALID")
        common = {
            "queue_id": queue["queue_id"], "queue_revision": queue["revision"], "task_id": task_id,
            "finding_id": binding["parent_finding_id"], "slice_id": binding["slice_id"], "phase": "A4",
            "worker": lease["worker"], "lease_token_sha256": sha256_bytes(str(lease["token"]).encode("utf-8")),
            "preclaim_sha256": sha256_bytes(preclaim_data), "engine_sha256": engine.engine_sha256(),
            "platform_permission_external": True, "platform_permission_basis": "codex-host-require-escalated",
            "runtime_mutation": True, "sensitive_data_included": False, "raw_session_content_included": False,
        }
        for index, plan in enumerate(plans, 1):
            body = {
                "schema_version": TARGET_RECEIPT_SCHEMA, "outcome": "SUCCEEDED", **common,
                "target_realpath": str(plan.target), "source_sha256": plan.source_sha256,
                "pre_sha256": plan.target_pre_sha256, "post_sha256": sha256_path(plan.target),
                "pre_mode": plan.target_pre_mode, "post_mode": stat.S_IMODE(plan.target.stat(follow_symlinks=False).st_mode),
            }
            receipt = {**body, "receipt_body_sha256": sha256_bytes(canonical_json(body))}
            target_path = staging / f"{index:04d}-{sha256_bytes(str(plan.target).encode())[:20]}.json"
            write_new(target_path, canonical_json(receipt))
            target_refs.append({"target_realpath": str(plan.target), "receipt": target_path.name, "receipt_sha256": sha256_bytes(canonical_json(receipt))})
        batch_body = {
            "schema_version": BATCH_RECEIPT_SCHEMA, "outcome": "SUCCEEDED", **common,
            "target_count": len(plans), "target_receipts": target_refs,
            "scope": {"portable": False, "live": True, "current": False, "delete": False},
            "redacted_summary": f"Applied the exact immutable A4 {binding['parent_finding_id']} slice to {len(plans)} Live targets with per-target receipts and no Current write.",
        }
        batch = {**batch_body, "receipt_body_sha256": sha256_bytes(canonical_json(batch_body))}
        write_new(staging / "A4-EXECUTION-RECEIPT.json", canonical_json(batch))
        os.replace(staging, receipt_dir)
        fsync_dir(receipt_dir.parent)
        return batch, receipt_dir / "A4-EXECUTION-RECEIPT.json"
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise


def validate_claim_after_preclaim(queue: dict[str, Any], preclaim: dict[str, Any], task_id: str) -> None:
    """Allow unrelated approved-slice progress, never a stale or replaced claim.

    A no-write preclaim binds the exact target state and immutable phase ledger.
    Another independent slice may be approved before this slice is claimed; the
    current binding/pre-hash checks still prove safety.  The current queue must
    nevertheless have advanced beyond the preclaim and end in this task's own
    claim event, so a previous or replaced lease can never be reused.
    """
    revision = preclaim.get("queue_revision")
    events = queue.get("events")
    if (
        not isinstance(revision, int)
        or queue.get("revision") <= revision
        or not isinstance(events, list)
        or not events
        or events[-1].get("event") != "TASK_CLAIMED"
        or events[-1].get("task_id") != task_id
    ):
        raise ExecutorError("CLAIM_EVENT_INVALID")


def apply(engine: Any, queue_path: Path, task_id: str, approval_path: Path, preclaim_path: Path, receipt_dir: Path, result_path: Path) -> dict[str, Any]:
    queue, _ = engine.read_private_json_with_sha(queue_path)
    record = queue.get("tasks", {}).get(task_id)
    if not isinstance(record, dict) or record.get("status") != "RUNNING" or not isinstance(record.get("lease"), dict):
        raise ExecutorError("TASK_NOT_CLAIMED")
    preclaim, preclaim_data = load_private_json(preclaim_path, "PRECLAIM_UNSAFE")
    if preclaim.get("queue_path") != str(queue_path):
        raise ExecutorError("CLAIM_PATH_INVALID")
    validate_claim_after_preclaim(queue, preclaim, task_id)
    plans = validate_preclaim(preclaim, engine, queue, task_id, approval_path)
    binding = binding_for_task(engine, queue, task_id, record["approval"])
    applied: list[tuple[TargetPlan, bytes | None]] = []
    try:
        for plan in plans:
            preimage = None if plan.target_pre_sha256 == "missing" else plan.target.read_bytes()
            source_data = plan.source.read_bytes()
            if sha256_bytes(source_data) != plan.source_sha256:
                raise ExecutorError("SOURCE_HASH_DRIFT")
            atomic_publish(plan, source_data)
            applied.append((plan, preimage))
        batch, batch_path = staged_receipts(receipt_dir, queue, task_id, binding, plans, preclaim_path, preclaim_data, engine)
    except BaseException as exc:
        try:
            compensate(applied)
        except ExecutorError as compensation_error:
            raise compensation_error from exc
        if isinstance(exc, ExecutorError):
            raise
        raise ExecutorError("A4_APPLY_FAILED") from exc
    result = {
        "schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": "SUCCEEDED",
        "redacted_summary": batch["redacted_summary"],
        "evidence_refs": [f"a4-receipt:{batch_path}", f"a4-receipt-sha256:{batch['receipt_body_sha256']}"],
        "verification_evidence": ["per-target-post-hash-match", "atomic-publish-and-batch-receipt"],
        "runtime_mutation": True, "sensitive_data_included": False, "raw_session_content_included": False,
    }
    engine.validate_result(result, task_id, record)
    write_new(result_path, engine.canonical_json(result))
    return {"target_count": len(plans), "receipt": str(batch_path), "result": str(result_path)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name in ("preclaim", "apply"):
        sub = subparsers.add_parser(name)
        sub.add_argument("--queue", type=Path, required=True)
        sub.add_argument("--engine", type=Path, required=True)
        sub.add_argument("--task-id", required=True)
        sub.add_argument("--approval", type=Path, required=True)
        sub.add_argument("--preclaim", type=Path)
        sub.add_argument("--output", type=Path)
        sub.add_argument("--receipt-dir", type=Path)
        sub.add_argument("--result", type=Path)
    args = parser.parse_args(argv)
    engine = load_engine(args.engine)
    if args.command == "preclaim":
        if args.output is None or any(item is not None for item in (args.receipt_dir, args.result)):
            raise SystemExit("preclaim requires only --output")
        payload = preclaim_payload(engine, args.queue.resolve(), args.task_id, args.approval.resolve())
        write_new(args.output.resolve(), canonical_json(payload))
        print(json.dumps({"ok": True, "task_id": args.task_id, "target_count": len(payload["targets"]), "queue_revision": payload["queue_revision"]}, sort_keys=True))
        return 0
    if args.preclaim is None or args.receipt_dir is None or args.result is None or args.output is not None:
        raise SystemExit("apply requires --preclaim, --receipt-dir, and --result")
    value = apply(engine, args.queue.resolve(), args.task_id, args.approval.resolve(), args.preclaim.resolve(), args.receipt_dir.resolve(), args.result.resolve())
    print(json.dumps({"ok": True, **value}, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ExecutorError as exc:
        print(json.dumps({"ok": False, "error_code": str(exc)}, sort_keys=True))
        raise SystemExit(1)
