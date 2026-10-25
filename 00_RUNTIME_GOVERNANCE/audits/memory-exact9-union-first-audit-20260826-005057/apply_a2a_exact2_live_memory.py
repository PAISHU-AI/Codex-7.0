#!/usr/bin/env python3
"""Apply the authorized A2a exact2 Portable-to-Live Memory creates."""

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
AUDIT_DIR = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact9-union-first-audit-20260826-005057"
PROPOSAL = AUDIT_DIR / "EXACT9-STAGED-RESOLUTION-PROPOSAL.json"
PORTABLE_ROOT = PROJECT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
LOCK = AUDIT_DIR / ".a2a-exact2.lock"

PROPOSAL_SHA256 = "a39077a1a383e150f1cbf96703f2880d7ec0f674404b4a48fb21bf4bf5fe4c8e"
OVERALL_PLAN_DIGEST = "23db2e2c1ad67e1bbd1e7919c8661dd5392a6c89b0a1e62a74dec632ca0dcecc"
TARGET_DIGEST = "c0a5bc5847b6bbbfc8ca79e7e9192d07650e8c832d1e33df79dc7524680483e8"
APPLY_DIGEST = "35403fb268ed79ffbe22da0b23d579d61ccdd543798adff3feea663b9d1f5194"
CLOSURE_DIGEST = "d1fa960feb9343f63f0bbb12883d445df608082ca3b58fde0aaf8c912272bf8c"
PLAN_DIGEST = "d0805b9351d74622ddb29edf2dae1ee898dbf7a1ad3b83ee669bc9589a9d3a24"
EXACT61_APPLY_RECEIPT_SHA256 = "17662d0776c9725c03aec133442f255113f75ea7113d3a74bb6d6ebf64875949"
EXACT61_POSTGATE_RECEIPT_SHA256 = "f9d847e3802beced47b31874baffed767f9e5a101b24e28ed3777839bf06f39c"
AUTH_SCHEMA = "paishu-memory/a2a-exact2-live-create-authorization-v1"
RECEIPT_SCHEMA = "paishu-memory/a2a-exact2-live-create-receipt-v1"


class TransactionError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def regular(path: Path, mode: int | None = None) -> os.stat_result:
    try:
        info = path.lstat()
    except FileNotFoundError as exc:
        raise TransactionError(f"required_file_absent:{path.name}") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise TransactionError(f"regular_non_symlink_required:{path.name}")
    if mode is not None and stat.S_IMODE(info.st_mode) != mode:
        raise TransactionError(f"mode_mismatch:{path.name}")
    return info


def load_json(path: Path, private: bool = False) -> dict[str, Any]:
    regular(path, 0o600 if private else None)
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TransactionError("json_object_required")
    return value


def safe_relative(value: str) -> str:
    pure = PurePosixPath(value)
    if not value or pure.is_absolute() or value != pure.as_posix() or any(part in {"", ".", ".."} for part in pure.parts):
        raise TransactionError("unsafe_relative_path")
    if pure.parts[0] != "rollout_summaries" or pure.suffix != ".md":
        raise TransactionError("target_outside_rollout_summaries")
    return value


def load_plan() -> list[dict[str, Any]]:
    regular(PROPOSAL, 0o600)
    if sha256_file(PROPOSAL) != PROPOSAL_SHA256:
        raise TransactionError("proposal_sha256_drift")
    proposal = load_json(PROPOSAL, private=True)
    if proposal.get("overall_plan_digest") != OVERALL_PLAN_DIGEST or proposal.get("immediately_authorizable_scope") != "A2a exact2 no-overwrite creates only":
        raise TransactionError("overall_plan_binding_drift")
    phase = proposal.get("phase_A2a_exact2_safe_create")
    if not isinstance(phase, dict):
        raise TransactionError("a2a_phase_missing")
    expected = {
        "status": "ready_for_independent_A2_authorization",
        "mutation_authority": False,
        "target_digest": TARGET_DIGEST,
        "apply_digest": APPLY_DIGEST,
        "closure_digest": CLOSURE_DIGEST,
        "plan_digest": PLAN_DIGEST,
        "apply_performed": False,
        "authorization_generated": False,
    }
    for key, value in expected.items():
        if phase.get(key) != value:
            raise TransactionError(f"a2a_phase_drift:{key}")
    entries = phase.get("exact_target_set")
    if not isinstance(entries, list) or len(entries) != 2:
        raise TransactionError("exact2_cardinality_drift")
    return entries


