#!/usr/bin/env python3
"""Apply the authorized exact7 preimage-bound Portable Memory promotion."""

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
PROPOSAL = STAGING / "EXACT7-A1-PORTABLE-PROMOTION-PROPOSAL.json"
MANIFEST = STAGING / "EXACT7-CANDIDATE-MANIFEST.json"
TEST_RECEIPT = STAGING / "EXACT7-CANDIDATE-TEST-RECEIPT.json"
OVERLAY_RECEIPT = STAGING / "EXACT7-CANDIDATE-OVERLAY-AUDIT-RECEIPT.json"
PORTABLE_ROOT = PROJECT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
LOCK = STAGING / ".exact7-a1.lock"

PROPOSAL_SHA256 = "2f58e53833a354bd5f1c237145da73facf59c6fd2717f4442ba098629fb12257"
MANIFEST_SHA256 = "bad977b187fd213998cb8a22fcb0e5c64a72dae3e1adcfdc33f352cc30ded839"
TEST_RECEIPT_SHA256 = "615271e64c3c22fca0ac36edc3fb866a0691bc56e239e64798ccb2a954d8dea2"
OVERLAY_RECEIPT_SHA256 = "41e7cb8b17e243e65e75ec5197a52ae14c274281eec139538ab58d89caff480d"
TARGET_DIGEST = "85cdf5b5eb1775006e434e49687c245b47ab487b34a457ac7c02ce18e9b481d7"
APPLY_DIGEST = "72af36051ff68c598e678e58e83d43aa30a0768feaff49d51460cc2a1f1afe48"
CLOSURE_DIGEST = "2806693e76661ef20147433fa9bde53b94d5a99c9a362af6db4eb0f70a2afbfa"
PLAN_DIGEST = "db0519885600bd8be4a9c7159fa07833e395d6281e833927795139aa94ebe9bc"
AUTH_SCHEMA = "paishu-memory/exact7-a1-portable-promotion-authorization-v1"
RECEIPT_SCHEMA = "paishu-memory/exact7-a1-portable-promotion-receipt-v1"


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


def validate_evidence() -> list[dict[str, Any]]:
    expected_files = ((PROPOSAL, PROPOSAL_SHA256), (MANIFEST, MANIFEST_SHA256), (TEST_RECEIPT, TEST_RECEIPT_SHA256), (OVERLAY_RECEIPT, OVERLAY_RECEIPT_SHA256))
    for path, expected in expected_files:
        regular(path, 0o600)
        if sha256_file(path) != expected:
            raise TransactionError(f"evidence_sha256_drift:{path.name}")
    proposal = load_json(PROPOSAL, private=True)
    if proposal.get("status") != "waiting_independent_A1_approval" or proposal.get("action_class") != "A1" or proposal.get("mutation_authority") is not False or proposal.get("target_count") != 7:
        raise TransactionError("proposal_state_drift")
    digests = proposal.get("digests")
    if not isinstance(digests, dict) or (digests.get("candidate_target"), digests.get("candidate_apply"), digests.get("candidate_closure"), digests.get("candidate_plan")) != (TARGET_DIGEST, APPLY_DIGEST, CLOSURE_DIGEST, PLAN_DIGEST):
        raise TransactionError("candidate_digest_drift")
    manifest = load_json(MANIFEST, private=True)
    if manifest.get("target_count") != 7 or manifest.get("targets") != proposal.get("targets") or manifest.get("mutation_authority") is not False:
        raise TransactionError("manifest_binding_drift")
    targets = proposal.get("targets")
    if not isinstance(targets, list) or len(targets) != 7:
        raise TransactionError("exact7_cardinality_drift")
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
        candidate = Path(str(entry.get("candidate_path", "")))
        target = Path(str(entry.get("portable_target_path", "")))
        live = Path(str(entry.get("live_source_path", "")))
        if candidate != STAGING / "candidate-memory" / relative or target != PORTABLE_ROOT / relative or live != LIVE_ROOT / relative:
            raise TransactionError("path_binding_drift")
        mode = int(str(entry.get("mode")), 8)
        candidate_info = regular(candidate)
        target_info = regular(target)
        regular(live)
        if stat.S_IMODE(candidate_info.st_mode) != mode or stat.S_IMODE(target_info.st_mode) != mode:
            raise TransactionError("mode_binding_drift")
        if sha256_file(candidate) != entry.get("candidate_post_sha256") or sha256_file(target) != entry.get("portable_pre_sha256") or sha256_file(live) != entry.get("live_current_sha256"):
            raise TransactionError("content_binding_drift")


