#!/usr/bin/env python3
"""Exact durable-memory settlement for the 2026-08-04 closure.

The plan is deliberately bounded to the current Live/Portable memory drift. It
does not delete files, does not copy secrets, and fails on any prehash drift.
"""

from __future__ import annotations

import argparse
import filecmp
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any


PROJECT = Path(__file__).resolve().parents[3]
LIVE = Path("/Users/hinchamtsang/.codex/memories")
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
PLAN_PATH = Path(__file__).with_name("MEMORY_UNION_PLAN.json")
RECEIPT_PATH = Path(__file__).with_name("MEMORY_UNION_RECEIPT.json")

PLAN_SCHEMA = "paishu/executive-owner-memory-union-plan-v1"
RECEIPT_SCHEMA = "paishu/executive-owner-memory-union-receipt-v1"
MAX_FILE_BYTES = 2 * 1024 * 1024
SAFE_SUFFIXES = {".md", ".json", ".jsonl", ".txt", ".toml"}
DENIED_PARTS = {
    ".env",
    "auth",
    "browser-profile",
    "cookie",
    "cookies",
    "credential",
    "credentials",
    "id_rsa",
    "keychain",
    "oauth",
    "private-key",
    "secret",
    "secrets",
    "session",
    "sessions",
    "token",
    "tokens",
}
SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(
        rb"(?i)(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)\s*[:=]\s*['\"]?[A-Za-z0-9_./+\-=]{16,}"
    ),
    re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(rb"\bgh[opusr]_[A-Za-z0-9]{20,}\b"),
)

LIVE_AUTHORITATIVE_CONFLICTS = {
    "MEMORY.md": "current-live-platform-memory-aggregate",
    "memory_summary.md": "current-live-platform-summary",
    "raw_memories.md": "current-live-platform-raw-memory",
    "skills/knowledge-gated-ecommerce-article-delivery/SKILL.md": "newer-live-memory-skill-stricter-qa-rule",
}


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def _safe_relative(value: str) -> str:
    pure = PurePosixPath(value)
    if (
        not value
        or pure.is_absolute()
        or value != pure.as_posix()
        or any(part in {"", ".", ".."} for part in pure.parts)
    ):
        raise SystemExit(f"unsafe_relative_path={value!r}")
    folded = {part.casefold() for part in pure.parts}
    if ".git" in folded or folded & DENIED_PARTS:
        raise SystemExit(f"privacy_denied_path={value}")
    if pure.suffix.casefold() not in SAFE_SUFFIXES:
        raise SystemExit(f"unsafe_suffix={value}")
    return value


def privacy_check(path: Path, relative: str) -> None:
    _safe_relative(relative)
    if not path.is_file() or path.is_symlink():
        raise SystemExit(f"not_regular_file={path}")
    if path.stat(follow_symlinks=False).st_size > MAX_FILE_BYTES:
        raise SystemExit(f"file_too_large={relative}")
    payload = path.read_bytes()
    try:
        payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SystemExit(f"not_utf8={relative}") from exc
    for pattern in SECRET_PATTERNS:
        if pattern.search(payload):
            raise SystemExit(f"possible_secret_content={relative}")


def inventory(root: Path) -> dict[str, dict[str, Any]]:
    if not root.is_dir() or root.is_symlink():
        raise SystemExit(f"invalid_memory_root={root}")
    result: dict[str, dict[str, Any]] = {}
    for path in sorted(root.rglob("*")):
        if ".git" in path.parts:
            continue
        if path.is_symlink():
            raise SystemExit(f"symlink_not_allowed={path}")
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        result[relative] = {
            "sha256": sha256_file(path),
            "mode": stat.S_IMODE(path.stat(follow_symlinks=False).st_mode),
            "size": path.stat(follow_symlinks=False).st_size,
        }
    return result


def inventory_digest(value: dict[str, dict[str, Any]]) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(value)).hexdigest()