def validate_entries(entries: list[dict[str, Any]]) -> None:
    if not PORTABLE_ROOT.is_dir() or PORTABLE_ROOT.is_symlink() or not LIVE_ROOT.is_dir() or LIVE_ROOT.is_symlink():
        raise TransactionError("memory_root_invalid")
    parent = LIVE_ROOT / "rollout_summaries"
    if not parent.is_dir() or parent.is_symlink():
        raise TransactionError("live_rollout_parent_invalid")
    identities: set[str] = set()
    for entry in entries:
        if entry.get("operation") != "no_overwrite_create" or entry.get("target_prestate") != "absent" or entry.get("target_pre_sha256") is not None:
            raise TransactionError("unsupported_operation")
        relative = safe_relative(str(entry.get("relative_path", "")))
        if relative in identities:
            raise TransactionError("duplicate_target")
        identities.add(relative)
        source = Path(str(entry.get("source_path", "")))
        target = Path(str(entry.get("target_path", "")))
        if source != PORTABLE_ROOT / relative or target != LIVE_ROOT / relative:
            raise TransactionError("path_binding_drift")
        info = regular(source)
        mode = int(str(entry.get("mode")), 8)
        if stat.S_IMODE(info.st_mode) != mode or sha256_file(source) != entry.get("source_sha256"):
            raise TransactionError("source_binding_drift")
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
        "operation": "a2a_exact2_portable_to_live_no_overwrite_create",
        "proposal_path": str(PROPOSAL),
        "proposal_sha256": PROPOSAL_SHA256,
        "entry_path": str(Path(__file__).resolve()),
        "entry_sha256": entry_sha256,
        "exact61_apply_receipt_sha256": EXACT61_APPLY_RECEIPT_SHA256,
        "exact61_postgate_receipt_sha256": EXACT61_POSTGATE_RECEIPT_SHA256,
        "target_count": 2,
        "target_digest": TARGET_DIGEST,
        "apply_digest": APPLY_DIGEST,
        "closure_digest": CLOSURE_DIGEST,
        "plan_digest": PLAN_DIGEST,
        "overall_plan_digest": OVERALL_PLAN_DIGEST,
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
    if load_json(path, private=True) != expected_authorization(sha256_file(Path(__file__).resolve())):
        raise TransactionError("authorization_binding_drift")
    return sha256_file(path)


def create_file(entry: dict[str, Any]) -> None:
    source = Path(entry["source_path"])
    target = Path(entry["target_path"])
    mode = int(entry["mode"], 8)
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
    for target, expected_sha in reversed(created):
        try:
            info = target.lstat()
            if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or sha256_file(target) != expected_sha:
                failures.append(target.name)
                continue
            target.unlink()
        except FileNotFoundError:
            continue
        except OSError:
            failures.append(target.name)
    return failures


def write_receipt(path: Path, value: dict[str, Any]) -> str:
    if path.parent != AUDIT_DIR or path.exists() or path.is_symlink():
        raise TransactionError("receipt_target_invalid")
    payload = json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return hashlib.sha256(payload).hexdigest()


def apply_transaction(entries: list[dict[str, Any]], authorization: Path, receipt_path: Path, fail_after: int | None = None) -> dict[str, Any]:
    auth_sha = validate_authorization(authorization)
    validate_entries(entries)
    if receipt_path.exists() or receipt_path.is_symlink():
        raise TransactionError("receipt_target_not_absent")
    lock_fd = os.open(LOCK, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(lock_fd)
    created: list[tuple[Path, str]] = []
    try:
        for index, entry in enumerate(entries, start=1):
            create_file(entry)
            target = Path(entry["target_path"])
            observed = sha256_file(target)
            if observed != entry["source_sha256"]:
                raise TransactionError("post_create_hash_mismatch")
            created.append((target, observed))
            if fail_after is not None and index >= fail_after:
                raise TransactionError("injected_failure")
        for entry in entries:
            source = Path(entry["source_path"])
            target = Path(entry["target_path"])
            if sha256_file(source) != entry["source_sha256"] or sha256_file(target) != entry["source_sha256"]:
                raise TransactionError("post_parity_mismatch")
            if stat.S_IMODE(target.lstat().st_mode) != int(entry["mode"], 8):
                raise TransactionError("post_mode_mismatch")
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "status": "a2a_exact2_applied",
            "applied_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "authorization_sha256": auth_sha,
            "proposal_sha256": PROPOSAL_SHA256,
            "entry_sha256": sha256_file(Path(__file__).resolve()),
            "target_count": 2,
            "target_digest": TARGET_DIGEST,
            "apply_digest": APPLY_DIGEST,
            "closure_digest": CLOSURE_DIGEST,
            "plan_digest": PLAN_DIGEST,
            "overall_plan_digest": OVERALL_PLAN_DIGEST,
            "created_count": 2,
            "overwrite_count": 0,
            "delete_count": 0,
            "portable_write_count": 0,
            "raw_memory_output": False,
            "results": [{"relative_path": e["relative_path"], "sha256": e["source_sha256"], "mode": e["mode"]} for e in entries],
        }
        return {"ok": True, "created_count": 2, "receipt_sha256": write_receipt(receipt_path, receipt)}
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--receipt", type=Path, default=AUDIT_DIR / "A2A-EXACT2-LIVE-MEMORY-APPLY-RECEIPT.json")
    args = parser.parse_args()
    try:
        entries = load_plan()
        if args.dry_run:
            validate_entries(entries)
            print(json.dumps({"ok": True, "state": "ready", "target_count": 2, "writes_performed": False}, sort_keys=True))
            return 0
        if args.authorization is None:
            raise TransactionError("authorization_required")
        print(json.dumps(apply_transaction(entries, args.authorization.resolve(strict=True), args.receipt.resolve()), sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, TransactionError):
        print(json.dumps({"ok": False, "error": "a2a_exact2_failed_without_raw_memory_output"}), file=os.sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
