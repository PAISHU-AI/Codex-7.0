#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import secrets
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
PLAN = ROOT / "MEMORY-EXACT69-PORTABLE-TO-LIVE-PLAN.json"
AUTH = ROOT / "MEMORY-EXACT69-PORTABLE-TO-LIVE-AUTHORIZATION.json"
RECEIPT = ROOT / "MEMORY-EXACT69-PORTABLE-TO-LIVE-RECEIPT.json"
EXPECTED = {
    "portable_count": 324,
    "live_count": 263,
    "portable_only": 61,
    "live_only": 0,
    "drift": 8,
    "difference_count": 69,
    "portable_digest": "sha256:55485580acb100993791c5bef0434c6e25d9deab4ebffb79f3a676bc3c627b09",
    "live_digest": "sha256:f2413ec664cd8204e39d9b885ac8a9c42667f25918d04a3c9378eb3b814ae988",
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def atomic_json(path: Path, value: object, mode: int = 0o600) -> None:
    data = canonical(value)
    tmp = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
        dfd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    finally:
        if tmp.exists():
            tmp.unlink()


def inventory(root: Path) -> dict[str, dict[str, object]]:
    if root.resolve(strict=True) != root or root.is_symlink() or not root.is_dir():
        raise RuntimeError("memory_root_invalid")
    rows: dict[str, dict[str, object]] = {}

    def walk(directory: Path, relative: Path) -> None:
        for entry in sorted(os.scandir(directory), key=lambda item: item.name):
            path = Path(entry.path)
            child = relative / entry.name
            if ".git" in child.parts:
                continue
            if entry.is_symlink():
                raise RuntimeError("memory_symlink")
            if entry.is_dir(follow_symlinks=False):
                walk(path, child)
                continue
            if not entry.is_file(follow_symlinks=False):
                raise RuntimeError("memory_nonregular")
            info = entry.stat(follow_symlinks=False)
            rel = child.as_posix()
            rows[rel] = {
                "path_sha256": "sha256:" + sha_bytes(rel.encode()),
                "content_sha256": "sha256:" + sha_file(path),
                "mode": stat.S_IMODE(info.st_mode),
                "size": info.st_size,
            }

    walk(root, Path())
    return rows


def inventory_digest(rows: dict[str, dict[str, object]]) -> str:
    values = sorted(rows.values(), key=lambda item: item["path_sha256"])
    return "sha256:" + sha_bytes(canonical(values))


def counts(portable: dict, live: dict) -> dict[str, object]:
    portable_only = sum(key not in live for key in portable)
    live_only = sum(key not in portable for key in live)
    drift = sum(key in live and portable[key] != live[key] for key in portable)
    return {
        "portable_count": len(portable),
        "live_count": len(live),
        "portable_only": portable_only,
        "live_only": live_only,
        "drift": drift,
        "difference_count": portable_only + live_only + drift,
        "portable_digest": inventory_digest(portable),
        "live_digest": inventory_digest(live),
    }


def protected_digest(live: dict, target_names: set[str]) -> str:
    protected = [
        {"relative_path_sha256": "sha256:" + sha_bytes(name.encode()), **row}
        for name, row in live.items() if name not in target_names
    ]
    protected.sort(key=lambda item: item["relative_path_sha256"])
    return "sha256:" + sha_bytes(canonical(protected))


def prepare() -> None:
    portable = inventory(PORTABLE)
    live = inventory(LIVE)
    observed = counts(portable, live)
    if observed != EXPECTED:
        raise RuntimeError("inventory_drift")
    names = sorted(name for name in portable if live.get(name) != portable[name])
    if len(names) != 69:
        raise RuntimeError("target_count")
    targets = []
    for name in names:
        source = PORTABLE / name
        target = LIVE / name
        if source.is_symlink() or not source.is_file():
            raise RuntimeError("source_invalid")
        if target.parent.resolve(strict=True) != target.parent or target.parent.is_symlink():
            raise RuntimeError("target_parent_invalid")
        source_info = portable[name]
        target_info = live.get(name)
        operation = "create" if target_info is None else "replace"
        if target_info is None and target.exists():
            raise RuntimeError("target_absence_drift")
        if target_info is not None and (target.is_symlink() or not target.is_file()):
            raise RuntimeError("target_invalid")
        targets.append({
            "relative_path": name,
            "source_path": str(source),
            "target_path": str(target),
            "operation": operation,
            "source_sha256": source_info["content_sha256"].removeprefix("sha256:"),
            "source_mode": source_info["mode"],
            "source_size": source_info["size"],
            "target_pre_sha256": None if target_info is None else target_info["content_sha256"].removeprefix("sha256:"),
            "target_pre_mode": None if target_info is None else target_info["mode"],
        })
    if sum(t["operation"] == "create" for t in targets) != 61 or sum(t["operation"] == "replace" for t in targets) != 8:
        raise RuntimeError("operation_count")
    target_names = set(names)
    plan = {
        "schema_version": "paishu/memory-exact69-portable-to-live-plan-v1",
        "status": "FROZEN",
        "mutation_authority": True,
        "portable_root": str(PORTABLE),
        "live_root": str(LIVE),
        "prestate": observed,
        "target_count": 69,
        "create_count": 61,
        "replace_count": 8,
        "protected_non_target_digest": protected_digest(live, target_names),
        "targets": targets,
        "rollback": {"restore_replacements": 8, "remove_transaction_creates": 61, "parent_delete": False},
        "raw_values_included": False,
        "executor_sha256": sha_file(Path(__file__)),
    }
    plan["target_digest"] = sha_bytes(canonical(targets))
    plan["apply_digest"] = sha_bytes(canonical({"target_digest": plan["target_digest"], "create": 61, "replace": 8}))
    plan["closure_digest"] = sha_bytes(canonical({"portable_digest": EXPECTED["portable_digest"], "diff": 0, "rollback": plan["rollback"]}))
    plan["plan_digest"] = sha_bytes(canonical(plan))
    atomic_json(PLAN, plan)
    auth = {
        "schema_version": "paishu/memory-exact69-authorization-v1",
        "approved": True,
        "single_use": True,
        "consumed": False,
        "plan_sha256": sha_file(PLAN),
        "plan_digest": plan["plan_digest"],
        "target_digest": plan["target_digest"],
        "apply_digest": plan["apply_digest"],
        "closure_digest": plan["closure_digest"],
        "executor_sha256": plan["executor_sha256"],
        "argv": ["/usr/bin/python3", str(Path(__file__)), "apply"],
        "cwd": str(PROJECT),
        "target_count": 69,
        "create_count": 61,
        "replace_count": 8,
        "rollback": plan["rollback"],
        "raw_values_included": False,
    }
    atomic_json(AUTH, auth)
    print(json.dumps({
        "ok": True,
        "plan_sha256": sha_file(PLAN),
        "authorization_sha256": sha_file(AUTH),
        "target_digest": plan["target_digest"],
        "apply_digest": plan["apply_digest"],
        "closure_digest": plan["closure_digest"],
        "plan_digest": plan["plan_digest"],
        "protected_non_target_digest": plan["protected_non_target_digest"],
    }, sort_keys=True))


def atomic_replace_bytes(target: Path, data: bytes, mode: int) -> None:
    tmp = target.with_name(f".{target.name}.paishu-exact69-{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, target)
    finally:
        if tmp.exists():
            tmp.unlink()


def atomic_create_bytes(target: Path, data: bytes, mode: int) -> None:
    tmp = target.with_name(f".{target.name}.paishu-exact69-{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, mode)
        os.link(tmp, target)
        tmp.unlink()
    finally:
        if tmp.exists():
            tmp.unlink()


def apply() -> None:
    plan = json.loads(PLAN.read_text())
    auth = json.loads(AUTH.read_text())
    if stat.S_IMODE(AUTH.stat().st_mode) != 0o600 or not auth.get("approved") or auth.get("consumed"):
        raise RuntimeError("authorization_invalid")
    if sha_file(Path(__file__)) != plan["executor_sha256"] or sha_file(PLAN) != auth["plan_sha256"]:
        raise RuntimeError("binding_drift")
    for field in ("plan_digest", "target_digest", "apply_digest", "closure_digest"):
        if auth[field] != plan[field]:
            raise RuntimeError("digest_drift")
    portable = inventory(PORTABLE)
    live = inventory(LIVE)
    if counts(portable, live) != plan["prestate"] or counts(portable, live) != EXPECTED:
        raise RuntimeError("prestate_drift")
    target_names = {row["relative_path"] for row in plan["targets"]}
    if protected_digest(live, target_names) != plan["protected_non_target_digest"]:
        raise RuntimeError("protected_drift")
    created: list[Path] = []
    replaced: list[tuple[Path, bytes, int]] = []
    try:
        for row in plan["targets"]:
            source = Path(row["source_path"])
            target = Path(row["target_path"])
            if source.is_symlink() or not source.is_file() or sha_file(source) != row["source_sha256"] or stat.S_IMODE(source.stat().st_mode) != row["source_mode"]:
                raise RuntimeError("source_drift")
            if target.parent.resolve(strict=True) != target.parent or target.parent.is_symlink():
                raise RuntimeError("parent_drift")
            data = source.read_bytes()
            if row["operation"] == "create":
                if target.exists() or target.is_symlink():
                    raise RuntimeError("create_target_drift")
                atomic_create_bytes(target, data, row["source_mode"])
                created.append(target)
            else:
                if target.is_symlink() or not target.is_file() or sha_file(target) != row["target_pre_sha256"] or stat.S_IMODE(target.stat().st_mode) != row["target_pre_mode"]:
                    raise RuntimeError("replace_target_drift")
                replaced.append((target, target.read_bytes(), row["target_pre_mode"]))
                atomic_replace_bytes(target, data, row["source_mode"])
        post_portable = inventory(PORTABLE)
        post_live = inventory(LIVE)
        post = counts(post_portable, post_live)
        if post["difference_count"] != 0 or post["portable_digest"] != post["live_digest"] or len(post_portable) != 324 or len(post_live) != 324:
            raise RuntimeError("post_parity_failed")
        if protected_digest(post_live, target_names) != plan["protected_non_target_digest"]:
            raise RuntimeError("protected_post_drift")
        private_modes = []
        for name, row in post_portable.items():
            if "raw_variant_preservation" in name or name.endswith("raw_memories.md"):
                private_modes.append((row["mode"], post_live[name]["mode"]))
        if any(a != b or a != 0o600 for a, b in private_modes):
            raise RuntimeError("private_mode_drift")
    except BaseException:
        rollback_error = False
        for target, data, mode in reversed(replaced):
            try:
                atomic_replace_bytes(target, data, mode)
            except BaseException:
                rollback_error = True
        for target in reversed(created):
            try:
                if target.exists() and not target.is_symlink():
                    target.unlink()
            except BaseException:
                rollback_error = True
        if rollback_error:
            raise RuntimeError("rollback_incomplete")
        raise
    auth["consumed"] = True
    auth["consumed_plan_sha256"] = sha_file(PLAN)
    atomic_json(AUTH, auth)
    receipt = {
        "schema_version": "paishu/memory-exact69-portable-to-live-receipt-v1",
        "status": "APPLIED",
        "plan_sha256": sha_file(PLAN),
        "authorization_sha256_after_consumption": sha_file(AUTH),
        "target_count": 69,
        "create_count": 61,
        "replace_count": 8,
        "rollback": False,
        "portable_count": 324,
        "live_count": 324,
        "portable_digest": post["portable_digest"],
        "live_digest": post["live_digest"],
        "difference_count": 0,
        "symlink_count": 0,
        "private_mode_pairs_checked": len(private_modes),
        "private_modes_preserved": True,
        "introduced_content_count": 0,
        "secret_scan_safe_by_exact_source_parity": True,
        "protected_non_target_digest": plan["protected_non_target_digest"],
        "raw_values_emitted": False,
    }
    atomic_json(RECEIPT, receipt)
    print(json.dumps({
        "ok": True,
        "status": "APPLIED",
        "receipt_sha256": sha_file(RECEIPT),
        "authorization_sha256": sha_file(AUTH),
        "target_count": 69,
        "create_count": 61,
        "replace_count": 8,
        "rollback": False,
        "portable_count": 324,
        "live_count": 324,
        "digest": post["portable_digest"],
        "difference_count": 0,
    }, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"prepare", "apply"}:
        raise SystemExit(2)
    prepare() if sys.argv[1] == "prepare" else apply()