def expected_authorization(entry_sha256: str) -> dict[str, Any]:
    return {
        "schema_version": AUTH_SCHEMA,
        "approved": True,
        "action_class": "A1",
        "operation": "exact7_preimage_bound_portable_memory_promotion",
        "proposal_path": str(PROPOSAL),
        "proposal_sha256": PROPOSAL_SHA256,
        "manifest_sha256": MANIFEST_SHA256,
        "test_receipt_sha256": TEST_RECEIPT_SHA256,
        "overlay_receipt_sha256": OVERLAY_RECEIPT_SHA256,
        "entry_path": str(Path(__file__).resolve()),
        "entry_sha256": entry_sha256,
        "target_count": 7,
        "target_digest": TARGET_DIGEST,
        "apply_digest": APPLY_DIGEST,
        "closure_digest": CLOSURE_DIGEST,
        "plan_digest": PLAN_DIGEST,
        "portable_write": True,
        "live_write": False,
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
    descriptor, raw = tempfile.mkstemp(prefix=".paishu-exact7-a1.", dir=path.parent)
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
    preimages = [(Path(entry["portable_target_path"]), Path(entry["portable_target_path"]).read_bytes(), int(entry["mode"], 8)) for entry in targets]
    lock_fd = os.open(LOCK, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(lock_fd)
    changed: list[Path] = []
    try:
        for index, entry in enumerate(targets, start=1):
            target = Path(entry["portable_target_path"])
            candidate = Path(entry["candidate_path"])
            atomic_write(target, candidate.read_bytes(), int(entry["mode"], 8))
            if sha256_file(target) != entry["candidate_post_sha256"]:
                raise TransactionError("posthash_mismatch")
            changed.append(target)
            if fail_after is not None and index >= fail_after:
                raise TransactionError("injected_failure")
        for entry in targets:
            if sha256_file(Path(entry["portable_target_path"])) != entry["candidate_post_sha256"]:
                raise TransactionError("postgate_hash_mismatch")
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "status": "portable_promoted_awaiting_a2b",
            "applied_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "authorization_sha256": authorization_sha,
            "proposal_sha256": PROPOSAL_SHA256,
            "manifest_sha256": MANIFEST_SHA256,
            "entry_sha256": sha256_file(Path(__file__).resolve()),
            "target_count": len(targets),
            "target_digest": TARGET_DIGEST,
            "apply_digest": APPLY_DIGEST,
            "closure_digest": CLOSURE_DIGEST,
            "plan_digest": PLAN_DIGEST,
            "replaced_count": len(targets),
            "live_write_count": 0,
            "delete_count": 0,
            "raw_memory_output": False,
            "results": [{"relative_path": e["relative_path"], "pre_sha256": e["portable_pre_sha256"], "post_sha256": e["candidate_post_sha256"], "mode": e["mode"]} for e in targets],
        }
        return {"ok": True, "replaced_count": len(targets), "receipt_sha256": write_receipt(receipt_path, receipt)}
    except Exception as exc:
        rollback_failures: list[str] = []
        for target, payload, mode in preimages:
            try:
                atomic_write(target, payload, mode)
            except OSError:
                rollback_failures.append(target.name)
        if rollback_failures:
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
    parser.add_argument("--receipt", type=Path, default=STAGING / "EXACT7-A1-PORTABLE-PROMOTION-RECEIPT.json")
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
        print(json.dumps({"ok": False, "error": "exact7_a1_failed_without_raw_memory_output"}), file=os.sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
