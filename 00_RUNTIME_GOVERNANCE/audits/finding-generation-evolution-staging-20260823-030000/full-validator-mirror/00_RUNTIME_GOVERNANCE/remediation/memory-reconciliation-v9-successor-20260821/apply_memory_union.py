#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONFLICT_PATH = ROOT / "00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/memory-drift/lane2_conflict_settlement.py"
PLAN_FILE_SHA256 = "223d964dfe5577ecc0460846df2b808f2167c73ed4d097cbb80c6667814e10f8"
PLAN_SHA256 = "sha256:5f35cfc12a935ecd49d983d94c107e22552293b3d11ecf2d7474faaee4a428f4"
AUTH_SCHEMA = "paishu/memory-reconciliation-authorization-v1"


class ApplyError(RuntimeError):
    pass


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


conflict = load_module("memory_union_conflict", CONFLICT_PATH)


def sha(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def read_regular(path: Path, expected_mode: int | None = None) -> bytes:
    if not path.is_absolute() or path.is_symlink() or path.resolve(strict=True) != path:
        raise ApplyError(f"unsafe path: {path}")
    info = path.stat(follow_symlinks=False)
    if not stat.S_ISREG(info.st_mode):
        raise ApplyError(f"not a regular file: {path}")
    if expected_mode is not None and stat.S_IMODE(info.st_mode) != expected_mode:
        raise ApplyError(f"mode drift: {path}")
    return path.read_bytes()


def verify_side(path: Path, expected: dict) -> bytes | None:
    if expected["presence"] == "missing":
        if path.exists() or path.is_symlink():
            raise ApplyError(f"expected missing target exists: {path}")
        return None
    payload = read_regular(path)
    info = path.stat(follow_symlinks=False)
    if (
        "sha256:" + sha(payload) != expected["sha256"]
        or format(stat.S_IMODE(info.st_mode), "04o") != expected["mode"]
        or len(payload) != expected["size"]
    ):
        raise ApplyError(f"precondition drift: {path}")
    return payload


def atomic_write(path: Path, payload: bytes, mode: int) -> None:
    descriptor, raw_name = tempfile.mkstemp(prefix=".paishu-memory-union-", dir=path.parent)
    temp = Path(raw_name)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        parent = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(parent)
        finally:
            os.close(parent)
    finally:
        if temp.exists():
            temp.unlink()


def validate(plan_path: Path, authorization_path: Path, receipt_path: Path):
    plan_raw = read_regular(plan_path, 0o600)
    if sha(plan_raw) != PLAN_FILE_SHA256:
        raise ApplyError("plan file hash drift")
    plan = json.loads(plan_raw)
    if plan.get("plan_sha256") != PLAN_SHA256 or plan.get("entry_count") != 71:
        raise ApplyError("plan identity drift")
    if plan.get("mutation_contract", {}).get("delete_allowed") is not False:
        raise ApplyError("plan permits deletion")
    auth_raw = read_regular(authorization_path, 0o600)
    auth = json.loads(auth_raw)
    if (
        auth.get("schema_version") != AUTH_SCHEMA
        or auth.get("approved") is not True
        or auth.get("action_class") != "A2"
        or auth.get("one_time") is not True
        or auth.get("plan_file_sha256") != PLAN_FILE_SHA256
        or auth.get("plan_sha256") != PLAN_SHA256
        or auth.get("memory") is not True
        or any(auth.get(field) is not False for field in ("delete", "current", "cleanup", "provider"))
    ):
        raise ApplyError("authorization scope drift")
    if receipt_path.exists() or receipt_path.is_symlink() or not receipt_path.is_absolute():
        raise ApplyError("receipt path unavailable")
    roots = {"portable": Path(plan["portable_root"]), "live": Path(plan["live_root"])}
    writes: list[dict] = []
    for entry in plan["entries"]:
        relative = entry["relative_path"]
        if entry["strategy"] == "copy_unique_no_delete":
            source = roots[entry["source_side"]] / relative
            target = roots[entry["target_side"]] / relative
            source_raw = read_regular(source)
            if (
                "sha256:" + sha(source_raw) != entry["source_sha256"]
                or len(source_raw) != entry["source_size"]
            ):
                raise ApplyError(f"source drift: {relative}")
            preimage = verify_side(target, entry["target_precondition"])
            writes.append({"path": target, "payload": source_raw, "mode": int(entry["target_mode"], 8), "preimage": preimage})
            continue
        portable_path = roots["portable"] / relative
        live_path = roots["live"] / relative
        portable_raw = verify_side(portable_path, entry["portable_precondition"])
        live_raw = verify_side(live_path, entry["live_precondition"])
        assert portable_raw is not None and live_raw is not None
        candidate, strategy = conflict.build_candidate(relative, portable_raw, live_raw)
        if strategy != entry["strategy"] or "sha256:" + sha(candidate) != entry["target_sha256"] or len(candidate) != entry["target_size"]:
            raise ApplyError(f"derived candidate drift: {relative}")
        for side in entry["target_sides"]:
            target = roots[side] / relative
            writes.append({"path": target, "payload": candidate, "mode": int(entry["target_mode"], 8), "preimage": portable_raw if side == "portable" else live_raw})
    if len(writes) != 73:
        raise ApplyError("write count drift")
    return plan, auth_raw, writes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--authorization", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        plan, auth_raw, writes = validate(args.plan, args.authorization, args.receipt)
        if not args.apply:
            print(json.dumps({"ok": True, "operation": "preflight", "write_count": len(writes), "mutation_performed": False, "platform_permission_required": True}, sort_keys=True))
            return 0
        completed: list[dict] = []
        try:
            for row in writes:
                atomic_write(row["path"], row["payload"], row["mode"])
                if sha(read_regular(row["path"])) != sha(row["payload"]):
                    raise ApplyError(f"post-state drift: {row['path']}")
                completed.append(row)
        except BaseException:
            for row in reversed(completed):
                if row["preimage"] is None:
                    row["path"].unlink(missing_ok=True)
                else:
                    atomic_write(row["path"], row["preimage"], row["mode"])
            raise
        receipt = {
            "schema_version": "paishu/memory-reconciliation-receipt-v1",
            "plan_file_sha256": PLAN_FILE_SHA256,
            "plan_sha256": PLAN_SHA256,
            "authorization_sha256": sha(auth_raw),
            "entry_count": plan["entry_count"],
            "write_count": len(writes),
            "memory_mutated": True,
            "delete_performed": False,
            "current_mutated": False,
            "cleanup_mutated": False,
            "provider_mutated": False,
            "post_hashes": {str(row["path"]): sha(row["payload"]) for row in writes},
        }
        encoded = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode()
        descriptor = os.open(args.receipt, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        print(json.dumps({"ok": True, "operation": "apply", "write_count": len(writes), "mutation_performed": True, "receipt": str(args.receipt)}, sort_keys=True))
        return 0
    except (ApplyError, OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(json.dumps({"ok": False, "error": type(error).__name__, "mutation_performed": False}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
