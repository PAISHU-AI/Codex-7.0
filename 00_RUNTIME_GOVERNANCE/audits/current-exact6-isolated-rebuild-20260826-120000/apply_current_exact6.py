#!/usr/bin/env python3
"""Apply one authorized preimage-bound Current exact-six replacement."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = Path(__file__).resolve().parent
PROPOSAL = ROOT / "CURRENT-EXACT6-A2-PROPOSAL.json"
CANDIDATES = ROOT / "exact6-candidates"
CURRENT = PROJECT / "输出/资产包工作区/Current"
LOCK = ROOT / ".current-exact6.lock"
NAMES = ("PAISHU-Codex-Current.zip", "PAISHU-Codex-Current.SHA256.txt", "PAISHU-Codex-Current.install.sh", "PAISHU-Codex-Current.install.sh.SHA256.txt", "PAISHU-Codex-Current.system-prompt-runtime.txt", "PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt")
AUTH_SCHEMA = "paishu-current/exact6-authorization-v1"


class TransactionError(RuntimeError):
    pass


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def regular(path: Path, mode: int | None = None) -> os.stat_result:
    try: info = path.lstat()
    except FileNotFoundError as exc: raise TransactionError("required_file_absent") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode): raise TransactionError("regular_non_symlink_required")
    if mode is not None and stat.S_IMODE(info.st_mode) != mode: raise TransactionError("mode_drift")
    return info


def load_json(path: Path, private: bool = False) -> dict[str, Any]:
    regular(path, 0o600 if private else None); value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict): raise TransactionError("json_object_required")
    return value


def validate_proposal() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    proposal = load_json(PROPOSAL, private=True)
    if proposal.get("schema_version") != "paishu-current/exact6-a2-proposal-v1" or proposal.get("status") != "waiting_independent_A2_consumption" or proposal.get("mutation_authority") is not False:
        raise TransactionError("proposal_state_drift")
    rows = proposal.get("targets")
    if not isinstance(rows, list) or len(rows) != 6 or tuple(row.get("name") for row in rows) != NAMES:
        raise TransactionError("exact6_identity_drift")
    if sha_bytes(canonical([row["target_path"] for row in rows])) != proposal.get("target_digest") or sha_bytes(canonical(rows)) != proposal.get("apply_digest"):
        raise TransactionError("proposal_digest_drift")
    closure = proposal.get("closure_contract")
    if sha_bytes(canonical(closure)) != proposal.get("closure_digest"):
        raise TransactionError("closure_digest_drift")
    plan = {"target_digest": proposal["target_digest"], "apply_digest": proposal["apply_digest"], "closure_digest": proposal["closure_digest"], "lineage": proposal["lineage"]}
    if sha_bytes(canonical(plan)) != proposal.get("plan_digest"):
        raise TransactionError("plan_digest_drift")
    return proposal, rows


def validate_targets(rows: list[dict[str, Any]]) -> None:
    if CURRENT.is_symlink() or not CURRENT.is_dir() or CANDIDATES.is_symlink() or not CANDIDATES.is_dir(): raise TransactionError("surface_invalid")
    if sorted(path.name for path in CANDIDATES.iterdir() if path.is_file()) != sorted(NAMES): raise TransactionError("candidate_exact6_drift")
    for row in rows:
        source, target = Path(row["candidate_path"]), Path(row["target_path"])
        if source != CANDIDATES / row["name"] or target != CURRENT / row["name"]: raise TransactionError("path_binding_drift")
        si, ti = regular(source), regular(target)
        if sha_file(source) != row["candidate_sha256"] or stat.S_IMODE(si.st_mode) != int(row["candidate_mode"], 8) or si.st_size != row["candidate_size"]: raise TransactionError("candidate_binding_drift")
        if sha_file(target) != row["target_pre_sha256"] or stat.S_IMODE(ti.st_mode) != int(row["target_pre_mode"], 8) or ti.st_size != row["target_pre_size"]: raise TransactionError("target_preimage_drift")


def expected_authorization(proposal: dict[str, Any], *, approved: bool, mutation_authority: bool) -> dict[str, Any]:
    return {"schema_version": AUTH_SCHEMA, "approved": approved, "mutation_authority": mutation_authority, "action_class": "A2", "operation": "current_exact6_atomic_replace", "proposal_path": str(PROPOSAL), "proposal_sha256": sha_file(PROPOSAL), "entry_path": str(Path(__file__).resolve()), "entry_sha256": sha_file(Path(__file__).resolve()), "target_count": 6, "target_digest": proposal["target_digest"], "apply_digest": proposal["apply_digest"], "closure_digest": proposal["closure_digest"], "plan_digest": proposal["plan_digest"], "current_write": True, "seventh_file_write": False, "delete_other_current": False, "portable_write": False, "live_write": False, "memory_write": False, "queue_write": False, "provider_action": False, "permission_change": False, "restore_apply": False}


def validate_authorization(path: Path, proposal: dict[str, Any]) -> str:
    if load_json(path, private=True) != expected_authorization(proposal, approved=True, mutation_authority=True): raise TransactionError("authorization_binding_drift")
    return sha_file(path)


def atomic_replace(path: Path, payload: bytes, mode: int) -> None:
    descriptor, raw = tempfile.mkstemp(prefix=".paishu-current6.", dir=path.parent); temporary = Path(raw)
    try:
        with os.fdopen(descriptor, "wb") as handle: handle.write(payload); handle.flush(); os.fsync(handle.fileno())
        os.chmod(temporary, mode); os.replace(temporary, path)
    finally:
        if temporary.exists(): temporary.unlink()


def write_receipt(path: Path, value: dict[str, Any]) -> str:
    if path.parent != ROOT or path.exists() or path.is_symlink(): raise TransactionError("receipt_target_invalid")
    payload = json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True).encode() + b"\n"; fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle: handle.write(payload); handle.flush(); os.fsync(handle.fileno())
    return sha_bytes(payload)


def apply_transaction(rows: list[dict[str, Any]], authorization: Path, receipt: Path, *, fail_after: int | None = None) -> dict[str, Any]:
    proposal, canonical_rows = validate_proposal()
    if rows != canonical_rows: raise TransactionError("target_argument_drift")
    auth_sha = validate_authorization(authorization, proposal); validate_targets(rows)
    preimages = [(Path(row["target_path"]), Path(row["target_path"]).read_bytes(), int(row["target_pre_mode"], 8)) for row in rows]
    fd = os.open(LOCK, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600); os.close(fd)
    applied = 0
    try:
        for row in rows:
            atomic_replace(Path(row["target_path"]), Path(row["candidate_path"]).read_bytes(), int(row["candidate_mode"], 8)); applied += 1
            if sha_file(Path(row["target_path"])) != row["candidate_sha256"]: raise TransactionError("posthash_drift")
            if fail_after is not None and applied >= fail_after: raise TransactionError("injected_failure")
        result = {"schema_version": "paishu-current/exact6-apply-receipt-v1", "status": "applied_pending_release_closeout", "applied_at": datetime.now().astimezone().isoformat(timespec="seconds"), "proposal_sha256": sha_file(PROPOSAL), "authorization_sha256": auth_sha, "entry_sha256": sha_file(Path(__file__).resolve()), "target_count": 6, "target_digest": proposal["target_digest"], "apply_digest": proposal["apply_digest"], "closure_digest": proposal["closure_digest"], "plan_digest": proposal["plan_digest"], "replaced_count": 6, "seventh_file_write": False, "delete_count": 0, "results": [{"name": row["name"], "pre_sha256": row["target_pre_sha256"], "post_sha256": row["candidate_sha256"]} for row in rows]}
        return {"ok": True, "replaced_count": 6, "receipt_sha256": write_receipt(receipt, result)}
    except Exception as exc:
        failures = []
        for target, payload, mode in preimages:
            try: atomic_replace(target, payload, mode)
            except OSError: failures.append(target.name)
        if failures: raise TransactionError("rollback_incomplete") from exc
        raise TransactionError("transaction_failed_rolled_back") from exc
    finally:
        try: LOCK.unlink()
        except FileNotFoundError: pass


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__); modes = parser.add_mutually_exclusive_group(required=True); modes.add_argument("--dry-run", action="store_true"); modes.add_argument("--apply", action="store_true"); parser.add_argument("--authorization", type=Path); parser.add_argument("--receipt", type=Path, default=ROOT / "CURRENT-EXACT6-APPLY-RECEIPT.json"); args = parser.parse_args()
    try:
        proposal, rows = validate_proposal(); validate_targets(rows)
        if args.dry_run:
            print(json.dumps({"ok": True, "state": "ready", "target_count": 6, "writes_performed": False}, sort_keys=True)); return 0
        if args.authorization is None: raise TransactionError("authorization_required")
        print(json.dumps(apply_transaction(rows, args.authorization.resolve(strict=True), args.receipt.resolve()), sort_keys=True)); return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, TransactionError):
        print(json.dumps({"ok": False, "error": "current_exact6_failed_without_raw_output"}), file=os.sys.stderr); return 2


if __name__ == "__main__": raise SystemExit(main())
