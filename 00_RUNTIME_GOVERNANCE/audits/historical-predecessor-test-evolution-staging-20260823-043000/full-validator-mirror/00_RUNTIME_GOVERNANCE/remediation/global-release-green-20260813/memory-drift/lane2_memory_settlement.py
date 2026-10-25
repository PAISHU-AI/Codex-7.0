#!/usr/bin/env python3
"""Lane 2 durable-memory settlement helper.

Default mode is dry-run.  The helper consumes the metadata-only inventory created
by durable_memory_successor_plan.py scan, verifies every source/target pre-hash,
performs a small high-confidence secret scan, and copies only exact inventory
records.  It never deletes files and never emits memory bodies.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any


INVENTORY_SCHEMA = "paishu-ceo-agent/durable-memory-successor-inventory-v1"
PLAN_SCHEMA = "paishu-global-release/lane2-memory-settlement-plan-v3"
RESULT_SCHEMA = "paishu-global-release/lane2-memory-settlement-result-v3"
KINDS = {"live_only", "portable_only", "same_path_conflict"}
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
SAFE_SUFFIXES = {".md"}
SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(
        rb"(?i)(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)"
        rb"\s*[:=]\s*['\"]?[A-Za-z0-9_./+\-=]{16,}"
    ),
    re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(rb"\bgh[opusr]_[A-Za-z0-9]{20,}\b"),
)
MAX_BYTES = 2 * 1024 * 1024


class SettlementError(RuntimeError):
    pass


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return "sha256:" + digest.hexdigest()


def safe_root(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise SettlementError(f"{label} must be absolute")
    resolved = path.resolve(strict=True)
    if resolved != path or not path.is_dir() or path.is_symlink():
        raise SettlementError(f"{label} must be a canonical non-symlink directory")
    return path


def safe_relative(value: str) -> str:
    pure = PurePosixPath(value)
    if (
        not value
        or pure.is_absolute()
        or value != pure.as_posix()
        or any(part in {"", ".", ".."} for part in pure.parts)
    ):
        raise SettlementError(f"unsafe relative path: {value!r}")
    folded = {part.casefold() for part in pure.parts}
    if ".git" in folded or folded & DENIED_PARTS:
        raise SettlementError(f"privacy-denied path: {value}")
    if pure.suffix.casefold() not in SAFE_SUFFIXES:
        raise SettlementError(f"unsupported memory suffix: {value}")
    return value


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise SettlementError(f"cannot load JSON: {path}") from exc


def validate_side(side: dict[str, Any], label: str) -> None:
    if set(side) != {"presence", "sha256", "mode", "size"}:
        raise SettlementError(f"{label} field set mismatch")
    if side["presence"] == "missing":
        if side["sha256"] is not None or side["mode"] is not None or side["size"] is not None:
            raise SettlementError(f"{label} missing state mismatch")
        return
    if side["presence"] != "present":
        raise SettlementError(f"{label} invalid presence")
    if not isinstance(side["sha256"], str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", side["sha256"]):
        raise SettlementError(f"{label} invalid sha256")
    if not isinstance(side["mode"], str) or not re.fullmatch(r"0[0-7]{3}", side["mode"]):
        raise SettlementError(f"{label} invalid mode")
    if not isinstance(side["size"], int) or side["size"] < 0:
        raise SettlementError(f"{label} invalid size")


def load_inventory(path: Path) -> dict[str, Any]:
    data = load_json(path)
    required = {
        "schema_version",
        "portable_root",
        "live_root",
        "portable_count",
        "live_count",
        "portable_digest",
        "live_digest",
        "difference_count",
        "class_totals",
        "protected_count",
        "records",
    }
    if not isinstance(data, dict) or set(data) != required or data["schema_version"] != INVENTORY_SCHEMA:
        raise SettlementError("inventory schema mismatch")
    if set(data["class_totals"]) != KINDS:
        raise SettlementError("inventory class totals mismatch")
    previous = ""
    actual = {kind: 0 for kind in KINDS}
    for index, row in enumerate(data["records"]):
        if not isinstance(row, dict) or set(row) != {"relative_path", "kind", "portable", "live"}:
            raise SettlementError(f"inventory record {index} field set mismatch")
        relative = safe_relative(row["relative_path"])
        if relative <= previous:
            raise SettlementError("inventory records must be sorted and unique")
        previous = relative
        if row["kind"] not in KINDS:
            raise SettlementError(f"invalid kind for {relative}")
        validate_side(row["portable"], f"{relative}.portable")
        validate_side(row["live"], f"{relative}.live")
        actual[row["kind"]] += 1
    if data["difference_count"] != len(data["records"]) or data["class_totals"] != actual:
        raise SettlementError("inventory count mismatch")
    return data


def privacy_check(path: Path, expected_sha: str, expected_size: int) -> None:
    if not path.is_file() or path.is_symlink():
        raise SettlementError(f"source is not a regular file: {path}")
    info = path.stat(follow_symlinks=False)
    if info.st_size != expected_size or info.st_size > MAX_BYTES:
        raise SettlementError(f"source size drift or limit exceeded: {path}")
    payload = path.read_bytes()
    if sha256_bytes(payload) != expected_sha:
        raise SettlementError(f"source hash drift: {path}")
    payload.decode("utf-8")
    if any(pattern.search(payload) for pattern in SECRET_PATTERNS):
        raise SettlementError(f"secret-pattern rejected: {path}")


def build_plan(inventory: dict[str, Any], include_kinds: set[str]) -> dict[str, Any]:
    portable_root = safe_root(inventory["portable_root"], "portable_root")
    live_root = safe_root(inventory["live_root"], "live_root")
    if portable_root == live_root:
        raise SettlementError("roots must be distinct")
    entries: list[dict[str, Any]] = []
    for row in inventory["records"]:
        relative = safe_relative(row["relative_path"])
        kind = row["kind"]
        if kind not in include_kinds:
            continue
        if kind == "live_only":
            source_side, target_side, operation, rationale = (
                "live",
                "portable",
                "atomic-copy-no-delete",
                "promote_live_only_candidate_into_portable_to_preserve_unique_memory",
            )
        elif kind == "portable_only":
            source_side, target_side, operation, rationale = (
                "portable",
                "live",
                "atomic-copy-no-delete",
                "mirror_portable_only_authority_into_live",
            )
        else:
            source_side, target_side, operation, rationale = (
                "live",
                "portable",
                "atomic-overwrite-no-delete",
                "live_active_runtime_conflict_variant_selected_after_no_secret_scan",
            )
        source_meta = row[source_side]
        target_meta = row[target_side]
        if source_meta["presence"] != "present":
            raise SettlementError(f"source missing for {relative}")
        source_root = live_root if source_side == "live" else portable_root
        target_root = live_root if target_side == "live" else portable_root
        source = source_root / relative
        target = target_root / relative
        privacy_check(source, source_meta["sha256"], source_meta["size"])
        if not target.parent.is_dir() or target.parent.is_symlink():
            raise SettlementError(f"target parent unavailable: {relative}")
        if target_meta["presence"] == "missing":
            target_precondition = {"kind": "absent"}
            if target.exists():
                raise SettlementError(f"target expected absent: {relative}")
        else:
            target_precondition = {
                "kind": "file",
                "sha256": target_meta["sha256"],
                "mode": target_meta["mode"],
                "size": target_meta["size"],
            }
            if not target.is_file() or target.is_symlink():
                raise SettlementError(f"target is unsafe: {relative}")
            if sha256_file(target) != target_meta["sha256"]:
                raise SettlementError(f"target prehash drift: {relative}")
        entries.append(
            {
                "relative_path": relative,
                "kind": kind,
                "operation": operation,
                "source_side": source_side,
                "target_side": target_side,
                "source_sha256": source_meta["sha256"],
                "source_mode": source_meta["mode"],
                "source_size": source_meta["size"],
                "target_precondition": target_precondition,
                "rationale": rationale,
            }
        )
    body = {
        "schema_version": PLAN_SCHEMA,
        "operation": "PLAN",
        "portable_root": str(portable_root),
        "live_root": str(live_root),
        "inventory_sha256": sha256_file(Path(args.inventory).resolve(strict=True)),
        "inventory_snapshot": {
            "portable_count": inventory["portable_count"],
            "live_count": inventory["live_count"],
            "difference_count": inventory["difference_count"],
            "class_totals": inventory["class_totals"],
            "protected_count": inventory["protected_count"],
        },
        "entry_count": len(entries),
        "selected_class_totals": {kind: sum(1 for row in entries if row["kind"] == kind) for kind in sorted(include_kinds)},
        "excluded_class_totals": {
            kind: inventory["class_totals"][kind] - sum(1 for row in entries if row["kind"] == kind)
            for kind in sorted(KINDS)
        },
        "entries": entries,
        "mutation_contract": {
            "mutation_authority": "none_in_plan_or_dry_run; apply_requires_user_A2_and_host_platform_permission",
            "authorized_action": "exact_lane2_memory_settlement_only",
            "path_scope": [
                "portable-runtime/.codex/memories",
                "$HOME/.codex/memories",
            ],
            "delete_allowed": False,
            "provider_action_allowed": False,
            "queue_mutation_allowed": False,
            "current_rebuild_allowed": False,
            "live_runtime_script_execution_allowed": False,
            "portable_and_live_memory_writes_allowed_only_with_apply": True,
            "memory_bodies_emitted": False,
            "same_path_conflict_handling": (
                "included_only_with_separate_reviewed_successor_merge_plan"
                if "same_path_conflict" in include_kinds
                else "excluded_requires_separate_reviewed_successor_merge_plan"
            ),
            "conflict_overwrite_disclosed": "same_path_conflict" in include_kinds,
        },
    }
    plan_sha = sha256_bytes(canonical_json(body))
    return {**body, "plan_sha256": plan_sha, "plan_id": "lane2-memory-" + plan_sha[7:23]}


def validate_target_precondition(target: Path, precondition: dict[str, Any]) -> None:
    if precondition["kind"] == "absent":
        if target.exists() or target.is_symlink():
            raise SettlementError(f"target expected absent: {target}")
        return
    if precondition["kind"] != "file":
        raise SettlementError("invalid target precondition")
    if not target.is_file() or target.is_symlink():
        raise SettlementError(f"target expected regular file: {target}")
    if sha256_file(target) != precondition["sha256"]:
        raise SettlementError(f"target prehash drift: {target}")
    if target.stat(follow_symlinks=False).st_size != precondition["size"]:
        raise SettlementError(f"target size drift: {target}")


def atomic_copy(source: Path, target: Path, mode: str) -> None:
    fd, raw_temp = tempfile.mkstemp(prefix=".paishu-lane2-memory.", dir=target.parent)
    temp = Path(raw_temp)
    try:
        with source.open("rb") as reader, os.fdopen(fd, "wb") as writer:
            for block in iter(lambda: reader.read(1024 * 1024), b""):
                writer.write(block)
            writer.flush()
            os.fsync(writer.fileno())
        os.chmod(temp, int(mode, 8))
        os.replace(temp, target)
    finally:
        if temp.exists():
            temp.unlink()


def apply_plan(plan: dict[str, Any]) -> list[dict[str, Any]]:
    roots = {"portable": Path(plan["portable_root"]), "live": Path(plan["live_root"])}
    results: list[dict[str, Any]] = []
    for row in plan["entries"]:
        relative = safe_relative(row["relative_path"])
        source = roots[row["source_side"]] / relative
        target = roots[row["target_side"]] / relative
        privacy_check(source, row["source_sha256"], row["source_size"])
        validate_target_precondition(target, row["target_precondition"])
        atomic_copy(source, target, row["source_mode"])
        post_hash = sha256_file(target)
        if post_hash != row["source_sha256"]:
            raise SettlementError(f"post-copy hash mismatch: {relative}")
        results.append(
            {
                "relative_path": relative,
                "operation": row["operation"],
                "target_side": row["target_side"],
                "post_sha256": post_hash,
            }
        )
    return results


def write_json_exclusive(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    try:
        fd = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise SettlementError(f"refusing to overwrite output: {path}") from exc
    with os.fdopen(fd, "wb") as handle:
        handle.write(canonical_json(payload))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--plan-output")
    parser.add_argument("--result-output")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument(
        "--include-kind",
        choices=sorted(KINDS),
        action="append",
        help="Inventory kind to include. Defaults to all kinds when omitted.",
    )
    return parser.parse_args()


args = parse_args()


def main() -> int:
    inventory_path = Path(args.inventory).resolve(strict=True)
    inventory = load_inventory(inventory_path)
    include_kinds = set(args.include_kind) if args.include_kind else set(KINDS)
    plan = build_plan(inventory, include_kinds)
    if args.plan_output:
        write_json_exclusive(Path(args.plan_output), plan)
    result: dict[str, Any] = {
        "schema_version": RESULT_SCHEMA,
        "operation": "apply" if args.apply else "dry-run",
        "plan_id": plan["plan_id"],
        "plan_sha256": plan["plan_sha256"],
        "entry_count": len(plan["entries"]),
        "selected_class_totals": plan["selected_class_totals"],
        "excluded_class_totals": plan["excluded_class_totals"],
        "mutation_performed": False,
        "memory_bodies_emitted": False,
    }
    if args.apply:
        result["applied"] = apply_plan(plan)
        result["mutation_performed"] = True
    if args.result_output:
        write_json_exclusive(Path(args.result_output), result)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (SettlementError, UnicodeDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, sort_keys=True), file=os.sys.stderr)
        raise SystemExit(2)
