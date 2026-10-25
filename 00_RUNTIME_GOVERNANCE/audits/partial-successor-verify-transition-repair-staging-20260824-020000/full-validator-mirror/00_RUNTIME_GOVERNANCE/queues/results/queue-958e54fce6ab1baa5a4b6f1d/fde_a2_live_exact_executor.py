#!/usr/bin/env python3
"""Queue-bound create-only Live publisher for the PAISHU FDE Agent.

This helper is intentionally frozen to one Queue, one approved A2 phase slice,
and twelve previously missing Live files.  It never writes Portable, Current,
memory, provider state, routes, or unrelated Live assets.  Published targets are
never deleted or overwritten; failures retain any already-published target and
fail closed for a fresh audit.  Only unpublished transaction staging is removed.
"""

from __future__ import annotations

import argparse
import ctypes
import datetime as dt
import errno
import hashlib
import importlib.util
import json
import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any


sys.dont_write_bytecode = True

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260807-093000-fde-live-current-remediate.json"
RESULT_ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/queues/results/queue-958e54fce6ab1baa5a4b6f1d"
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
APPROVAL = RESULT_ROOT / "approval-REMEDIATE-SLICE-0db52b174da5a5f68f0337206501a917-rev99.json"
PRECLAIM = RESULT_ROOT / "A2-FDE-LIVE-PRECLAIM-REV100.json"
RECEIPT = RESULT_ROOT / "A2-FDE-LIVE-EXECUTION-RECEIPT-REV101.json"
RESULT = RESULT_ROOT / "REMEDIATE-SLICE-0db52b174da5a5f68f0337206501a917-result-rev101.json"

QUEUE_ID = "queue-958e54fce6ab1baa5a4b6f1d"
TASK_ID = "REMEDIATE-SLICE-0db52b174da5a5f68f0337206501a917"
PLAN_DIGEST = "ad64c1d7c9368ad7cd2fcf9b96ba3230e600d7a3b8ba04e10df9f6f1d5f4cac0"
TARGET_BINDINGS_DIGEST = "602745c8a40ca4805e12fa7e1a611bf7bd85733635996ee90b5e7d6f11f20739"
PHASE_SLICE_BINDINGS_DIGEST = "bf3022c3eac19cc86dc68bf370fe95744738a4bb1ebc60ff9165b6653ddf5e3c"
EXPECTED_READY_REVISION = 100
EXPECTED_CLAIMED_REVISION = 101

PORTABLE_ROOT = PROJECT / "portable-runtime/.codex/agents"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/agents")
PORTABLE_TOML = PORTABLE_ROOT / "paishu-fde-agent.toml"
PORTABLE_RESOURCE = PORTABLE_ROOT / "paishu-fde-agent"
LIVE_TOML = LIVE_ROOT / "paishu-fde-agent.toml"
LIVE_RESOURCE = LIVE_ROOT / "paishu-fde-agent"

RESOURCE_FILES = (
    "AGENT_RUNTIME.md",
    "contracts/fde-delivery-contract.md",
    "evals/fde-intake-cases.jsonl",
    "schemas/delivery-closeout-v1.json",
    "schemas/delivery-ledger-v1.json",
    "schemas/engagement-brief-v1.json",
    "schemas/productization-candidate-v1.json",
    "scripts/intake_policy.py",
    "tests/test_agent_definition.py",
    "tests/test_intake_policy.py",
    "tests/test_schema_contracts.py",
)

PRECLAIM_SCHEMA = "paishu-ceo-agent/fde-a2-create-only-preclaim-v1"
RECEIPT_SCHEMA = "paishu-ceo-agent/fde-a2-create-only-execution-receipt-v1"
RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"
RENAME_EXCL = 0x00000004
AT_FDCWD = -2


class ExecutorError(RuntimeError):
    pass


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


