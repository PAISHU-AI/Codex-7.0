#!/usr/bin/env python3
"""Fail-closed exact A3 executor for the frozen G02/G12 bundle.

The executor is intentionally outside ``task_queue.py``.  It never approves,
claims, completes, cancels, supersedes, or otherwise edits a Queue.  The Host
must obtain real workspace-write permission before claim and invocation; no
workspace JSON file can grant or emulate that platform permission.

Each execution applies one immutable approved phase slice, including its ordered
target set.  Each target is published atomically and receives its own durable
receipt.  Existing targets keep mode-0600 preimages in a mode-0700 batch
transaction directory so an inactive claim can compensate them exactly.
Create-only targets use atomic no-overwrite hard-link publish and fail closed
for manual recovery if a lost claim leaves one published.  A strict batch
receipt can be replayed into a Queue result without repeating a target write.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import stat
import sys
import tempfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any


QUEUE_SCHEMA = "paishu-ceo-agent/control-plane-queue-v1"
MANIFEST_SCHEMA = "paishu-ceo-agent/a3-candidate-manifest-v1"
APPROVAL_SCHEMA = "paishu-ceo-agent/task-approval-v1"
PRECLAIM_SCHEMA = "paishu-ceo-agent/a3-exact-preclaim-v1"
AUTHORIZATION_SCHEMA = "paishu-ceo-agent/a3-exact-execution-authorization-v1"
JOURNAL_SCHEMA = "paishu-ceo-agent/a3-exact-execution-journal-v1"
TARGET_RECEIPT_SCHEMA = "paishu-ceo-agent/a3-exact-target-receipt-v1"
RECEIPT_SCHEMA = "paishu-ceo-agent/a3-exact-execution-receipt-v2"
JOURNAL_SCHEMA = "paishu-ceo-agent/a3-exact-execution-journal-v2"
RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"

ALLOWED_FINDINGS = {
    "G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT",
    "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED",
    "G09-PROJECT-EVIDENCE-HASH-DRIFT",
    "G12-CLEANER-P0-P4-SCHEMA-MIGRATION",
}
MANIFEST_FINDINGS = ALLOWED_FINDINGS
PLATFORM_PERMISSION_BASIS = "codex-host-workspace-write-tool-context"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,127}$")
ALLOWED_FILE_MODES = {0o600, 0o640, 0o644, 0o700, 0o750, 0o755}

SCOPE = {
    "project_and_portable_source_targets_only": True,
    "project_memory": True,
    "global_memory": False,
    "queue": False,
    "live": False,
    "current": False,
    "cleanup": False,
    "platform_permission_external": True,
}

MANIFEST_FIELDS = {
    "schema_version",
    "queue_id",
    "run_id",
    "audit_id",
    "artifact_set_sha256",
    "finding_snapshot_sha256",
    "candidate_root",
    "target_count",
    "targets",
    "mutation_authority",
    "portable_apply_performed",
    "live_sync_performed",
    "current_rebuild_performed",
    "sensitive_data_included",
    "raw_session_content_included",
}
TARGET_FIELDS = {
    "finding_id",
    "relative_target",
    "target_realpath",
    "pre_sha256",
    "candidate_sha256",
    "action_class",
}
PRECLAIM_FIELDS = {
    "schema_version",
    "creator",
    "rationale",
    "issued_at",
    "expires_at",
    "queue_schema_version",
    "queue_id",
    "queue_path",
    "preclaim_queue_sha256",
    "preclaim_queue_revision",
    "run_id",
    "task_id",
    "finding_id",
    "slice_id",
    "phase",
    "manifest_path",
    "manifest_sha256",
    "candidate_root",
    "executor_sha256",
    "engine_path",
    "engine_sha256",
    "approval_path",
    "approval_sha256",
    "approval_payload_sha256",
    "phase_slice_bindings_digest",
    "target_realpaths",
    "target_modes",
    "target_subset_sha256",
    "scope",
    "mutation_authority",
    "platform_permission_required",
    "sensitive_data_included",
    "raw_session_content_included",
}
AUTHORIZATION_FIELDS = {
    "schema_version",
    "decision",
    "authorizer",
    "rationale",
    "issued_at",
    "expires_at",
    "queue_schema_version",
    "queue_id",
    "queue_path",
    "queue_sha256",
    "queue_revision",
    "preclaim_queue_sha256",
    "preclaim_queue_revision",
    "run_id",
    "task_id",
    "finding_id",
    "slice_id",
    "phase",
    "worker",
    "lease_token_sha256",
    "lease_expires_at",
    "manifest_path",
    "manifest_sha256",
    "candidate_root",
    "executor_sha256",
    "engine_path",
    "engine_sha256",
    "approval_path",
    "approval_sha256",
    "approval_payload_sha256",
    "preclaim_path",
    "preclaim_sha256",
    "platform_permission_external",
    "platform_permission_basis",
    "phase_slice_bindings_digest",
    "target_realpaths",
    "target_modes",
    "target_subset_sha256",
    "scope",
    "mutation_authority",
    "sensitive_data_included",
    "raw_session_content_included",
}
JOURNAL_FIELDS = {
    "schema_version",
    "state",
    "created_at",
    "queue_id",
    "queue_revision",
    "queue_sha256",
    "task_id",
    "finding_id",
    "slice_id",
    "worker",
    "lease_token_sha256",
    "manifest_sha256",
    "executor_sha256",
    "engine_sha256",
    "approval_sha256",
    "preclaim_sha256",
    "authorization_sha256",
    "target_subset_sha256",
    "receipt_path",
    "targets",
    "preimages",
    "platform_permission_external",
    "platform_permission_basis",
    "sensitive_data_included",
    "raw_session_content_included",
}
TARGET_RECEIPT_FIELDS = {
    "schema_version",
    "outcome",
    "completed_at",
    "queue_id",
    "queue_revision",
    "queue_sha256",
    "task_id",
    "finding_id",
    "slice_id",
    "worker",
    "lease_token_sha256",
    "lease_expires_at",
    "manifest_sha256",
    "executor_sha256",
    "engine_sha256",
    "approval_sha256",
    "preclaim_sha256",
    "authorization_sha256",
    "target_subset_sha256",
    "target_count",
    "targets",
    "platform_permission_external",
    "platform_permission_basis",
    "runtime_mutation",
    "journal_recovery_required",
    "scope",
    "redacted_summary",
    "sensitive_data_included",
    "raw_session_content_included",
    "receipt_body_sha256",
}
BATCH_RECEIPT_FIELDS = TARGET_RECEIPT_FIELDS | {"target_receipts"}
RECEIPT_TARGET_FIELDS = {
    "relative_target",
    "target_realpath",
    "pre_sha256",
    "post_sha256",
    "pre_mode",
    "post_mode",
}
JOURNAL_TARGET_FIELDS = RECEIPT_TARGET_FIELDS
PREIMAGE_FIELDS = {"present", "path", "sha256", "mode"}
BATCH_PREIMAGE_FIELDS = PREIMAGE_FIELDS | {"target_realpath"}
TARGET_RECEIPT_REF_FIELDS = {"target_realpath", "receipt_path", "receipt_sha256"}

SENSITIVE_CONTENT_PATTERNS = (
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(rb"AKIA[0-9A-Z]{16}"),
    re.compile(
        rb"(?:ghp_|github_pat_)[A-Za-z0-9_-]{20,}"
        rb"|sk-(?:proj-)?[A-Za-z0-9]{20,}"
    ),
    re.compile(
        rb"(?i)(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)"
        rb"\s*[:=]\s*[\"']?[A-Za-z0-9/+_.-]{16,}"
    ),
)


class ExecutorError(RuntimeError):
    """Stable redacted failure suitable for CLI output and Queue evidence."""

    def __init__(self, code: str):
        if re.fullmatch(r"[A-Z0-9_]{3,96}", code) is None:
            code = "INTERNAL_ERROR"
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Layout:
    project_root: Path
    bundle_root: Path
    queue_root: Path
    engine_path: Path
    executor_path: Path


@dataclass(frozen=True)
class TargetPlan:
    finding_id: str
    relative_target: str
    target_realpath: str
    pre_sha256: str
    candidate_sha256: str
    pre_mode: int | None
    candidate_mode: int
    source_path: Path
    target_path: Path


@dataclass(frozen=True)
class ExecutionPlan:
    layout: Layout
    queue_path: Path
    manifest_path: Path
    approval_path: Path
    preclaim_path: Path
    authorization_path: Path
    queue: dict[str, Any]
    manifest: dict[str, Any]
    approval: dict[str, Any]
    preclaim: dict[str, Any]
    authorization: dict[str, Any]
    task_id: str
    finding_id: str
    slice_id: str
    worker: str
    lease_token_sha256: str
    lease_expires_at: dt.datetime
    target_subset_sha256: str
    manifest_sha256: str
    approval_sha256: str
    preclaim_sha256: str
    authorization_sha256: str
    rows: tuple[dict[str, Any], ...]
    targets: tuple[TargetPlan, ...]
    target: TargetPlan


@dataclass(frozen=True)
class PreclaimPlan:
    queue_id: str
    queue_revision: int
    task_id: str
    finding_id: str
    slice_id: str
    target_subset_sha256: str
    target_count: int
    preclaim_sha256: str


@dataclass(frozen=True)
class SliceSnapshot:
    queue: dict[str, Any]
    queue_data: bytes
    manifest: dict[str, Any]
    manifest_data: bytes
    approval: dict[str, Any]
    approval_data: bytes
    binding: dict[str, Any]
    rows: tuple[dict[str, Any], ...]
    targets: tuple[TargetPlan, ...]


QueueLoader = Callable[[Layout, Path], dict[str, Any]]


def production_layout() -> Layout:
    executor = Path(__file__).absolute()
    bundle = executor.parent
    project = bundle.parents[2]
    return Layout(
        project_root=project,
        bundle_root=bundle,
        queue_root=project / "00_RUNTIME_GOVERNANCE/queues",
        engine_path=project
        / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py",
        executor_path=executor,
    )


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def payload_sha256(value: Any) -> str:
    return sha256_bytes(canonical_json(value))


def parse_time(value: Any, code: str) -> dt.datetime:
    if not isinstance(value, str) or not value:
        raise ExecutorError(code)
    try:
        parsed = dt.datetime.fromisoformat(value)
    except ValueError as exc:
        raise ExecutorError(code) from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ExecutorError(code)
    return parsed.astimezone(dt.timezone.utc)


def require_sha(value: Any, code: str, *, missing: bool = False) -> str:
    if missing and value == "missing":
        return value
    if not isinstance(value, str) or SHA256_RE.fullmatch(value) is None:
        raise ExecutorError(code)
    return value


def require_slug(value: Any, code: str) -> str:
    if not isinstance(value, str) or SLUG_RE.fullmatch(value) is None:
        raise ExecutorError(code)
    return value


def require_string(value: Any, code: str) -> str:
    if not isinstance(value, str) or not value or "\x00" in value:
        raise ExecutorError(code)
    return value


def _exact_fields(value: dict[str, Any], expected: set[str], code: str) -> None:
    if set(value) != expected:
        raise ExecutorError(code)


def _ensure_root(root: Path, code: str) -> Path:
    if not root.is_absolute():
        raise ExecutorError(code)
    try:
        info = os.lstat(root)
        resolved = root.resolve(strict=True)
    except OSError as exc:
        raise ExecutorError(code) from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode) or resolved != root:
        raise ExecutorError(code)
    return root


def _relative_parts(relative: str, code: str) -> tuple[str, ...]:
    if not isinstance(relative, str) or not relative or "\x00" in relative:
        raise ExecutorError(code)
    pure = PurePosixPath(relative)
    if (
        pure.is_absolute()
        or not pure.parts
        or any(part in {"", ".", ".."} for part in pure.parts)
        or pure.as_posix() != relative
    ):
        raise ExecutorError(code)
    return pure.parts


def _relative_under(path: Path, root: Path, code: str) -> str:
    if not path.is_absolute():
        raise ExecutorError(code)
    try:
        relative = path.relative_to(root).as_posix()
    except ValueError as exc:
        raise ExecutorError(code) from exc
    _relative_parts(relative, code)
    return relative


def _open_dir_chain(root: Path, parts: Iterable[str], code: str) -> int:
    _ensure_root(root, code)
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    try:
        current = os.open(root, flags | nofollow)
        for part in parts:
            nxt = os.open(part, flags | nofollow, dir_fd=current)
            os.close(current)
            current = nxt
        return current
    except OSError as exc:
        with contextlib.suppress(UnboundLocalError, OSError):
            os.close(current)
        raise ExecutorError(code) from exc


def _read_fd(fd: int, code: str) -> tuple[bytes, os.stat_result]:
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode):
            raise ExecutorError(code)
        os.lseek(fd, 0, os.SEEK_SET)
        chunks: list[bytes] = []
        while True:
            chunk = os.read(fd, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        after = os.fstat(fd)
    except OSError as exc:
        raise ExecutorError(code) from exc
    fingerprint = lambda value: (
        value.st_dev,
        value.st_ino,
        value.st_size,
        value.st_mtime_ns,
        stat.S_IMODE(value.st_mode),
    )
    if fingerprint(before) != fingerprint(after):
        raise ExecutorError("FILE_CHANGED_DURING_READ")
    return b"".join(chunks), before


def _read_relative(root: Path, relative: str, code: str) -> tuple[bytes, os.stat_result]:
    parts = _relative_parts(relative, code)
    parent_fd = _open_dir_chain(root, parts[:-1], code)
    fd: int | None = None
    try:
        fd = os.open(
            parts[-1], os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0), dir_fd=parent_fd
        )
        return _read_fd(fd, code)
    except OSError as exc:
        raise ExecutorError(code) from exc
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent_fd)


def _read_optional_relative(
    root: Path, relative: str, code: str
) -> tuple[bytes | None, os.stat_result | None]:
    parts = _relative_parts(relative, code)
    parent_fd = _open_dir_chain(root, parts[:-1], code)
    fd: int | None = None
    try:
        try:
            fd = os.open(
                parts[-1],
                os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0),
                dir_fd=parent_fd,
            )
        except FileNotFoundError:
            return None, None
        return _read_fd(fd, code)
    except OSError as exc:
        raise ExecutorError(code) from exc
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent_fd)


def secure_read_file(
    path: Path,
    *,
    root: Path,
    code: str,
    require_mode_600: bool = False,
) -> bytes:
    relative = _relative_under(path, root, code)
    data, info = _read_relative(root, relative, code)
    if require_mode_600 and stat.S_IMODE(info.st_mode) != 0o600:
        raise ExecutorError("AUTHORITY_FILE_MODE_INVALID")
    return data


def decode_json(data: bytes, code: str) -> dict[str, Any]:
    try:
        value = json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExecutorError(code) from exc
    if not isinstance(value, dict):
        raise ExecutorError(code)
    return value


G08_FINDING = "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED"
G08_MEMORY_PREFIX = "portable-runtime/.codex/memories/"


def _forbidden_target(relative: str, finding_id: str) -> bool:
    parts = PurePosixPath(relative).parts
    lowered = tuple(part.lower() for part in parts)
    if not parts:
        return True
    if parts[:2] == ("00_RUNTIME_GOVERNANCE", "queues"):
        return True
    if parts[:3] == (
        "00_RUNTIME_GOVERNANCE",
        "remediation",
        "authority-hierarchy-p0-p4-20260721",
    ):
        return True
    if lowered[:3] == ("portable-runtime", ".codex", "memories"):
        # Durable-memory bytes remain outside the generic A3 executor scope.
        # The reviewed G08 lossless-union slice is the one narrow exception:
        # its immutable target binding, candidate manifest, approval, and
        # sensitive-content scan provide the additional evidence required for
        # Portable-first memory promotion.
        return finding_id != G08_FINDING
    if finding_id == G08_FINDING:
        # G08 is not a general Portable write waiver. Its binding may contain
        # only the canonical Portable-memory subtree represented by the
        # reviewed lossless candidate.
        return True
    if any(part.startswith("paishu-codex-current") for part in lowered):
        return True
    if any(
        part in {
            ".env",
            ".ssh",
            ".aws",
            "secrets",
            "credentials",
            "oauth",
            "tokens",
            "browser-profiles",
            "plugin-cache",
            "plugin-caches",
            "execution-receipts",
            "execution-journals",
            "authorizations",
            "approvals",
            "preclaims",
            "archive",
            "archives",
            "backup",
            "backups",
            "trash",
            ".trash",
            "quarantine",
        }
        for part in lowered
    ):
        return True
    if any(part.startswith(".env.") and part != ".env.example" for part in lowered):
        return True
    return False


def _reject_sensitive_content(data: bytes) -> None:
    if any(pattern.search(data) is not None for pattern in SENSITIVE_CONTENT_PATTERNS):
        raise ExecutorError("TARGET_SENSITIVE_CONTENT")


def _validate_layout(layout: Layout) -> None:
    for root, code in (
        (layout.project_root, "PROJECT_ROOT_UNSAFE"),
        (layout.bundle_root, "BUNDLE_ROOT_UNSAFE"),
        (layout.queue_root, "QUEUE_ROOT_UNSAFE"),
    ):
        _ensure_root(root, code)
    if layout.bundle_root.parent.parent.parent != layout.project_root:
        raise ExecutorError("LAYOUT_INVALID")
    if layout.queue_root != layout.project_root / "00_RUNTIME_GOVERNANCE/queues":
        raise ExecutorError("LAYOUT_INVALID")
    expected_engine = (
        layout.project_root
        / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
    )
    if layout.engine_path != expected_engine:
        raise ExecutorError("LAYOUT_INVALID")
    if layout.executor_path != layout.bundle_root / "a3_exact_executor.py":
        raise ExecutorError("LAYOUT_INVALID")


def load_manifest(
    layout: Layout, manifest_path: Path
) -> tuple[dict[str, Any], bytes, dict[str, dict[str, Any]]]:
    data = secure_read_file(
        manifest_path,
        root=layout.bundle_root,
        code="MANIFEST_UNSAFE",
        require_mode_600=True,
    )
    value = decode_json(data, "MANIFEST_JSON_INVALID")
    _exact_fields(value, MANIFEST_FIELDS, "MANIFEST_FIELDS_INVALID")
    if value.get("schema_version") != MANIFEST_SCHEMA:
        raise ExecutorError("MANIFEST_SCHEMA_INVALID")
    if value.get("mutation_authority") is not False:
        raise ExecutorError("MANIFEST_CANNOT_GRANT_AUTHORITY")
    for field in (
        "portable_apply_performed",
        "live_sync_performed",
        "current_rebuild_performed",
        "sensitive_data_included",
        "raw_session_content_included",
    ):
        if value.get(field) is not False:
            raise ExecutorError("MANIFEST_BOUNDARY_INVALID")
    require_string(value.get("queue_id"), "MANIFEST_QUEUE_ID_INVALID")
    require_string(value.get("run_id"), "MANIFEST_RUN_ID_INVALID")
    require_string(value.get("audit_id"), "MANIFEST_AUDIT_ID_INVALID")
    require_sha(value.get("artifact_set_sha256"), "MANIFEST_ARTIFACT_HASH_INVALID")
    require_sha(value.get("finding_snapshot_sha256"), "MANIFEST_FINDING_HASH_INVALID")
    candidate_root = Path(
        require_string(value.get("candidate_root"), "CANDIDATE_ROOT_INVALID")
    )
    _relative_under(candidate_root, layout.bundle_root, "CANDIDATE_ROOT_OUTSIDE_BUNDLE")
    _ensure_root(candidate_root, "CANDIDATE_ROOT_UNSAFE")
    targets = value.get("targets")
    if (
        not isinstance(targets, list)
        or not targets
        or value.get("target_count") != len(targets)
    ):
        raise ExecutorError("MANIFEST_TARGET_COUNT_INVALID")
    indexed: dict[str, dict[str, Any]] = {}
    realpaths: set[str] = set()
    for row in targets:
        if not isinstance(row, dict):
            raise ExecutorError("MANIFEST_TARGET_INVALID")
        _exact_fields(row, TARGET_FIELDS, "MANIFEST_TARGET_FIELDS_INVALID")
        if row.get("finding_id") not in MANIFEST_FINDINGS or row.get("action_class") != "A3":
            raise ExecutorError("MANIFEST_FINDING_INVALID")
        relative = require_string(row.get("relative_target"), "TARGET_RELATIVE_INVALID")
        _relative_parts(relative, "TARGET_RELATIVE_INVALID")
        if _forbidden_target(relative, row["finding_id"]):
            raise ExecutorError("TARGET_SCOPE_FORBIDDEN")
        target_realpath = str(layout.project_root / relative)
        if row.get("target_realpath") != target_realpath:
            raise ExecutorError("TARGET_REALPATH_MISMATCH")
        require_sha(row.get("pre_sha256"), "TARGET_PREHASH_INVALID", missing=True)
        require_sha(row.get("candidate_sha256"), "TARGET_POSTHASH_INVALID")
        if relative in indexed or target_realpath in realpaths:
            raise ExecutorError("TARGET_DUPLICATE")
        indexed[relative] = row
        realpaths.add(target_realpath)
    return value, data, indexed


def _load_queue_with_engine(layout: Layout, queue_path: Path) -> dict[str, Any]:
    spec = importlib.util.spec_from_file_location(
        "a3_bound_queue_engine", layout.engine_path
    )
    if spec is None or spec.loader is None:
        raise ExecutorError("ENGINE_IMPORT_FAILED")
    module = importlib.util.module_from_spec(spec)
    previous = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(module)
        value = module.load_queue(queue_path)
    except BaseException as exc:
        raise ExecutorError("QUEUE_VALIDATION_FAILED") from exc
    finally:
        sys.dont_write_bytecode = previous
    if not isinstance(value, dict):
        raise ExecutorError("QUEUE_VALIDATION_FAILED")
    return value


def _load_queue(
    layout: Layout, queue_path: Path, queue_loader: QueueLoader
) -> tuple[dict[str, Any], bytes]:
    data = secure_read_file(
        queue_path,
        root=layout.queue_root,
        code="QUEUE_UNSAFE",
        require_mode_600=True,
    )
    queue = queue_loader(layout, queue_path)
    if queue.get("schema_version") != QUEUE_SCHEMA:
        raise ExecutorError("QUEUE_SCHEMA_INVALID")
    if queue.get("approval_contract_version") != 2:
        raise ExecutorError("QUEUE_APPROVAL_CONTRACT_INVALID")
    if queue.get("target_mode") != "REMEDIATE":
        raise ExecutorError("QUEUE_STAGE_INVALID")
    if queue.get("project_root") not in {None, str(layout.project_root)}:
        raise ExecutorError("QUEUE_PROJECT_ROOT_MISMATCH")
    return queue, data


def _target_subset_digest(
    rows: Iterable[dict[str, Any]], target_modes: dict[str, dict[str, int | None]]
) -> str:
    normalized = []
    for row in rows:
        modes = target_modes.get(row["target_realpath"])
        if not isinstance(modes, dict):
            raise ExecutorError("TARGET_MODES_INVALID")
        normalized.append(
            {
                "finding_id": row["finding_id"],
                "relative_target": row["relative_target"],
                "target_realpath": row["target_realpath"],
                "pre_sha256": row["pre_sha256"],
                "candidate_sha256": row["candidate_sha256"],
                "action_class": row["action_class"],
                "pre_mode": modes.get("pre_mode"),
                "candidate_mode": modes.get("candidate_mode"),
            }
        )
    return payload_sha256(normalized)


def _candidate_relative(finding_id: str, relative: str) -> str:
    """Map a target to its reviewed candidate-tree location.

    The G08 compiler deliberately stores the candidate at the memory-root
    level, while its immutable A3 target paths are project-relative. Keep that
    one mapping explicit instead of copying the candidate into a second tree.
    """
    if finding_id == G08_FINDING:
        if not relative.startswith(G08_MEMORY_PREFIX):
            raise ExecutorError("G08_TARGET_SCOPE_INVALID")
        candidate_relative = relative.removeprefix(G08_MEMORY_PREFIX)
        _relative_parts(candidate_relative, "G08_TARGET_SCOPE_INVALID")
        return candidate_relative
    return relative


def _source_bytes_and_mode(
    candidate_root: Path, relative: str, finding_id: str
) -> tuple[bytes, int]:
    candidate_relative = _candidate_relative(finding_id, relative)
    data, info = _read_relative(candidate_root, candidate_relative, "SOURCE_UNSAFE")
    mode = stat.S_IMODE(info.st_mode)
    if mode not in ALLOWED_FILE_MODES:
        raise ExecutorError("SOURCE_MODE_INVALID")
    _reject_sensitive_content(data)
    return data, mode


def _source_bytes(candidate_root: Path, relative: str, finding_id: str) -> bytes:
    return _source_bytes_and_mode(candidate_root, relative, finding_id)[0]


def _validate_approval(
    approval: dict[str, Any],
    queue: dict[str, Any],
    record: dict[str, Any],
    binding: dict[str, Any],
    task_id: str,
    engine_sha256: str,
) -> None:
    if approval.get("schema_version") != APPROVAL_SCHEMA:
        raise ExecutorError("APPROVAL_SCHEMA_INVALID")
    if approval.get("task_id") != task_id or approval.get("decision") != "approved":
        raise ExecutorError("APPROVAL_DECISION_INVALID")
    if record.get("approval") != approval:
        raise ExecutorError("APPROVAL_PAYLOAD_MISMATCH")
    require_slug(approval.get("approver"), "APPROVER_INVALID")
    require_string(approval.get("rationale"), "APPROVAL_RATIONALE_INVALID")
    parse_time(approval.get("issued_at"), "APPROVAL_TIME_INVALID")
    if (
        approval.get("queue_id") != queue.get("queue_id")
        or approval.get("catalog_sha256") != queue.get("catalog_sha256")
        or approval.get("target_mode") != "REMEDIATE"
        or approval.get("plan_digest") != queue.get("plan_digest")
        or approval.get("target_bindings_digest")
        != queue.get("target_bindings_digest")
        or approval.get("phase_slice_bindings_digest")
        != queue.get("phase_slice_bindings_digest")
        or approval.get("engine_sha256") != engine_sha256
    ):
        raise ExecutorError("APPROVAL_BINDING_MISMATCH")
    for field in (
        "audit_id",
        "artifact_set_sha256",
        "finding_snapshot_sha256",
        "idempotency_key",
        "parent_finding_id",
        "slice_id",
        "phase",
        "parent_binding_digest",
        "slice_plan_digest",
        "slice_prehash_digest",
        "target_realpaths",
        "current_pre_hashes",
    ):
        if approval.get(field) != binding.get(field):
            raise ExecutorError("APPROVAL_BINDING_MISMATCH")
    if approval.get("sensitive_data_included") is not False or approval.get(
        "raw_session_content_included"
    ) is not False:
        raise ExecutorError("APPROVAL_PRIVACY_INVALID")


def _target_modes_from_state(
    layout: Layout, row: dict[str, Any], candidate_root: Path
) -> tuple[dict[str, dict[str, int | None]], TargetPlan]:
    relative = row["relative_target"]
    source, source_mode = _source_bytes_and_mode(
        candidate_root, relative, row["finding_id"]
    )
    if sha256_bytes(source) != row["candidate_sha256"]:
        raise ExecutorError("SOURCE_HASH_DRIFT")
    current, info = _read_optional_relative(layout.project_root, relative, "TARGET_UNSAFE")
    current_sha = "missing" if current is None else sha256_bytes(current)
    if current_sha != row["pre_sha256"]:
        raise ExecutorError("TARGET_PREHASH_DRIFT")
    if current is not None:
        _reject_sensitive_content(current)
    pre_mode = None if info is None else stat.S_IMODE(info.st_mode)
    if pre_mode is not None and pre_mode not in ALLOWED_FILE_MODES:
        raise ExecutorError("TARGET_MODE_INVALID")
    candidate_mode = source_mode if pre_mode is None else pre_mode
    modes: dict[str, dict[str, int | None]] = {
        row["target_realpath"]: {
            "pre_mode": pre_mode,
            "candidate_mode": candidate_mode,
        }
    }
    target = TargetPlan(
        finding_id=row["finding_id"],
        relative_target=relative,
        target_realpath=row["target_realpath"],
        pre_sha256=row["pre_sha256"],
        candidate_sha256=row["candidate_sha256"],
        pre_mode=pre_mode,
        candidate_mode=candidate_mode,
        source_path=candidate_root / _candidate_relative(row["finding_id"], relative),
        target_path=layout.project_root / relative,
    )
    return modes, target


def _validate_modes(
    value: Any, rows: Iterable[dict[str, Any]], *, code: str
) -> dict[str, dict[str, int | None]]:
    rows = tuple(rows)
    expected = {row["target_realpath"] for row in rows}
    if not isinstance(value, dict) or set(value) != expected:
        raise ExecutorError(code)
    for row in rows:
        mode_row = value.get(row["target_realpath"])
        if not isinstance(mode_row, dict) or set(mode_row) != {"pre_mode", "candidate_mode"}:
            raise ExecutorError(code)
        pre_mode = mode_row.get("pre_mode")
        candidate_mode = mode_row.get("candidate_mode")
        if pre_mode is not None and (
            isinstance(pre_mode, bool)
            or not isinstance(pre_mode, int)
            or pre_mode not in ALLOWED_FILE_MODES
        ):
            raise ExecutorError(code)
        if (
            isinstance(candidate_mode, bool)
            or not isinstance(candidate_mode, int)
            or candidate_mode not in ALLOWED_FILE_MODES
        ):
            raise ExecutorError(code)
        if row["pre_sha256"] == "missing":
            if pre_mode is not None:
                raise ExecutorError(code)
        elif pre_mode is None or candidate_mode != pre_mode:
            raise ExecutorError("MODE_CHANGE_NOT_ALLOWED")
    return value


def _slice_snapshot(
    *,
    layout: Layout,
    queue_path: Path,
    manifest_path: Path,
    approval_path: Path,
    expected_status: str,
    queue_loader: QueueLoader,
    bound_modes: dict[str, dict[str, int | None]] | None = None,
    allow_post: bool = False,
) -> SliceSnapshot:
    _validate_layout(layout)
    queue, queue_data = _load_queue(layout, queue_path, queue_loader)
    manifest, manifest_data, indexed = load_manifest(layout, manifest_path)
    approval_data = secure_read_file(
        approval_path,
        root=layout.bundle_root,
        code="APPROVAL_UNSAFE",
        require_mode_600=True,
    )
    approval = decode_json(approval_data, "APPROVAL_JSON_INVALID")
    task_id = require_string(approval.get("task_id"), "APPROVAL_TASK_INVALID")
    record = queue.get("tasks", {}).get(task_id)
    if not isinstance(record, dict) or record.get("status") != expected_status:
        raise ExecutorError(
            "TASK_NOT_CLAIMED"
            if expected_status == "RUNNING"
            else "TASK_NOT_READY_FOR_PRECLAIM"
        )
    definition = record.get("definition")
    binding = definition.get("phase_slice_binding") if isinstance(definition, dict) else None
    if (
        not isinstance(definition, dict)
        or definition.get("kind") != "finding-remediation-slice"
        or definition.get("action_class") != "A3"
        or definition.get("stage") != "REMEDIATE"
        or definition.get("handler") is not None
        or not isinstance(binding, dict)
        or binding.get("parent_finding_id") not in ALLOWED_FINDINGS
        or binding.get("phase") != "A3"
    ):
        raise ExecutorError("TASK_IS_NOT_EXTERNAL_A3_SLICE")
    target_realpaths = binding.get("target_realpaths")
    prehashes = binding.get("current_pre_hashes")
    if (
        not isinstance(target_realpaths, list)
        or not target_realpaths
        or len(set(target_realpaths)) != len(target_realpaths)
        or not isinstance(prehashes, dict)
        or set(prehashes) != set(target_realpaths)
    ):
        raise ExecutorError("A3_SLICE_TARGET_SET_INVALID")
    rows: list[dict[str, Any]] = []
    for target_realpath in target_realpaths:
        relative = _relative_under(
            Path(target_realpath), layout.project_root, "TARGET_OUTSIDE_PROJECT"
        )
        row = indexed.get(relative)
        if (
            not isinstance(row, dict)
            or row.get("target_realpath") != target_realpath
            or row.get("finding_id") != binding.get("parent_finding_id")
            or row.get("pre_sha256") != prehashes.get(target_realpath)
        ):
            raise ExecutorError("TARGET_NOT_IN_MANIFEST_SLICE")
        if _forbidden_target(relative, row["finding_id"]):
            raise ExecutorError("TARGET_SCOPE_FORBIDDEN")
        rows.append(row)
    if (
        manifest.get("queue_id") != queue.get("queue_id")
        or manifest.get("run_id") != queue.get("run_id")
    ):
        raise ExecutorError("MANIFEST_QUEUE_BINDING_MISMATCH")
    engine_data = secure_read_file(
        layout.engine_path, root=layout.project_root, code="ENGINE_UNSAFE"
    )
    _validate_approval(
        approval,
        queue,
        record,
        binding,
        task_id,
        sha256_bytes(engine_data),
    )
    candidate_root = Path(manifest["candidate_root"])
    targets: list[TargetPlan] = []
    if bound_modes is None:
        modes: dict[str, dict[str, int | None]] = {}
        for row in rows:
            target_modes, target = _target_modes_from_state(layout, row, candidate_root)
            modes.update(target_modes)
            targets.append(target)
    else:
        modes = _validate_modes(bound_modes, rows, code="TARGET_MODES_INVALID")
        for row in rows:
            relative = row["relative_target"]
            mode_row = modes[row["target_realpath"]]
            pre_mode = mode_row["pre_mode"]
            candidate_mode = mode_row["candidate_mode"]
            source, _ = _source_bytes_and_mode(
                candidate_root, relative, row["finding_id"]
            )
            if sha256_bytes(source) != row["candidate_sha256"]:
                raise ExecutorError("SOURCE_HASH_DRIFT")
            current, info = _read_optional_relative(
                layout.project_root, relative, "TARGET_UNSAFE"
            )
            current_sha = "missing" if current is None else sha256_bytes(current)
            current_mode = None if info is None else stat.S_IMODE(info.st_mode)
            allowed_states = {(row["pre_sha256"], pre_mode)}
            if allow_post:
                allowed_states.add((row["candidate_sha256"], candidate_mode))
            if (current_sha, current_mode) not in allowed_states:
                raise ExecutorError("TARGET_STATE_DRIFT")
            if current is not None:
                _reject_sensitive_content(current)
            targets.append(
                TargetPlan(
                    finding_id=row["finding_id"],
                    relative_target=relative,
                    target_realpath=row["target_realpath"],
                    pre_sha256=row["pre_sha256"],
                    candidate_sha256=row["candidate_sha256"],
                    pre_mode=pre_mode,
                    candidate_mode=candidate_mode,
                    source_path=candidate_root / _candidate_relative(
                        row["finding_id"], relative
                    ),
                    target_path=layout.project_root / relative,
                )
            )
    if _target_subset_digest(rows, modes) == "":  # pragma: no cover
        raise ExecutorError("TARGET_SUBSET_INVALID")
    return SliceSnapshot(
        queue=queue,
        queue_data=queue_data,
        manifest=manifest,
        manifest_data=manifest_data,
        approval=approval,
        approval_data=approval_data,
        binding=binding,
        rows=tuple(rows),
        targets=tuple(targets),
    )


def _load_preclaim(
    layout: Layout, preclaim_path: Path
) -> tuple[dict[str, Any], bytes]:
    data = secure_read_file(
        preclaim_path,
        root=layout.bundle_root,
        code="PRECLAIM_UNSAFE",
        require_mode_600=True,
    )
    value = decode_json(data, "PRECLAIM_JSON_INVALID")
    _exact_fields(value, PRECLAIM_FIELDS, "PRECLAIM_FIELDS_INVALID")
    if value.get("schema_version") != PRECLAIM_SCHEMA:
        raise ExecutorError("PRECLAIM_SCHEMA_INVALID")
    require_slug(value.get("creator"), "PRECLAIM_CREATOR_INVALID")
    require_string(value.get("rationale"), "PRECLAIM_RATIONALE_INVALID")
    if (
        value.get("scope") != SCOPE
        or value.get("mutation_authority") is not False
        or value.get("platform_permission_required") is not True
        or value.get("sensitive_data_included") is not False
        or value.get("raw_session_content_included") is not False
    ):
        raise ExecutorError("PRECLAIM_BOUNDARY_INVALID")
    parse_time(value.get("issued_at"), "PRECLAIM_TIME_INVALID")
    parse_time(value.get("expires_at"), "PRECLAIM_TIME_INVALID")
    return value, data


def _preclaim_bindings(
    *,
    layout: Layout,
    snapshot: SliceSnapshot,
    queue_path: Path,
    manifest_path: Path,
    approval_path: Path,
    target_modes: dict[str, dict[str, int | None]],
) -> dict[str, Any]:
    executor_data = secure_read_file(
        layout.executor_path, root=layout.bundle_root, code="EXECUTOR_UNSAFE"
    )
    engine_data = secure_read_file(
        layout.engine_path, root=layout.project_root, code="ENGINE_UNSAFE"
    )
    return {
        "queue_schema_version": QUEUE_SCHEMA,
        "queue_id": snapshot.queue["queue_id"],
        "queue_path": str(queue_path),
        "preclaim_queue_sha256": sha256_bytes(snapshot.queue_data),
        "preclaim_queue_revision": snapshot.queue["revision"],
        "run_id": snapshot.queue["run_id"],
        "task_id": snapshot.approval["task_id"],
        "finding_id": snapshot.binding["parent_finding_id"],
        "slice_id": snapshot.binding["slice_id"],
        "phase": "A3",
        "manifest_path": str(manifest_path),
        "manifest_sha256": sha256_bytes(snapshot.manifest_data),
        "candidate_root": snapshot.manifest["candidate_root"],
        "executor_sha256": sha256_bytes(executor_data),
        "engine_path": str(layout.engine_path),
        "engine_sha256": sha256_bytes(engine_data),
        "approval_path": str(approval_path),
        "approval_sha256": sha256_bytes(snapshot.approval_data),
        "approval_payload_sha256": payload_sha256(snapshot.approval),
        "phase_slice_bindings_digest": snapshot.queue[
            "phase_slice_bindings_digest"
        ],
        "target_realpaths": snapshot.binding["target_realpaths"],
        "target_modes": target_modes,
        "target_subset_sha256": _target_subset_digest(snapshot.rows, target_modes),
    }


def preclaim_payload(
    *,
    layout: Layout,
    queue_path: Path,
    manifest_path: Path,
    approval_path: Path,
    creator: str,
    rationale: str,
    ttl_seconds: int,
    queue_loader: QueueLoader = _load_queue_with_engine,
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    require_slug(creator, "PRECLAIM_CREATOR_INVALID")
    require_string(rationale, "PRECLAIM_RATIONALE_INVALID")
    if not isinstance(ttl_seconds, int) or isinstance(ttl_seconds, bool) or not 30 <= ttl_seconds <= 1800:
        raise ExecutorError("PRECLAIM_TTL_INVALID")
    snapshot = _slice_snapshot(
        layout=layout,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        expected_status="READY",
        queue_loader=queue_loader,
    )
    target_modes = {
        target.target_realpath: {
            "pre_mode": target.pre_mode,
            "candidate_mode": target.candidate_mode,
        }
        for target in snapshot.targets
    }
    issued = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    return {
        "schema_version": PRECLAIM_SCHEMA,
        "creator": creator,
        "rationale": rationale,
        "issued_at": issued.isoformat(),
        "expires_at": (issued + dt.timedelta(seconds=ttl_seconds)).isoformat(),
        **_preclaim_bindings(
            layout=layout,
            snapshot=snapshot,
            queue_path=queue_path,
            manifest_path=manifest_path,
            approval_path=approval_path,
            target_modes=target_modes,
        ),
        "scope": SCOPE,
        "mutation_authority": False,
        "platform_permission_required": True,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def validate_preclaim(
    *,
    layout: Layout,
    queue_path: Path,
    manifest_path: Path,
    approval_path: Path,
    preclaim_path: Path,
    queue_loader: QueueLoader = _load_queue_with_engine,
    now: dt.datetime | None = None,
) -> PreclaimPlan:
    preclaim, preclaim_data = _load_preclaim(layout, preclaim_path)
    snapshot = _slice_snapshot(
        layout=layout,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        expected_status="READY",
        queue_loader=queue_loader,
    )
    target_modes = {
        target.target_realpath: {
            "pre_mode": target.pre_mode,
            "candidate_mode": target.candidate_mode,
        }
        for target in snapshot.targets
    }
    expected = _preclaim_bindings(
        layout=layout,
        snapshot=snapshot,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        target_modes=target_modes,
    )
    for field, bound in expected.items():
        if preclaim.get(field) != bound:
            raise ExecutorError("PRECLAIM_BINDING_MISMATCH")
    issued = parse_time(preclaim["issued_at"], "PRECLAIM_TIME_INVALID")
    expires = parse_time(preclaim["expires_at"], "PRECLAIM_TIME_INVALID")
    current = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    if issued >= expires or current < issued or current >= expires:
        raise ExecutorError("PRECLAIM_EXPIRED")
    return PreclaimPlan(
        queue_id=snapshot.queue["queue_id"],
        queue_revision=snapshot.queue["revision"],
        task_id=snapshot.approval["task_id"],
        finding_id=snapshot.binding["parent_finding_id"],
        slice_id=snapshot.binding["slice_id"],
        target_subset_sha256=expected["target_subset_sha256"],
        target_count=len(snapshot.targets),
        preclaim_sha256=sha256_bytes(preclaim_data),
    )


def _validate_claim_transition(
    queue: dict[str, Any], preclaim: dict[str, Any], task_id: str
) -> None:
    revision = preclaim.get("preclaim_queue_revision")
    if (
        isinstance(revision, bool)
        or not isinstance(revision, int)
        or queue.get("revision") != revision + 1
    ):
        raise ExecutorError("CLAIM_REVISION_TRANSITION_INVALID")
    events = queue.get("events")
    if (
        not isinstance(events, list)
        or not events
        or not isinstance(events[-1], dict)
        or events[-1].get("event") != "TASK_CLAIMED"
        or events[-1].get("task_id") != task_id
    ):
        raise ExecutorError("CLAIM_EVENT_MISMATCH")


def authorization_payload(
    *,
    layout: Layout,
    queue_path: Path,
    manifest_path: Path,
    approval_path: Path,
    preclaim_path: Path,
    authorizer: str,
    rationale: str,
    ttl_seconds: int,
    queue_loader: QueueLoader = _load_queue_with_engine,
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    require_slug(authorizer, "AUTHORIZER_INVALID")
    require_string(rationale, "AUTHORIZATION_RATIONALE_INVALID")
    if not isinstance(ttl_seconds, int) or isinstance(ttl_seconds, bool) or not 30 <= ttl_seconds <= 1800:
        raise ExecutorError("AUTHORIZATION_TTL_INVALID")
    preclaim, preclaim_data = _load_preclaim(layout, preclaim_path)
    target_modes = preclaim.get("target_modes")
    if not isinstance(target_modes, dict):
        raise ExecutorError("TARGET_MODES_INVALID")
    snapshot = _slice_snapshot(
        layout=layout,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        expected_status="RUNNING",
        queue_loader=queue_loader,
        bound_modes=target_modes,
    )
    _validate_claim_transition(snapshot.queue, preclaim, snapshot.approval["task_id"])
    preclaim_modes = _validate_modes(target_modes, snapshot.rows, code="TARGET_MODES_INVALID")
    expected_preclaim = _preclaim_bindings(
        layout=layout,
        snapshot=snapshot,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        target_modes=preclaim_modes,
    )
    expected_preclaim["preclaim_queue_sha256"] = preclaim.get("preclaim_queue_sha256")
    expected_preclaim["preclaim_queue_revision"] = preclaim.get("preclaim_queue_revision")
    for field, bound in expected_preclaim.items():
        if preclaim.get(field) != bound:
            raise ExecutorError("PRECLAIM_BINDING_MISMATCH")
    lease = snapshot.queue["tasks"][snapshot.approval["task_id"]].get("lease")
    if not isinstance(lease, dict):
        raise ExecutorError("TASK_LEASE_INVALID")
    worker = require_slug(lease.get("worker"), "TASK_LEASE_INVALID")
    lease_token_sha = sha256_bytes(
        require_string(lease.get("token"), "TASK_LEASE_INVALID").encode("utf-8")
    )
    lease_expires = parse_time(lease.get("expires_at"), "TASK_LEASE_INVALID")
    current = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    pre_issued = parse_time(preclaim["issued_at"], "PRECLAIM_TIME_INVALID")
    pre_expires = parse_time(preclaim["expires_at"], "PRECLAIM_TIME_INVALID")
    if current < pre_issued or current >= pre_expires or current >= lease_expires:
        raise ExecutorError("AUTHORITY_EXPIRED")
    expires = current + dt.timedelta(seconds=ttl_seconds)
    if expires > pre_expires or expires > lease_expires:
        raise ExecutorError("AUTHORIZATION_EXCEEDS_LEASE")
    executor_data = secure_read_file(
        layout.executor_path, root=layout.bundle_root, code="EXECUTOR_UNSAFE"
    )
    engine_data = secure_read_file(
        layout.engine_path, root=layout.project_root, code="ENGINE_UNSAFE"
    )
    return {
        "schema_version": AUTHORIZATION_SCHEMA,
        "decision": "approved",
        "authorizer": authorizer,
        "rationale": rationale,
        "issued_at": current.isoformat(),
        "expires_at": expires.isoformat(),
        "queue_schema_version": QUEUE_SCHEMA,
        "queue_id": snapshot.queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_sha256": sha256_bytes(snapshot.queue_data),
        "queue_revision": snapshot.queue["revision"],
        "preclaim_queue_sha256": preclaim["preclaim_queue_sha256"],
        "preclaim_queue_revision": preclaim["preclaim_queue_revision"],
        "run_id": snapshot.queue["run_id"],
        "task_id": snapshot.approval["task_id"],
        "finding_id": snapshot.binding["parent_finding_id"],
        "slice_id": snapshot.binding["slice_id"],
        "phase": "A3",
        "worker": worker,
        "lease_token_sha256": lease_token_sha,
        "lease_expires_at": lease["expires_at"],
        "manifest_path": str(manifest_path),
        "manifest_sha256": sha256_bytes(snapshot.manifest_data),
        "candidate_root": snapshot.manifest["candidate_root"],
        "executor_sha256": sha256_bytes(executor_data),
        "engine_path": str(layout.engine_path),
        "engine_sha256": sha256_bytes(engine_data),
        "approval_path": str(approval_path),
        "approval_sha256": sha256_bytes(snapshot.approval_data),
        "approval_payload_sha256": payload_sha256(snapshot.approval),
        "preclaim_path": str(preclaim_path),
        "preclaim_sha256": sha256_bytes(preclaim_data),
        "platform_permission_external": True,
        "platform_permission_basis": PLATFORM_PERMISSION_BASIS,
        "phase_slice_bindings_digest": snapshot.queue["phase_slice_bindings_digest"],
        "target_realpaths": snapshot.binding["target_realpaths"],
        "target_modes": preclaim_modes,
        "target_subset_sha256": _target_subset_digest(snapshot.rows, preclaim_modes),
        "scope": SCOPE,
        "mutation_authority": True,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def validate_execution(
    *,
    layout: Layout,
    queue_path: Path,
    manifest_path: Path,
    approval_path: Path,
    preclaim_path: Path,
    authorization_path: Path,
    queue_loader: QueueLoader = _load_queue_with_engine,
    now: dt.datetime | None = None,
    allow_applied: bool = False,
    allow_expired_for_recovery: bool = False,
) -> ExecutionPlan:
    preclaim, preclaim_data = _load_preclaim(layout, preclaim_path)
    target_modes = preclaim.get("target_modes")
    if not isinstance(target_modes, dict):
        raise ExecutorError("TARGET_MODES_INVALID")
    snapshot = _slice_snapshot(
        layout=layout,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        expected_status="RUNNING",
        queue_loader=queue_loader,
        bound_modes=target_modes,
        allow_post=allow_applied,
    )
    _validate_claim_transition(snapshot.queue, preclaim, snapshot.approval["task_id"])
    authorization_data = secure_read_file(
        authorization_path,
        root=layout.bundle_root,
        code="AUTHORIZATION_UNSAFE",
        require_mode_600=True,
    )
    authorization = decode_json(authorization_data, "AUTHORIZATION_JSON_INVALID")
    _exact_fields(
        authorization, AUTHORIZATION_FIELDS, "AUTHORIZATION_FIELDS_INVALID"
    )
    if (
        authorization.get("schema_version") != AUTHORIZATION_SCHEMA
        or authorization.get("decision") != "approved"
    ):
        raise ExecutorError("AUTHORIZATION_DECISION_INVALID")
    require_slug(authorization.get("authorizer"), "AUTHORIZER_INVALID")
    require_string(authorization.get("rationale"), "AUTHORIZATION_RATIONALE_INVALID")
    if (
        authorization.get("scope") != SCOPE
        or authorization.get("mutation_authority") is not True
        or authorization.get("platform_permission_external") is not True
        or authorization.get("platform_permission_basis")
        != PLATFORM_PERMISSION_BASIS
        or authorization.get("sensitive_data_included") is not False
        or authorization.get("raw_session_content_included") is not False
    ):
        raise ExecutorError("AUTHORIZATION_BOUNDARY_INVALID")
    record = snapshot.queue["tasks"][snapshot.approval["task_id"]]
    lease = record.get("lease")
    if not isinstance(lease, dict):
        raise ExecutorError("TASK_LEASE_INVALID")
    worker = require_slug(lease.get("worker"), "TASK_LEASE_INVALID")
    token = require_string(lease.get("token"), "TASK_LEASE_INVALID")
    lease_token_sha = sha256_bytes(token.encode("utf-8"))
    lease_expires = parse_time(lease.get("expires_at"), "TASK_LEASE_INVALID")
    preclaim_modes = _validate_modes(
        target_modes, snapshot.rows, code="TARGET_MODES_INVALID"
    )
    expected_preclaim = _preclaim_bindings(
        layout=layout,
        snapshot=snapshot,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        target_modes=preclaim_modes,
    )
    expected_preclaim["preclaim_queue_sha256"] = preclaim[
        "preclaim_queue_sha256"
    ]
    expected_preclaim["preclaim_queue_revision"] = preclaim[
        "preclaim_queue_revision"
    ]
    for field, bound in expected_preclaim.items():
        if preclaim.get(field) != bound:
            raise ExecutorError("PRECLAIM_BINDING_MISMATCH")
    manifest_sha = sha256_bytes(snapshot.manifest_data)
    approval_sha = sha256_bytes(snapshot.approval_data)
    preclaim_sha = sha256_bytes(preclaim_data)
    executor_sha = sha256_bytes(
        secure_read_file(
            layout.executor_path, root=layout.bundle_root, code="EXECUTOR_UNSAFE"
        )
    )
    engine_sha = sha256_bytes(
        secure_read_file(
            layout.engine_path, root=layout.project_root, code="ENGINE_UNSAFE"
        )
    )
    subset_sha = _target_subset_digest(snapshot.rows, preclaim_modes)
    expected_authorization = {
        "queue_schema_version": QUEUE_SCHEMA,
        "queue_id": snapshot.queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_sha256": sha256_bytes(snapshot.queue_data),
        "queue_revision": snapshot.queue["revision"],
        "preclaim_queue_sha256": preclaim["preclaim_queue_sha256"],
        "preclaim_queue_revision": preclaim["preclaim_queue_revision"],
        "run_id": snapshot.queue["run_id"],
        "task_id": snapshot.approval["task_id"],
        "finding_id": snapshot.binding["parent_finding_id"],
        "slice_id": snapshot.binding["slice_id"],
        "phase": "A3",
        "worker": worker,
        "lease_token_sha256": lease_token_sha,
        "lease_expires_at": lease["expires_at"],
        "manifest_path": str(manifest_path),
        "manifest_sha256": manifest_sha,
        "candidate_root": snapshot.manifest["candidate_root"],
        "executor_sha256": executor_sha,
        "engine_path": str(layout.engine_path),
        "engine_sha256": engine_sha,
        "approval_path": str(approval_path),
        "approval_sha256": approval_sha,
        "approval_payload_sha256": payload_sha256(snapshot.approval),
        "preclaim_path": str(preclaim_path),
        "preclaim_sha256": preclaim_sha,
        "platform_permission_external": True,
        "platform_permission_basis": PLATFORM_PERMISSION_BASIS,
        "phase_slice_bindings_digest": snapshot.queue[
            "phase_slice_bindings_digest"
        ],
        "target_realpaths": snapshot.binding["target_realpaths"],
        "target_modes": preclaim_modes,
        "target_subset_sha256": subset_sha,
        "scope": SCOPE,
        "mutation_authority": True,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    for field, bound in expected_authorization.items():
        if authorization.get(field) != bound:
            raise ExecutorError("AUTHORIZATION_BINDING_MISMATCH")
    pre_issued = parse_time(preclaim["issued_at"], "PRECLAIM_TIME_INVALID")
    pre_expires = parse_time(preclaim["expires_at"], "PRECLAIM_TIME_INVALID")
    auth_issued = parse_time(authorization.get("issued_at"), "AUTHORIZATION_TIME_INVALID")
    auth_expires = parse_time(
        authorization.get("expires_at"), "AUTHORIZATION_TIME_INVALID"
    )
    auth_lease_expires = parse_time(
        authorization.get("lease_expires_at"), "TASK_LEASE_INVALID"
    )
    if (
        pre_issued >= pre_expires
        or auth_issued < pre_issued
        or auth_issued >= auth_expires
        or auth_expires > pre_expires
        or auth_expires > auth_lease_expires
        or auth_lease_expires != lease_expires
    ):
        raise ExecutorError("AUTHORITY_TIME_INVALID")
    current = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    if not allow_expired_for_recovery and (
        current < auth_issued or current >= auth_expires or current >= lease_expires
    ):
        raise ExecutorError("AUTHORITY_EXPIRED")
    return ExecutionPlan(
        layout=layout,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        preclaim_path=preclaim_path,
        authorization_path=authorization_path,
        queue=snapshot.queue,
        manifest=snapshot.manifest,
        approval=snapshot.approval,
        preclaim=preclaim,
        authorization=authorization,
        task_id=snapshot.approval["task_id"],
        finding_id=snapshot.binding["parent_finding_id"],
        slice_id=snapshot.binding["slice_id"],
        worker=worker,
        lease_token_sha256=lease_token_sha,
        lease_expires_at=lease_expires,
        target_subset_sha256=subset_sha,
        manifest_sha256=manifest_sha,
        approval_sha256=approval_sha,
        preclaim_sha256=preclaim_sha,
        authorization_sha256=sha256_bytes(authorization_data),
        rows=snapshot.rows,
        targets=snapshot.targets,
        target=snapshot.targets[0],
    )


def _fsync_dir(path: Path) -> None:
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError as exc:
        raise ExecutorError("FSYNC_FAILED") from exc


def _ensure_output_directory(path: Path, layout: Layout) -> None:
    if path == layout.bundle_root:
        _ensure_root(path, "OUTPUT_DIRECTORY_UNSAFE")
        return
    relative = _relative_under(path, layout.bundle_root, "OUTPUT_OUTSIDE_BUNDLE")
    parts = _relative_parts(relative, "OUTPUT_OUTSIDE_BUNDLE")
    current = os.open(
        layout.bundle_root,
        os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0),
    )
    try:
        for part in parts:
            try:
                os.mkdir(part, 0o700, dir_fd=current)
                os.fsync(current)
            except FileExistsError:
                pass
            nxt = os.open(
                part,
                os.O_RDONLY
                | getattr(os, "O_DIRECTORY", 0)
                | getattr(os, "O_NOFOLLOW", 0),
                dir_fd=current,
            )
            os.close(current)
            current = nxt
            os.fchmod(current, 0o700)
    except OSError as exc:
        raise ExecutorError("OUTPUT_DIRECTORY_UNSAFE") from exc
    finally:
        os.close(current)


def _write_all(fd: int, data: bytes, code: str) -> None:
    view = memoryview(data)
    try:
        while view:
            written = os.write(fd, view)
            if written <= 0:
                raise ExecutorError(code)
            view = view[written:]
        os.fsync(fd)
    except OSError as exc:
        raise ExecutorError(code) from exc


def atomic_write_bytes(path: Path, data: bytes, mode: int = 0o600) -> None:
    """Atomically replace an executor-owned metadata file."""
    if not path.parent.is_dir() or path.parent.is_symlink():
        raise ExecutorError("OUTPUT_PARENT_UNSAFE")
    try:
        fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
        name = Path(temporary)
        try:
            os.fchmod(fd, mode)
            _write_all(fd, data, "OUTPUT_WRITE_FAILED")
            os.close(fd)
            fd = -1
            os.replace(name, path)
            os.chmod(path, mode)
            _fsync_dir(path.parent)
        finally:
            if fd >= 0:
                os.close(fd)
            with contextlib.suppress(FileNotFoundError):
                name.unlink()
    except ExecutorError:
        raise
    except OSError as exc:
        raise ExecutorError("OUTPUT_WRITE_FAILED") from exc


def atomic_write_json(path: Path, value: dict[str, Any], mode: int = 0o600) -> None:
    atomic_write_bytes(path, canonical_json(value), mode)


def atomic_create_bytes(path: Path, data: bytes, mode: int = 0o600) -> None:
    """Publish a new file atomically without ever replacing an existing path."""
    if not path.parent.is_dir() or path.parent.is_symlink():
        raise ExecutorError("OUTPUT_PARENT_UNSAFE")
    tag = sha256_bytes(data)[:20]
    temporary = path.parent / f".{path.name}.a3-{tag}.tmp"
    fd: int | None = None
    try:
        if temporary.exists() or temporary.is_symlink():
            existing = secure_read_file(
                temporary, root=path.parent, code="OUTPUT_TEMP_UNSAFE"
            )
            if existing != data or stat.S_IMODE(temporary.stat().st_mode) != mode:
                raise ExecutorError("OUTPUT_TEMP_COLLISION")
        else:
            fd = os.open(
                temporary.name,
                os.O_WRONLY
                | os.O_CREAT
                | os.O_EXCL
                | getattr(os, "O_NOFOLLOW", 0),
                mode,
                dir_fd=os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)),
            )
            os.fchmod(fd, mode)
            _write_all(fd, data, "OUTPUT_WRITE_FAILED")
            os.close(fd)
            fd = None
        try:
            os.link(temporary, path, follow_symlinks=False)
        except FileExistsError as exc:
            raise ExecutorError("OUTPUT_ALREADY_EXISTS") from exc
        _fsync_dir(path.parent)
        temporary.unlink()
        _fsync_dir(path.parent)
    except ExecutorError:
        raise
    except OSError as exc:
        raise ExecutorError("OUTPUT_WRITE_FAILED") from exc
    finally:
        if fd is not None:
            os.close(fd)


def atomic_create_json(path: Path, value: dict[str, Any], mode: int = 0o600) -> None:
    atomic_create_bytes(path, canonical_json(value), mode)


def _current_target_state(target: TargetPlan, layout: Layout) -> tuple[str, int | None]:
    data, info = _read_optional_relative(
        layout.project_root, target.relative_target, "TARGET_UNSAFE"
    )
    return (
        "missing" if data is None else sha256_bytes(data),
        None if info is None else stat.S_IMODE(info.st_mode),
    )


def _revalidate_queue_lease(
    plan: ExecutionPlan,
    *,
    queue_loader: QueueLoader = _load_queue_with_engine,
    now: dt.datetime | None = None,
    require_time: bool = True,
    require_exact_queue: bool = True,
) -> None:
    queue, data = _load_queue(plan.layout, plan.queue_path, queue_loader)
    if queue.get("queue_id") != plan.authorization.get("queue_id"):
        raise ExecutorError("QUEUE_ID_DRIFT")
    if require_exact_queue and (
        queue.get("revision") != plan.authorization.get("queue_revision")
        or sha256_bytes(data) != plan.authorization.get("queue_sha256")
    ):
        raise ExecutorError("QUEUE_STATE_DRIFT")
    record = queue.get("tasks", {}).get(plan.task_id)
    lease = record.get("lease") if isinstance(record, dict) else None
    if (
        queue.get("cancel_requested") is not False
        or not isinstance(record, dict)
        or record.get("status") != "RUNNING"
        or not isinstance(lease, dict)
        or lease.get("worker") != plan.worker
        or sha256_bytes(
            require_string(lease.get("token"), "TASK_LEASE_INVALID").encode("utf-8")
        )
        != plan.lease_token_sha256
    ):
        raise ExecutorError("CLAIM_NOT_CURRENT")
    lease_expires = parse_time(lease.get("expires_at"), "TASK_LEASE_INVALID")
    if lease_expires != plan.lease_expires_at:
        raise ExecutorError("CLAIM_NOT_CURRENT")
    if require_time:
        current = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
        auth_expires = parse_time(
            plan.authorization.get("expires_at"), "AUTHORIZATION_TIME_INVALID"
        )
        if current >= lease_expires or current >= auth_expires:
            raise ExecutorError("AUTHORITY_EXPIRED")


def _leaf_fingerprint(info: os.stat_result) -> tuple[int, int, int, int, int]:
    return (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        stat.S_IMODE(info.st_mode),
    )


def _target_temp_name(plan: ExecutionPlan) -> str:
    leaf = PurePosixPath(plan.target.relative_target).name
    return f".{leaf}.a3-{plan.authorization_sha256[:20]}.tmp"


def _publish_existing(plan: ExecutionPlan, data: bytes) -> None:
    target = plan.target
    if target.pre_mode is None:
        raise ExecutorError("TARGET_KIND_INVALID")
    parts = _relative_parts(target.relative_target, "TARGET_RELATIVE_INVALID")
    parent_fd = _open_dir_chain(
        plan.layout.project_root, parts[:-1], "TARGET_PARENT_UNSAFE"
    )
    leaf_fd: int | None = None
    temp_fd: int | None = None
    temporary = _target_temp_name(plan)
    try:
        leaf_fd = os.open(
            parts[-1], os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0), dir_fd=parent_fd
        )
        current, opened = _read_fd(leaf_fd, "TARGET_UNSAFE")
        if (
            sha256_bytes(current) != target.pre_sha256
            or stat.S_IMODE(opened.st_mode) != target.pre_mode
        ):
            raise ExecutorError("TARGET_PREHASH_DRIFT")
        try:
            temp_fd = os.open(
                temporary,
                os.O_WRONLY
                | os.O_CREAT
                | os.O_EXCL
                | getattr(os, "O_NOFOLLOW", 0),
                target.candidate_mode,
                dir_fd=parent_fd,
            )
            os.fchmod(temp_fd, target.candidate_mode)
            _write_all(temp_fd, data, "TARGET_TEMP_WRITE_FAILED")
            os.close(temp_fd)
            temp_fd = None
        except FileExistsError:
            temp_data, temp_info = _read_relative(
                plan.layout.project_root,
                "/".join((*parts[:-1], temporary)),
                "TARGET_TEMP_UNSAFE",
            )
            if (
                sha256_bytes(temp_data) != target.candidate_sha256
                or stat.S_IMODE(temp_info.st_mode) != target.candidate_mode
            ):
                raise ExecutorError("TARGET_TEMP_COLLISION")
        latest = os.stat(parts[-1], dir_fd=parent_fd, follow_symlinks=False)
        if _leaf_fingerprint(latest) != _leaf_fingerprint(opened):
            raise ExecutorError("TARGET_CHANGED_BEFORE_REPLACE")
        os.replace(temporary, parts[-1], src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        os.fsync(parent_fd)
    except ExecutorError:
        raise
    except OSError as exc:
        raise ExecutorError("TARGET_ATOMIC_REPLACE_FAILED") from exc
    finally:
        if temp_fd is not None:
            os.close(temp_fd)
        if leaf_fd is not None:
            os.close(leaf_fd)
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary, dir_fd=parent_fd)
        os.close(parent_fd)
    if _current_target_state(target, plan.layout) != (
        target.candidate_sha256,
        target.candidate_mode,
    ):
        raise ExecutorError("TARGET_POSTWRITE_MISMATCH")


def _publish_create(plan: ExecutionPlan, data: bytes) -> None:
    target = plan.target
    if target.pre_sha256 != "missing" or target.pre_mode is not None:
        raise ExecutorError("TARGET_KIND_INVALID")
    parts = _relative_parts(target.relative_target, "TARGET_RELATIVE_INVALID")
    parent_fd = _open_dir_chain(
        plan.layout.project_root, parts[:-1], "TARGET_PARENT_UNSAFE"
    )
    temporary = _target_temp_name(plan)
    temp_fd: int | None = None
    try:
        try:
            os.stat(parts[-1], dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:
            pass
        else:
            raise ExecutorError("TARGET_CREATE_COLLISION")
        try:
            temp_fd = os.open(
                temporary,
                os.O_WRONLY
                | os.O_CREAT
                | os.O_EXCL
                | getattr(os, "O_NOFOLLOW", 0),
                target.candidate_mode,
                dir_fd=parent_fd,
            )
            os.fchmod(temp_fd, target.candidate_mode)
            _write_all(temp_fd, data, "TARGET_TEMP_WRITE_FAILED")
            os.close(temp_fd)
            temp_fd = None
        except FileExistsError:
            temp_data, temp_info = _read_relative(
                plan.layout.project_root,
                "/".join((*parts[:-1], temporary)),
                "TARGET_TEMP_UNSAFE",
            )
            if (
                sha256_bytes(temp_data) != target.candidate_sha256
                or stat.S_IMODE(temp_info.st_mode) != target.candidate_mode
            ):
                raise ExecutorError("TARGET_TEMP_COLLISION")
        try:
            os.link(
                temporary,
                parts[-1],
                src_dir_fd=parent_fd,
                dst_dir_fd=parent_fd,
                follow_symlinks=False,
            )
        except FileExistsError as exc:
            raise ExecutorError("TARGET_CREATE_COLLISION") from exc
        os.fsync(parent_fd)
        os.unlink(temporary, dir_fd=parent_fd)
        os.fsync(parent_fd)
    except ExecutorError:
        raise
    except OSError as exc:
        raise ExecutorError("TARGET_ATOMIC_CREATE_FAILED") from exc
    finally:
        if temp_fd is not None:
            os.close(temp_fd)
        os.close(parent_fd)
    if _current_target_state(target, plan.layout) != (
        target.candidate_sha256,
        target.candidate_mode,
    ):
        raise ExecutorError("TARGET_POSTWRITE_MISMATCH")


def _publish_target(plan: ExecutionPlan, data: bytes) -> None:
    if plan.target.pre_sha256 == "missing":
        _publish_create(plan, data)
    else:
        _publish_existing(plan, data)


def _target_record(target: TargetPlan) -> dict[str, Any]:
    return {
        "relative_target": target.relative_target,
        "target_realpath": target.target_realpath,
        "pre_sha256": target.pre_sha256,
        "post_sha256": target.candidate_sha256,
        "pre_mode": target.pre_mode,
        "post_mode": target.candidate_mode,
    }


def _prepare_journal(plan: ExecutionPlan, journal: Path, receipt: Path) -> None:
    _relative_under(journal, plan.layout.bundle_root, "JOURNAL_OUTSIDE_BUNDLE")
    _relative_under(receipt, plan.layout.bundle_root, "RECEIPT_OUTSIDE_BUNDLE")
    if journal.exists() or journal.is_symlink():
        raise ExecutorError("JOURNAL_ALREADY_EXISTS")
    _ensure_output_directory(journal.parent, plan.layout)
    try:
        journal.mkdir(mode=0o700)
        os.chmod(journal, 0o700)
    except OSError as exc:
        raise ExecutorError("JOURNAL_CREATE_FAILED") from exc
    preimage_path: str | None = None
    preimage_sha: str | None = None
    try:
        if plan.target.pre_sha256 != "missing":
            before, info = _read_relative(
                plan.layout.project_root,
                plan.target.relative_target,
                "TARGET_UNSAFE",
            )
            if (
                sha256_bytes(before) != plan.target.pre_sha256
                or stat.S_IMODE(info.st_mode) != plan.target.pre_mode
            ):
                raise ExecutorError("TARGET_PREHASH_DRIFT")
            _reject_sensitive_content(before)
            preimage = journal / "preimage.bin"
            atomic_create_bytes(preimage, before, 0o600)
            preimage_path = str(preimage)
            preimage_sha = sha256_bytes(before)
        value = {
            "schema_version": JOURNAL_SCHEMA,
            "state": "PREPARED",
            "created_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "queue_id": plan.authorization["queue_id"],
            "queue_revision": plan.authorization["queue_revision"],
            "queue_sha256": plan.authorization["queue_sha256"],
            "task_id": plan.task_id,
            "finding_id": plan.finding_id,
            "slice_id": plan.slice_id,
            "worker": plan.worker,
            "lease_token_sha256": plan.lease_token_sha256,
            "manifest_sha256": plan.manifest_sha256,
            "executor_sha256": plan.authorization["executor_sha256"],
            "engine_sha256": plan.authorization["engine_sha256"],
            "approval_sha256": plan.approval_sha256,
            "preclaim_sha256": plan.preclaim_sha256,
            "authorization_sha256": plan.authorization_sha256,
            "target_subset_sha256": plan.target_subset_sha256,
            "receipt_path": str(receipt),
            "target": _target_record(plan.target),
            "preimage": {
                "present": preimage_path is not None,
                "path": preimage_path,
                "sha256": preimage_sha,
                "mode": plan.target.pre_mode,
            },
            "platform_permission_external": True,
            "platform_permission_basis": PLATFORM_PERMISSION_BASIS,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        atomic_create_json(journal / "journal.json", value, 0o600)
        _fsync_dir(journal)
    except BaseException:
        # No target write has occurred yet.  Best-effort cleanup is limited to
        # this newly-created transaction directory.
        with contextlib.suppress(BaseException):
            _remove_journal(journal, allow_incomplete=True)
        raise


def _validate_journal(plan: ExecutionPlan, journal: Path, receipt: Path) -> dict[str, Any]:
    relative = _relative_under(
        journal, plan.layout.bundle_root, "JOURNAL_OUTSIDE_BUNDLE"
    )
    parts = _relative_parts(relative, "JOURNAL_OUTSIDE_BUNDLE")
    parent_fd = _open_dir_chain(
        plan.layout.bundle_root, parts[:-1], "JOURNAL_UNSAFE"
    )
    try:
        info = os.stat(parts[-1], dir_fd=parent_fd, follow_symlinks=False)
    except OSError as exc:
        os.close(parent_fd)
        raise ExecutorError("JOURNAL_UNSAFE") from exc
    os.close(parent_fd)
    if not stat.S_ISDIR(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o700:
        raise ExecutorError("JOURNAL_MODE_INVALID")
    data = secure_read_file(
        journal / "journal.json",
        root=journal,
        code="JOURNAL_UNSAFE",
        require_mode_600=True,
    )
    value = decode_json(data, "JOURNAL_JSON_INVALID")
    _exact_fields(value, JOURNAL_FIELDS, "JOURNAL_FIELDS_INVALID")
    expected = {
        "schema_version": JOURNAL_SCHEMA,
        "state": "PREPARED",
        "queue_id": plan.authorization["queue_id"],
        "queue_revision": plan.authorization["queue_revision"],
        "queue_sha256": plan.authorization["queue_sha256"],
        "task_id": plan.task_id,
        "finding_id": plan.finding_id,
        "slice_id": plan.slice_id,
        "worker": plan.worker,
        "lease_token_sha256": plan.lease_token_sha256,
        "manifest_sha256": plan.manifest_sha256,
        "executor_sha256": plan.authorization["executor_sha256"],
        "engine_sha256": plan.authorization["engine_sha256"],
        "approval_sha256": plan.approval_sha256,
        "preclaim_sha256": plan.preclaim_sha256,
        "authorization_sha256": plan.authorization_sha256,
        "target_subset_sha256": plan.target_subset_sha256,
        "receipt_path": str(receipt),
        "target": _target_record(plan.target),
        "platform_permission_external": True,
        "platform_permission_basis": PLATFORM_PERMISSION_BASIS,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    for field, bound in expected.items():
        if value.get(field) != bound:
            raise ExecutorError("JOURNAL_BINDING_MISMATCH")
    parse_time(value.get("created_at"), "JOURNAL_TIME_INVALID")
    target_value = value.get("target")
    if not isinstance(target_value, dict):
        raise ExecutorError("JOURNAL_TARGET_INVALID")
    _exact_fields(target_value, JOURNAL_TARGET_FIELDS, "JOURNAL_TARGET_INVALID")
    preimage = value.get("preimage")
    if not isinstance(preimage, dict):
        raise ExecutorError("JOURNAL_PREIMAGE_INVALID")
    _exact_fields(preimage, PREIMAGE_FIELDS, "JOURNAL_PREIMAGE_INVALID")
    if plan.target.pre_sha256 == "missing":
        if preimage != {"present": False, "path": None, "sha256": None, "mode": None}:
            raise ExecutorError("JOURNAL_PREIMAGE_INVALID")
    else:
        expected_path = journal / "preimage.bin"
        if (
            preimage.get("present") is not True
            or preimage.get("path") != str(expected_path)
            or preimage.get("sha256") != plan.target.pre_sha256
            or preimage.get("mode") != plan.target.pre_mode
        ):
            raise ExecutorError("JOURNAL_PREIMAGE_INVALID")
        image = secure_read_file(
            expected_path,
            root=journal,
            code="JOURNAL_PREIMAGE_UNSAFE",
            require_mode_600=True,
        )
        if sha256_bytes(image) != plan.target.pre_sha256:
            raise ExecutorError("JOURNAL_PREIMAGE_DRIFT")
        _reject_sensitive_content(image)
    return value


def _remove_journal(journal: Path, *, allow_incomplete: bool = False) -> None:
    try:
        info = os.lstat(journal)
    except FileNotFoundError:
        return
    except OSError as exc:
        raise ExecutorError("JOURNAL_CLEANUP_FAILED") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        raise ExecutorError("JOURNAL_UNSAFE")
    try:
        names = {entry.name for entry in os.scandir(journal)}
    except OSError as exc:
        raise ExecutorError("JOURNAL_CLEANUP_FAILED") from exc
    allowed = {"journal.json", "preimage.bin"}
    if not names.issubset(allowed) or (not allow_incomplete and "journal.json" not in names):
        raise ExecutorError("JOURNAL_CONTENTS_INVALID")
    for name in sorted(names):
        path = journal / name
        try:
            item = os.lstat(path)
            if stat.S_ISLNK(item.st_mode) or not stat.S_ISREG(item.st_mode):
                raise ExecutorError("JOURNAL_CONTENTS_INVALID")
            path.unlink()
        except ExecutorError:
            raise
        except OSError as exc:
            raise ExecutorError("JOURNAL_CLEANUP_FAILED") from exc
    try:
        journal.rmdir()
        _fsync_dir(journal.parent)
    except OSError as exc:
        raise ExecutorError("JOURNAL_CLEANUP_FAILED") from exc


def _receipt_body(plan: ExecutionPlan, completed_at: str) -> dict[str, Any]:
    return {
        "schema_version": TARGET_RECEIPT_SCHEMA,
        "outcome": "SUCCEEDED",
        "completed_at": completed_at,
        "queue_id": plan.authorization["queue_id"],
        "queue_revision": plan.authorization["queue_revision"],
        "queue_sha256": plan.authorization["queue_sha256"],
        "task_id": plan.task_id,
        "finding_id": plan.finding_id,
        "slice_id": plan.slice_id,
        "worker": plan.worker,
        "lease_token_sha256": plan.lease_token_sha256,
        "lease_expires_at": plan.authorization["lease_expires_at"],
        "manifest_sha256": plan.manifest_sha256,
        "executor_sha256": plan.authorization["executor_sha256"],
        "engine_sha256": plan.authorization["engine_sha256"],
        "approval_sha256": plan.approval_sha256,
        "preclaim_sha256": plan.preclaim_sha256,
        "authorization_sha256": plan.authorization_sha256,
        "target_subset_sha256": plan.target_subset_sha256,
        "target_count": 1,
        "targets": [_target_record(plan.target)],
        "platform_permission_external": True,
        "platform_permission_basis": PLATFORM_PERMISSION_BASIS,
        "runtime_mutation": True,
        "journal_recovery_required": False,
        "scope": SCOPE,
        "redacted_summary": (
            "Exact approved A3 target applied atomically and post-state verified."
        ),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def _receipt(plan: ExecutionPlan) -> dict[str, Any]:
    completed = dt.datetime.now(dt.timezone.utc).isoformat()
    body = _receipt_body(plan, completed)
    return {**body, "receipt_body_sha256": payload_sha256(body)}


def _validate_target_receipt(plan: ExecutionPlan, receipt_path: Path) -> tuple[dict[str, Any], str]:
    data = secure_read_file(
        receipt_path,
        root=plan.layout.bundle_root,
        code="RECEIPT_UNSAFE",
        require_mode_600=True,
    )
    value = decode_json(data, "RECEIPT_JSON_INVALID")
    _exact_fields(value, TARGET_RECEIPT_FIELDS, "RECEIPT_FIELDS_INVALID")
    body = dict(value)
    body_hash = body.pop("receipt_body_sha256", None)
    if not isinstance(body_hash, str) or body_hash != payload_sha256(body):
        raise ExecutorError("RECEIPT_BODY_HASH_MISMATCH")
    expected = _receipt_body(plan, require_string(value.get("completed_at"), "RECEIPT_TIME_INVALID"))
    for field, bound in expected.items():
        if value.get(field) != bound:
            raise ExecutorError("RECEIPT_BINDING_MISMATCH")
    targets = value.get("targets")
    if not isinstance(targets, list) or len(targets) != 1 or not isinstance(targets[0], dict):
        raise ExecutorError("RECEIPT_TARGET_INVALID")
    _exact_fields(targets[0], RECEIPT_TARGET_FIELDS, "RECEIPT_TARGET_INVALID")
    completed = parse_time(value["completed_at"], "RECEIPT_TIME_INVALID")
    auth_issued = parse_time(plan.authorization["issued_at"], "AUTHORIZATION_TIME_INVALID")
    auth_expires = parse_time(plan.authorization["expires_at"], "AUTHORIZATION_TIME_INVALID")
    lease_expires = parse_time(
        plan.authorization["lease_expires_at"], "TASK_LEASE_INVALID"
    )
    if completed < auth_issued or completed >= auth_expires or completed >= lease_expires:
        raise ExecutorError("RECEIPT_TIME_INVALID")
    if _current_target_state(plan.target, plan.layout) != (
        plan.target.candidate_sha256,
        plan.target.candidate_mode,
    ):
        raise ExecutorError("RECEIPT_POSTSTATE_DRIFT")
    return value, sha256_bytes(data)


def _compensate_existing(plan: ExecutionPlan, journal: Path) -> None:
    _validate_journal(plan, journal, Path(plan.authorization.get("receipt_path", "")) if False else Path("/"))


def _restore_preimage(plan: ExecutionPlan, journal: Path, receipt: Path) -> None:
    _validate_journal(plan, journal, receipt)
    if plan.target.pre_sha256 == "missing" or plan.target.pre_mode is None:
        raise ExecutorError("CREATE_TARGET_CANNOT_BE_UNLINKED")
    state = _current_target_state(plan.target, plan.layout)
    if state == (plan.target.pre_sha256, plan.target.pre_mode):
        return
    if state != (plan.target.candidate_sha256, plan.target.candidate_mode):
        raise ExecutorError("RECOVERY_TARGET_STATE_UNKNOWN")
    image = secure_read_file(
        journal / "preimage.bin",
        root=journal,
        code="JOURNAL_PREIMAGE_UNSAFE",
        require_mode_600=True,
    )
    # Reuse the existing-target publication primitive with a temporary plan
    # whose pre/post state is reversed.  The same-dirfd inode recheck still
    # applies and no delete is performed.
    reverse_target = TargetPlan(
        finding_id=plan.target.finding_id,
        relative_target=plan.target.relative_target,
        target_realpath=plan.target.target_realpath,
        pre_sha256=plan.target.candidate_sha256,
        candidate_sha256=plan.target.pre_sha256,
        pre_mode=plan.target.candidate_mode,
        candidate_mode=plan.target.pre_mode,
        source_path=journal / "preimage.bin",
        target_path=plan.target.target_path,
    )
    reverse = dataclass_replace(plan, target=reverse_target)
    _publish_existing(reverse, image)


def dataclass_replace(plan: ExecutionPlan, *, target: TargetPlan) -> ExecutionPlan:
    """Typed local replacement without importing a broad mutation helper."""
    return ExecutionPlan(
        layout=plan.layout,
        queue_path=plan.queue_path,
        manifest_path=plan.manifest_path,
        approval_path=plan.approval_path,
        preclaim_path=plan.preclaim_path,
        authorization_path=plan.authorization_path,
        queue=plan.queue,
        manifest=plan.manifest,
        approval=plan.approval,
        preclaim=plan.preclaim,
        authorization=plan.authorization,
        task_id=plan.task_id,
        finding_id=plan.finding_id,
        slice_id=plan.slice_id,
        worker=plan.worker,
        lease_token_sha256=plan.lease_token_sha256,
        lease_expires_at=plan.lease_expires_at,
        target_subset_sha256=plan.target_subset_sha256,
        manifest_sha256=plan.manifest_sha256,
        approval_sha256=plan.approval_sha256,
        preclaim_sha256=plan.preclaim_sha256,
        authorization_sha256=plan.authorization_sha256,
        rows=plan.rows,
        targets=plan.targets,
        target=target,
    )


CheckpointHook = Callable[[str], None]


def _recover_single_execution(
    plan: ExecutionPlan,
    *,
    journal: Path,
    receipt: Path,
    queue_loader: QueueLoader = _load_queue_with_engine,
    checkpoint_hook: CheckpointHook | None = None,
) -> dict[str, Any]:
    if receipt.exists() or receipt.is_symlink():
        value, _ = _validate_target_receipt(plan, receipt)
        if journal.exists() and not journal.is_symlink():
            _validate_journal(plan, journal, receipt)
            _remove_journal(journal)
        return value
    if not journal.exists() or journal.is_symlink():
        raise ExecutorError("RECOVERY_JOURNAL_MISSING")
    _validate_journal(plan, journal, receipt)
    active = True
    try:
        _revalidate_queue_lease(plan, queue_loader=queue_loader)
    except ExecutorError as exc:
        if exc.code not in {
            "AUTHORITY_EXPIRED",
            "CLAIM_NOT_CURRENT",
            "QUEUE_STATE_DRIFT",
        }:
            raise
        active = False
    state = _current_target_state(plan.target, plan.layout)
    prestate = (plan.target.pre_sha256, plan.target.pre_mode)
    poststate = (plan.target.candidate_sha256, plan.target.candidate_mode)
    if not active:
        if plan.target.pre_sha256 == "missing":
            if state == ("missing", None):
                _remove_journal(journal)
                return {
                    "recovery_outcome": "PRESTATE_CONFIRMED",
                    "runtime_mutation": False,
                }
            raise ExecutorError("CREATE_TARGET_RECOVERY_REQUIRED")
        if state == poststate:
            _restore_preimage(plan, journal, receipt)
            mutated = True
        elif state == prestate:
            mutated = False
        else:
            raise ExecutorError("RECOVERY_TARGET_STATE_UNKNOWN")
        _remove_journal(journal)
        return {
            "recovery_outcome": "PRESTATE_COMPENSATED",
            "runtime_mutation": mutated,
        }
    if state == prestate:
        source = _source_bytes(
            Path(plan.manifest["candidate_root"]),
            plan.target.relative_target,
            plan.target.finding_id,
        )
        if sha256_bytes(source) != plan.target.candidate_sha256:
            raise ExecutorError("SOURCE_HASH_DRIFT")
        _revalidate_queue_lease(plan, queue_loader=queue_loader)
        _publish_target(plan, source)
    elif state != poststate:
        raise ExecutorError("RECOVERY_TARGET_STATE_UNKNOWN")
    if checkpoint_hook is not None:
        checkpoint_hook("after_publish")
    try:
        _revalidate_queue_lease(plan, queue_loader=queue_loader)
    except ExecutorError as exc:
        if plan.target.pre_sha256 != "missing":
            _restore_preimage(plan, journal, receipt)
            _remove_journal(journal)
            raise ExecutorError("CLAIM_LOST_COMPENSATED") from exc
        raise ExecutorError("CREATE_TARGET_RECOVERY_REQUIRED") from exc
    value = _receipt(plan)
    _ensure_output_directory(receipt.parent, plan.layout)
    atomic_create_json(receipt, value, 0o600)
    if checkpoint_hook is not None:
        checkpoint_hook("after_receipt")
    _validate_target_receipt(plan, receipt)
    _remove_journal(journal)
    return value


def _apply_single_execution(
    plan: ExecutionPlan,
    *,
    journal: Path,
    receipt: Path,
    queue_loader: QueueLoader = _load_queue_with_engine,
    checkpoint_hook: CheckpointHook | None = None,
) -> dict[str, Any]:
    _relative_under(receipt, plan.layout.bundle_root, "RECEIPT_OUTSIDE_BUNDLE")
    _relative_under(journal, plan.layout.bundle_root, "JOURNAL_OUTSIDE_BUNDLE")
    if receipt.exists() or journal.exists():
        return _recover_single_execution(
            plan,
            journal=journal,
            receipt=receipt,
            queue_loader=queue_loader,
            checkpoint_hook=checkpoint_hook,
        )
    _revalidate_queue_lease(plan, queue_loader=queue_loader)
    _prepare_journal(plan, journal, receipt)
    try:
        return _recover_single_execution(
            plan,
            journal=journal,
            receipt=receipt,
            queue_loader=queue_loader,
            checkpoint_hook=checkpoint_hook,
        )
    except ExecutorError:
        # The journal is intentionally retained unless recovery proved exact
        # prestate or wrote a strict success receipt.
        raise


def _result_from_target_receipt(plan: ExecutionPlan, receipt_path: Path) -> dict[str, Any]:
    _revalidate_queue_lease(
        plan,
        require_time=False,
        require_exact_queue=False,
    )
    _, receipt_sha = _validate_target_receipt(plan, receipt_path)
    return {
        "schema_version": RESULT_SCHEMA,
        "task_id": plan.task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": (
            "Exact approved single-target A3 project/Portable source slice applied; "
            "strict receipt and current post-state verified."
        ),
        "evidence_refs": [f"a3-execution-receipt-sha256:{receipt_sha}"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": True,
        "verification_evidence": [
            f"target-subset-sha256:{plan.target_subset_sha256}",
            f"authorization-sha256:{plan.authorization_sha256}",
            f"receipt-sha256:{receipt_sha}",
        ],
    }


def _batch_preimage_path(journal: Path, index: int) -> Path:
    return journal / "preimages" / f"{index:04d}.bin"


def _target_receipt_path(receipt: Path, index: int, target: TargetPlan) -> Path:
    token = sha256_bytes(target.target_realpath.encode("utf-8"))[:20]
    return receipt.parent / f"{receipt.name}.targets" / f"{index:04d}-{token}.json"


def _batch_journal_body(
    plan: ExecutionPlan,
    *,
    receipt: Path,
    preimages: list[dict[str, Any]],
    created_at: str,
) -> dict[str, Any]:
    return {
        "schema_version": JOURNAL_SCHEMA,
        "state": "PREPARED",
        "created_at": created_at,
        "queue_id": plan.authorization["queue_id"],
        "queue_revision": plan.authorization["queue_revision"],
        "queue_sha256": plan.authorization["queue_sha256"],
        "task_id": plan.task_id,
        "finding_id": plan.finding_id,
        "slice_id": plan.slice_id,
        "worker": plan.worker,
        "lease_token_sha256": plan.lease_token_sha256,
        "manifest_sha256": plan.manifest_sha256,
        "executor_sha256": plan.authorization["executor_sha256"],
        "engine_sha256": plan.authorization["engine_sha256"],
        "approval_sha256": plan.approval_sha256,
        "preclaim_sha256": plan.preclaim_sha256,
        "authorization_sha256": plan.authorization_sha256,
        "target_subset_sha256": plan.target_subset_sha256,
        "receipt_path": str(receipt),
        "targets": [_target_record(target) for target in plan.targets],
        "preimages": preimages,
        "platform_permission_external": True,
        "platform_permission_basis": PLATFORM_PERMISSION_BASIS,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def _prepare_batch_journal(plan: ExecutionPlan, journal: Path, receipt: Path) -> None:
    _relative_under(journal, plan.layout.bundle_root, "JOURNAL_OUTSIDE_BUNDLE")
    _relative_under(receipt, plan.layout.bundle_root, "RECEIPT_OUTSIDE_BUNDLE")
    if journal.exists() or journal.is_symlink():
        raise ExecutorError("JOURNAL_ALREADY_EXISTS")
    _ensure_output_directory(journal.parent, plan.layout)
    try:
        journal.mkdir(mode=0o700)
        os.chmod(journal, 0o700)
        _ensure_output_directory(journal / "preimages", plan.layout)
    except OSError as exc:
        raise ExecutorError("JOURNAL_CREATE_FAILED") from exc
    preimages: list[dict[str, Any]] = []
    try:
        for index, target in enumerate(plan.targets):
            entry: dict[str, Any] = {
                "target_realpath": target.target_realpath,
                "present": False,
                "path": None,
                "sha256": None,
                "mode": None,
            }
            if target.pre_sha256 != "missing":
                before, info = _read_relative(
                    plan.layout.project_root, target.relative_target, "TARGET_UNSAFE"
                )
                if (
                    sha256_bytes(before) != target.pre_sha256
                    or stat.S_IMODE(info.st_mode) != target.pre_mode
                ):
                    raise ExecutorError("TARGET_PREHASH_DRIFT")
                _reject_sensitive_content(before)
                path = _batch_preimage_path(journal, index)
                atomic_create_bytes(path, before, 0o600)
                entry = {
                    "target_realpath": target.target_realpath,
                    "present": True,
                    "path": str(path),
                    "sha256": target.pre_sha256,
                    "mode": target.pre_mode,
                }
            preimages.append(entry)
        value = _batch_journal_body(
            plan,
            receipt=receipt,
            preimages=preimages,
            created_at=dt.datetime.now(dt.timezone.utc).isoformat(),
        )
        atomic_create_json(journal / "journal.json", value, 0o600)
        _fsync_dir(journal)
    except BaseException:
        with contextlib.suppress(BaseException):
            _remove_batch_journal(journal)
        raise


def _validate_batch_journal(
    plan: ExecutionPlan, journal: Path, receipt: Path
) -> dict[str, Any]:
    _relative_under(journal, plan.layout.bundle_root, "JOURNAL_OUTSIDE_BUNDLE")
    info = os.lstat(journal)
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o700:
        raise ExecutorError("JOURNAL_MODE_INVALID")
    data = secure_read_file(
        journal / "journal.json", root=journal, code="JOURNAL_UNSAFE", require_mode_600=True
    )
    value = decode_json(data, "JOURNAL_JSON_INVALID")
    _exact_fields(value, JOURNAL_FIELDS, "JOURNAL_FIELDS_INVALID")
    expected = _batch_journal_body(
        plan,
        receipt=receipt,
        preimages=value.get("preimages") if isinstance(value.get("preimages"), list) else [],
        created_at=require_string(value.get("created_at"), "JOURNAL_TIME_INVALID"),
    )
    for field, bound in expected.items():
        if field != "preimages" and value.get(field) != bound:
            raise ExecutorError("JOURNAL_BINDING_MISMATCH")
    parse_time(value["created_at"], "JOURNAL_TIME_INVALID")
    targets = value.get("targets")
    if targets != [_target_record(target) for target in plan.targets]:
        raise ExecutorError("JOURNAL_TARGET_INVALID")
    preimages = value.get("preimages")
    if not isinstance(preimages, list) or len(preimages) != len(plan.targets):
        raise ExecutorError("JOURNAL_PREIMAGE_INVALID")
    for index, (target, entry) in enumerate(zip(plan.targets, preimages, strict=True)):
        if not isinstance(entry, dict):
            raise ExecutorError("JOURNAL_PREIMAGE_INVALID")
        _exact_fields(entry, BATCH_PREIMAGE_FIELDS, "JOURNAL_PREIMAGE_INVALID")
        if entry.get("target_realpath") != target.target_realpath:
            raise ExecutorError("JOURNAL_PREIMAGE_INVALID")
        if target.pre_sha256 == "missing":
            expected_entry = {
                "target_realpath": target.target_realpath,
                "present": False,
                "path": None,
                "sha256": None,
                "mode": None,
            }
            if entry != expected_entry:
                raise ExecutorError("JOURNAL_PREIMAGE_INVALID")
            continue
        path = _batch_preimage_path(journal, index)
        if (
            entry.get("present") is not True
            or entry.get("path") != str(path)
            or entry.get("sha256") != target.pre_sha256
            or entry.get("mode") != target.pre_mode
        ):
            raise ExecutorError("JOURNAL_PREIMAGE_INVALID")
        image = secure_read_file(path, root=journal, code="JOURNAL_PREIMAGE_UNSAFE", require_mode_600=True)
        if sha256_bytes(image) != target.pre_sha256:
            raise ExecutorError("JOURNAL_PREIMAGE_DRIFT")
        _reject_sensitive_content(image)
    return value


def _remove_batch_journal(journal: Path) -> None:
    try:
        info = os.lstat(journal)
    except FileNotFoundError:
        return
    except OSError as exc:
        raise ExecutorError("JOURNAL_CLEANUP_FAILED") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        raise ExecutorError("JOURNAL_UNSAFE")
    try:
        entries = {entry.name for entry in os.scandir(journal)}
    except OSError as exc:
        raise ExecutorError("JOURNAL_CLEANUP_FAILED") from exc
    if entries != {"journal.json", "preimages"}:
        raise ExecutorError("JOURNAL_CONTENTS_INVALID")
    preimages = journal / "preimages"
    try:
        pre_info = os.lstat(preimages)
        if stat.S_ISLNK(pre_info.st_mode) or not stat.S_ISDIR(pre_info.st_mode):
            raise ExecutorError("JOURNAL_CONTENTS_INVALID")
        for entry in sorted(os.scandir(preimages), key=lambda item: item.name):
            if not re.fullmatch(r"\d{4}\.bin", entry.name):
                raise ExecutorError("JOURNAL_CONTENTS_INVALID")
            item = os.lstat(entry.path)
            if stat.S_ISLNK(item.st_mode) or not stat.S_ISREG(item.st_mode):
                raise ExecutorError("JOURNAL_CONTENTS_INVALID")
            Path(entry.path).unlink()
        preimages.rmdir()
        (journal / "journal.json").unlink()
        journal.rmdir()
        _fsync_dir(journal.parent)
    except ExecutorError:
        raise
    except OSError as exc:
        raise ExecutorError("JOURNAL_CLEANUP_FAILED") from exc


def _single_target_plan(plan: ExecutionPlan, target: TargetPlan) -> ExecutionPlan:
    return dataclass_replace(plan, target=target)


def _write_target_receipt(
    plan: ExecutionPlan, *, index: int, receipt: Path, queue_loader: QueueLoader
) -> dict[str, Any]:
    target_plan = _single_target_plan(plan, plan.targets[index])
    target_receipt = _target_receipt_path(receipt, index, target_plan.target)
    _relative_under(target_receipt, plan.layout.bundle_root, "RECEIPT_OUTSIDE_BUNDLE")
    if target_receipt.exists() or target_receipt.is_symlink():
        _, digest = _validate_target_receipt(target_plan, target_receipt)
    else:
        _revalidate_queue_lease(plan, queue_loader=queue_loader)
        _ensure_output_directory(target_receipt.parent, plan.layout)
        atomic_create_json(target_receipt, _receipt(target_plan), 0o600)
        _, digest = _validate_target_receipt(target_plan, target_receipt)
    return {
        "target_realpath": target_plan.target.target_realpath,
        "receipt_path": str(target_receipt),
        "receipt_sha256": digest,
    }


def _batch_receipt_body(
    plan: ExecutionPlan, completed_at: str, target_receipts: list[dict[str, Any]]
) -> dict[str, Any]:
    return {
        "schema_version": RECEIPT_SCHEMA,
        "outcome": "SUCCEEDED",
        "completed_at": completed_at,
        "queue_id": plan.authorization["queue_id"],
        "queue_revision": plan.authorization["queue_revision"],
        "queue_sha256": plan.authorization["queue_sha256"],
        "task_id": plan.task_id,
        "finding_id": plan.finding_id,
        "slice_id": plan.slice_id,
        "worker": plan.worker,
        "lease_token_sha256": plan.lease_token_sha256,
        "lease_expires_at": plan.authorization["lease_expires_at"],
        "manifest_sha256": plan.manifest_sha256,
        "executor_sha256": plan.authorization["executor_sha256"],
        "engine_sha256": plan.authorization["engine_sha256"],
        "approval_sha256": plan.approval_sha256,
        "preclaim_sha256": plan.preclaim_sha256,
        "authorization_sha256": plan.authorization_sha256,
        "target_subset_sha256": plan.target_subset_sha256,
        "target_count": len(plan.targets),
        "targets": [_target_record(target) for target in plan.targets],
        "target_receipts": target_receipts,
        "platform_permission_external": True,
        "platform_permission_basis": PLATFORM_PERMISSION_BASIS,
        "runtime_mutation": True,
        "journal_recovery_required": False,
        "scope": SCOPE,
        "redacted_summary": (
            "Exact approved multi-target A3 project/Portable source phase slice applied "
            "with atomic target receipts and verified post-state."
        ),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def _batch_receipt(plan: ExecutionPlan, receipt: Path, queue_loader: QueueLoader) -> dict[str, Any]:
    refs = [
        _write_target_receipt(plan, index=index, receipt=receipt, queue_loader=queue_loader)
        for index in range(len(plan.targets))
    ]
    body = _batch_receipt_body(plan, dt.datetime.now(dt.timezone.utc).isoformat(), refs)
    return {**body, "receipt_body_sha256": payload_sha256(body)}


def validate_receipt(plan: ExecutionPlan, receipt_path: Path) -> tuple[dict[str, Any], str]:
    data = secure_read_file(
        receipt_path, root=plan.layout.bundle_root, code="RECEIPT_UNSAFE", require_mode_600=True
    )
    value = decode_json(data, "RECEIPT_JSON_INVALID")
    _exact_fields(value, BATCH_RECEIPT_FIELDS, "RECEIPT_FIELDS_INVALID")
    body = dict(value)
    body_hash = body.pop("receipt_body_sha256", None)
    if not isinstance(body_hash, str) or body_hash != payload_sha256(body):
        raise ExecutorError("RECEIPT_BODY_HASH_MISMATCH")
    refs = value.get("target_receipts")
    if not isinstance(refs, list) or len(refs) != len(plan.targets):
        raise ExecutorError("RECEIPT_TARGET_INVALID")
    verified_refs: list[dict[str, Any]] = []
    for index, (target, ref) in enumerate(zip(plan.targets, refs, strict=True)):
        if not isinstance(ref, dict):
            raise ExecutorError("RECEIPT_TARGET_INVALID")
        _exact_fields(ref, TARGET_RECEIPT_REF_FIELDS, "RECEIPT_TARGET_INVALID")
        expected_path = _target_receipt_path(receipt_path, index, target)
        if ref.get("target_realpath") != target.target_realpath or ref.get("receipt_path") != str(expected_path):
            raise ExecutorError("RECEIPT_TARGET_INVALID")
        _, target_digest = _validate_target_receipt(
            _single_target_plan(plan, target), expected_path
        )
        if ref.get("receipt_sha256") != target_digest:
            raise ExecutorError("RECEIPT_TARGET_INVALID")
        verified_refs.append(ref)
    completed_at = require_string(value.get("completed_at"), "RECEIPT_TIME_INVALID")
    expected = _batch_receipt_body(plan, completed_at, verified_refs)
    for field, bound in expected.items():
        if value.get(field) != bound:
            raise ExecutorError("RECEIPT_BINDING_MISMATCH")
    completed = parse_time(completed_at, "RECEIPT_TIME_INVALID")
    auth_issued = parse_time(plan.authorization["issued_at"], "AUTHORIZATION_TIME_INVALID")
    auth_expires = parse_time(plan.authorization["expires_at"], "AUTHORIZATION_TIME_INVALID")
    lease_expires = parse_time(plan.authorization["lease_expires_at"], "TASK_LEASE_INVALID")
    if completed < auth_issued or completed >= auth_expires or completed >= lease_expires:
        raise ExecutorError("RECEIPT_TIME_INVALID")
    return value, sha256_bytes(data)


def _restore_batch_target(
    plan: ExecutionPlan, target: TargetPlan, image_path: Path
) -> None:
    if target.pre_sha256 == "missing" or target.pre_mode is None:
        raise ExecutorError("CREATE_TARGET_CANNOT_BE_UNLINKED")
    if _current_target_state(target, plan.layout) == (target.pre_sha256, target.pre_mode):
        return
    if _current_target_state(target, plan.layout) != (target.candidate_sha256, target.candidate_mode):
        raise ExecutorError("RECOVERY_TARGET_STATE_UNKNOWN")
    image = secure_read_file(image_path, root=image_path.parent.parent, code="JOURNAL_PREIMAGE_UNSAFE", require_mode_600=True)
    reverse_target = TargetPlan(
        finding_id=target.finding_id,
        relative_target=target.relative_target,
        target_realpath=target.target_realpath,
        pre_sha256=target.candidate_sha256,
        candidate_sha256=target.pre_sha256,
        pre_mode=target.candidate_mode,
        candidate_mode=target.pre_mode,
        source_path=image_path,
        target_path=target.target_path,
    )
    _publish_existing(_single_target_plan(plan, reverse_target), image)


def _remove_target_receipts(plan: ExecutionPlan, receipt: Path) -> None:
    for index, target in enumerate(plan.targets):
        path = _target_receipt_path(receipt, index, target)
        try:
            info = os.lstat(path)
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise ExecutorError("RECEIPT_CLEANUP_FAILED") from exc
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600:
            raise ExecutorError("RECEIPT_CLEANUP_FAILED")
        try:
            path.unlink()
            _fsync_dir(path.parent)
        except OSError as exc:
            raise ExecutorError("RECEIPT_CLEANUP_FAILED") from exc
    directory = receipt.parent / f"{receipt.name}.targets"
    try:
        if directory.exists():
            directory.rmdir()
            _fsync_dir(directory.parent)
    except OSError as exc:
        raise ExecutorError("RECEIPT_CLEANUP_FAILED") from exc


def _compensate_batch(plan: ExecutionPlan, journal: Path, receipt: Path) -> bool:
    journal_value = _validate_batch_journal(plan, journal, receipt)
    preimages = journal_value["preimages"]
    mutated = False
    for index in reversed(range(len(plan.targets))):
        target = plan.targets[index]
        state = _current_target_state(target, plan.layout)
        prestate = (target.pre_sha256, target.pre_mode)
        poststate = (target.candidate_sha256, target.candidate_mode)
        if state == prestate:
            continue
        if state != poststate:
            raise ExecutorError("RECOVERY_TARGET_STATE_UNKNOWN")
        if target.pre_sha256 == "missing":
            raise ExecutorError("CREATE_TARGET_RECOVERY_REQUIRED")
        image_path = Path(preimages[index]["path"])
        _restore_batch_target(plan, target, image_path)
        mutated = True
    _remove_target_receipts(plan, receipt)
    _remove_batch_journal(journal)
    return mutated


def _execute_batch(
    plan: ExecutionPlan,
    *,
    journal: Path,
    receipt: Path,
    queue_loader: QueueLoader,
    checkpoint_hook: CheckpointHook | None,
) -> dict[str, Any]:
    _validate_batch_journal(plan, journal, receipt)
    for index, target in enumerate(plan.targets):
        target_plan = _single_target_plan(plan, target)
        prestate = (target.pre_sha256, target.pre_mode)
        poststate = (target.candidate_sha256, target.candidate_mode)
        state = _current_target_state(target, plan.layout)
        if state == prestate:
            source = _source_bytes(
                Path(plan.manifest["candidate_root"]),
                target.relative_target,
                target.finding_id,
            )
            if sha256_bytes(source) != target.candidate_sha256:
                raise ExecutorError("SOURCE_HASH_DRIFT")
            _revalidate_queue_lease(plan, queue_loader=queue_loader)
            _publish_target(target_plan, source)
            if checkpoint_hook is not None:
                checkpoint_hook(f"after_publish:{index}")
        elif state != poststate:
            raise ExecutorError("RECOVERY_TARGET_STATE_UNKNOWN")
        _revalidate_queue_lease(plan, queue_loader=queue_loader)
        _write_target_receipt(plan, index=index, receipt=receipt, queue_loader=queue_loader)
        if checkpoint_hook is not None:
            checkpoint_hook(f"after_target_receipt:{index}")
    _revalidate_queue_lease(plan, queue_loader=queue_loader)
    _ensure_output_directory(receipt.parent, plan.layout)
    atomic_create_json(receipt, _batch_receipt(plan, receipt, queue_loader), 0o600)
    value, _ = validate_receipt(plan, receipt)
    _remove_batch_journal(journal)
    return value


def recover_execution(
    plan: ExecutionPlan,
    *,
    journal: Path,
    receipt: Path,
    queue_loader: QueueLoader = _load_queue_with_engine,
    checkpoint_hook: CheckpointHook | None = None,
) -> dict[str, Any]:
    if receipt.exists() or receipt.is_symlink():
        value, _ = validate_receipt(plan, receipt)
        if journal.exists() and not journal.is_symlink():
            _validate_batch_journal(plan, journal, receipt)
            _remove_batch_journal(journal)
        return value
    if not journal.exists() or journal.is_symlink():
        raise ExecutorError("RECOVERY_JOURNAL_MISSING")
    try:
        _revalidate_queue_lease(plan, queue_loader=queue_loader)
        active = True
    except ExecutorError as exc:
        if exc.code not in {"AUTHORITY_EXPIRED", "CLAIM_NOT_CURRENT", "QUEUE_STATE_DRIFT"}:
            raise
        active = False
    if not active:
        return {
            "recovery_outcome": "PRESTATE_COMPENSATED",
            "runtime_mutation": _compensate_batch(plan, journal, receipt),
        }
    try:
        return _execute_batch(
            plan,
            journal=journal,
            receipt=receipt,
            queue_loader=queue_loader,
            checkpoint_hook=checkpoint_hook,
        )
    except ExecutorError:
        _compensate_batch(plan, journal, receipt)
        raise


def apply_execution(
    plan: ExecutionPlan,
    *,
    journal: Path,
    receipt: Path,
    queue_loader: QueueLoader = _load_queue_with_engine,
    checkpoint_hook: CheckpointHook | None = None,
) -> dict[str, Any]:
    _relative_under(receipt, plan.layout.bundle_root, "RECEIPT_OUTSIDE_BUNDLE")
    _relative_under(journal, plan.layout.bundle_root, "JOURNAL_OUTSIDE_BUNDLE")
    if receipt.exists() or journal.exists():
        return recover_execution(
            plan,
            journal=journal,
            receipt=receipt,
            queue_loader=queue_loader,
            checkpoint_hook=checkpoint_hook,
        )
    _revalidate_queue_lease(plan, queue_loader=queue_loader)
    _prepare_batch_journal(plan, journal, receipt)
    return recover_execution(
        plan,
        journal=journal,
        receipt=receipt,
        queue_loader=queue_loader,
        checkpoint_hook=checkpoint_hook,
    )


def result_from_receipt(
    plan: ExecutionPlan,
    receipt_path: Path,
    *,
    queue_loader: QueueLoader = _load_queue_with_engine,
) -> dict[str, Any]:
    _revalidate_queue_lease(
        plan,
        queue_loader=queue_loader,
        require_time=False,
        require_exact_queue=False,
    )
    _, receipt_sha = validate_receipt(plan, receipt_path)
    return {
        "schema_version": RESULT_SCHEMA,
        "task_id": plan.task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": (
            "Exact approved multi-target A3 project/Portable source phase slice applied; "
            "all target receipts and the current post-state verified."
        ),
        "evidence_refs": [f"a3-execution-receipt-sha256:{receipt_sha}"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": True,
        "verification_evidence": [
            f"target-subset-sha256:{plan.target_subset_sha256}",
            f"authorization-sha256:{plan.authorization_sha256}",
            f"receipt-sha256:{receipt_sha}",
            f"target-count:{len(plan.targets)}",
        ],
    }


def _absolute(value: str, code: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise ExecutorError(code)
    return path


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)
    preclaim_create = sub.add_parser("preclaim-create")
    preclaim_create.add_argument("--queue", required=True)
    preclaim_create.add_argument("--manifest", required=True)
    preclaim_create.add_argument("--approval", required=True)
    preclaim_create.add_argument("--creator", required=True)
    preclaim_create.add_argument("--rationale", required=True)
    preclaim_create.add_argument("--ttl-seconds", type=int, default=300)
    preclaim_create.add_argument("--output", required=True)
    preclaim = sub.add_parser("preclaim-validate")
    preclaim.add_argument("--queue", required=True)
    preclaim.add_argument("--manifest", required=True)
    preclaim.add_argument("--approval", required=True)
    preclaim.add_argument("--preclaim", required=True)
    authorization_create = sub.add_parser("authorization-create")
    authorization_create.add_argument("--queue", required=True)
    authorization_create.add_argument("--manifest", required=True)
    authorization_create.add_argument("--approval", required=True)
    authorization_create.add_argument("--preclaim", required=True)
    authorization_create.add_argument("--authorizer", required=True)
    authorization_create.add_argument("--rationale", required=True)
    authorization_create.add_argument("--ttl-seconds", type=int, default=300)
    authorization_create.add_argument("--confirm-host-workspace-write", action="store_true")
    authorization_create.add_argument("--output", required=True)
    for name in ("validate", "apply", "recover", "result"):
        command = sub.add_parser(name)
        command.add_argument("--queue", required=True)
        command.add_argument("--manifest", required=True)
        command.add_argument("--approval", required=True)
        command.add_argument("--preclaim", required=True)
        command.add_argument("--authorization", required=True)
        if name in {"apply", "recover"}:
            command.add_argument("--journal", required=True)
            command.add_argument("--receipt", required=True)
        if name == "result":
            command.add_argument("--receipt", required=True)
            command.add_argument("--output", required=True)
    return root


def _validated_plan(
    args: argparse.Namespace,
    layout: Layout,
    *,
    allow_applied: bool = False,
    allow_expired_for_recovery: bool = False,
) -> ExecutionPlan:
    return validate_execution(
        layout=layout,
        queue_path=_absolute(args.queue, "QUEUE_PATH_INVALID"),
        manifest_path=_absolute(args.manifest, "MANIFEST_PATH_INVALID"),
        approval_path=_absolute(args.approval, "APPROVAL_PATH_INVALID"),
        preclaim_path=_absolute(args.preclaim, "PRECLAIM_PATH_INVALID"),
        authorization_path=_absolute(
            args.authorization, "AUTHORIZATION_PATH_INVALID"
        ),
        allow_applied=allow_applied,
        allow_expired_for_recovery=allow_expired_for_recovery,
    )


def _error_payload(code: str) -> dict[str, Any]:
    return {
        "ok": False,
        "error_class": "a3_exact_executor",
        "error_code": code,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    layout = production_layout()
    try:
        if args.command == "preclaim-create":
            output = _absolute(args.output, "PRECLAIM_PATH_INVALID")
            _relative_under(output, layout.bundle_root, "PRECLAIM_OUTSIDE_BUNDLE")
            if output.exists() or output.is_symlink():
                raise ExecutorError("PRECLAIM_ALREADY_EXISTS")
            value = preclaim_payload(
                layout=layout,
                queue_path=_absolute(args.queue, "QUEUE_PATH_INVALID"),
                manifest_path=_absolute(args.manifest, "MANIFEST_PATH_INVALID"),
                approval_path=_absolute(args.approval, "APPROVAL_PATH_INVALID"),
                creator=args.creator,
                rationale=args.rationale,
                ttl_seconds=args.ttl_seconds,
            )
            _ensure_output_directory(output.parent, layout)
            atomic_create_json(output, value, 0o600)
            print(
                json.dumps(
                    {
                        "ok": True,
                        "preclaim_sha256": sha256_bytes(output.read_bytes()),
                        "target_count": len(value["target_realpaths"]),
                        "mutation_performed": False,
                    },
                    sort_keys=True,
                )
            )
            return 0
        if args.command == "preclaim-validate":
            plan = validate_preclaim(
                layout=layout,
                queue_path=_absolute(args.queue, "QUEUE_PATH_INVALID"),
                manifest_path=_absolute(args.manifest, "MANIFEST_PATH_INVALID"),
                approval_path=_absolute(args.approval, "APPROVAL_PATH_INVALID"),
                preclaim_path=_absolute(args.preclaim, "PRECLAIM_PATH_INVALID"),
            )
            value = {
                "ok": True,
                "task_id": plan.task_id,
                "finding_id": plan.finding_id,
                "preclaim_queue_revision": plan.queue_revision,
                "target_count": plan.target_count,
                "target_subset_sha256": plan.target_subset_sha256,
                "platform_permission_required": True,
                "mutation_performed": False,
            }
            print(json.dumps(value, sort_keys=True))
            return 0
        if args.command == "authorization-create":
            if not args.confirm_host_workspace_write:
                raise ExecutorError("HOST_PLATFORM_CONFIRMATION_REQUIRED")
            output = _absolute(args.output, "AUTHORIZATION_PATH_INVALID")
            _relative_under(output, layout.bundle_root, "AUTHORIZATION_OUTSIDE_BUNDLE")
            if output.exists() or output.is_symlink():
                raise ExecutorError("AUTHORIZATION_ALREADY_EXISTS")
            value = authorization_payload(
                layout=layout,
                queue_path=_absolute(args.queue, "QUEUE_PATH_INVALID"),
                manifest_path=_absolute(args.manifest, "MANIFEST_PATH_INVALID"),
                approval_path=_absolute(args.approval, "APPROVAL_PATH_INVALID"),
                preclaim_path=_absolute(args.preclaim, "PRECLAIM_PATH_INVALID"),
                authorizer=args.authorizer,
                rationale=args.rationale,
                ttl_seconds=args.ttl_seconds,
            )
            _ensure_output_directory(output.parent, layout)
            atomic_create_json(output, value, 0o600)
            print(
                json.dumps(
                    {
                        "ok": True,
                        "authorization_sha256": sha256_bytes(output.read_bytes()),
                        "target_count": len(value["target_realpaths"]),
                        "platform_permission_external": True,
                        "target_mutation": False,
                    },
                    sort_keys=True,
                )
            )
            return 0
        allow_applied = args.command in {"recover", "result"}
        plan = _validated_plan(
            args,
            layout,
            allow_applied=allow_applied,
            allow_expired_for_recovery=allow_applied,
        )
        if args.command == "validate":
            print(
                json.dumps(
                    {
                        "ok": True,
                        "task_id": plan.task_id,
                        "finding_id": plan.finding_id,
                        "target_count": len(plan.targets),
                        "target_subset_sha256": plan.target_subset_sha256,
                        "platform_permission_external": True,
                        "mutation_performed": False,
                    },
                    sort_keys=True,
                )
            )
            return 0
        receipt = _absolute(args.receipt, "RECEIPT_PATH_INVALID")
        if args.command == "result":
            output = _absolute(args.output, "RESULT_PATH_INVALID")
            _relative_under(output, layout.bundle_root, "RESULT_OUTSIDE_BUNDLE")
            if output.exists() or output.is_symlink():
                raise ExecutorError("RESULT_ALREADY_EXISTS")
            value = result_from_receipt(plan, receipt)
            _ensure_output_directory(output.parent, layout)
            atomic_create_json(output, value, 0o600)
            print(json.dumps({"ok": True, "result_sha256": payload_sha256(value)}))
            return 0
        journal = _absolute(args.journal, "JOURNAL_PATH_INVALID")
        value = (
            recover_execution(plan, journal=journal, receipt=receipt)
            if args.command == "recover"
            else apply_execution(plan, journal=journal, receipt=receipt)
        )
        print(
            json.dumps(
                {
                    "ok": True,
                    "task_id": plan.task_id,
                    "receipt_sha256": payload_sha256(value)
                    if value.get("schema_version") == RECEIPT_SCHEMA
                    else None,
                    **(
                        value
                        if value.get("schema_version") != RECEIPT_SCHEMA
                        else {}
                    ),
                },
                sort_keys=True,
            )
        )
        return 0
    except ExecutorError as exc:
        print(json.dumps(_error_payload(exc.code), sort_keys=True), file=sys.stderr)
        return 2
    except Exception:
        print(json.dumps(_error_payload("INTERNAL_ERROR"), sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
