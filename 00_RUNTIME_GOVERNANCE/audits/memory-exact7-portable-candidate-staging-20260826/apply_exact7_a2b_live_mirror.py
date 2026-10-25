#!/usr/bin/env python3
"""Apply the authorized exact7 preimage-bound Portable-to-Live mirror."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGING = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact7-portable-candidate-staging-20260826"
PROPOSAL = STAGING / "EXACT7-A2B-LIVE-MIRROR-PROPOSAL.json"
A1_RECEIPT = STAGING / "EXACT7-A1-PORTABLE-PROMOTION-RECEIPT.json"
A1_POSTGATE = STAGING / "EXACT7-A1-PORTABLE-POSTGATE-RECEIPT.json"
PORTABLE_ROOT = PROJECT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
LOCK = STAGING / ".exact7-a2b.lock"

PROPOSAL_SHA256 = "b39075463170ab6eb478ecc21f2c70d3243e13a7008db8e6e3c6b2638017f0e0"
A1_RECEIPT_SHA256 = "00b6574d34d9bc54e123613fc2136e7b1a528609cc411820e1cb9d2d68231b0a"
A1_POSTGATE_SHA256 = "c5ddba2bbe369962a11ff6ee081c559bc3c224ecbfe881ce89700a0e1279ac02"
TARGET_DIGEST = "50d9f3b25c775bfe2a193dcc1aa3a6988b83ae2f2b113d26a214e0bb24187d05"
APPLY_DIGEST = "9bf7d0e69df48769727acd49a3be7dad5b64639a5a5a64775a9e40b15f4b6dbf"
CLOSURE_DIGEST = "7cecbdfe9a5670e952dedb79b19ef96a3f7f7d79afda5f370ee5a5e6d8740594"
PLAN_DIGEST = "f87002c335b348c6ad03f0c444b7992958b8c445bcad3b96c8afc0dd3f81e1f9"
AUTH_SCHEMA = "paishu-memory/exact7-a2b-live-mirror-authorization-v1"
RECEIPT_SCHEMA = "paishu-memory/exact7-a2b-live-mirror-receipt-v1"


class TransactionError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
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
    if pure.suffix != ".md" or (len(pure.parts) > 1 and pure.parts[0] != "rollout_summaries"):
        raise TransactionError("target_outside_memory_scope")
    return value


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def validate_evidence() -> list[dict[str, Any]]:
    for path, expected in ((PROPOSAL, PROPOSAL_SHA256), (A1_RECEIPT, A1_RECEIPT_SHA256), (A1_POSTGATE, A1_POSTGATE_SHA256)):
        regular(path, 0o600)
        if sha256_file(path) != expected:
            raise TransactionError(f"evidence_sha256_drift:{path.name}")
    proposal = load_json(PROPOSAL, private=True)
    if proposal.get("status") != "waiting_independent_A2_authorization" or proposal.get("mutation_authority") is not False or proposal.get("action_class") != "A2" or proposal.get("target_count") != 7:
        raise TransactionError("proposal_state_drift")
    if (proposal.get("target_digest"), proposal.get("apply_digest"), proposal.get("closure_digest"), proposal.get("plan_digest")) != (TARGET_DIGEST, APPLY_DIGEST, CLOSURE_DIGEST, PLAN_DIGEST):
        raise TransactionError("proposal_digest_drift")
    targets = proposal.get("targets")
    if not isinstance(targets, list) or len(targets) != 7:
        raise TransactionError("exact7_cardinality_drift")
    if hashlib.sha256(canonical_json([row["target_live_path"] for row in targets])).hexdigest() != TARGET_DIGEST or hashlib.sha256(canonical_json(targets)).hexdigest() != APPLY_DIGEST:
        raise TransactionError("proposal_digest_recompute_failed")
    return targets


def validate_targets(targets: list[dict[str, Any]]) -> None:
    if not PORTABLE_ROOT.is_dir() or PORTABLE_ROOT.is_symlink() or not LIVE_ROOT.is_dir() or LIVE_ROOT.is_symlink():
        raise TransactionError("memory_root_invalid")
    identities: set[str] = set()
    for entry in targets:
        if entry.get("operation") != "preimage_bound_replace":
            raise TransactionError("unsupported_operation")
        relative = safe_relative(str(entry.get("relative_path", "")))
        if relative in identities:
            raise TransactionError("duplicate_target")
        identities.add(relative)
        source = Path(str(entry.get("source_portable_path", "")))
        target = Path(str(entry.get("target_live_path", "")))
        if source != PORTABLE_ROOT / relative or target != LIVE_ROOT / relative:
            raise TransactionError("path_binding_drift")
        source_info = regular(source)
        target_info = regular(target)
        if stat.S_IMODE(source_info.st_mode) != int(entry["source_mode"], 8) or stat.S_IMODE(target_info.st_mode) != int(entry["target_pre_mode"], 8):
            raise TransactionError("mode_binding_drift")
        if sha256_file(source) != entry.get("source_sha256") or sha256_file(target) != entry.get("target_pre_sha256"):
            raise TransactionError("content_binding_drift")


def expected_authorization(entry_sha256: str) -> dict[str, Any]:
    return {
        "schema_version": AUTH_SCHEMA,
        "approved": True,
        "action_class": "A2",
        "operation": "exact7_preimage_bound_portable_to_live_mirror",
        "proposal_path": str(PROPOSAL),
        "proposal_sha256": PROPOSAL_SHA256,
        "a1_receipt_sha256": A1_RECEIPT_SHA256,
        "a1_postgate_sha256": A1_POSTGATE_SHA256,
        "entry_path": str(Path(__file__).resolve()),
        "entry_sha256": entry_sha256,
        "target_count": 7,
        "target_digest": TARGET_DIGEST,
        "apply_digest": APPLY_DIGEST,
        "closure_digest": CLOSURE_DIGEST,
        "plan_digest": PLAN_DIGEST,
        "portable_write": False,
        "live_write": True,
        "overwrite": True,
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


def atomic_write(path: Path, payload: bytes, mode: int) -> None:
    descriptor, raw = tempfile.mkstemp(prefix=".paishu-exact7-a2b.", dir=path.parent)
    temporary = Path(raw)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def write_receipt(path: Path, value: dict[str, Any]) -> str:
    if path.parent != STAGING or path.exists() or path.is_symlink():
        raise TransactionError("receipt_target_invalid")
    payload = json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return hashlib.sha256(payload).hexdigest()


def apply_transaction(targets: list[dict[str, Any]], authorization: Path, receipt_path: Path, fail_after: int | None = None) -> dict[str, Any]:
    authorization_sha = validate_authorization(authorization)
    validate_targets(targets)
    if receipt_path.exists() or receipt_path.is_symlink():
        raise TransactionError("receipt_target_not_absent")
    preimages = [(Path(row["target_live_path"]), Path(row["target_live_path"]).read_bytes(), int(row["target_pre_mode"], 8)) for row in targets]
    lock_fd = os.open(LOCK, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(lock_fd)
    try:
        for index, row in enumerate(targets, start=1):
            source = Path(row["source_portable_path"])
            target = Path(row["target_live_path"])
            atomic_write(target, source.read_bytes(), int(row["source_mode"], 8))
            if sha256_file(target) != row["source_sha256"]:
                raise TransactionError("posthash_mismatch")
            if fail_after is not None and index >= fail_after:
                raise TransactionError("injected_failure")
        for row in targets:
            source = Path(row["source_portable_path"])
            target = Path(row["target_live_path"])
            if sha256_file(target) != sha256_file(source) or stat.S_IMODE(target.lstat().st_mode) != int(row["source_mode"], 8):
                raise TransactionError("postgate_parity_mismatch")
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "status": "live_mirror_applied_pending_full_closeout",
            "applied_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "authorization_sha256": authorization_sha,
            "proposal_sha256": PROPOSAL_SHA256,
            "a1_receipt_sha256": A1_RECEIPT_SHA256,
            "entry_sha256": sha256_file(Path(__file__).resolve()),
            "target_count": len(targets),
            "target_digest": TARGET_DIGEST,
            "apply_digest": APPLY_DIGEST,
            "closure_digest": CLOSURE_DIGEST,
            "plan_digest": PLAN_DIGEST,
            "replaced_count": len(targets),
            "portable_write_count": 0,
            "delete_count": 0,
            "raw_memory_output": False,
            "results": [{"relative_path": row["relative_path"], "pre_sha256": row["target_pre_sha256"], "post_sha256": row["source_sha256"], "pre_mode": row["target_pre_mode"], "post_mode": row["source_mode"]} for row in targets],
        }
        return {"ok": True, "replaced_count": len(targets), "receipt_sha256": write_receipt(receipt_path, receipt)}
    except Exception as exc:
        failures: list[str] = []
        for target, payload, mode in preimages:
            try:
                atomic_write(target, payload, mode)
            except OSError:
                failures.append(target.name)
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
    parser.add_argument("--receipt", type=Path, default=STAGING / "EXACT7-A2B-LIVE-MIRROR-RECEIPT.json")
    args = parser.parse_args()
    try:
        targets = validate_evidence()
        if args.dry_run:
            validate_targets(targets)
            print(json.dumps({"ok": True, "state": "ready", "target_count": 7, "writes_performed": False}, sort_keys=True))
            return 0
        if args.authorization is None:
            raise TransactionError("authorization_required")
        print(json.dumps(apply_transaction(targets, args.authorization.resolve(strict=True), args.receipt.resolve()), sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, TransactionError):
        print(json.dumps({"ok": False, "error": "exact7_a2b_failed_without_raw_memory_output"}), file=os.sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
