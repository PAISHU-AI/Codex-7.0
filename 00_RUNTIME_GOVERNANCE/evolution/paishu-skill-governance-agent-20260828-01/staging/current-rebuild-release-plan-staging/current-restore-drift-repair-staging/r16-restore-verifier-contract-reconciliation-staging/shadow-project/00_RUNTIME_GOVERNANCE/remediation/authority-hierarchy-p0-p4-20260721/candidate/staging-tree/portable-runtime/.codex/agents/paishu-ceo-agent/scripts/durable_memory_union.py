#!/usr/bin/env python3
"""Review Live-only memory and perform exact Portable-to-Live A4 mirrors.

Canonical Portable is the source authority. Live-only bytes can become only a
read-only intake candidate; they are never copied into Portable by this tool.
Same-path review conflicts fail closed. Any write is Portable-to-Live A4.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any


PLAN_SCHEMA = "paishu-ceo-agent/durable-memory-reconciliation-plan-v2"
ALLOWLIST_SCHEMA = "paishu-ceo-agent/durable-memory-union-allowlist-v1"
AUTHORIZATION_SCHEMA = "paishu-ceo-agent/durable-memory-reconciliation-authorization-v2"
RESULT_SCHEMA = "paishu-ceo-agent/durable-memory-reconciliation-result-v2"
STRATEGIES = {"review-live-only", "mirror-portable-to-live"}
SAFE_CONTENT_CLASSES = {
    "durable-project-governance",
    "durable-runtime-governance",
    "redacted-rollout-summary",
    "redacted-user-preference",
}
SAFE_SUFFIXES = {".json", ".jsonl", ".md", ".toml", ".txt"}
DENIED_PARTS = {
    ".env",
    "auth",
    "browser-profile",
    "cookie",
    "cookies",
    "credential",
    "credentials",
    "id_rsa",
    "keychain",
    "oauth",
    "private-key",
    "secret",
    "secrets",
    "session",
    "sessions",
    "token",
    "tokens",
}
SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(rb"(?i)(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)\s*[:=]\s*['\"]?[A-Za-z0-9_./+\-=]{16,}"),
    re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(rb"\bgh[opusr]_[A-Za-z0-9]{20,}\b"),
)
MAX_FILE_BYTES = 2 * 1024 * 1024


class UnionError(RuntimeError):
    """The requested reconciliation is unsafe, stale, or unauthorized."""


def _strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise UnionError(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def load_json(path: Path) -> Any:
    try:
        return json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_strict_object,
            parse_constant=lambda value: (_ for _ in ()).throw(
                UnionError(f"non-finite JSON constant: {value}")
            ),
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise UnionError(f"cannot read JSON {path}: {exc}") from exc


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def _safe_root(path: Path, label: str) -> Path:
    if not path.is_absolute():
        raise UnionError(f"{label} must be an absolute path")
    if not path.exists() or not path.is_dir() or path.is_symlink():
        raise UnionError(f"{label} must be an existing non-symlink directory")
    return path.resolve(strict=True)


def _safe_relative(value: Any) -> str:
    if not isinstance(value, str) or not value:
        raise UnionError("allowlist relative_path must be a non-empty string")
    pure = PurePosixPath(value)
    if pure.is_absolute() or value != pure.as_posix() or any(part in {"", ".", ".."} for part in pure.parts):
        raise UnionError(f"unsafe relative path: {value!r}")
    folded = {part.casefold() for part in pure.parts}
    if ".git" in folded or folded & DENIED_PARTS:
        raise UnionError(f"privacy-denied path: {value}")
    if pure.suffix.casefold() not in SAFE_SUFFIXES:
        raise UnionError(f"file suffix is not privacy-whitelisted: {value}")
    return value


def inventory(root: Path) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}

    def walk(directory: Path, prefix: PurePosixPath) -> None:
        try:
            entries = sorted(os.scandir(directory), key=lambda item: item.name)
        except OSError as exc:
            raise UnionError(f"cannot inventory {directory}: {exc}") from exc
        for entry in entries:
            relative = prefix / entry.name
            if ".git" in relative.parts:
                continue
            path = Path(entry.path)
            if entry.is_symlink():
                raise UnionError(f"symlink is forbidden in memory root: {relative.as_posix()}")
            if entry.is_dir(follow_symlinks=False):
                walk(path, relative)
            elif entry.is_file(follow_symlinks=False):
                info = entry.stat(follow_symlinks=False)
                result[relative.as_posix()] = {
                    "sha256": sha256_file(path),
                    "mode": stat.S_IMODE(info.st_mode),
                    "size": info.st_size,
                }
            else:
                raise UnionError(f"unsupported filesystem entry: {relative.as_posix()}")

    walk(root, PurePosixPath())
    return result


def inventory_digest(value: dict[str, dict[str, Any]]) -> str:
    return sha256_bytes(canonical_json(value))


def _privacy_check(path: Path, relative: str, content_class: str) -> None:
    if content_class not in SAFE_CONTENT_CLASSES:
        raise UnionError(f"content_class is not privacy-whitelisted for {relative}")
    _safe_relative(relative)
    try:
        size = path.stat(follow_symlinks=False).st_size
        if size > MAX_FILE_BYTES:
            raise UnionError(f"file exceeds privacy scan limit: {relative}")
        payload = path.read_bytes()
        payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise UnionError(f"memory file is not UTF-8 text: {relative}") from exc
    except OSError as exc:
        raise UnionError(f"cannot privacy-check {relative}: {exc}") from exc
    for pattern in SECRET_PATTERNS:
        if pattern.search(payload):
            raise UnionError(f"possible secret content rejected: {relative}")


def _load_allowlist(path: Path) -> dict[str, str]:
    raw = load_json(path)
    if not isinstance(raw, dict) or raw.get("schema_version") != ALLOWLIST_SCHEMA:
        raise UnionError("allowlist schema mismatch")
    entries = raw.get("entries")
    if not isinstance(entries, list):
        raise UnionError("allowlist entries must be a list")
    result: dict[str, str] = {}
    for index, row in enumerate(entries):
        if not isinstance(row, dict) or set(row) != {
            "relative_path", "content_class", "durable", "non_secret"
        }:
            raise UnionError(f"allowlist entry {index} has an invalid field set")
        relative = _safe_relative(row.get("relative_path"))
        if relative in result:
            raise UnionError(f"duplicate allowlist path: {relative}")
        if row.get("durable") is not True or row.get("non_secret") is not True:
            raise UnionError(f"allowlist entry is not durable and non-secret: {relative}")
        content_class = row.get("content_class")
        if content_class not in SAFE_CONTENT_CLASSES:
            raise UnionError(f"invalid content_class for {relative}")
        result[relative] = content_class
    return result


def _difference_paths(live: dict[str, dict[str, Any]], portable: dict[str, dict[str, Any]]) -> set[str]:
    return {
        relative
        for relative in set(live) | set(portable)
        if live.get(relative) != portable.get(relative)
    }


def _action_class(entries: list[dict[str, Any]]) -> str:
    """Read-only intake is A1; every permitted write is Portable-to-Live A4."""
    if not entries:
        raise UnionError("cannot derive action class from an empty plan")
    writes = [row for row in entries if row.get("operation") == "atomic-copy-no-delete"]
    if not writes:
        return "A1"
    if any(
        row.get("source_side") != "portable" or row.get("target_side") != "live"
        for row in writes
    ):
        raise UnionError("only Portable-to-Live writes are permitted")
    return "A4"


def _copy_entry(
    relative: str,
    content_class: str,
    source_side: str,
    target_side: str,
    inventories: dict[str, dict[str, dict[str, Any]]],
    roots: dict[str, Path],
) -> dict[str, Any]:
    source_meta = inventories[source_side].get(relative)
    target_meta = inventories[target_side].get(relative)
    if source_meta is None:
        raise UnionError(f"mirror source is absent for {relative}")
    _privacy_check(roots[source_side] / relative, relative, content_class)
    return {
        "relative_path": relative,
        "content_class": content_class,
        "source_side": source_side,
        "target_side": target_side,
        "source_sha256": source_meta["sha256"],
        "source_mode": source_meta["mode"],
        "target_precondition": (
            {"kind": "absent"}
            if target_meta is None
            else {"kind": "file", "sha256": target_meta["sha256"], "mode": target_meta["mode"]}
        ),
        "operation": "atomic-copy-no-delete",
    }


def _preserve_entry(
    relative: str,
    content_class: str,
    preserve_side: str,
    inventories: dict[str, dict[str, dict[str, Any]]],
    roots: dict[str, Path],
) -> dict[str, Any]:
    preserved_meta = inventories[preserve_side].get(relative)
    if preserved_meta is None:
        raise UnionError(f"preserved target is absent for {relative}")
    _privacy_check(roots[preserve_side] / relative, relative, content_class)
    return {
        "relative_path": relative,
        "content_class": content_class,
        "preserve_side": preserve_side,
        "preserved_sha256": preserved_meta["sha256"],
        "preserved_mode": preserved_meta["mode"],
        "operation": "preserve-target-noop",
    }


def _live_only_intake_entry(
    relative: str,
    content_class: str,
    inventories: dict[str, dict[str, dict[str, Any]]],
    roots: dict[str, Path],
) -> dict[str, Any]:
    live_meta = inventories["live"].get(relative)
    if live_meta is None or inventories["portable"].get(relative) is not None:
        raise UnionError(f"live-only intake identity is invalid for {relative}")
    _privacy_check(roots["live"] / relative, relative, content_class)
    return {
        "relative_path": relative,
        "content_class": content_class,
        "source_side": "live",
        "source_sha256": live_meta["sha256"],
        "source_mode": live_meta["mode"],
        "provenance": "live-runtime-observation",
        "classification": "candidate-only-untrusted-source",
        "portable_promotion_required": True,
        "mutation_authority": False,
        "operation": "live-only-intake-noop",
    }


def build_plan(live_root: Path, portable_root: Path, allowlist_path: Path, strategy: str) -> dict[str, Any]:
    if strategy not in STRATEGIES:
        raise UnionError(f"invalid strategy: {strategy}")
    roots = {
        "live": _safe_root(live_root, "live_root"),
        "portable": _safe_root(portable_root, "portable_root"),
    }
    if roots["live"] == roots["portable"]:
        raise UnionError("live_root and portable_root must be distinct")
    allowlist_realpath = allowlist_path.resolve(strict=True)
    if any(allowlist_realpath == root or root in allowlist_realpath.parents for root in roots.values()):
        raise UnionError("allowlist must be outside both memory roots")
    inventories = {side: inventory(root) for side, root in roots.items()}
    differences = _difference_paths(inventories["live"], inventories["portable"])
    allowlist = _load_allowlist(allowlist_path)
    if set(allowlist) != differences:
        missing = sorted(differences - set(allowlist))
        extra = sorted(set(allowlist) - differences)
        raise UnionError(f"allowlist must exactly cover current differences; missing={missing} extra={extra}")
    if not differences:
        raise UnionError("no memory differences require reconciliation")

    entries: list[dict[str, Any]] = []
    for relative in sorted(differences):
        live_meta = inventories["live"].get(relative)
        portable_meta = inventories["portable"].get(relative)
        if live_meta is not None and portable_meta is not None and strategy == "review-live-only":
            raise UnionError(f"same-path conflict requires owner review and fails closed: {relative}")
        if live_meta is not None and portable_meta is None:
            entries.append(
                _live_only_intake_entry(
                    relative, allowlist[relative], inventories, roots,
                )
            )
        elif strategy == "review-live-only":
            entries.append(
                _preserve_entry(
                    relative,
                    allowlist[relative],
                    "portable",
                    inventories,
                    roots,
                )
            )
        else:
            entries.append(
                _copy_entry(
                    relative,
                    allowlist[relative],
                    "portable",
                    "live",
                    inventories,
                    roots,
                )
            )

    expected = {side: {key: dict(value) for key, value in items.items()} for side, items in inventories.items()}
    for row in entries:
        if row["operation"] in {"preserve-target-noop", "live-only-intake-noop"}:
            continue
        expected[row["target_side"]][row["relative_path"]] = dict(
            inventories[row["source_side"]][row["relative_path"]]
        )
    action_class = _action_class(entries)
    body = {
        "schema_version": PLAN_SCHEMA,
        "strategy": strategy,
        "roots": {side: str(root) for side, root in roots.items()},
        "pre_inventory_sha256": {side: inventory_digest(value) for side, value in inventories.items()},
        "expected_post_inventory_sha256": {side: inventory_digest(value) for side, value in expected.items()},
        "entries": entries,
        "mutation_contract": {
            "action_class": action_class,
            "delete_allowed": False,
            "portable_is_source_authority": True,
            "live_to_portable_write_allowed": False,
            "live_only_requires_compiled_candidate": True,
            "authorization_mode": "0600",
            "rollback_required": True,
            "same_plan_idempotent": True,
        },
    }
    plan_sha = sha256_bytes(canonical_json(body))
    return {**body, "plan_sha256": plan_sha, "plan_id": "memory-union-" + plan_sha[7:23]}


def _validate_plan(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict) or raw.get("schema_version") != PLAN_SCHEMA:
        raise UnionError("plan schema mismatch")
    plan = dict(raw)
    plan_sha = plan.pop("plan_sha256", None)
    plan_id = plan.pop("plan_id", None)
    expected_sha = sha256_bytes(canonical_json(plan))
    if plan_sha != expected_sha or plan_id != "memory-union-" + expected_sha[7:23]:
        raise UnionError("plan digest or plan_id mismatch")
    if plan.get("strategy") not in STRATEGIES:
        raise UnionError("plan strategy is invalid")
    entries = plan.get("entries")
    if not isinstance(entries, list):
        raise UnionError("plan entries must be a list")
    if plan.get("mutation_contract") != {
        "action_class": _action_class(entries),
        "delete_allowed": False,
        "portable_is_source_authority": True,
        "live_to_portable_write_allowed": False,
        "live_only_requires_compiled_candidate": True,
        "authorization_mode": "0600",
        "rollback_required": True,
        "same_plan_idempotent": True,
    }:
        raise UnionError("plan mutation contract mismatch")
    return raw


def write_plan(path: Path, plan: dict[str, Any]) -> None:
    output_realpath = path.resolve(strict=False)
    for raw_root in plan.get("roots", {}).values():
        root = Path(raw_root)
        if output_realpath == root or root in output_realpath.parents:
            raise UnionError("plan output must be outside both memory roots")
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    try:
        descriptor = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise UnionError(f"refusing to overwrite existing plan: {path}") from exc
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(canonical_json(plan))


def _root_state(plan: dict[str, Any]) -> tuple[dict[str, Path], dict[str, str]]:
    roots: dict[str, Path] = {}
    digests: dict[str, str] = {}
    for side in ("live", "portable"):
        raw = plan.get("roots", {}).get(side)
        if not isinstance(raw, str):
            raise UnionError(f"plan root missing: {side}")
        root = _safe_root(Path(raw), f"plan.{side}_root")
        if str(root) != raw:
            raise UnionError(f"plan root realpath drift: {side}")
        roots[side] = root
        digests[side] = inventory_digest(inventory(root))
    return roots, digests


def _operation_counts(plan: dict[str, Any]) -> dict[str, int]:
    entries = plan.get("entries", [])
    return {
        "write_count": sum(row.get("operation") == "atomic-copy-no-delete" for row in entries),
        "preserved_noop_count": sum(row.get("operation") == "preserve-target-noop" for row in entries),
        "live_only_intake_count": sum(row.get("operation") == "live-only-intake-noop" for row in entries),
    }


def preview(plan_path: Path) -> dict[str, Any]:
    plan = _validate_plan(load_json(plan_path))
    plan_realpath = plan_path.resolve(strict=True)
    if any(plan_realpath == Path(root) or Path(root) in plan_realpath.parents for root in plan["roots"].values()):
        raise UnionError("plan file must be outside both memory roots")
    _, current = _root_state(plan)
    pre = plan.get("pre_inventory_sha256")
    post = plan.get("expected_post_inventory_sha256")
    if current == pre:
        state = "ready"
    elif current == post:
        state = "already_applied"
    else:
        state = "drifted"
    return {
        "schema_version": RESULT_SCHEMA,
        "operation": "preview",
        "state": state,
        "plan_id": plan["plan_id"],
        "plan_sha256": plan["plan_sha256"],
        "entry_count": len(plan.get("entries", [])),
        **_operation_counts(plan),
        "current_inventory_sha256": current,
        "mutation_performed": False,
    }


def _validate_authorization(path: Path, plan: dict[str, Any]) -> str:
    mode = stat.S_IMODE(path.stat(follow_symlinks=False).st_mode)
    if path.is_symlink() or not path.is_file() or mode != 0o600:
        raise UnionError("authorization must be a regular non-symlink file with mode 0600")
    authorization_realpath = path.resolve(strict=True)
    if any(
        authorization_realpath == Path(root) or Path(root) in authorization_realpath.parents
        for root in plan["roots"].values()
    ):
        raise UnionError("authorization must be outside both memory roots")
    raw = load_json(path)
    if not isinstance(raw, dict) or set(raw) != {
        "schema_version", "approved", "action_class", "plan_id", "plan_sha256", "target_realpaths"
    }:
        raise UnionError("authorization field set is invalid")
    if raw.get("schema_version") != AUTHORIZATION_SCHEMA:
        raise UnionError("authorization schema mismatch")
    expected_action_class = plan["mutation_contract"]["action_class"]
    if raw.get("approved") is not True or raw.get("action_class") != expected_action_class:
        raise UnionError(f"authorization does not grant planned {expected_action_class}")
    if raw.get("plan_id") != plan["plan_id"] or raw.get("plan_sha256") != plan["plan_sha256"]:
        raise UnionError("authorization is not bound to this plan")
    targets = sorted(
        str((Path(plan["roots"][row["target_side"]]) / row["relative_path"]).resolve(strict=False))
        for row in plan["entries"]
        if row.get("operation") == "atomic-copy-no-delete"
    )
    if raw.get("target_realpaths") != targets:
        raise UnionError("authorization target_realpaths mismatch")
    return sha256_file(path)


def _validate_entries(plan: dict[str, Any], roots: dict[str, Path]) -> None:
    entries = plan.get("entries")
    if not isinstance(entries, list) or not entries:
        raise UnionError("plan entries must be a non-empty list")
    seen: set[tuple[str, str]] = set()
    for row in entries:
        if not isinstance(row, dict):
            raise UnionError("plan entry is not an object")
        relative = _safe_relative(row.get("relative_path"))
        operation = row.get("operation")
        if operation == "live-only-intake-noop":
            if row.get("source_side") != "live" or row.get("mutation_authority") is not False:
                raise UnionError(f"invalid Live-only intake boundary for {relative}")
            if row.get("provenance") != "live-runtime-observation" or row.get("classification") != "candidate-only-untrusted-source":
                raise UnionError(f"invalid Live-only intake provenance for {relative}")
            if row.get("portable_promotion_required") is not True:
                raise UnionError(f"Live-only intake lacks Portable promotion gate: {relative}")
            source = roots["live"] / relative
            target = roots["portable"] / relative
            if source.is_symlink() or not source.is_file() or target.exists():
                raise UnionError(f"Live-only intake state drift: {relative}")
            if sha256_file(source) != row.get("source_sha256"):
                raise UnionError(f"Live-only intake prehash drift: {relative}")
            if stat.S_IMODE(source.stat().st_mode) != row.get("source_mode"):
                raise UnionError(f"Live-only intake mode drift: {relative}")
            _privacy_check(source, relative, row.get("content_class"))
            continue
        if operation == "preserve-target-noop":
            preserve_side = row.get("preserve_side")
            if preserve_side not in {"live", "portable"}:
                raise UnionError(f"invalid preserve side for {relative}")
            if (preserve_side, relative) in seen:
                raise UnionError(f"duplicate preserved entry: {relative}")
            seen.add((preserve_side, relative))
            preserved = roots[preserve_side] / relative
            if preserved.is_symlink() or not preserved.is_file():
                raise UnionError(f"preserved target is no longer a regular file: {relative}")
            if sha256_file(preserved) != row.get("preserved_sha256"):
                raise UnionError(f"preserved target prehash drift: {relative}")
            if stat.S_IMODE(preserved.stat().st_mode) != row.get("preserved_mode"):
                raise UnionError(f"preserved target mode drift: {relative}")
            _privacy_check(preserved, relative, row.get("content_class"))
            continue
        if operation != "atomic-copy-no-delete":
            raise UnionError(f"invalid plan operation for {relative}")
        source_side = row.get("source_side")
        target_side = row.get("target_side")
        if source_side != "portable" or target_side != "live":
            raise UnionError(f"invalid source/target sides for {relative}")
        if (target_side, relative) in seen:
            raise UnionError(f"duplicate target entry: {relative}")
        seen.add((target_side, relative))
        source = roots[source_side] / relative
        target = roots[target_side] / relative
        if source.is_symlink() or not source.is_file():
            raise UnionError(f"source is no longer a regular file: {relative}")
        if target.is_symlink():
            raise UnionError(f"target became a symlink: {relative}")
        if not target.parent.is_dir() or target.parent.is_symlink():
            raise UnionError(f"target parent must already exist: {relative}")
        if sha256_file(source) != row.get("source_sha256"):
            raise UnionError(f"source prehash drift: {relative}")
        _privacy_check(source, relative, row.get("content_class"))
        precondition = row.get("target_precondition")
        if not isinstance(precondition, dict):
            raise UnionError(f"target precondition missing: {relative}")
        if precondition.get("kind") == "absent":
            if target.exists():
                raise UnionError(f"target expected absent: {relative}")
        elif precondition.get("kind") == "file":
            if not target.is_file() or sha256_file(target) != precondition.get("sha256"):
                raise UnionError(f"target prehash drift: {relative}")
            if stat.S_IMODE(target.stat().st_mode) != precondition.get("mode"):
                raise UnionError(f"target mode drift: {relative}")
        else:
            raise UnionError(f"invalid target precondition: {relative}")


def _atomic_copy(source: Path, target: Path, mode: int) -> None:
    descriptor, raw_temp = tempfile.mkstemp(prefix=".paishu-memory-union.", dir=target.parent)
    temp_path = Path(raw_temp)
    try:
        with source.open("rb") as reader, os.fdopen(descriptor, "wb") as writer:
            shutil.copyfileobj(reader, writer)
            writer.flush()
            os.fsync(writer.fileno())
        os.chmod(temp_path, mode)
        os.replace(temp_path, target)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def _rollback(backups: list[tuple[Path, bytes | None, int | None]]) -> None:
    errors: list[str] = []
    for target, payload, mode in reversed(backups):
        try:
            if payload is None:
                if target.exists() and target.is_file() and not target.is_symlink():
                    target.unlink()
            else:
                descriptor, raw_temp = tempfile.mkstemp(prefix=".paishu-memory-rollback.", dir=target.parent)
                temp_path = Path(raw_temp)
                try:
                    with os.fdopen(descriptor, "wb") as handle:
                        handle.write(payload)
                        handle.flush()
                        os.fsync(handle.fileno())
                    os.chmod(temp_path, int(mode))
                    os.replace(temp_path, target)
                finally:
                    if temp_path.exists():
                        temp_path.unlink()
        except OSError as exc:
            errors.append(f"{target}: {exc}")
    if errors:
        raise UnionError("rollback failed: " + "; ".join(errors))


def apply(plan_path: Path, authorization_path: Path) -> dict[str, Any]:
    plan = _validate_plan(load_json(plan_path))
    plan_realpath = plan_path.resolve(strict=True)
    if any(plan_realpath == Path(root) or Path(root) in plan_realpath.parents for root in plan["roots"].values()):
        raise UnionError("plan file must be outside both memory roots")
    authorization_sha = _validate_authorization(authorization_path, plan)
    roots, current = _root_state(plan)
    if current == plan.get("expected_post_inventory_sha256"):
        return {
            "schema_version": RESULT_SCHEMA,
            "operation": "apply",
            "state": "already_applied",
            "plan_id": plan["plan_id"],
            "plan_sha256": plan["plan_sha256"],
            "authorization_sha256": authorization_sha,
            "entry_count": len(plan["entries"]),
            **_operation_counts(plan),
            "mutation_performed": False,
            "rollback_performed": False,
        }
    if current != plan.get("pre_inventory_sha256"):
        raise UnionError("full preflight failed: root inventory drift")
    _validate_entries(plan, roots)
    # Recompute after the entry-level checks to close the ordinary preflight race.
    if {side: inventory_digest(inventory(root)) for side, root in roots.items()} != current:
        raise UnionError("full preflight failed: root changed during validation")

    backups: list[tuple[Path, bytes | None, int | None]] = []
    try:
        for row in plan["entries"]:
            if row["operation"] in {"preserve-target-noop", "live-only-intake-noop"}:
                continue
            source = roots[row["source_side"]] / row["relative_path"]
            target = roots[row["target_side"]] / row["relative_path"]
            backups.append(
                (
                    target,
                    target.read_bytes() if target.exists() else None,
                    stat.S_IMODE(target.stat().st_mode) if target.exists() else None,
                )
            )
            if sha256_file(source) != row["source_sha256"]:
                raise UnionError(f"source changed during apply: {row['relative_path']}")
            _atomic_copy(source, target, int(row["source_mode"]))
        actual_post = {side: inventory_digest(inventory(root)) for side, root in roots.items()}
        if actual_post != plan.get("expected_post_inventory_sha256"):
            raise UnionError("post-apply inventory does not match the frozen plan")
    except Exception as exc:
        _rollback(backups)
        if isinstance(exc, UnionError):
            raise
        raise UnionError(f"apply failed and rollback completed: {exc}") from exc

    return {
        "schema_version": RESULT_SCHEMA,
        "operation": "apply",
        "state": "applied",
        "plan_id": plan["plan_id"],
        "plan_sha256": plan["plan_sha256"],
        "authorization_sha256": authorization_sha,
        "entry_count": len(plan["entries"]),
        **_operation_counts(plan),
        "mutation_performed": True,
        "rollback_performed": False,
        "post_inventory_sha256": plan["expected_post_inventory_sha256"],
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan")
    plan.add_argument("--live-root", type=Path, required=True)
    plan.add_argument("--portable-root", type=Path, required=True)
    plan.add_argument("--allowlist", type=Path, required=True)
    plan.add_argument("--strategy", choices=sorted(STRATEGIES), required=True)
    plan.add_argument("--output", type=Path, required=True)
    preview_command = commands.add_parser("preview")
    preview_command.add_argument("--plan", type=Path, required=True)
    apply_command = commands.add_parser("apply")
    apply_command.add_argument("--plan", type=Path, required=True)
    apply_command.add_argument("--authorization", type=Path, required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "plan":
            value = build_plan(args.live_root, args.portable_root, args.allowlist, args.strategy)
            write_plan(args.output, value)
            result = {
                "schema_version": RESULT_SCHEMA,
                "operation": "plan",
                "state": "planned",
                "plan_id": value["plan_id"],
                "plan_sha256": value["plan_sha256"],
                "entry_count": len(value["entries"]),
                **_operation_counts(value),
                "plan_path": str(args.output.resolve(strict=True)),
                "mutation_performed": False,
            }
        elif args.command == "preview":
            result = preview(args.plan)
        else:
            result = apply(args.plan, args.authorization)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (UnionError, OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
