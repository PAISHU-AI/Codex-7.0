#!/usr/bin/env python3
"""Apply the authorized exact61 Portable-to-Live Memory create transaction."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
AUDIT_DIR = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-authority-freshness-resolution-audit-20260825-235529"
PROPOSAL = AUDIT_DIR / "MEMORY-RESOLUTION-PROPOSAL.json"
PORTABLE_ROOT = PROJECT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
LOCK = AUDIT_DIR / ".exact61-apply.lock"

EXPECTED_PROPOSAL_SHA256 = "dc8717aecd626ae0dd87ea2640f5a3d9e35c91ad8095862fa785e874b3257eaa"
EXPECTED_TARGET_DIGEST = "927a5aa0fb5231262e897149dd7bdeba4283c258a1cae0c7ac140886a4aab534"
EXPECTED_APPLY_DIGEST = "245b8ae6a07c3217afd9061b0d0a1d787b3ad7b0e87acc31259aaf49dfd2b1b3"
EXPECTED_CLOSURE_DIGEST = "c0419c74c467056f2daaea6ac7bcd1df9bf8bf959e150ba099d46aacc6238077"
EXPECTED_PLAN_DIGEST = "33133230b6f1b1e38d55a98dfc3072499ac0268e3ee405d1dca50106beafc071"
EXPECTED_TARGET_COUNT = 61
AUTH_SCHEMA = "paishu-memory/exact61-live-create-authorization-v1"
RECEIPT_SCHEMA = "paishu-memory/exact61-live-create-receipt-v1"


class TransactionError(RuntimeError):
    pass


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_regular(path: Path, *, mode: int | None = None) -> os.stat_result:
    try:
        info = path.lstat()
    except FileNotFoundError as exc:
        raise TransactionError(f"required_path_absent:{path.name}") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise TransactionError(f"regular_non_symlink_required:{path.name}")
    if mode is not None and stat.S_IMODE(info.st_mode) != mode:
        raise TransactionError(f"mode_mismatch:{path.name}")
    return info


def load_json(path: Path, *, private: bool = False) -> dict[str, Any]:
    require_regular(path, mode=0o600 if private else None)
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TransactionError(f"json_object_required:{path.name}")
    return value


def safe_relative(value: str) -> str:
    pure = PurePosixPath(value)
    if not value or pure.is_absolute() or value != pure.as_posix() or any(part in {"", ".", ".."} for part in pure.parts):
        raise TransactionError("unsafe_relative_path")
    if pure.parts[0] != "rollout_summaries" or pure.suffix != ".md":
        raise TransactionError("target_outside_rollout_summaries")
    return value


def validate_proposal(proposal_path: Path = PROPOSAL) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    require_regular(proposal_path, mode=0o600)
    if sha256_file(proposal_path) != EXPECTED_PROPOSAL_SHA256:
        raise TransactionError("proposal_sha256_drift")
    proposal = load_json(proposal_path, private=True)
    expected_fields = {
        "target_count": EXPECTED_TARGET_COUNT,
        "target_digest": EXPECTED_TARGET_DIGEST,
        "apply_digest": EXPECTED_APPLY_DIGEST,
        "closure_digest": EXPECTED_CLOSURE_DIGEST,
        "plan_digest": EXPECTED_PLAN_DIGEST,
        "mutation_authority": False,
    }
    for field, expected in expected_fields.items():
        if proposal.get(field) != expected:
            raise TransactionError(f"proposal_field_drift:{field}")
    boundary = proposal.get("authorization_boundary")
    if not isinstance(boundary, dict) or boundary.get("partial_exact61_no_overwrite_boundary_ready") is not True or boundary.get("full_live_parity_boundary_ready") is not False:
        raise TransactionError("authorization_boundary_drift")
    targets = proposal.get("exact_target_set")
    if not isinstance(targets, list) or len(targets) != EXPECTED_TARGET_COUNT:
        raise TransactionError("target_count_drift")
    if len({item.get("relative_path") for item in targets if isinstance(item, dict)}) != EXPECTED_TARGET_COUNT:
        raise TransactionError("target_identity_not_unique")
    return proposal, targets


def validate_targets(targets: list[dict[str, Any]]) -> None:
    require_regular(PROPOSAL, mode=0o600)
    if not PORTABLE_ROOT.is_dir() or PORTABLE_ROOT.is_symlink() or not LIVE_ROOT.is_dir() or LIVE_ROOT.is_symlink():
        raise TransactionError("memory_root_invalid")
    expected_parent = LIVE_ROOT / "rollout_summaries"
    if not expected_parent.is_dir() or expected_parent.is_symlink():
        raise TransactionError("live_rollout_parent_invalid")
    for entry in targets:
        if not isinstance(entry, dict) or entry.get("operation") != "no_overwrite_create" or entry.get("target_prestate") != "absent":
            raise TransactionError("unsupported_target_operation")
        relative = safe_relative(str(entry.get("relative_path", "")))
        source = Path(str(entry.get("source_path", "")))
        target = Path(str(entry.get("target_path", "")))
        if source != PORTABLE_ROOT / relative or target != LIVE_ROOT / relative:
            raise TransactionError("target_path_binding_drift")
        info = require_regular(source)
        expected_mode = int(str(entry.get("source_mode")), 8)
        if stat.S_IMODE(info.st_mode) != expected_mode or info.st_size != entry.get("source_size"):
            raise TransactionError("source_metadata_drift")
        if sha256_file(source) != entry.get("source_sha256"):
            raise TransactionError("source_sha256_drift")
        try:
            target.lstat()
        except FileNotFoundError:
            pass
        else:
            raise TransactionError("target_no_longer_absent")


def expected_authorization(entry_sha256: str) -> dict[str, Any]:
    return {
        "schema_version": AUTH_SCHEMA,
        "approved": True,
        "action_class": "A2",
        "operation": "exact61_portable_to_live_no_overwrite_create",
        "proposal_path": str(PROPOSAL),
        "proposal_sha256": EXPECTED_PROPOSAL_SHA256,
        "entry_path": str(Path(__file__).resolve()),
        "entry_sha256": entry_sha256,
        "target_count": EXPECTED_TARGET_COUNT,
        "target_digest": EXPECTED_TARGET_DIGEST,
        "apply_digest": EXPECTED_APPLY_DIGEST,
        "closure_digest": EXPECTED_CLOSURE_DIGEST,
        "plan_digest": EXPECTED_PLAN_DIGEST,
        "portable_write": False,
        "live_write": True,
        "overwrite": False,
        "delete": False,
        "current_write": False,
        "queue_write": False,
        "provider_action": False,
        "raw_memory_output": False,
    }


def validate_authorization(path: Path) -> str:
    entry_sha256 = sha256_file(Path(__file__).resolve())
    if load_json(path, private=True) != expected_authorization(entry_sha256):
        raise TransactionError("authorization_binding_drift")
    return sha256_file(path)


def write_receipt(path: Path, value: dict[str, Any]) -> str:
    if path.parent != AUDIT_DIR or path.exists() or path.is_symlink():
        raise TransactionError("receipt_target_must_be_absent_in_audit_dir")
    payload = json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return sha256_bytes(payload)


def create_one(entry: dict[str, Any]) -> None:
    source = Path(entry["source_path"])
    target = Path(entry["target_path"])
    mode = int(entry["source_mode"], 8)
    descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        with source.open("rb") as reader, os.fdopen(descriptor, "wb", closefd=False) as writer:
            for chunk in iter(lambda: reader.read(1024 * 1024), b""):
                writer.write(chunk)
            writer.flush()
            os.fsync(writer.fileno())
        os.fchmod(descriptor, mode)
    finally:
        os.close(descriptor)


def rollback(created: list[tuple[Path, str]]) -> list[str]:
    failures: list[str] = []
    for target, expected_sha256 in reversed(created):
        try:
            info = target.lstat()
            if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or sha256_file(target) != expected_sha256:
                failures.append(target.name)
                continue
            target.unlink()
        except FileNotFoundError:
            continue
        except OSError:
            failures.append(target.name)
    return failures


def apply_transaction(targets: list[dict[str, Any]], authorization_path: Path, receipt_path: Path, *, fail_after: int | None = None) -> dict[str, Any]:
    authorization_sha256 = validate_authorization(authorization_path)
    validate_targets(targets)
    if receipt_path.exists() or receipt_path.is_symlink():
        raise TransactionError("receipt_target_not_absent")
    lock_fd = os.open(LOCK, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(lock_fd)
    created: list[tuple[Path, str]] = []
    try:
        for position, entry in enumerate(targets, start=1):
            create_one(entry)
            target = Path(entry["target_path"])
            observed = sha256_file(target)
            if observed != entry["source_sha256"]:
                raise TransactionError("post_create_sha256_mismatch")
            created.append((target, entry["source_sha256"]))
            if fail_after is not None and position >= fail_after:
                raise TransactionError("injected_failure")
        validate_targets_after_apply(targets)
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "status": "applied_partial_parity",
            "applied_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "authorization_sha256": authorization_sha256,
            "proposal_sha256": EXPECTED_PROPOSAL_SHA256,
            "entry_sha256": sha256_file(Path(__file__).resolve()),
            "target_count": EXPECTED_TARGET_COUNT,
            "target_digest": EXPECTED_TARGET_DIGEST,
            "apply_digest": EXPECTED_APPLY_DIGEST,
            "closure_digest": EXPECTED_CLOSURE_DIGEST,
            "plan_digest": EXPECTED_PLAN_DIGEST,
            "created_count": len(created),
            "overwrite_count": 0,
            "delete_count": 0,
            "portable_write_count": 0,
            "raw_memory_output": False,
            "results": [
                {"relative_path": entry["relative_path"], "sha256": entry["source_sha256"], "mode": entry["source_mode"]}
                for entry in targets
            ],
        }
        receipt_sha256 = write_receipt(receipt_path, receipt)
        return {"ok": True, "created_count": len(created), "receipt_sha256": receipt_sha256}
    except Exception as exc:
        failures = rollback(created)
        if failures:
            raise TransactionError("transaction_failed_rollback_incomplete") from exc
        raise TransactionError("transaction_failed_rolled_back") from exc
    finally:
        try:
            LOCK.unlink()
        except FileNotFoundError:
            pass


def validate_targets_after_apply(targets: list[dict[str, Any]]) -> None:
    for entry in targets:
        source = Path(entry["source_path"])
        target = Path(entry["target_path"])
        source_info = require_regular(source)
        target_info = require_regular(target)
        expected_mode = int(entry["source_mode"], 8)
        if stat.S_IMODE(source_info.st_mode) != expected_mode or stat.S_IMODE(target_info.st_mode) != expected_mode:
            raise TransactionError("post_mode_mismatch")
        source_sha = sha256_file(source)
        if source_sha != entry["source_sha256"] or sha256_file(target) != source_sha:
            raise TransactionError("post_parity_mismatch")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--receipt", type=Path, default=AUDIT_DIR / "EXACT61-LIVE-MEMORY-APPLY-RECEIPT.json")
    args = parser.parse_args()
    try:
        _, targets = validate_proposal()
        if args.dry_run:
            validate_targets(targets)
            print(json.dumps({"ok": True, "state": "ready", "target_count": len(targets), "writes_performed": False}, sort_keys=True))
            return 0
        if args.authorization is None:
            raise TransactionError("authorization_required")
        result = apply_transaction(targets, args.authorization.resolve(strict=True), args.receipt.resolve())
        print(json.dumps(result, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, TransactionError):
        print(json.dumps({"ok": False, "error": "exact61_transaction_failed_without_raw_memory_output"}), file=os.sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
