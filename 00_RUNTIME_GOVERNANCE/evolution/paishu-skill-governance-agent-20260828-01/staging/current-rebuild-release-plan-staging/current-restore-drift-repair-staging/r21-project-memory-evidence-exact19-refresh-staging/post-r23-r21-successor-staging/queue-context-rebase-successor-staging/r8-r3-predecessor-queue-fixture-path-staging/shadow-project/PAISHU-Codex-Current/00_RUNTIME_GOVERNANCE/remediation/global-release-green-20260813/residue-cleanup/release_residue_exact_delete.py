#!/usr/bin/env python3
"""Exact release-residue deletion helper for the 2026-08-13 release lane.

This helper is intentionally narrow:

- The target universe is exactly the candidates reported by
  scripts/clean_after_delivery.py --include-output-junk --include-runtime-junk.
- Allowed standalone files are .DS_Store, .pyc, and .pyo only.
- Allowed directory targets are __pycache__, .pytest_cache, and .mypy_cache.
- Directory deletion is tree-bound by a canonical no-follow manifest digest.
- Mutation requires an authorization JSON bound to the frozen plan hash.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any


PLAN_SCHEMA = "paishu-global-release/release-residue-exact-delete-plan-v1"
AUTH_SCHEMA = "paishu-global-release/release-residue-exact-delete-authorization-v1"
RECEIPT_SCHEMA = "paishu-global-release/release-residue-exact-delete-receipt-v1"
OPERATION = "release-residue-exact-delete"
SAFE_FILE_NAMES = {".DS_Store"}
SAFE_SUFFIXES = {".pyc", ".pyo"}
SAFE_DIR_NAMES = {"__pycache__", ".pytest_cache", ".mypy_cache"}


class ResidueError(ValueError):
    pass


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def project_root() -> Path:
    return Path(__file__).resolve().parents[4]


def load_cleaner_module(root: Path):
    script = root / "scripts/clean_after_delivery.py"
    spec = importlib.util.spec_from_file_location("paishu_clean_after_delivery", script)
    if spec is None or spec.loader is None:
        raise ResidueError("cannot load clean_after_delivery.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def collect_candidates(root: Path) -> list[Path]:
    module = load_cleaner_module(root)
    candidates = module.collect_targets(include_output_junk=True, include_runtime_junk=True)
    normalized: list[Path] = []
    for path in candidates:
        path = Path(path)
        if not path.is_absolute():
            path = root / path
        try:
            resolved = path.resolve(strict=True)
        except OSError as exc:
            raise ResidueError(f"candidate unavailable: {path}") from exc
        if resolved != path:
            raise ResidueError(f"candidate is not canonical: {path}")
        try:
            path.relative_to(root)
        except ValueError as exc:
            raise ResidueError(f"candidate escapes project root: {path}") from exc
        normalized.append(path)
    return normalized


def stat_row(path: Path) -> dict[str, Any]:
    try:
        info = os.lstat(path)
    except OSError as exc:
        raise ResidueError(f"lstat failed: {path}") from exc
    if stat.S_ISLNK(info.st_mode):
        raise ResidueError(f"symlink candidate is forbidden: {path}")
    return {
        "mode": stat.S_IMODE(info.st_mode),
        "device": info.st_dev,
        "inode": info.st_ino,
        "size": info.st_size,
        "mtime_ns": info.st_mtime_ns,
        "ctime_ns": info.st_ctime_ns,
        "nlink": info.st_nlink,
    }


def ensure_safe_file(path: Path) -> None:
    if path.name not in SAFE_FILE_NAMES and path.suffix not in SAFE_SUFFIXES:
        raise ResidueError(f"standalone file is not allowlisted: {path}")
    info = os.lstat(path)
    if not stat.S_ISREG(info.st_mode):
        raise ResidueError(f"file target is not a regular file: {path}")
    if info.st_nlink != 1:
        raise ResidueError(f"hard-linked file target is forbidden: {path}")


def ensure_safe_dir(path: Path) -> None:
    if path.name not in SAFE_DIR_NAMES:
        raise ResidueError(f"directory target is not allowlisted: {path}")
    info = os.lstat(path)
    if not stat.S_ISDIR(info.st_mode):
        raise ResidueError(f"directory target is not a directory: {path}")


def tree_records(path: Path) -> list[dict[str, Any]]:
    ensure_safe_dir(path)
    records: list[dict[str, Any]] = []

    def visit(current: Path, rel: str) -> None:
        row = stat_row(current)
        info = os.lstat(current)
        if stat.S_ISDIR(info.st_mode):
            kind = "directory"
        elif stat.S_ISREG(info.st_mode):
            kind = "file"
            if info.st_nlink != 1:
                raise ResidueError(f"hard-linked file inside directory target is forbidden: {current}")
        else:
            raise ResidueError(f"special file inside directory target is forbidden: {current}")
        record: dict[str, Any] = {"relative": rel, "kind": kind, **row}
        if kind == "file":
            record["sha256"] = sha256_file(current)
        records.append(record)
        if kind == "directory":
            try:
                children = sorted(os.scandir(current), key=lambda item: item.name)
            except OSError as exc:
                raise ResidueError(f"cannot scan directory target: {current}") from exc
            for child in children:
                child_path = Path(child.path)
                visit(child_path, child.name if rel == "." else f"{rel}/{child.name}")

    visit(path, ".")
    return records


def bind_target(path: Path, root: Path) -> dict[str, Any]:
    rel = path.relative_to(root).as_posix()
    if path.is_file():
        ensure_safe_file(path)
        return {
            "relative_path": rel,
            "kind": "file",
            "file_name": path.name,
            "suffix": path.suffix,
            "stat": stat_row(path),
            "sha256": sha256_file(path),
        }
    if path.is_dir():
        records = tree_records(path)
        return {
            "relative_path": rel,
            "kind": "directory",
            "dir_name": path.name,
            "stat": stat_row(path),
            "tree_entry_count": len(records),
            "tree_digest": sha256_bytes(canonical_json(records).encode("utf-8")),
            "tree_records": records,
        }
    raise ResidueError(f"candidate is neither file nor directory: {path}")


def digest_bindings(bindings: list[dict[str, Any]]) -> str:
    return sha256_bytes(canonical_json(bindings).encode("utf-8"))


def write_new(path: Path, value: Any) -> None:
    if path.exists() or path.is_symlink():
        raise ResidueError(f"output already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    data = canonical_json(value).encode("utf-8")
    descriptor, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def plan(output: Path, receipt: Path) -> dict[str, Any]:
    root = project_root().resolve(strict=True)
    candidates = collect_candidates(root)
    bindings = [bind_target(path, root) for path in candidates]
    bindings.sort(key=lambda row: row["relative_path"])
    rels = [row["relative_path"] for row in bindings]
    if len(rels) != len(set(rels)):
        raise ResidueError("duplicate candidates are forbidden")
    target_digest = digest_bindings(bindings)
    value = {
        "schema_version": PLAN_SCHEMA,
        "operation": OPERATION,
        "project_root": str(root),
        "candidate_source": "scripts/clean_after_delivery.py --include-output-junk --include-runtime-junk",
        "target_count": len(bindings),
        "file_target_count": sum(1 for row in bindings if row["kind"] == "file"),
        "directory_target_count": sum(1 for row in bindings if row["kind"] == "directory"),
        "target_bindings_digest": target_digest,
        "receipt_path": str(receipt),
        "created_at": now_utc(),
        "mutation_authority": False,
        "targets": bindings,
    }
    value["plan_id"] = sha256_bytes(canonical_json({
        "operation": OPERATION,
        "project_root": value["project_root"],
        "target_bindings_digest": target_digest,
        "receipt_path": value["receipt_path"],
    }).encode("utf-8"))
    write_new(output, value)
    return {"status": "PLAN_CREATED", "plan_path": str(output), "plan_id": value["plan_id"], "target_count": len(bindings)}


def validate_plan(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("schema_version") != PLAN_SCHEMA or value.get("operation") != OPERATION:
        raise ResidueError("plan schema mismatch")
    root = Path(value.get("project_root", ""))
    if root != project_root().resolve(strict=True):
        raise ResidueError("project root mismatch")
    targets = value.get("targets")
    if not isinstance(targets, list) or not targets:
        raise ResidueError("plan targets are invalid")
    if value.get("target_count") != len(targets):
        raise ResidueError("target count mismatch")
    if value.get("target_bindings_digest") != digest_bindings(targets):
        raise ResidueError("target bindings digest mismatch")
    return value


def current_bindings_for_plan(value: dict[str, Any]) -> list[dict[str, Any]]:
    root = Path(value["project_root"])
    current = collect_candidates(root)
    current_rels = sorted(path.relative_to(root).as_posix() for path in current)
    planned_rels = sorted(row["relative_path"] for row in value["targets"])
    if current_rels != planned_rels:
        missing = sorted(set(planned_rels) - set(current_rels))
        extra = sorted(set(current_rels) - set(planned_rels))
        raise ResidueError(f"cleanup candidate drift: missing={len(missing)} extra={len(extra)}")
    bindings = [bind_target(path, root) for path in current]
    bindings.sort(key=lambda row: row["relative_path"])
    return bindings


def preview(plan_path: Path) -> dict[str, Any]:
    raw = validate_plan(read_json(plan_path))
    bindings = current_bindings_for_plan(raw)
    if digest_bindings(bindings) != raw["target_bindings_digest"]:
        raise ResidueError("target binding drift")
    return {
        "status": "PREVIEW_ONLY",
        "mutation_performed": False,
        "plan_sha256": sha256_bytes(plan_path.read_bytes()),
        "plan_id": raw["plan_id"],
        "target_count": raw["target_count"],
        "file_target_count": raw["file_target_count"],
        "directory_target_count": raw["directory_target_count"],
        "target_bindings_digest": raw["target_bindings_digest"],
    }


def authorize(plan_path: Path, output: Path, approver: str) -> dict[str, Any]:
    raw = validate_plan(read_json(plan_path))
    plan_sha = sha256_bytes(plan_path.read_bytes())
    value = {
        "schema_version": AUTH_SCHEMA,
        "operation": OPERATION,
        "decision": "approved",
        "action_class": "A2",
        "approver": approver,
        "issued_at": now_utc(),
        "plan_id": raw["plan_id"],
        "plan_sha256": plan_sha,
        "project_root": raw["project_root"],
        "receipt_path": raw["receipt_path"],
        "target_count": raw["target_count"],
        "target_bindings_digest": raw["target_bindings_digest"],
        "expires_on_drift": True,
        "mutation_authority": True,
        "exact_delete_only": True,
        "recursive_directory_delete_only_for_bound_safe_cache_dirs": True,
        "external_side_effect": False,
        "data_leaves_device": False,
    }
    value["idempotency_key"] = sha256_bytes(canonical_json({
        "operation": OPERATION,
        "plan_id": value["plan_id"],
        "plan_sha256": value["plan_sha256"],
        "target_bindings_digest": value["target_bindings_digest"],
    }).encode("utf-8"))
    write_new(output, value)
    return {"status": "AUTHORIZATION_CREATED", "authorization_path": str(output), "plan_sha256": plan_sha}


def validate_authorization(auth: Any, plan_value: dict[str, Any], plan_sha: str) -> dict[str, Any]:
    if not isinstance(auth, dict) or auth.get("schema_version") != AUTH_SCHEMA or auth.get("operation") != OPERATION:
        raise ResidueError("authorization schema mismatch")
    expected = {
        "decision": "approved",
        "action_class": "A2",
        "plan_id": plan_value["plan_id"],
        "plan_sha256": plan_sha,
        "project_root": plan_value["project_root"],
        "receipt_path": plan_value["receipt_path"],
        "target_count": plan_value["target_count"],
        "target_bindings_digest": plan_value["target_bindings_digest"],
        "expires_on_drift": True,
        "mutation_authority": True,
        "exact_delete_only": True,
        "recursive_directory_delete_only_for_bound_safe_cache_dirs": True,
        "external_side_effect": False,
        "data_leaves_device": False,
    }
    for key, item in expected.items():
        if auth.get(key) != item:
            raise ResidueError(f"authorization binding mismatch: {key}")
    if not isinstance(auth.get("approver"), str) or not auth["approver"]:
        raise ResidueError("authorization approver is missing")
    if not isinstance(auth.get("idempotency_key"), str) or len(auth["idempotency_key"]) != 64:
        raise ResidueError("authorization idempotency key is invalid")
    return auth


def target_path(root: Path, relative: str) -> Path:
    path = root / relative
    resolved = path.resolve(strict=True)
    if resolved != path:
        raise ResidueError(f"target path drift or symlink: {path}")
    return path


def delete_tree(path: Path) -> list[str]:
    records = tree_records(path)
    deleted: list[str] = []

    def depth(relative: str) -> int:
        return 0 if relative == "." else relative.count("/") + 1

    for record in sorted(records, key=lambda row: depth(row["relative"]), reverse=True):
        current = path if record["relative"] == "." else path / record["relative"]
        if record["kind"] == "file":
            ensure_safe_file(current) if current.name in SAFE_FILE_NAMES or current.suffix in SAFE_SUFFIXES else None
            os.unlink(current)
            deleted.append(str(current))
    for record in sorted((row for row in records if row["kind"] == "directory"), key=lambda row: depth(row["relative"]), reverse=True):
        current = path if record["relative"] == "." else path / record["relative"]
        os.rmdir(current)
        deleted.append(str(current))
    return deleted


def apply(plan_path: Path, authorization_path: Path) -> dict[str, Any]:
    plan_value = validate_plan(read_json(plan_path))
    plan_sha = sha256_bytes(plan_path.read_bytes())
    auth = validate_authorization(read_json(authorization_path), plan_value, plan_sha)
    receipt = Path(plan_value["receipt_path"])
    if receipt.exists() or receipt.is_symlink():
        raise ResidueError(f"receipt already exists: {receipt}")
    bindings = current_bindings_for_plan(plan_value)
    if digest_bindings(bindings) != plan_value["target_bindings_digest"]:
        raise ResidueError("target binding drift")

    root = Path(plan_value["project_root"])
    dir_targets = [row for row in bindings if row["kind"] == "directory"]
    file_targets = [row for row in bindings if row["kind"] == "file"]
    dir_rels = {row["relative_path"] for row in dir_targets}
    covered_by_dir: set[str] = set()
    deleted_paths: list[str] = []

    # Delete whole safe cache directories first, but only after their exact
    # tree manifests were validated above.
    for row in sorted(dir_targets, key=lambda item: item["relative_path"].count("/"), reverse=True):
        rel = row["relative_path"]
        if any(rel.startswith(parent + "/") for parent in dir_rels if parent != rel):
            continue
        path = target_path(root, rel)
        records = tree_records(path)
        if sha256_bytes(canonical_json(records).encode("utf-8")) != row["tree_digest"]:
            raise ResidueError(f"directory target tree drift: {rel}")
        for record in records:
            if record["relative"] == ".":
                covered_by_dir.add(rel)
            else:
                covered_by_dir.add(f"{rel}/{record['relative']}")
        deleted_paths.extend(delete_tree(path))

    for row in file_targets:
        rel = row["relative_path"]
        if any(rel == covered or rel.startswith(covered + "/") for covered in dir_rels):
            continue
        path = target_path(root, rel)
        ensure_safe_file(path)
        current = bind_target(path, root)
        if current != row:
            raise ResidueError(f"file target drift: {rel}")
        os.unlink(path)
        deleted_paths.append(str(path))

    remaining = collect_candidates(root)
    receipt_value = {
        "schema_version": RECEIPT_SCHEMA,
        "operation": OPERATION,
        "status": "COMPLETE" if not remaining else "PARTIAL",
        "mutation_performed": True,
        "plan_id": plan_value["plan_id"],
        "plan_sha256": plan_sha,
        "authorization_sha256": sha256_bytes(authorization_path.read_bytes()),
        "idempotency_key": auth["idempotency_key"],
        "target_count": plan_value["target_count"],
        "deleted_path_count": len(deleted_paths),
        "remaining_cleanup_targets": len(remaining),
        "target_bindings_digest": plan_value["target_bindings_digest"],
        "completed_at": now_utc(),
    }
    write_new(receipt, receipt_value)
    return {
        "status": receipt_value["status"],
        "mutation_performed": True,
        "target_count": plan_value["target_count"],
        "deleted_path_count": len(deleted_paths),
        "remaining_cleanup_targets": len(remaining),
        "receipt_path": str(receipt),
    }


def post_check() -> dict[str, Any]:
    root = project_root().resolve(strict=True)
    remaining = collect_candidates(root)
    return {
        "status": "PASS" if not remaining else "FAIL",
        "cleanup_targets": len(remaining),
        "remaining": [path.relative_to(root).as_posix() for path in remaining[:50]],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p_plan = sub.add_parser("plan")
    p_plan.add_argument("--output", required=True)
    p_plan.add_argument("--receipt", required=True)
    p_preview = sub.add_parser("preview")
    p_preview.add_argument("--plan", required=True)
    p_auth = sub.add_parser("authorize")
    p_auth.add_argument("--plan", required=True)
    p_auth.add_argument("--output", required=True)
    p_auth.add_argument("--approver", required=True)
    p_apply = sub.add_parser("apply")
    p_apply.add_argument("--plan", required=True)
    p_apply.add_argument("--authorization", required=True)
    sub.add_parser("post-check")
    args = parser.parse_args(argv)
    try:
        if args.command == "plan":
            result = plan(Path(args.output), Path(args.receipt))
        elif args.command == "preview":
            result = preview(Path(args.plan))
        elif args.command == "authorize":
            result = authorize(Path(args.plan), Path(args.output), args.approver)
        elif args.command == "apply":
            result = apply(Path(args.plan), Path(args.authorization))
        else:
            result = post_check()
    except Exception as exc:
        print(f"release-residue-exact-delete: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result.get("status") not in {"FAIL", "PARTIAL"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
