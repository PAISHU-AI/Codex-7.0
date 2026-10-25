#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path

PORTABLE = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design")
LIVE = Path("/Users/hinchamtsang/.codex/skills/paishu-content-file-design")
PLAN_SHA256 = "4a82fe9990d0a615a43b490ba97ed94389ada6234df9e397df9426e573dda3e9"
AUTH_SCHEMA = "paishu/skill-live-sync-authorization-v1"


class SyncError(RuntimeError):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_regular(path: Path, expected_mode: int | None = None) -> bytes:
    if not path.is_absolute() or path.is_symlink() or path.resolve(strict=True) != path:
        raise SyncError(f"unsafe path: {path}")
    info = path.stat(follow_symlinks=False)
    if not stat.S_ISREG(info.st_mode) or (expected_mode is not None and stat.S_IMODE(info.st_mode) != expected_mode):
        raise SyncError(f"file type or mode drift: {path}")
    return path.read_bytes()


def atomic_write(path: Path, payload: bytes, mode: int) -> None:
    descriptor, name = tempfile.mkstemp(prefix=".paishu-skill-sync-", dir=path.parent)
    temp = Path(name)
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


def validate(plan_path: Path, auth_path: Path, receipt_path: Path):
    plan_raw = read_regular(plan_path)
    if sha(plan_raw) != PLAN_SHA256:
        raise SyncError("plan hash drift")
    plan = json.loads(plan_raw)
    auth_raw = read_regular(auth_path, 0o600)
    auth = json.loads(auth_raw)
    if (
        auth.get("schema_version") != AUTH_SCHEMA
        or auth.get("approved") is not True
        or auth.get("action_class") != "A2"
        or auth.get("one_time") is not True
        or auth.get("plan_sha256") != PLAN_SHA256
        or auth.get("skill") != "paishu-content-file-design"
        or any(auth.get(field) is not False for field in ("memory", "current", "cleanup", "provider", "other_skills"))
    ):
        raise SyncError("authorization drift")
    if receipt_path.exists() or receipt_path.is_symlink() or not receipt_path.is_absolute():
        raise SyncError("receipt path unavailable")
    checked = []
    for row in plan["targets"]:
        source = PORTABLE / row["relative_path"]
        target = LIVE / row["relative_path"]
        source_raw = read_regular(source, row["source_mode"])
        if len(source_raw) != row["source_size"] or sha(source_raw) != row["source_sha256"]:
            raise SyncError("source drift")
        if row["target_pre_sha256"] == "missing":
            if target.exists() or target.is_symlink():
                raise SyncError("missing target appeared")
            preimage = None
        else:
            preimage = read_regular(target, row["target_pre_mode"])
            if len(preimage) != row["target_pre_size"] or sha(preimage) != row["target_pre_sha256"]:
                raise SyncError("target pre-state drift")
        if not target.parent.is_dir() or target.parent.is_symlink():
            raise SyncError("target parent unavailable")
        checked.append((row, target, source_raw, preimage))
    if len(checked) != 7:
        raise SyncError("target count drift")
    return plan, auth_raw, checked


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--authorization", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        plan, auth_raw, checked = validate(args.plan, args.authorization, args.receipt)
        if not args.apply:
            print(json.dumps({"ok": True, "operation": "preflight", "target_count": 7, "mutation_performed": False, "platform_permission_required": True}, sort_keys=True))
            return 0
        completed = []
        try:
            for row, target, source_raw, preimage in checked:
                atomic_write(target, source_raw, row["source_mode"])
                post = read_regular(target, row["source_mode"])
                if post != source_raw or sha(post) != row["source_sha256"]:
                    raise SyncError("post-state drift")
                completed.append((row, target, preimage))
        except BaseException:
            for row, target, preimage in reversed(completed):
                if preimage is None:
                    target.unlink(missing_ok=True)
                else:
                    atomic_write(target, preimage, row["target_pre_mode"])
            raise
        receipt = {
            "schema_version": "paishu/skill-live-sync-receipt-v1",
            "skill": plan["skill"],
            "plan_sha256": PLAN_SHA256,
            "authorization_sha256": sha(auth_raw),
            "target_count": 7,
            "skill_mutated": True,
            "memory_mutated": False,
            "current_mutated": False,
            "cleanup_mutated": False,
            "provider_mutated": False,
            "delete_performed": False,
            "posts": [{"relative_path": row["relative_path"], "sha256": row["source_sha256"], "mode": row["source_mode"], "size": row["source_size"]} for row, _, _, _ in checked],
        }
        encoded = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode()
        descriptor = os.open(args.receipt, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        print(json.dumps({"ok": True, "operation": "apply", "target_count": 7, "mutation_performed": True, "receipt": str(args.receipt)}, sort_keys=True))
        return 0
    except (SyncError, OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(json.dumps({"ok": False, "error": type(error).__name__, "mutation_performed": False}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