def classify_action(relative: str, live_meta: dict[str, Any] | None, portable_meta: dict[str, Any] | None) -> dict[str, Any]:
    if live_meta is None and portable_meta is not None:
        return {
            "kind": "create_live_from_portable",
            "relative_path": relative,
            "source_side": "portable",
            "target_side": "live",
            "reason": "portable-only durable memory must be present in Live mirror",
        }
    if live_meta is not None and portable_meta is None:
        return {
            "kind": "create_portable_from_live",
            "relative_path": relative,
            "source_side": "live",
            "target_side": "portable",
            "reason": "live-only durable rollout memory promoted into Portable without overwrite",
        }
    if live_meta is not None and portable_meta is not None:
        if relative in LIVE_AUTHORITATIVE_CONFLICTS:
            return {
                "kind": "replace_portable_from_live",
                "relative_path": relative,
                "source_side": "live",
                "target_side": "portable",
                "reason": LIVE_AUTHORITATIVE_CONFLICTS[relative],
            }
        return {
            "kind": "replace_live_from_portable",
            "relative_path": relative,
            "source_side": "portable",
            "target_side": "live",
            "reason": "portable rollout summary is content-superset or canonical portable version",
        }
    raise SystemExit(f"invalid_difference={relative}")


def path_for(side: str, relative: str) -> Path:
    return (LIVE if side == "live" else PORTABLE) / relative


def observe_action(action: dict[str, Any]) -> dict[str, Any]:
    relative = _safe_relative(action["relative_path"])
    source = path_for(action["source_side"], relative)
    target = path_for(action["target_side"], relative)
    privacy_check(source, relative)
    if target.exists():
        if target.is_symlink() or not target.is_file():
            raise SystemExit(f"unsafe_target={target}")
        target_meta = {
            "sha256": sha256_file(target),
            "mode": stat.S_IMODE(target.stat(follow_symlinks=False).st_mode),
            "size": target.stat(follow_symlinks=False).st_size,
        }
    else:
        target_meta = None
    source_meta = {
        "sha256": sha256_file(source),
        "mode": stat.S_IMODE(source.stat(follow_symlinks=False).st_mode),
        "size": source.stat(follow_symlinks=False).st_size,
    }
    return {
        **action,
        "source_sha256": source_meta["sha256"],
        "source_mode": source_meta["mode"],
        "source_size": source_meta["size"],
        "target_precondition": (
            {"kind": "missing"}
            if target_meta is None
            else {
                "kind": "file",
                "sha256": target_meta["sha256"],
                "mode": target_meta["mode"],
                "size": target_meta["size"],
            }
        ),
    }


def build_plan() -> dict[str, Any]:
    live = inventory(LIVE)
    portable = inventory(PORTABLE)
    differences: list[str] = []
    for relative in sorted(set(live) | set(portable)):
        live_meta = live.get(relative)
        portable_meta = portable.get(relative)
        if live_meta is None or portable_meta is None:
            differences.append(relative)
        elif not filecmp.cmp(LIVE / relative, PORTABLE / relative, shallow=False):
            differences.append(relative)
    if not differences:
        raise SystemExit("no_memory_drift")
    entries = [
        observe_action(classify_action(relative, live.get(relative), portable.get(relative)))
        for relative in differences
    ]
    expected_live = {key: dict(value) for key, value in live.items()}
    expected_portable = {key: dict(value) for key, value in portable.items()}
    for entry in entries:
        source_meta = {
            "sha256": entry["source_sha256"],
            "mode": entry["source_mode"],
            "size": entry["source_size"],
        }
        if entry["target_side"] == "live":
            expected_live[entry["relative_path"]] = source_meta
        else:
            expected_portable[entry["relative_path"]] = source_meta
    body = {
        "schema_version": PLAN_SCHEMA,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "authority_model": {
            "canonical_portable": True,
            "live_runtime_can_supply_missing_durable_memory": True,
            "delete_allowed": False,
            "provider_action": False,
            "secrets_allowed": False,
            "aggregate_policy": "live-current-aggregate-promoted-to-portable-then-parity",
        },
        "roots": {"live": str(LIVE), "portable": str(PORTABLE.resolve(strict=True))},
        "pre_inventory_sha256": {
            "live": inventory_digest(live),
            "portable": inventory_digest(portable),
        },
        "expected_post_inventory_sha256": {
            "live": inventory_digest(expected_live),
            "portable": inventory_digest(expected_portable),
        },
        "entry_count": len(entries),
        "entries": entries,
    }
    plan_sha = "sha256:" + hashlib.sha256(canonical_json(body)).hexdigest()
    return {**body, "plan_sha256": plan_sha, "plan_id": "memory-exact-" + plan_sha[7:23]}


