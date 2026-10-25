#!/usr/bin/env python3
"""One-target, fail-closed A4 mirror for the approved queue-engine evolution."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path
from typing import Any


PLAN_SCHEMA = "paishu-rule-governor/evolution-live-mirror-plan-v1"
AUTH_SCHEMA = "paishu-rule-governor/evolution-live-mirror-authorization-v1"
PRECLAIM_SCHEMA = "paishu-rule-governor/evolution-live-mirror-preclaim-v1"
RECEIPT_SCHEMA = "paishu-rule-governor/evolution-live-mirror-receipt-v1"
PLATFORM_BASIS = "codex-host-require-escalated"


class MirrorError(RuntimeError):
    pass


def digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> str:
    return digest(path.read_bytes())


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def canonical_file(path: Path, *, private: bool = False) -> Path:
    if not path.is_absolute() or path.is_symlink() or not path.is_file() or path.resolve() != path:
        raise MirrorError("FILE_UNSAFE")
    mode = stat.S_IMODE(path.stat(follow_symlinks=False).st_mode)
    if private and mode != 0o600:
        raise MirrorError("PRIVATE_FILE_UNSAFE")
    return path


def load_private_json(path: Path) -> tuple[dict[str, Any], bytes]:
    path = canonical_file(path, private=True)
    raw = path.read_bytes()
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise MirrorError("JSON_INVALID") from exc
    if not isinstance(value, dict):
        raise MirrorError("JSON_INVALID")
    return value, raw


def require_fields(value: dict[str, Any], expected: set[str], code: str) -> None:
    if set(value) != expected:
        raise MirrorError(code)


def write_new(path: Path, data: bytes) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir() or path.parent.is_symlink():
        raise MirrorError("OUTPUT_UNSAFE")
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
        fsync_directory(path.parent)
    finally:
        temporary.unlink(missing_ok=True)


def fsync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def target_file(path: Path) -> Path:
    path = canonical_file(path)
    if path.parent.is_symlink() or not path.parent.is_dir():
        raise MirrorError("TARGET_PARENT_UNSAFE")
    return path


def validate_plan(plan: dict[str, Any], plan_path: Path) -> dict[str, Any]:
    expected = {
        "schema_version", "candidate_id", "action_class", "a3_receipt_path", "a3_receipt_sha256",
        "executor_sha256", "source", "source_sha256", "source_mode", "target", "target_pre_sha256",
        "target_pre_mode", "target_post_sha256", "target_post_mode", "portable_only", "current_authorized",
        "memory_authorized", "cleanup_authorized", "sensitive_data_included", "raw_session_content_included",
    }
    require_fields(plan, expected, "PLAN_FIELDS_INVALID")
    if plan.get("schema_version") != PLAN_SCHEMA or plan.get("action_class") != "A4" or not isinstance(plan.get("candidate_id"), str):
        raise MirrorError("PLAN_IDENTITY_INVALID")
    if plan.get("portable_only") is not False or any(plan.get(field) is not False for field in ("current_authorized", "memory_authorized", "cleanup_authorized", "sensitive_data_included", "raw_session_content_included")):
        raise MirrorError("PLAN_SCOPE_INVALID")
    for field in ("a3_receipt_sha256", "executor_sha256", "source_sha256", "target_pre_sha256", "target_post_sha256"):
        if not isinstance(plan.get(field), str) or not plan[field].startswith("sha256:") or len(plan[field]) != 71:
            raise MirrorError("PLAN_HASH_INVALID")
    source = canonical_file(Path(plan["source"]))
    target = target_file(Path(plan["target"]))
    if source == target or source != source.resolve() or target != target.resolve():
        raise MirrorError("PLAN_PATH_INVALID")
    if file_digest(source) != plan["source_sha256"] or plan["target_post_sha256"] != plan["source_sha256"]:
        raise MirrorError("PORTABLE_SOURCE_DRIFT")
    if stat.S_IMODE(source.stat().st_mode) != plan["source_mode"]:
        raise MirrorError("SOURCE_MODE_DRIFT")
    if file_digest(target) != plan["target_pre_sha256"] or stat.S_IMODE(target.stat().st_mode) != plan["target_pre_mode"]:
        raise MirrorError("LIVE_PRESTATE_DRIFT")
    executor = canonical_file(Path(__file__).resolve())
    if file_digest(executor) != plan["executor_sha256"]:
        raise MirrorError("EXECUTOR_DRIFT")
    a3 = canonical_file(Path(plan["a3_receipt_path"]), private=True)
    if file_digest(a3) != plan["a3_receipt_sha256"]:
        raise MirrorError("A3_RECEIPT_DRIFT")
    try:
        receipt = json.loads(a3.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise MirrorError("A3_RECEIPT_INVALID") from exc
    if receipt.get("state") != "PORTABLE_VERIFIED_AWAITING_A4" or receipt.get("candidate_id") != plan["candidate_id"] or receipt.get("portable_only") is not True:
        raise MirrorError("A3_RECEIPT_INVALID")
    return plan


def validate_authorization(auth: dict[str, Any], auth_path: Path, plan: dict[str, Any], plan_raw: bytes) -> None:
    expected = {
        "schema_version", "approved", "action_class", "candidate_id", "plan_sha256", "executor_sha256",
        "source_sha256", "target_pre_sha256", "target_post_sha256", "target", "live_sync_authority",
        "current_rebuild_authority", "memory_authority", "cleanup_authority", "platform_permission_required",
        "platform_permission_granted_by_approval", "sensitive_data_included", "raw_session_content_included",
    }
    require_fields(auth, expected, "AUTH_FIELDS_INVALID")
    exact = (
        auth.get("schema_version") == AUTH_SCHEMA and auth.get("approved") is True and auth.get("action_class") == "A4"
        and auth.get("candidate_id") == plan["candidate_id"] and auth.get("plan_sha256") == digest(plan_raw)
        and auth.get("executor_sha256") == plan["executor_sha256"] and auth.get("source_sha256") == plan["source_sha256"]
        and auth.get("target_pre_sha256") == plan["target_pre_sha256"] and auth.get("target_post_sha256") == plan["target_post_sha256"]
        and auth.get("target") == plan["target"] and auth.get("live_sync_authority") is True
        and auth.get("current_rebuild_authority") is False and auth.get("memory_authority") is False and auth.get("cleanup_authority") is False
        and auth.get("platform_permission_required") is True and auth.get("platform_permission_granted_by_approval") is False
        and auth.get("sensitive_data_included") is False and auth.get("raw_session_content_included") is False
    )
    if not exact or auth_path.stat().st_mode & 0o777 != 0o600:
        raise MirrorError("AUTH_BINDING_INVALID")


def preclaim(plan_path: Path, auth_path: Path, output: Path) -> dict[str, Any]:
    plan, plan_raw = load_private_json(plan_path)
    plan = validate_plan(plan, plan_path)
    auth, auth_raw = load_private_json(auth_path)
    validate_authorization(auth, auth_path, plan, plan_raw)
    target = target_file(Path(plan["target"]))
    receipt = {
        "schema_version": PRECLAIM_SCHEMA,
        "candidate_id": plan["candidate_id"],
        "plan_path": str(plan_path),
        "plan_sha256": digest(plan_raw),
        "authorization_path": str(auth_path),
        "authorization_sha256": digest(auth_raw),
        "executor_sha256": plan["executor_sha256"],
        "source": plan["source"],
        "source_sha256": file_digest(Path(plan["source"])),
        "target": str(target),
        "target_pre_sha256": file_digest(target),
        "target_pre_mode": stat.S_IMODE(target.stat().st_mode),
        "target_post_sha256": plan["target_post_sha256"],
        "platform_permission_required": True,
        "runtime_mutation": False,
        "current_mutation": False,
        "memory_mutation": False,
        "cleanup_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    write_new(output, canonical(receipt))
    return receipt


def apply(plan_path: Path, auth_path: Path, preclaim_path: Path, receipt_path: Path, platform_permission: str) -> dict[str, Any]:
    if platform_permission != PLATFORM_BASIS:
        raise MirrorError("PLATFORM_PERMISSION_REQUIRED")
    plan, plan_raw = load_private_json(plan_path)
    plan = validate_plan(plan, plan_path)
    auth, auth_raw = load_private_json(auth_path)
    validate_authorization(auth, auth_path, plan, plan_raw)
    claim, claim_raw = load_private_json(preclaim_path)
    expected_claim = {
        "schema_version": PRECLAIM_SCHEMA, "candidate_id": plan["candidate_id"], "plan_path": str(plan_path),
        "plan_sha256": digest(plan_raw), "authorization_path": str(auth_path), "authorization_sha256": digest(auth_raw),
        "executor_sha256": plan["executor_sha256"], "source": plan["source"], "source_sha256": plan["source_sha256"],
        "target": plan["target"], "target_pre_sha256": plan["target_pre_sha256"], "target_pre_mode": plan["target_pre_mode"],
        "target_post_sha256": plan["target_post_sha256"], "platform_permission_required": True, "runtime_mutation": False,
        "current_mutation": False, "memory_mutation": False, "cleanup_mutation": False, "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    if claim != expected_claim:
        raise MirrorError("PRECLAIM_DRIFT")
    source = canonical_file(Path(plan["source"]))
    target = target_file(Path(plan["target"]))
    source_data = source.read_bytes()
    preimage = target.read_bytes()
    published = False
    try:
        if digest(source_data) != plan["source_sha256"] or digest(preimage) != plan["target_pre_sha256"]:
            raise MirrorError("PREWRITE_HASH_DRIFT")
        descriptor, raw = tempfile.mkstemp(prefix=f".{target.name}.", dir=target.parent)
        temporary = Path(raw)
        try:
            os.fchmod(descriptor, plan["target_post_mode"])
            with os.fdopen(descriptor, "wb", closefd=True) as handle:
                handle.write(source_data)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, target)
            published = True
            fsync_directory(target.parent)
        finally:
            temporary.unlink(missing_ok=True)
        if file_digest(target) != plan["target_post_sha256"] or stat.S_IMODE(target.stat().st_mode) != plan["target_post_mode"]:
            raise MirrorError("POSTWRITE_VERIFY_FAILED")
        receipt = {
            "schema_version": RECEIPT_SCHEMA, "candidate_id": plan["candidate_id"], "outcome": "SUCCEEDED", "action_class": "A4",
            "plan_sha256": digest(plan_raw), "authorization_sha256": digest(auth_raw), "preclaim_sha256": digest(claim_raw),
            "executor_sha256": plan["executor_sha256"], "source_sha256": plan["source_sha256"], "target": str(target),
            "target_pre_sha256": plan["target_pre_sha256"], "target_post_sha256": file_digest(target),
            "target_post_mode": stat.S_IMODE(target.stat().st_mode), "platform_permission_basis": PLATFORM_BASIS,
            "runtime_mutation": True, "current_mutation": False, "memory_mutation": False, "cleanup_mutation": False,
            "compensation_performed": False, "sensitive_data_included": False, "raw_session_content_included": False,
        }
        write_new(receipt_path, canonical(receipt))
        return receipt
    except BaseException:
        if published:
            descriptor, raw = tempfile.mkstemp(prefix=f".{target.name}.compensate.", dir=target.parent)
            temporary = Path(raw)
            try:
                os.fchmod(descriptor, plan["target_pre_mode"])
                with os.fdopen(descriptor, "wb", closefd=True) as handle:
                    handle.write(preimage)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temporary, target)
                fsync_directory(target.parent)
            finally:
                temporary.unlink(missing_ok=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("preclaim", "apply"):
        sub = commands.add_parser(name)
        sub.add_argument("--plan", type=Path, required=True)
        sub.add_argument("--authorization", type=Path, required=True)
        sub.add_argument("--preclaim", type=Path, required=True)
        if name == "apply":
            sub.add_argument("--receipt", type=Path, required=True)
            sub.add_argument("--platform-permission", required=True)
    args = parser.parse_args()
    try:
        if args.command == "preclaim":
            value = preclaim(args.plan.resolve(), args.authorization.resolve(), args.preclaim.resolve())
        else:
            value = apply(args.plan.resolve(), args.authorization.resolve(), args.preclaim.resolve(), args.receipt.resolve(), args.platform_permission)
        print(json.dumps({"ok": True, "candidate_id": value["candidate_id"], "outcome": value.get("outcome", "PRECLAIM"), "target": value["target"], "runtime_mutation": value["runtime_mutation"]}, sort_keys=True))
        return 0
    except (MirrorError, OSError) as exc:
        print(json.dumps({"ok": False, "error_code": str(exc)}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
