#!/usr/bin/env python3
"""Apply one authorized exact70 Portable-to-Live Memory closure transaction."""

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
BUNDLE = Path(__file__).resolve().parent
PROPOSAL = BUNDLE / "EXACT70-PROPOSAL.json"
PORTABLE_ROOT = PROJECT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
LOCK = BUNDLE / ".exact70.lock"
AUTH_SCHEMA = "paishu-memory/exact70-live-closure-authorization-v1"
RECEIPT_SCHEMA = "paishu-memory/exact70-live-closure-receipt-v1"
PROPOSAL_SCHEMA = "paishu-memory/exact70-live-closure-proposal-v1"


class TransactionError(RuntimeError):
    pass


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def regular(path: Path, mode: int | None = None) -> os.stat_result:
    try:
        info = path.lstat()
    except FileNotFoundError as exc:
        raise TransactionError("required_file_absent") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise TransactionError("regular_non_symlink_required")
    if mode is not None and stat.S_IMODE(info.st_mode) != mode:
        raise TransactionError("mode_mismatch")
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


def validate_proposal(path: Path | None = None) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    path = PROPOSAL if path is None else path
    proposal = load_json(path, private=True)
    if proposal.get("schema_version") != PROPOSAL_SCHEMA or proposal.get("status") != "waiting_independent_A2_consumption" or proposal.get("mutation_authority") is not False:
        raise TransactionError("proposal_state_drift")
    targets = proposal.get("targets")
    if not isinstance(targets, list) or len(targets) != 70:
        raise TransactionError("target_cardinality_drift")
    creates = [row for row in targets if row.get("operation") == "no_overwrite_create"]
    replacements = [row for row in targets if row.get("operation") == "preimage_bound_replace"]
    if len(creates) != 63 or len(replacements) != 7:
        raise TransactionError("operation_cardinality_drift")
    if len({row.get("relative_path") for row in targets}) != 70:
        raise TransactionError("target_identity_not_unique")
    target_digest = sha_bytes(canonical([row["target_path"] for row in targets]))
    apply_digest = sha_bytes(canonical(targets))
    if target_digest != proposal.get("target_digest") or apply_digest != proposal.get("apply_digest"):
        raise TransactionError("proposal_digest_recompute_failed")
    closure = proposal.get("closure_contract")
    if sha_bytes(canonical(closure)) != proposal.get("closure_digest"):
        raise TransactionError("closure_digest_recompute_failed")
    plan = {"target_digest": target_digest, "apply_digest": apply_digest, "closure_digest": proposal["closure_digest"], "lineage": proposal["lineage"]}
    if sha_bytes(canonical(plan)) != proposal.get("plan_digest"):
        raise TransactionError("plan_digest_recompute_failed")
    return proposal, targets


def validate_targets(targets: list[dict[str, Any]]) -> None:
    if not PORTABLE_ROOT.is_dir() or PORTABLE_ROOT.is_symlink() or not LIVE_ROOT.is_dir() or LIVE_ROOT.is_symlink():
        raise TransactionError("memory_root_invalid")
    rollout_parent = LIVE_ROOT / "rollout_summaries"
    if not rollout_parent.is_dir() or rollout_parent.is_symlink():
        raise TransactionError("live_rollout_parent_invalid")
    for row in targets:
        relative = safe_relative(str(row.get("relative_path", "")))
        source = Path(str(row.get("source_path", "")))
        target = Path(str(row.get("target_path", "")))
        if source != PORTABLE_ROOT / relative or target != LIVE_ROOT / relative:
            raise TransactionError("path_binding_drift")
        source_info = regular(source)
        source_mode = int(str(row.get("source_mode")), 8)
        if stat.S_IMODE(source_info.st_mode) != source_mode or source_info.st_size != row.get("source_size") or sha_file(source) != row.get("source_sha256"):
            raise TransactionError("source_binding_drift")
        if row["operation"] == "no_overwrite_create":
            if row.get("target_prestate") != "absent":
                raise TransactionError("create_prestate_drift")
            try:
                target.lstat()
            except FileNotFoundError:
                pass
            else:
                raise TransactionError("create_target_not_absent")
        elif row["operation"] == "preimage_bound_replace":
            target_info = regular(target)
            if stat.S_IMODE(target_info.st_mode) != int(str(row.get("target_pre_mode")), 8) or target_info.st_size != row.get("target_pre_size") or sha_file(target) != row.get("target_pre_sha256"):
                raise TransactionError("replace_preimage_drift")
        else:
            raise TransactionError("unsupported_operation")


def expected_authorization(proposal: dict[str, Any], proposal_sha: str, entry_sha: str, *, approved: bool, mutation_authority: bool) -> dict[str, Any]:
    return {
        "schema_version": AUTH_SCHEMA,
        "approved": approved,
        "mutation_authority": mutation_authority,
        "action_class": "A2",
        "operation": "exact70_portable_to_live_closure",
        "proposal_path": str(PROPOSAL),
        "proposal_sha256": proposal_sha,
        "entry_path": str(Path(__file__).resolve()),
        "entry_sha256": entry_sha,
        "target_count": 70,
        "create_count": 63,
        "replace_count": 7,
        "target_digest": proposal["target_digest"],
        "apply_digest": proposal["apply_digest"],
        "closure_digest": proposal["closure_digest"],
        "plan_digest": proposal["plan_digest"],
        "portable_write": False,
        "live_write": True,
        "delete": False,
        "current_write": False,
        "queue_write": False,
        "provider_action": False,
        "permission_change": False,
        "restore_apply": False,
        "raw_memory_output": False,
    }