def write_plan(path: Path) -> dict[str, Any]:
    plan = build_plan()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return plan


def load_plan(path: Path, supplied_digest: str) -> dict[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    body = dict(raw)
    plan_sha = body.pop("plan_sha256", None)
    plan_id = body.pop("plan_id", None)
    expected = "sha256:" + hashlib.sha256(canonical_json(body)).hexdigest()
    if plan_sha != expected or supplied_digest != expected or plan_id != "memory-exact-" + expected[7:23]:
        raise SystemExit(f"plan_digest_mismatch expected={expected}")
    return raw


def validate_entry(entry: dict[str, Any]) -> None:
    relative = _safe_relative(entry["relative_path"])
    source = path_for(entry["source_side"], relative)
    target = path_for(entry["target_side"], relative)
    privacy_check(source, relative)
    if sha256_file(source) != entry["source_sha256"]:
        raise SystemExit(f"source_hash_drift={relative}")
    precondition = entry["target_precondition"]
    if precondition["kind"] == "missing":
        if target.exists():
            raise SystemExit(f"target_should_be_missing={relative}")
    else:
        if not target.is_file() or target.is_symlink():
            raise SystemExit(f"target_missing_or_unsafe={relative}")
        if sha256_file(target) != precondition["sha256"]:
            raise SystemExit(f"target_hash_drift={relative}")


def atomic_copy(source: Path, target: Path, mode: int) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_raw = tempfile.mkstemp(prefix=".paishu-memory-exact.", dir=target.parent)
    temp = Path(temp_raw)
    try:
        with source.open("rb") as reader, os.fdopen(descriptor, "wb") as writer:
            shutil.copyfileobj(reader, writer)
            writer.flush()
            os.fsync(writer.fileno())
        os.chmod(temp, mode)
        os.replace(temp, target)
    finally:
        if temp.exists():
            temp.unlink()


def apply_plan(plan: dict[str, Any]) -> dict[str, Any]:
    for entry in plan["entries"]:
        validate_entry(entry)
    results: list[dict[str, Any]] = []
    for entry in plan["entries"]:
        relative = entry["relative_path"]
        source = path_for(entry["source_side"], relative)
        target = path_for(entry["target_side"], relative)
        atomic_copy(source, target, int(entry["source_mode"]))
        observed = sha256_file(target)
        if observed != entry["source_sha256"]:
            raise SystemExit(f"post_hash_mismatch={relative}")
        results.append(
            {
                "relative_path": relative,
                "kind": entry["kind"],
                "target_side": entry["target_side"],
                "status": "verified",
                "sha256": observed,
            }
        )
    live = inventory(LIVE)
    portable = inventory(PORTABLE)
    post = {
        "live": inventory_digest(live),
        "portable": inventory_digest(portable),
    }
    if post != plan["expected_post_inventory_sha256"]:
        raise SystemExit("post_inventory_digest_mismatch")
    if post["live"] != post["portable"]:
        raise SystemExit("post_memory_parity_not_equal")
    receipt = {
        "schema_version": RECEIPT_SCHEMA,
        "applied_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "plan_id": plan["plan_id"],
        "plan_sha256": plan["plan_sha256"],
        "status": "verified",
        "delete_allowed": False,
        "provider_action": False,
        "entry_count": len(results),
        "post_inventory_sha256": post,
        "results": results,
    }
    RECEIPT_PATH.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return receipt


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write-plan", action="store_true")
    mode.add_argument("--apply", action="store_true")
    parser.add_argument("--plan", default=str(PLAN_PATH))
    parser.add_argument("--plan-digest")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    plan_path = Path(args.plan)
    if args.write_plan:
        plan = write_plan(plan_path)
        print(
            json.dumps(
                {
                    "ok": True,
                    "plan": str(plan_path),
                    "plan_id": plan["plan_id"],
                    "plan_sha256": plan["plan_sha256"],
                    "entry_count": plan["entry_count"],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    if not args.plan_digest:
        raise SystemExit("--plan-digest is required with --apply")
    plan = load_plan(plan_path, args.plan_digest)
    receipt = apply_plan(plan)
    print(
        json.dumps(
            {
                "ok": True,
                "receipt": str(RECEIPT_PATH),
                "plan_id": receipt["plan_id"],
                "plan_sha256": receipt["plan_sha256"],
                "entry_count": receipt["entry_count"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
