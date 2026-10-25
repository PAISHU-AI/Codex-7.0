#!/usr/bin/env python3
"""Apply the frozen G08 lossless memory candidate to Canonical Portable.

This is a bounded A3 executor for the current remediation directory. It never
writes Live memory, never deletes targets, and only writes the exact Portable
targets listed in the candidate manifest and authorization file.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import stat
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


MANIFEST_SCHEMA = "paishu-ceo-agent/g08-lossless-union-candidate-v1"
AUTH_SCHEMA = "paishu-ceo/host-a3-lossless-memory-candidate-authorization-v1"
RESULT_SCHEMA = "paishu-ceo/host-a3-lossless-memory-candidate-result-v1"


class ApplyError(RuntimeError):
    pass


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ApplyError(f"cannot load JSON: {path}") from exc
    if not isinstance(value, dict):
        raise ApplyError("JSON root must be an object")
    return value


def load_union(path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if resolved.is_symlink() or not resolved.is_file():
        raise ApplyError("durable memory union module must be a regular file")
    spec = importlib.util.spec_from_file_location("paishu_motion_kimi_union", resolved)
    if spec is None or spec.loader is None:
        raise ApplyError("cannot load durable memory union module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def ensure_root(path: Path, label: str) -> Path:
    resolved = path.resolve(strict=True)
    if not path.is_absolute() or path.is_symlink() or not resolved.is_dir() or resolved.is_symlink():
        raise ApplyError(f"{label} must be an absolute non-symlink directory")
    return resolved


def file_mode(path: Path) -> int:
    return stat.S_IMODE(path.stat(follow_symlinks=False).st_mode)


def mode_or_none(path: Path) -> int | None:
    return file_mode(path) if path.exists() else None


def hash_or_missing(path: Path) -> str:
    return sha256_file(path) if path.exists() else "missing"


def verify_authorization(
    authorization: dict[str, Any],
    *,
    manifest_sha256: str,
    target_realpaths: list[str],
    current_pre_hashes: dict[str, str],
) -> None:
    if authorization.get("schema_version") != AUTH_SCHEMA:
        raise ApplyError("authorization schema mismatch")
    expected = {
        "schema_version",
        "approved",
        "action_class",
        "manifest_sha256",
        "target_realpaths",
        "current_pre_hashes",
        "delete_allowed",
        "live_write_allowed",
        "current_rebuild_allowed",
        "rationale",
    }
    if set(authorization) != expected:
        raise ApplyError("authorization field set mismatch")
    if (
        authorization.get("approved") is not True
        or authorization.get("action_class") != "A3"
        or authorization.get("manifest_sha256") != manifest_sha256
        or authorization.get("target_realpaths") != target_realpaths
        or authorization.get("current_pre_hashes") != current_pre_hashes
        or authorization.get("delete_allowed") is not False
        or authorization.get("live_write_allowed") is not False
        or authorization.get("current_rebuild_allowed") is not False
    ):
        raise ApplyError("authorization is not bound to the frozen A3 candidate")


def build_entries(manifest: dict[str, Any], portable_root: Path, union: Any) -> list[dict[str, Any]]:
    if manifest.get("schema_version") != MANIFEST_SCHEMA:
        raise ApplyError("candidate manifest schema mismatch")
    if (
        manifest.get("mutation_authority") is not False
        or manifest.get("runtime_mutation_performed") is not False
        or manifest.get("live_or_portable_runtime_written") is not False
        or manifest.get("delete_allowed") is not False
    ):
        raise ApplyError("candidate manifest is not a no-authority staging artifact")
    candidate_root = ensure_root(Path(manifest.get("target_root", "")), "candidate target root")
    if candidate_root.is_relative_to(portable_root):
        raise ApplyError("candidate root must not live inside Portable memory")
    rows = manifest.get("entries")
    if not isinstance(rows, list) or len(rows) != manifest.get("entry_count") or not rows:
        raise ApplyError("candidate entries are unavailable")

    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ApplyError("candidate entry is invalid")
        relative = row.get("relative_path")
        if not isinstance(relative, str):
            raise ApplyError("candidate relative path is invalid")
        union._safe_relative(relative)
        target = (portable_root / relative).resolve(strict=False)
        source = candidate_root / relative
        expected_target = row.get("candidate_target_realpath")
        if str(target) != expected_target or str(target) in seen:
            raise ApplyError("candidate target binding mismatch")
        seen.add(str(target))
        if not str(target).startswith(str(portable_root) + os.sep):
            raise ApplyError("candidate target escapes Portable memory root")
        if source.is_symlink() or not source.is_file():
            raise ApplyError(f"candidate source is unavailable: {relative}")
        if not target.parent.is_dir() or target.parent.is_symlink():
            raise ApplyError(f"target parent is unavailable: {relative}")
        expected_sha = row.get("candidate_sha256")
        if sha256_file(source) != expected_sha:
            raise ApplyError(f"candidate source hash drift: {relative}")
        content_class = row.get("content_class")
        union._privacy_check(source, relative, content_class)
        before = row.get("source_hashes", {}).get("portable")
        if not isinstance(before, dict) or before.get("kind") not in {"file", "absent"}:
            raise ApplyError(f"portable precondition missing: {relative}")
        if before["kind"] == "absent":
            expected_pre = "missing"
            if target.exists() or target.is_symlink():
                raise ApplyError(f"target expected absent: {relative}")
        else:
            expected_pre = before.get("sha256")
            if target.is_symlink() or not target.is_file() or sha256_file(target) != expected_pre:
                raise ApplyError(f"target prehash drift: {relative}")
            if before.get("mode") != file_mode(target):
                raise ApplyError(f"target mode drift: {relative}")
        entries.append(
            {
                "relative_path": relative,
                "classification": row.get("classification"),
                "source": source,
                "target": target,
                "target_realpath": str(target),
                "pre_sha256": expected_pre,
                "candidate_sha256": expected_sha,
                "candidate_mode": file_mode(source),
                "pre_mode": mode_or_none(target),
            }
        )
    return entries


def atomic_apply(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    receipts: list[dict[str, Any]] = []
    backups: list[tuple[Path, bytes | None, int | None]] = []
    staged: list[tuple[Path, Path, dict[str, Any]]] = []
    try:
        for row in entries:
            target = row["target"]
            source = row["source"]
            backups.append(
                (
                    target,
                    target.read_bytes() if target.exists() else None,
                    file_mode(target) if target.exists() else None,
                )
            )
            fd, raw_temp = tempfile.mkstemp(prefix=".paishu-a3-memory.", dir=target.parent)
            temp_path = Path(raw_temp)
            with source.open("rb") as reader, os.fdopen(fd, "wb") as writer:
                shutil.copyfileobj(reader, writer)
                writer.flush()
                os.fsync(writer.fileno())
            os.chmod(temp_path, row["candidate_mode"])
            staged.append((temp_path, target, row))
        for temp_path, target, row in staged:
            if row["pre_sha256"] == "missing":
                if target.exists() or target.is_symlink():
                    raise ApplyError(f"target appeared before replace: {row['relative_path']}")
            elif target.is_symlink() or not target.is_file() or sha256_file(target) != row["pre_sha256"]:
                raise ApplyError(f"target drifted before replace: {row['relative_path']}")
            os.replace(temp_path, target)
            post = sha256_file(target)
            if post != row["candidate_sha256"]:
                raise ApplyError(f"post hash mismatch: {row['relative_path']}")
            receipts.append(
                {
                    "relative_path": row["relative_path"],
                    "target_realpath": row["target_realpath"],
                    "pre_sha256": row["pre_sha256"],
                    "post_sha256": post,
                    "post_mode": file_mode(target),
                }
            )
        return receipts
    except Exception:
        for temp_path, _, _ in staged:
            temp_path.unlink(missing_ok=True)
        for target, payload, mode in reversed(backups):
            if payload is None:
                if target.exists() and target.is_file() and not target.is_symlink():
                    target.unlink()
            else:
                fd, raw_temp = tempfile.mkstemp(prefix=".paishu-a3-rollback.", dir=target.parent)
                temp_path = Path(raw_temp)
                with os.fdopen(fd, "wb") as writer:
                    writer.write(payload)
                    writer.flush()
                    os.fsync(writer.fileno())
                os.chmod(temp_path, int(mode))
                os.replace(temp_path, target)
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--portable-root", type=Path, required=True)
    parser.add_argument("--union-script", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)

    portable_root = ensure_root(args.portable_root, "portable root")
    union = load_union(args.union_script)
    manifest = load_json(args.manifest.resolve(strict=True))
    manifest_sha = sha256_file(args.manifest.resolve(strict=True))
    entries = build_entries(manifest, portable_root, union)
    target_realpaths = sorted(row["target_realpath"] for row in entries)
    current_pre_hashes = {row["target_realpath"]: hash_or_missing(row["target"]) for row in entries}
    authorization = load_json(args.authorization.resolve(strict=True))
    verify_authorization(
        authorization,
        manifest_sha256=manifest_sha,
        target_realpaths=target_realpaths,
        current_pre_hashes=current_pre_hashes,
    )

    mutation_performed = False
    target_receipts: list[dict[str, Any]] = []
    if args.apply:
        target_receipts = atomic_apply(entries)
        mutation_performed = True

    result_body = {
        "schema_version": RESULT_SCHEMA,
        "action_class": "A3",
        "manifest_sha256": manifest_sha,
        "authorization_sha256": sha256_file(args.authorization.resolve(strict=True)),
        "target_count": len(entries),
        "mutation_performed": mutation_performed,
        "live_write_performed": False,
        "delete_performed": False,
        "current_rebuild_performed": False,
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "target_receipts": target_receipts
        if args.apply
        else [
            {
                "relative_path": row["relative_path"],
                "target_realpath": row["target_realpath"],
                "pre_sha256": row["pre_sha256"],
                "candidate_sha256": row["candidate_sha256"],
            }
            for row in entries
        ],
    }
    result = {**result_body, "result_sha256": sha256_bytes(canonical_json(result_body))}
    if args.receipt.exists() or args.receipt.is_symlink() or not args.receipt.parent.is_dir():
        raise ApplyError("receipt output must be a new file under an existing directory")
    fd, raw_temp = tempfile.mkstemp(prefix=f".{args.receipt.name}.", dir=args.receipt.parent)
    temp_path = Path(raw_temp)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(canonical_json(result))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, args.receipt)
        os.chmod(args.receipt, 0o600)
    finally:
        temp_path.unlink(missing_ok=True)
    print(json.dumps({"ok": True, "target_count": len(entries), "mutation_performed": mutation_performed, "result_sha256": result["result_sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ApplyError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