def validate_authorization(path: Path, proposal: dict[str, Any]) -> str:
    expected = expected_authorization(proposal, sha_file(PROPOSAL), sha_file(Path(__file__).resolve()), approved=True, mutation_authority=True)
    if load_json(path, private=True) != expected:
        raise TransactionError("authorization_binding_drift")
    return sha_file(path)


def create_one(row: dict[str, Any]) -> None:
    source = Path(row["source_path"])
    target = Path(row["target_path"])
    mode = int(row["source_mode"], 8)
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


def atomic_replace(path: Path, payload: bytes, mode: int) -> None:
    descriptor, raw = tempfile.mkstemp(prefix=".paishu-exact70.", dir=path.parent)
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


def rollback(created: list[tuple[Path, str]], replaced: list[tuple[Path, bytes, int]]) -> list[str]:
    failures = []
    for target, payload, mode in reversed(replaced):
        try:
            atomic_replace(target, payload, mode)
        except OSError:
            failures.append(target.name)
    for target, expected_sha in reversed(created):
        try:
            info = target.lstat()
            if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or sha_file(target) != expected_sha:
                failures.append(target.name)
            else:
                target.unlink()
        except FileNotFoundError:
            continue
        except OSError:
            failures.append(target.name)
    return failures


def write_receipt(path: Path, value: dict[str, Any]) -> str:
    if path.parent != BUNDLE or path.exists() or path.is_symlink():
        raise TransactionError("receipt_target_invalid")
    payload = json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2).encode() + b"\n"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return sha_bytes(payload)


def apply_transaction(targets: list[dict[str, Any]], authorization: Path, receipt_path: Path, *, fail_after: int | None = None) -> dict[str, Any]:
    proposal, canonical_targets = validate_proposal()
    if targets != canonical_targets:
        raise TransactionError("target_argument_drift")
    authorization_sha = validate_authorization(authorization, proposal)
    validate_targets(targets)
    if receipt_path.exists() or receipt_path.is_symlink():
        raise TransactionError("receipt_target_not_absent")
    preimages = [(Path(row["target_path"]), Path(row["target_path"]).read_bytes(), int(row["target_pre_mode"], 8)) for row in targets if row["operation"] == "preimage_bound_replace"]
    lock_fd = os.open(LOCK, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(lock_fd)
    created: list[tuple[Path, str]] = []
    replaced: list[tuple[Path, bytes, int]] = []
    operation_count = 0
    try:
        for row in targets:
            if row["operation"] == "no_overwrite_create":
                create_one(row)
                created.append((Path(row["target_path"]), row["source_sha256"]))
            else:
                target = Path(row["target_path"])
                pre = next(item for item in preimages if item[0] == target)
                atomic_replace(target, Path(row["source_path"]).read_bytes(), int(row["source_mode"], 8))
                replaced.append(pre)
            operation_count += 1
            if sha_file(Path(row["target_path"])) != row["source_sha256"]:
                raise TransactionError("posthash_mismatch")
            if fail_after is not None and operation_count >= fail_after:
                raise TransactionError("injected_failure")
        for row in targets:
            target = Path(row["target_path"])
            if sha_file(target) != row["source_sha256"] or stat.S_IMODE(target.stat().st_mode) != int(row["source_mode"], 8):
                raise TransactionError("postgate_mismatch")
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "status": "exact70_applied_pending_host_stability_closeout",
            "applied_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "authorization_sha256": authorization_sha,
            "proposal_sha256": sha_file(PROPOSAL),
            "entry_sha256": sha_file(Path(__file__).resolve()),
            "target_count": 70,
            "created_count": 63,
            "replaced_count": 7,
            "target_digest": proposal["target_digest"],
            "apply_digest": proposal["apply_digest"],
            "closure_digest": proposal["closure_digest"],
            "plan_digest": proposal["plan_digest"],
            "delete_count": 0,
            "portable_write_count": 0,
            "raw_memory_output": False,
            "results": [{"relative_path": row["relative_path"], "operation": row["operation"], "pre_sha256": row.get("target_pre_sha256"), "post_sha256": row["source_sha256"], "post_mode": row["source_mode"]} for row in targets],
        }
        return {"ok": True, "created_count": 63, "replaced_count": 7, "receipt_sha256": write_receipt(receipt_path, receipt)}
    except Exception as exc:
        failures = rollback(created, replaced)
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
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--dry-run", action="store_true")
    modes.add_argument("--apply", action="store_true")
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--receipt", type=Path, default=BUNDLE / "EXACT70-APPLY-RECEIPT.json")
    args = parser.parse_args()
    try:
        _, targets = validate_proposal()
        validate_targets(targets)
        if args.dry_run:
            print(json.dumps({"ok": True, "state": "ready", "target_count": 70, "create_count": 63, "replace_count": 7, "writes_performed": False}, sort_keys=True))
            return 0
        if args.authorization is None:
            raise TransactionError("authorization_required")
        print(json.dumps(apply_transaction(targets, args.authorization.resolve(strict=True), args.receipt.resolve()), sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, TransactionError):
        print(json.dumps({"ok": False, "error": "exact70_transaction_failed_without_raw_memory_output"}), file=os.sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
