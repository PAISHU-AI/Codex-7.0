#!/usr/bin/env python3
"""Approval-bound deletion of an exact list of Python bytecode residue files.

This is intentionally not a general cleanup utility.  It accepts only canonical
absolute ``.pyc``/``.pyo`` regular files beneath one canonical root, freezes
their identity and content in a private plan, and removes only those exact
directory entries after a second full preflight.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterator


PLAN_SCHEMA = "paishu-ceo-agent/exact-residue-delete-plan-v1"
AUTH_SCHEMA = "paishu-ceo-agent/exact-residue-delete-authorization-v1"
RECEIPT_SCHEMA = "paishu-ceo-agent/exact-residue-delete-receipt-v1"
OPERATION = "exact-residue-delete"
ALLOWED_SUFFIXES = {".pyc", ".pyo"}
WILDCARD_CHARS = frozenset("*?[]{}")
PLAN_FIELDS = {
    "schema_version", "operation", "plan_id", "root_realpath",
    "receipt_path", "targets", "target_bindings_digest", "created_at",
    "mutation_authority",
}
TARGET_FIELDS = {
    "target_realpath", "file_type", "sha256", "size", "mode",
    "device", "inode", "link_count",
}
AUTH_FIELDS = {
    "schema_version", "operation", "decision", "action_class", "approver",
    "rationale", "plan_id", "plan_sha256", "root_realpath", "receipt_path",
    "target_realpaths", "target_bindings_digest", "idempotency_key",
    "expires_on_drift", "mutation_authority", "exact_unlink_only",
    "external_side_effect", "data_leaves_device", "issued_at",
}
RECEIPT_FIELDS = {
    "schema_version", "operation", "state", "plan_id", "plan_sha256",
    "authorization_sha256", "idempotency_key", "root_realpath",
    "receipt_path", "target_bindings_digest", "completed_targets",
    "started_at", "updated_at", "completed_at",
}
COMPLETED_TARGET_FIELDS = {
    "target_realpath", "sha256", "device", "inode", "deleted_at",
}


class ResidueDeleteError(ValueError):
    """Fail-closed plan, authorization, drift, or mutation error."""


def _reject_constant(value: str) -> None:
    raise ResidueDeleteError(f"non-finite JSON constant is forbidden: {value}")


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ResidueDeleteError(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def strict_json(data: bytes, label: str) -> Any:
    try:
        text = data.decode("utf-8")
        return json.loads(
            text, object_pairs_hook=_pairs, parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, ResidueDeleteError) as exc:
        raise ResidueDeleteError(f"invalid JSON in {label}: {exc}") from exc


def canonical_json(value: Any) -> bytes:
    return (json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _is_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def _same_identity(left: os.stat_result, right: os.stat_result) -> bool:
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    return all(getattr(left, field) == getattr(right, field) for field in fields)


def _require_absolute_normalized(path: Path, label: str) -> None:
    if not path.is_absolute() or Path(os.path.normpath(str(path))) != path:
        raise ResidueDeleteError(f"{label} must be an absolute normalized path: {path}")
    if any(character in str(path) for character in WILDCARD_CHARS):
        raise ResidueDeleteError(f"wildcards are forbidden in {label}: {path}")


def _canonical_directory(path: Path, label: str) -> Path:
    _require_absolute_normalized(path, label)
    try:
        resolved = path.resolve(strict=True)
        info = os.lstat(path)
    except (FileNotFoundError, OSError) as exc:
        raise ResidueDeleteError(f"{label} is unavailable: {path}") from exc
    if resolved != path or not stat.S_ISDIR(info.st_mode) or path.is_symlink():
        raise ResidueDeleteError(f"{label} must be a canonical non-symlink directory: {path}")
    return path


def _canonical_output_path(path: Path, label: str, *, may_exist: bool) -> Path:
    _require_absolute_normalized(path, label)
    parent = _canonical_directory(path.parent, f"{label} parent")
    expected = parent / path.name
    if expected != path:
        raise ResidueDeleteError(f"{label} is not canonical: {path}")
    if path.exists() or path.is_symlink():
        if not may_exist:
            raise ResidueDeleteError(f"{label} already exists: {path}")
        try:
            info = os.lstat(path)
        except OSError as exc:
            raise ResidueDeleteError(f"{label} is unavailable: {path}") from exc
        if path.is_symlink() or not stat.S_ISREG(info.st_mode) or path.resolve(strict=True) != path:
            raise ResidueDeleteError(f"{label} must be a canonical regular file: {path}")
    return path


def _read_fd_all(descriptor: int) -> bytes:
    pieces: list[bytes] = []
    while True:
        chunk = os.read(descriptor, 1024 * 1024)
        if not chunk:
            return b"".join(pieces)
        pieces.append(chunk)


@contextlib.contextmanager
def locked_private_json(
    path: Path, *, exclusive: bool = False,
) -> Iterator[tuple[Any, bytes]]:
    _require_absolute_normalized(path, "private JSON path")
    try:
        if path.resolve(strict=True) != path:
            raise ResidueDeleteError(f"private JSON path is not canonical: {path}")
        before = os.lstat(path)
    except (FileNotFoundError, OSError) as exc:
        raise ResidueDeleteError(f"private JSON file is unavailable: {path}") from exc
    if path.is_symlink() or not stat.S_ISREG(before.st_mode) or stat.S_IMODE(before.st_mode) != 0o600:
        raise ResidueDeleteError("private JSON must be a mode-0600 regular non-symlink file")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise ResidueDeleteError(f"private JSON cannot be opened safely: {path}") from exc
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH)
        opened = os.fstat(descriptor)
        if not _same_identity(before, opened) or stat.S_IMODE(opened.st_mode) != 0o600:
            raise ResidueDeleteError("private JSON identity or mode changed before open")
        data = _read_fd_all(descriptor)
        after = os.fstat(descriptor)
        current = os.lstat(path)
        if not _same_identity(opened, after) or not _same_identity(after, current):
            raise ResidueDeleteError("private JSON changed while being read")
        yield strict_json(data, str(path)), data
    finally:
        os.close(descriptor)


def _write_private_new(path: Path, value: Any) -> None:
    _canonical_output_path(path, "private output", may_exist=False)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        data = canonical_json(value)
        offset = 0
        while offset < len(data):
            offset += os.write(descriptor, data[offset:])
        os.fsync(descriptor)
    except Exception:
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass
        raise
    finally:
        os.close(descriptor)


def _write_private_replace(path: Path, value: Any) -> None:
    _canonical_output_path(path, "private output", may_exist=True)
    info = os.lstat(path)
    if stat.S_IMODE(info.st_mode) != 0o600:
        raise ResidueDeleteError("existing private output must remain mode 0600")
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        os.fchmod(descriptor, 0o600)
        data = canonical_json(value)
        offset = 0
        while offset < len(data):
            offset += os.write(descriptor, data[offset:])
        os.fsync(descriptor)
        os.close(descriptor)
        descriptor = -1
        os.replace(temporary, path)
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def _hash_descriptor(descriptor: int) -> str:
    digest = hashlib.sha256()
    os.lseek(descriptor, 0, os.SEEK_SET)
    while True:
        chunk = os.read(descriptor, 1024 * 1024)
        if not chunk:
            break
        digest.update(chunk)
    os.lseek(descriptor, 0, os.SEEK_SET)
    return digest.hexdigest()


def _open_target(path: Path, root: Path) -> tuple[int, os.stat_result]:
    _require_absolute_normalized(path, "target")
    if path.suffix not in ALLOWED_SUFFIXES:
        raise ResidueDeleteError(f"target suffix is not allowlisted: {path}")
    try:
        path.relative_to(root)
    except ValueError as exc:
        raise ResidueDeleteError(f"target is outside bound root: {path}") from exc
    if path == root:
        raise ResidueDeleteError("bound root cannot be a target")
    try:
        resolved = path.resolve(strict=True)
        before = os.lstat(path)
    except (FileNotFoundError, OSError) as exc:
        raise ResidueDeleteError(f"target is unavailable: {path}") from exc
    if resolved != path or path.is_symlink() or not stat.S_ISREG(before.st_mode):
        raise ResidueDeleteError(f"target must be a canonical regular non-symlink file: {path}")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise ResidueDeleteError(f"target cannot be opened safely: {path}") from exc
    opened = os.fstat(descriptor)
    current = os.lstat(path)
    if not _same_identity(before, opened) or not _same_identity(opened, current):
        os.close(descriptor)
        raise ResidueDeleteError(f"target identity changed while opening: {path}")
    if opened.st_nlink != 1:
        os.close(descriptor)
        raise ResidueDeleteError(f"hard-linked target is forbidden: {path}")
    return descriptor, opened


def _target_binding(path: Path, root: Path) -> dict[str, Any]:
    descriptor, info = _open_target(path, root)
    try:
        digest = _hash_descriptor(descriptor)
        if not _same_identity(info, os.fstat(descriptor)):
            raise ResidueDeleteError(f"target changed while hashing: {path}")
    finally:
        os.close(descriptor)
    return {
        "target_realpath": str(path),
        "file_type": "regular_file",
        "sha256": digest,
        "size": info.st_size,
        "mode": stat.S_IMODE(info.st_mode),
        "device": info.st_dev,
        "inode": info.st_ino,
        "link_count": info.st_nlink,
    }


def _binding_digest(targets: list[dict[str, Any]]) -> str:
    return sha256_bytes(canonical_json(targets))


def _plan_id(root: str, receipt: str, binding_digest: str) -> str:
    return sha256_bytes(canonical_json({
        "operation": OPERATION,
        "root_realpath": root,
        "receipt_path": receipt,
        "target_bindings_digest": binding_digest,
    }))


def create_plan(
    root: Path, targets: list[Path], receipt_path: Path, output_path: Path,
    *, created_at: str | None = None,
) -> dict[str, Any]:
    root = _canonical_directory(root, "bound root")
    _canonical_output_path(receipt_path, "receipt path", may_exist=False)
    _canonical_output_path(output_path, "plan path", may_exist=False)
    if receipt_path == output_path:
        raise ResidueDeleteError("plan and receipt paths must be distinct")
    if not targets:
        raise ResidueDeleteError("at least one exact target is required")
    raw = [str(path) for path in targets]
    if len(raw) != len(set(raw)):
        raise ResidueDeleteError("duplicate target paths are forbidden")
    bindings = [_target_binding(path, root) for path in targets]
    bindings.sort(key=lambda row: row["target_realpath"])
    identities = [(row["device"], row["inode"]) for row in bindings]
    if len(identities) != len(set(identities)):
        raise ResidueDeleteError("multiple target paths to one inode are forbidden")
    binding_digest = _binding_digest(bindings)
    plan = {
        "schema_version": PLAN_SCHEMA,
        "operation": OPERATION,
        "plan_id": _plan_id(str(root), str(receipt_path), binding_digest),
        "root_realpath": str(root),
        "receipt_path": str(receipt_path),
        "targets": bindings,
        "target_bindings_digest": binding_digest,
        "created_at": created_at or utc_now(),
        "mutation_authority": False,
    }
    _write_private_new(output_path, plan)
    return plan


def validate_plan(plan: Any) -> dict[str, Any]:
    if not isinstance(plan, dict) or set(plan) != PLAN_FIELDS:
        raise ResidueDeleteError("plan fields mismatch")
    if plan["schema_version"] != PLAN_SCHEMA or plan["operation"] != OPERATION:
        raise ResidueDeleteError("plan schema or operation mismatch")
    if plan["mutation_authority"] is not False:
        raise ResidueDeleteError("a plan cannot grant mutation authority")
    if not isinstance(plan["created_at"], str) or not plan["created_at"]:
        raise ResidueDeleteError("plan created_at is invalid")
    if not isinstance(plan["root_realpath"], str) or not isinstance(plan["receipt_path"], str):
        raise ResidueDeleteError("plan root and receipt paths must be strings")
    if not _is_sha256(plan["plan_id"]) or not _is_sha256(plan["target_bindings_digest"]):
        raise ResidueDeleteError("plan id or target bindings digest is invalid")
    root = _canonical_directory(Path(plan["root_realpath"]), "bound root")
    receipt = _canonical_output_path(Path(plan["receipt_path"]), "receipt path", may_exist=True)
    targets = plan["targets"]
    if not isinstance(targets, list) or not targets:
        raise ResidueDeleteError("plan targets must be a non-empty list")
    names: list[str] = []
    identities: list[tuple[int, int]] = []
    for row in targets:
        if not isinstance(row, dict) or set(row) != TARGET_FIELDS:
            raise ResidueDeleteError("plan target fields mismatch")
        if row["file_type"] != "regular_file" or row["link_count"] != 1:
            raise ResidueDeleteError("plan target type or link count is invalid")
        if not _is_sha256(row["sha256"]):
            raise ResidueDeleteError("plan target sha256 is invalid")
        if not all(isinstance(row[field], int) and not isinstance(row[field], bool)
                   for field in ("size", "mode", "device", "inode", "link_count")):
            raise ResidueDeleteError("plan target numeric binding is invalid")
        if not isinstance(row["target_realpath"], str):
            raise ResidueDeleteError("plan target realpath must be a string")
        target = Path(row["target_realpath"])
        _require_absolute_normalized(target, "target")
        if target.suffix not in ALLOWED_SUFFIXES:
            raise ResidueDeleteError(f"target suffix is not allowlisted: {target}")
        try:
            target.relative_to(root)
        except ValueError as exc:
            raise ResidueDeleteError(f"target is outside bound root: {target}") from exc
        _canonical_directory(target.parent, "target parent")
        if target.parent / target.name != target:
            raise ResidueDeleteError(f"target is not canonical: {target}")
        names.append(str(target))
        identities.append((row["device"], row["inode"]))
    if names != sorted(names) or len(names) != len(set(names)):
        raise ResidueDeleteError("plan targets must be sorted and unique")
    if len(identities) != len(set(identities)):
        raise ResidueDeleteError("plan target inode identities must be unique")
    expected_digest = _binding_digest(targets)
    if plan["target_bindings_digest"] != expected_digest:
        raise ResidueDeleteError("plan target bindings digest mismatch")
    expected_plan_id = _plan_id(str(root), str(receipt), expected_digest)
    if plan["plan_id"] != expected_plan_id:
        raise ResidueDeleteError("plan id mismatch")
    return plan


def authorization_bindings(plan: dict[str, Any], plan_sha256: str) -> dict[str, Any]:
    plan = validate_plan(plan)
    if not _is_sha256(plan_sha256):
        raise ResidueDeleteError("plan SHA-256 is invalid")
    idempotency_key = sha256_bytes(canonical_json({
        "operation": OPERATION,
        "plan_id": plan["plan_id"],
        "plan_sha256": plan_sha256,
        "target_bindings_digest": plan["target_bindings_digest"],
    }))
    return {
        "plan_id": plan["plan_id"],
        "plan_sha256": plan_sha256,
        "root_realpath": plan["root_realpath"],
        "receipt_path": plan["receipt_path"],
        "target_realpaths": [row["target_realpath"] for row in plan["targets"]],
        "target_bindings_digest": plan["target_bindings_digest"],
        "idempotency_key": idempotency_key,
    }


def validate_authorization(
    authorization: Any, plan: dict[str, Any], plan_sha256: str,
) -> dict[str, Any]:
    if not isinstance(authorization, dict) or set(authorization) != AUTH_FIELDS:
        raise ResidueDeleteError("authorization fields mismatch")
    if authorization["schema_version"] != AUTH_SCHEMA or authorization["operation"] != OPERATION:
        raise ResidueDeleteError("authorization schema or operation mismatch")
    if authorization["decision"] != "approved" or authorization["action_class"] != "A3":
        raise ResidueDeleteError("authorization decision or action class is invalid")
    if not isinstance(authorization["approver"], str) or not authorization["approver"]:
        raise ResidueDeleteError("authorization approver is required")
    if not isinstance(authorization["rationale"], str) or not authorization["rationale"]:
        raise ResidueDeleteError("authorization rationale is required")
    if not isinstance(authorization["issued_at"], str) or not authorization["issued_at"]:
        raise ResidueDeleteError("authorization issued_at is required")
    invariants = {
        "expires_on_drift": True,
        "mutation_authority": True,
        "exact_unlink_only": True,
        "external_side_effect": False,
        "data_leaves_device": False,
    }
    for field, expected in invariants.items():
        if authorization[field] is not expected:
            raise ResidueDeleteError(f"authorization invariant mismatch: {field}")
    expected_bindings = authorization_bindings(plan, plan_sha256)
    for field, expected in expected_bindings.items():
        if authorization[field] != expected:
            raise ResidueDeleteError(f"authorization binding mismatch: {field}")
    return authorization


class TargetHandle:
    def __init__(
        self, binding: dict[str, Any], file_descriptor: int,
        parent_descriptor: int,
    ) -> None:
        self.binding = binding
        self.file_descriptor = file_descriptor
        self.parent_descriptor = parent_descriptor

    def close(self) -> None:
        os.close(self.file_descriptor)
        os.close(self.parent_descriptor)


def _matches_binding(info: os.stat_result, binding: dict[str, Any]) -> bool:
    return (
        stat.S_ISREG(info.st_mode)
        and stat.S_IMODE(info.st_mode) == binding["mode"]
        and info.st_size == binding["size"]
        and info.st_dev == binding["device"]
        and info.st_ino == binding["inode"]
        and info.st_nlink == binding["link_count"] == 1
    )


def _preflight_target(root: Path, binding: dict[str, Any]) -> TargetHandle:
    path = Path(binding["target_realpath"])
    file_descriptor, info = _open_target(path, root)
    parent_flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        parent_descriptor = os.open(path.parent, parent_flags)
    except OSError as exc:
        os.close(file_descriptor)
        raise ResidueDeleteError(f"target parent cannot be opened safely: {path.parent}") from exc
    try:
        named = os.stat(path.name, dir_fd=parent_descriptor, follow_symlinks=False)
        if not _matches_binding(info, binding) or not _matches_binding(named, binding):
            raise ResidueDeleteError(f"target type or identity drift: {path}")
        if _hash_descriptor(file_descriptor) != binding["sha256"]:
            raise ResidueDeleteError(f"target content hash drift: {path}")
        if not _same_identity(info, os.fstat(file_descriptor)):
            raise ResidueDeleteError(f"target changed during preflight: {path}")
    except Exception:
        os.close(file_descriptor)
        os.close(parent_descriptor)
        raise
    return TargetHandle(binding, file_descriptor, parent_descriptor)


def full_preflight(plan: dict[str, Any]) -> list[TargetHandle]:
    plan = validate_plan(plan)
    root = Path(plan["root_realpath"])
    handles: list[TargetHandle] = []
    try:
        for binding in plan["targets"]:
            handles.append(_preflight_target(root, binding))
    except Exception:
        for handle in handles:
            handle.close()
        raise
    return handles


def preview(plan_path: Path) -> dict[str, Any]:
    with locked_private_json(plan_path) as (raw_plan, plan_bytes):
        plan = validate_plan(raw_plan)
        handles = full_preflight(plan)
        try:
            return {
                "status": "PREVIEW_ONLY",
                "mutation_performed": False,
                "plan_id": plan["plan_id"],
                "plan_sha256": sha256_bytes(plan_bytes),
                "root_realpath": plan["root_realpath"],
                "receipt_path": plan["receipt_path"],
                "target_count": len(handles),
                "target_realpaths": [item.binding["target_realpath"] for item in handles],
                "target_bindings_digest": plan["target_bindings_digest"],
            }
        finally:
            for handle in handles:
                handle.close()


def _receipt_base(
    plan: dict[str, Any], plan_sha: str, authorization_sha: str,
    idempotency_key: str, now: str,
) -> dict[str, Any]:
    return {
        "schema_version": RECEIPT_SCHEMA,
        "operation": OPERATION,
        "state": "APPLYING",
        "plan_id": plan["plan_id"],
        "plan_sha256": plan_sha,
        "authorization_sha256": authorization_sha,
        "idempotency_key": idempotency_key,
        "root_realpath": plan["root_realpath"],
        "receipt_path": plan["receipt_path"],
        "target_bindings_digest": plan["target_bindings_digest"],
        "completed_targets": [],
        "started_at": now,
        "updated_at": now,
        "completed_at": None,
    }


def _validate_receipt(
    value: Any, plan: dict[str, Any], plan_sha: str, authorization_sha: str,
    idempotency_key: str,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != RECEIPT_FIELDS:
        raise ResidueDeleteError("receipt fields mismatch")
    if value["schema_version"] != RECEIPT_SCHEMA or value["operation"] != OPERATION:
        raise ResidueDeleteError("receipt schema or operation mismatch")
    if value["state"] not in {"APPLYING", "COMPLETE"}:
        raise ResidueDeleteError("receipt state is invalid")
    for field in ("started_at", "updated_at"):
        if not isinstance(value[field], str) or not value[field]:
            raise ResidueDeleteError(f"receipt timestamp is invalid: {field}")
    expected = {
        "plan_id": plan["plan_id"],
        "plan_sha256": plan_sha,
        "authorization_sha256": authorization_sha,
        "idempotency_key": idempotency_key,
        "root_realpath": plan["root_realpath"],
        "receipt_path": plan["receipt_path"],
        "target_bindings_digest": plan["target_bindings_digest"],
    }
    for field, item in expected.items():
        if value[field] != item:
            raise ResidueDeleteError(f"receipt binding mismatch: {field}")
    completed = value["completed_targets"]
    if not isinstance(completed, list):
        raise ResidueDeleteError("receipt completed_targets must be a list")
    if len(completed) > len(plan["targets"]):
        raise ResidueDeleteError("receipt contains excess completed targets")
    for index, row in enumerate(completed):
        if not isinstance(row, dict) or set(row) != COMPLETED_TARGET_FIELDS:
            raise ResidueDeleteError("receipt completed target fields mismatch")
        binding = plan["targets"][index]
        for field in ("target_realpath", "sha256", "device", "inode"):
            if row[field] != binding[field]:
                raise ResidueDeleteError(f"receipt completed target binding mismatch: {field}")
        if not isinstance(row["deleted_at"], str) or not row["deleted_at"]:
            raise ResidueDeleteError("receipt deletion timestamp is invalid")
    if value["state"] == "COMPLETE":
        if len(completed) != len(plan["targets"]) or not value["completed_at"]:
            raise ResidueDeleteError("complete receipt is incomplete")
    elif value["completed_at"] is not None:
        raise ResidueDeleteError("applying receipt cannot have completed_at")
    return value


@contextlib.contextmanager
def _receipt_lock(receipt: Path) -> Iterator[None]:
    lock_path = Path(f"{receipt}.lock")
    _canonical_output_path(lock_path, "receipt lock", may_exist=True)
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(lock_path, flags, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600:
            raise ResidueDeleteError("receipt lock must be a mode-0600 regular file")
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        os.close(descriptor)


def _require_absent(binding: dict[str, Any]) -> None:
    path = Path(binding["target_realpath"])
    try:
        os.lstat(path)
    except FileNotFoundError:
        return
    raise ResidueDeleteError(f"completed target reappeared: {path}")


def apply(plan_path: Path, authorization_path: Path) -> dict[str, Any]:
    with locked_private_json(plan_path, exclusive=True) as (raw_plan, plan_bytes):
        plan = validate_plan(raw_plan)
        plan_sha = sha256_bytes(plan_bytes)
        receipt_path = Path(plan["receipt_path"])
        control_paths = {str(plan_path), str(authorization_path), str(receipt_path)}
        if len(control_paths) != 3:
            raise ResidueDeleteError("plan, authorization, and receipt paths must be distinct")
        target_paths = {row["target_realpath"] for row in plan["targets"]}
        if target_paths & control_paths:
            raise ResidueDeleteError("control artifacts cannot be deletion targets")
        with locked_private_json(authorization_path) as (raw_authorization, authorization_bytes):
            authorization = validate_authorization(raw_authorization, plan, plan_sha)
        authorization_sha = sha256_bytes(authorization_bytes)
        with _receipt_lock(receipt_path):
            if receipt_path.exists() or receipt_path.is_symlink():
                with locked_private_json(receipt_path) as (raw_receipt, _receipt_bytes):
                    receipt = _validate_receipt(
                        raw_receipt, plan, plan_sha, authorization_sha,
                        authorization["idempotency_key"],
                    )
            else:
                # No mutation occurs until every target has passed one complete
                # preflight and all checked descriptors are retained.
                handles = full_preflight(plan)
                now = utc_now()
                receipt = _receipt_base(
                    plan, plan_sha, authorization_sha,
                    authorization["idempotency_key"], now,
                )
                try:
                    _write_private_new(receipt_path, receipt)
                except Exception:
                    for handle in handles:
                        handle.close()
                    raise
                for handle in handles:
                    handle.close()

            completed_count = len(receipt["completed_targets"])
            for binding in plan["targets"][:completed_count]:
                _require_absent(binding)
            if receipt["state"] == "COMPLETE":
                return {
                    "status": "ALREADY_APPLIED",
                    "mutation_performed": False,
                    "plan_id": plan["plan_id"],
                    "target_count": len(plan["targets"]),
                    "receipt_path": str(receipt_path),
                }

            remaining = plan["targets"][completed_count:]
            handles: list[TargetHandle] = []
            try:
                # Full preflight of every still-pending target happens before
                # this invocation performs its first unlink.
                root = Path(plan["root_realpath"])
                handles = [_preflight_target(root, binding) for binding in remaining]
                for handle in handles:
                    binding = handle.binding
                    target = Path(binding["target_realpath"])
                    named = os.stat(
                        target.name, dir_fd=handle.parent_descriptor,
                        follow_symlinks=False,
                    )
                    if not _matches_binding(named, binding) or not _matches_binding(
                        os.fstat(handle.file_descriptor), binding,
                    ):
                        raise ResidueDeleteError(f"target drift immediately before unlink: {target}")
                    os.unlink(target.name, dir_fd=handle.parent_descriptor)
                    try:
                        os.stat(target.name, dir_fd=handle.parent_descriptor, follow_symlinks=False)
                    except FileNotFoundError:
                        pass
                    else:
                        raise ResidueDeleteError(f"target still exists after unlink: {target}")
                    deleted_at = utc_now()
                    receipt["completed_targets"].append({
                        "target_realpath": str(target),
                        "sha256": binding["sha256"],
                        "device": binding["device"],
                        "inode": binding["inode"],
                        "deleted_at": deleted_at,
                    })
                    receipt["updated_at"] = deleted_at
                    _write_private_replace(receipt_path, receipt)
            finally:
                for handle in handles:
                    handle.close()

            completed_at = utc_now()
            receipt["state"] = "COMPLETE"
            receipt["updated_at"] = completed_at
            receipt["completed_at"] = completed_at
            _write_private_replace(receipt_path, receipt)
            return {
                "status": "APPLIED",
                "mutation_performed": bool(remaining),
                "plan_id": plan["plan_id"],
                "target_count": len(plan["targets"]),
                "receipt_path": str(receipt_path),
            }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Exact, approval-bound .pyc/.pyo residue deletion",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser("plan", help="freeze an exact private plan")
    plan_parser.add_argument("--root", required=True)
    plan_parser.add_argument("--target", action="append", required=True)
    plan_parser.add_argument("--receipt", required=True)
    plan_parser.add_argument("--output", required=True)

    preview_parser = subparsers.add_parser("preview", help="validate without mutation")
    preview_parser.add_argument("--plan", required=True)

    apply_parser = subparsers.add_parser("apply", help="apply an exact approved plan")
    apply_parser.add_argument("--plan", required=True)
    apply_parser.add_argument("--authorization", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "plan":
            value = create_plan(
                Path(args.root), [Path(item) for item in args.target],
                Path(args.receipt), Path(args.output),
            )
            result = {
                "status": "PLAN_CREATED",
                "mutation_performed": False,
                "plan_id": value["plan_id"],
                "target_count": len(value["targets"]),
                "plan_path": args.output,
            }
        elif args.command == "preview":
            result = preview(Path(args.plan))
        else:
            result = apply(Path(args.plan), Path(args.authorization))
    except (OSError, ResidueDeleteError) as exc:
        print(f"exact-residue-delete: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