def fsync_file(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def fsync_dir(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def write_new(path: Path, value: dict[str, Any], mode: int = 0o600) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise ExecutorError("OUTPUT_COLLISION")
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(canonical_json(value))
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary, path, follow_symlinks=False)
        fsync_dir(path.parent)
    finally:
        temporary.unlink(missing_ok=True)


def load_engine() -> Any:
    resolved = ENGINE.resolve(strict=True)
    if ENGINE.is_symlink() or not resolved.is_file() or resolved != ENGINE:
        raise ExecutorError("ENGINE_UNSAFE")
    spec = importlib.util.spec_from_file_location("fde_a2_queue_engine", resolved)
    if spec is None or spec.loader is None:
        raise ExecutorError("ENGINE_LOAD_FAILED")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_private(path: Path) -> tuple[dict[str, Any], bytes]:
    info = path.stat(follow_symlinks=False)
    if path.is_symlink() or not path.is_file() or stat.S_IMODE(info.st_mode) != 0o600:
        raise ExecutorError("PRIVATE_INPUT_UNSAFE")
    data = path.read_bytes()
    try:
        value = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExecutorError("PRIVATE_INPUT_INVALID") from exc
    if not isinstance(value, dict):
        raise ExecutorError("PRIVATE_INPUT_INVALID")
    return value, data


def expected_target_sources() -> list[tuple[Path, Path]]:
    rows = [(PORTABLE_TOML, LIVE_TOML)]
    rows.extend((PORTABLE_RESOURCE / relative, LIVE_RESOURCE / relative) for relative in RESOURCE_FILES)
    return rows


def validate_roots() -> None:
    for root in (PROJECT, PORTABLE_ROOT, LIVE_ROOT):
        resolved = root.resolve(strict=True)
        if not root.is_absolute() or root.is_symlink() or not root.is_dir() or resolved != root:
            raise ExecutorError("ROOT_UNSAFE")
    if LIVE_ROOT != Path.home() / ".codex/agents":
        raise ExecutorError("LIVE_ROOT_MISMATCH")


def validate_queue_binding(engine: Any, *, status: str, revision: int) -> tuple[dict[str, Any], bytes, dict[str, Any], bytes, dict[str, Any]]:
    queue, queue_data = load_private(QUEUE)
    approval, approval_data = load_private(APPROVAL)
    engine.validate_queue_data(queue, path=QUEUE)
    if (
        queue.get("queue_id") != QUEUE_ID
        or queue.get("revision") != revision
        or queue.get("target_mode") != "REMEDIATE"
        or queue.get("plan_digest") != PLAN_DIGEST
        or queue.get("target_bindings_digest") != TARGET_BINDINGS_DIGEST
        or queue.get("phase_slice_bindings_digest") != PHASE_SLICE_BINDINGS_DIGEST
    ):
        raise ExecutorError("QUEUE_BINDING_DRIFT")
    record = queue.get("tasks", {}).get(TASK_ID)
    binding = record.get("definition", {}).get("phase_slice_binding") if isinstance(record, dict) else None
    if (
        not isinstance(record, dict)
        or record.get("status") != status
        or not isinstance(binding, dict)
        or record.get("approval") != approval
        or approval.get("decision") != "approved"
        or approval.get("user_action_class") != "A2"
        or approval.get("task_id") != TASK_ID
        or approval.get("queue_id") != QUEUE_ID
        or approval.get("plan_digest") != PLAN_DIGEST
        or approval.get("target_bindings_digest") != TARGET_BINDINGS_DIGEST
        or approval.get("phase_slice_bindings_digest") != PHASE_SLICE_BINDINGS_DIGEST
        or binding.get("phase") != "A4"
        or binding.get("user_action_class") != "A2"
        or binding.get("compensation_scope", "").startswith("No automatic compensation") is not True
    ):
        raise ExecutorError("APPROVAL_OR_SLICE_INVALID")
    engine.validate_current_lineage(queue)
    engine.validate_phase_slice_state(queue)
    targets = [str(target) for _, target in expected_target_sources()]
    if binding.get("target_realpaths") != targets or approval.get("target_realpaths") != targets:
        raise ExecutorError("TARGET_SET_DRIFT")
    expected_prehashes = {target: "missing" for target in targets}
    if binding.get("current_pre_hashes") != expected_prehashes or approval.get("current_pre_hashes") != expected_prehashes:
        raise ExecutorError("TARGET_PREHASH_BINDING_DRIFT")
    return queue, queue_data, approval, approval_data, binding


def source_rows() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for source, target in expected_target_sources():
        if source.is_symlink() or not source.is_file():
            raise ExecutorError("SOURCE_UNSAFE")
        if target.exists() or target.is_symlink():
            raise ExecutorError("TARGET_NOT_MISSING")
        mode = stat.S_IMODE(source.stat(follow_symlinks=False).st_mode)
        if mode != 0o644:
            raise ExecutorError("SOURCE_MODE_DRIFT")
        rows.append(
            {
                "source_realpath": str(source),
                "target_realpath": str(target),
                "source_sha256": sha256_file(source),
                "source_mode": mode,
                "target_pre_sha256": "missing",
            }
        )
    return rows


def preclaim() -> dict[str, Any]:
    engine = load_engine()
    validate_roots()
    queue, queue_data, _, approval_data, binding = validate_queue_binding(
        engine, status="READY", revision=EXPECTED_READY_REVISION
    )
    value = {
        "schema_version": PRECLAIM_SCHEMA,
        "queue_id": QUEUE_ID,
        "queue_path": str(QUEUE),
        "queue_revision": EXPECTED_READY_REVISION,
        "queue_sha256": sha256_bytes(queue_data),
        "run_id": queue["run_id"],
        "task_id": TASK_ID,
        "finding_id": binding["parent_finding_id"],
        "slice_id": binding["slice_id"],
        "approval_path": str(APPROVAL),
        "approval_sha256": sha256_bytes(approval_data),
        "plan_digest": PLAN_DIGEST,
        "target_bindings_digest": TARGET_BINDINGS_DIGEST,
        "phase_slice_bindings_digest": PHASE_SLICE_BINDINGS_DIGEST,
        "targets": source_rows(),
        "mutation_authority": False,
        "platform_permission_required": True,
        "create_only": True,
        "overwrite_allowed": False,
        "published_target_delete_allowed": False,
        "current_written": False,
        "memory_written": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    write_new(PRECLAIM, value)
    return value


def validate_preclaim_current(*, status: str, revision: int) -> tuple[Any, dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    engine = load_engine()
    validate_roots()
    queue, _, _, approval_data, binding = validate_queue_binding(engine, status=status, revision=revision)
    value, _ = load_private(PRECLAIM)
    required = {
        "schema_version", "queue_id", "queue_path", "queue_revision", "queue_sha256", "run_id",
        "task_id", "finding_id", "slice_id", "approval_path", "approval_sha256", "plan_digest",
        "target_bindings_digest", "phase_slice_bindings_digest", "targets", "mutation_authority",
        "platform_permission_required", "create_only", "overwrite_allowed", "published_target_delete_allowed",
        "current_written", "memory_written", "sensitive_data_included", "raw_session_content_included",
    }
    if set(value) != required or value.get("schema_version") != PRECLAIM_SCHEMA:
        raise ExecutorError("PRECLAIM_SCHEMA_INVALID")
    if (
        value.get("queue_id") != QUEUE_ID
        or value.get("queue_path") != str(QUEUE)
        or value.get("queue_revision") != EXPECTED_READY_REVISION
        or value.get("run_id") != queue.get("run_id")
        or value.get("task_id") != TASK_ID
        or value.get("finding_id") != binding.get("parent_finding_id")
        or value.get("slice_id") != binding.get("slice_id")
        or value.get("approval_path") != str(APPROVAL)
        or value.get("approval_sha256") != sha256_bytes(approval_data)
        or value.get("plan_digest") != PLAN_DIGEST
        or value.get("target_bindings_digest") != TARGET_BINDINGS_DIGEST
        or value.get("phase_slice_bindings_digest") != PHASE_SLICE_BINDINGS_DIGEST
        or value.get("mutation_authority") is not False
        or value.get("platform_permission_required") is not True
        or value.get("create_only") is not True
        or value.get("overwrite_allowed") is not False
        or value.get("published_target_delete_allowed") is not False
        or value.get("current_written") is not False
        or value.get("memory_written") is not False
        or value.get("sensitive_data_included") is not False
        or value.get("raw_session_content_included") is not False
    ):
        raise ExecutorError("PRECLAIM_BINDING_DRIFT")
    current_rows = source_rows()
    if value.get("targets") != current_rows:
        raise ExecutorError("SOURCE_OR_TARGET_DRIFT")
    return engine, queue, value, current_rows


def permission_check() -> dict[str, Any]:
    _, queue, value, rows = validate_preclaim_current(
        status="READY", revision=EXPECTED_READY_REVISION
    )
    if not os.access(LIVE_ROOT, os.W_OK | os.X_OK):
        raise ExecutorError("PLATFORM_PERMISSION_UNAVAILABLE")
    return {
        "ok": True,
        "queue_id": queue["queue_id"],
        "queue_revision": queue["revision"],
        "task_id": TASK_ID,
        "target_count": len(rows),
        "preclaim_sha256": sha256_file(PRECLAIM),
        "platform_permission_observed": True,
        "runtime_mutation": False,
    }


def mkdir_stage() -> Path:
    raw = tempfile.mkdtemp(prefix=".paishu-fde-agent.a2-stage-", dir=LIVE_ROOT)
    stage = Path(raw)
    os.chmod(stage, 0o700)
    return stage


def create_stage_tree(stage: Path, expected: dict[str, dict[str, Any]]) -> None:
    for relative in RESOURCE_FILES:
        source = PORTABLE_RESOURCE / relative
        target = stage / relative
        target.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
        os.chmod(target.parent, 0o755)
        descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        try:
            with source.open("rb") as source_handle, os.fdopen(descriptor, "wb", closefd=True) as target_handle:
                shutil.copyfileobj(source_handle, target_handle)
                target_handle.flush()
                os.fsync(target_handle.fileno())
        except BaseException:
            try:
                os.close(descriptor)
            except OSError:
                pass
            raise
        expected_row = expected[str(LIVE_RESOURCE / relative)]
        if sha256_file(target) != expected_row["source_sha256"] or stat.S_IMODE(target.stat().st_mode) != 0o644:
            raise ExecutorError("STAGE_RESOURCE_MISMATCH")
    observed = sorted(path.relative_to(stage).as_posix() for path in stage.rglob("*") if path.is_file())
    if observed != sorted(RESOURCE_FILES):
        raise ExecutorError("STAGE_RESOURCE_SET_MISMATCH")
    for directory in sorted((path for path in stage.rglob("*") if path.is_dir()), key=lambda item: len(item.parts), reverse=True):
        fsync_dir(directory)
    fsync_dir(stage)


def create_stage_toml(expected_hash: str) -> Path:
    descriptor, raw = tempfile.mkstemp(prefix=".paishu-fde-agent.toml.a2-stage-", dir=LIVE_ROOT)
    stage = Path(raw)
    try:
        os.fchmod(descriptor, 0o644)
        with PORTABLE_TOML.open("rb") as source_handle, os.fdopen(descriptor, "wb", closefd=True) as target_handle:
            shutil.copyfileobj(source_handle, target_handle)
            target_handle.flush()
            os.fsync(target_handle.fileno())
    except BaseException:
        try:
            os.close(descriptor)
        except OSError:
            pass
        stage.unlink(missing_ok=True)
        raise
    if sha256_file(stage) != expected_hash or stat.S_IMODE(stage.stat().st_mode) != 0o644:
        stage.unlink(missing_ok=True)
        raise ExecutorError("STAGE_TOML_MISMATCH")
    return stage


def rename_exclusive(source: Path, target: Path) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    function = getattr(libc, "renameatx_np", None)
    if function is None:
        raise ExecutorError("RENAME_EXCL_UNAVAILABLE")
    function.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    function.restype = ctypes.c_int
    result = function(
        AT_FDCWD,
        os.fsencode(source),
        AT_FDCWD,
        os.fsencode(target),
        RENAME_EXCL,
    )
    if result != 0:
        observed_errno = ctypes.get_errno()
        if observed_errno in {errno.EEXIST, errno.ENOTEMPTY}:
            raise ExecutorError("TARGET_CREATE_COLLISION")
        raise ExecutorError(f"RENAME_EXCL_FAILED_{observed_errno}")


def write_failure_receipt(error_code: str, *, resource_published: bool, toml_published: bool) -> None:
    if RECEIPT.exists():
        return
    value = {
        "schema_version": RECEIPT_SCHEMA,
        "outcome": "FAILED",
        "error_code": error_code,
        "queue_id": QUEUE_ID,
        "queue_revision": EXPECTED_CLAIMED_REVISION,
        "task_id": TASK_ID,
        "resource_directory_published": resource_published,
        "toml_published": toml_published,
        "published_target_delete_attempted": False,
        "overwrite_attempted": False,
        "current_written": False,
        "memory_written": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    try:
        write_new(RECEIPT, value)
    except (OSError, ExecutorError):
        pass


def apply() -> dict[str, Any]:
    engine, queue, preclaim_value, rows = validate_preclaim_current(
        status="RUNNING", revision=EXPECTED_CLAIMED_REVISION
    )
    record = queue["tasks"][TASK_ID]
    lease = record.get("lease")
    events = queue.get("events")
    if (
        not isinstance(lease, dict)
        or lease.get("worker") != "fde-live-host"
        or not isinstance(events, list)
        or not events
        or events[-1].get("event") != "TASK_CLAIMED"
        or events[-1].get("task_id") != TASK_ID
    ):
        raise ExecutorError("CLAIM_BINDING_INVALID")
    expiry = dt.datetime.fromisoformat(str(lease.get("expires_at")))
    if expiry <= dt.datetime.now(dt.timezone.utc):
        raise ExecutorError("LEASE_EXPIRED")
    expected = {row["target_realpath"]: row for row in rows}
    stage_resource: Path | None = None
    stage_toml: Path | None = None
    resource_published = False
    toml_published = False
    try:
        stage_resource = mkdir_stage()
        create_stage_tree(stage_resource, expected)
        stage_toml = create_stage_toml(expected[str(LIVE_TOML)]["source_sha256"])
        # Last no-write recheck before the two create-only publishes.
        for _, target in expected_target_sources():
            if target.exists() or target.is_symlink():
                raise ExecutorError("TARGET_PREPUBLISH_DRIFT")
        rename_exclusive(stage_resource, LIVE_RESOURCE)
        stage_resource = None
        resource_published = True
        fsync_dir(LIVE_ROOT)
        try:
            os.link(stage_toml, LIVE_TOML, follow_symlinks=False)
        except FileExistsError as exc:
            raise ExecutorError("TARGET_CREATE_COLLISION") from exc
        toml_published = True
        fsync_dir(LIVE_ROOT)
        stage_toml.unlink(missing_ok=True)
        stage_toml = None
        post_rows = []
        for source, target in expected_target_sources():
            observed = sha256_path(target)
            source_hash = expected[str(target)]["source_sha256"]
            if observed != source_hash or stat.S_IMODE(target.stat(follow_symlinks=False).st_mode) != 0o644:
                raise ExecutorError("TARGET_POSTWRITE_MISMATCH")
            post_rows.append(
                {
                    "target_realpath": str(target),
                    "source_sha256": source_hash,
                    "pre_sha256": "missing",
                    "post_sha256": observed,
                    "post_mode": 0o644,
                }
            )
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "outcome": "SUCCEEDED",
            "queue_id": QUEUE_ID,
            "queue_revision": EXPECTED_CLAIMED_REVISION,
            "task_id": TASK_ID,
            "worker": lease["worker"],
            "lease_token_sha256": sha256_bytes(str(lease["token"]).encode("utf-8")),
            "preclaim_sha256": sha256_file(PRECLAIM),
            "platform_permission_external": True,
            "platform_permission_basis": "codex-host-require-escalated-exact-executor",
            "target_count": len(post_rows),
            "targets": post_rows,
            "resource_directory_published": True,
            "toml_published": True,
            "published_target_delete_attempted": False,
            "overwrite_attempted": False,
            "scope": {"portable": False, "live": True, "current": False, "memory": False, "delete": False},
            "runtime_mutation": True,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        write_new(RECEIPT, receipt)
        result = {
            "schema_version": RESULT_SCHEMA,
            "task_id": TASK_ID,
            "outcome": "SUCCEEDED",
            "redacted_summary": "Created the exact 12 approved FDE Live files from Canonical Portable with no overwrite, no published-target deletion, and verified byte parity.",
            "evidence_refs": [
                f"fde-a2-receipt:{RECEIPT}",
                f"fde-a2-receipt-sha256:{sha256_file(RECEIPT)}",
            ],
            "verification_evidence": ["12-target-post-hash-match", "create-only-directory-and-toml-publish"],
            "runtime_mutation": True,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        engine.validate_result(result, TASK_ID, record)
        write_new(RESULT, result)
        return {
            "ok": True,
            "queue_id": QUEUE_ID,
            "task_id": TASK_ID,
            "target_count": len(post_rows),
            "receipt": str(RECEIPT),
            "result": str(RESULT),
        }
    except BaseException as exc:
        code = str(exc) if isinstance(exc, ExecutorError) else "FDE_A2_APPLY_FAILED"
        write_failure_receipt(
            code,
            resource_published=resource_published,
            toml_published=toml_published,
        )
        raise ExecutorError(code) from exc
    finally:
        # Transaction staging is not a published target. Published Live targets
        # are deliberately retained on failure under the frozen no-delete scope.
        if stage_resource is not None and stage_resource.parent == LIVE_ROOT and stage_resource.name.startswith(".paishu-fde-agent.a2-stage-"):
            shutil.rmtree(stage_resource, ignore_errors=True)
        if stage_toml is not None and stage_toml.parent == LIVE_ROOT and stage_toml.name.startswith(".paishu-fde-agent.toml.a2-stage-"):
            stage_toml.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("preclaim", "permission-check", "apply"))
    args = parser.parse_args()
    if args.command == "preclaim":
        value = preclaim()
        print(json.dumps({"ok": True, "queue_revision": value["queue_revision"], "target_count": len(value["targets"]), "preclaim": str(PRECLAIM)}, sort_keys=True))
        return 0
    if args.command == "permission-check":
        print(json.dumps(permission_check(), sort_keys=True))
        return 0
    print(json.dumps(apply(), sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ExecutorError as exc:
        print(json.dumps({"ok": False, "error_code": str(exc)}, sort_keys=True))
        raise SystemExit(1)
