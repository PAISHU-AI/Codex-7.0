#!/usr/bin/env python3
"""A3-only, no-overwrite promotion of the exact frozen Live memory findings."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path, PurePosixPath

SCHEMA = "paishu-ceo-agent/live-to-portable-memory-promotion-v1"
MAX_BYTES = 2 * 1024 * 1024
SAFE_CLASSES = {"durable-project-governance", "durable-runtime-governance", "redacted-rollout-summary", "redacted-user-preference"}
DENIED_PARTS = {".env", "auth", "browser-profile", "cookie", "cookies", "credential", "credentials", "id_rsa", "keychain", "oauth", "private-key", "secret", "secrets", "session", "sessions", "token", "tokens"}
SECRET_PATTERNS = (re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), re.compile(rb"(?i)(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)\s*[:=]\s*['\"]?[A-Za-z0-9_./+\-=]{16,}"), re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"), re.compile(rb"\bgh[opusr]_[A-Za-z0-9]{20,}\b"))
TARGET_PARENT_DIRECTORY_FIELD = "target_parent_directory"
TARGET_PARENT_DIRECTORY_MODE = 0o755
GLOB_CHARACTERS = frozenset("*?[]{}")

class PromotionError(RuntimeError): pass

def load_json(path: Path) -> dict:
    try: return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc: raise PromotionError("cannot load required JSON") from exc

def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""): value.update(chunk)
    return value.hexdigest()

def safe_root(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute() or not path.is_dir() or path.is_symlink(): raise PromotionError(f"{label} is not an existing non-symlink directory")
    return path.resolve(strict=True)

def safe_relative(value: object) -> str:
    if not isinstance(value, str): raise PromotionError("relative path is invalid")
    pure = PurePosixPath(value)
    if not value or pure.is_absolute() or value != pure.as_posix() or any(part in {"", ".", ".."} for part in pure.parts) or any(character in GLOB_CHARACTERS for character in value): raise PromotionError("unsafe relative path")
    parts = {part.casefold() for part in pure.parts}
    if pure.suffix.casefold() != ".md" or ".git" in parts or parts & DENIED_PARTS: raise PromotionError("privacy-denied path")
    return value

def safe_directory_relative(value: object) -> str:
    if not isinstance(value, str): raise PromotionError("target parent directory is invalid")
    pure = PurePosixPath(value)
    if not value or pure.is_absolute() or value != pure.as_posix() or any(part in {"", ".", ".."} for part in pure.parts) or any(character in GLOB_CHARACTERS for character in value): raise PromotionError("target parent directory is invalid")
    if ".git" in {part.casefold() for part in pure.parts}: raise PromotionError("target parent directory is invalid")
    return value

def existing_non_symlink_directory(root: Path, directory: Path, label: str) -> None:
    try: relative = directory.relative_to(root)
    except ValueError as exc: raise PromotionError(f"{label} escapes target root") from exc
    current = root
    for part in relative.parts:
        current /= part
        if current.is_symlink() or not current.is_dir(): raise PromotionError(f"{label} is not an existing non-symlink directory")

def planned_target_parent(manifest: dict, portable: Path, targets: list[Path]) -> Path | None:
    value = manifest.get(TARGET_PARENT_DIRECTORY_FIELD)
    missing_parents = {target.parent for target in targets if not target.parent.exists()}
    if value is None:
        if missing_parents: raise PromotionError("target parent must remain an existing non-symlink directory")
        return None
    relative = safe_directory_relative(value)
    parent = portable / relative
    if parent.is_symlink() or parent.exists(): raise PromotionError("target parent directory must remain missing")
    existing_non_symlink_directory(portable, parent.parent, "target parent directory parent")
    if missing_parents != {parent}: raise PromotionError("target parent directory is not the single exact missing target parent")
    return parent

def privacy_check(source: Path, row: dict) -> None:
    if row.get("content_class") not in SAFE_CLASSES: raise PromotionError("unapproved content class")
    safe_relative(row.get("relative_path"))
    if not source.is_file() or source.is_symlink() or source.stat().st_size > MAX_BYTES: raise PromotionError("source is not an eligible regular file")
    payload = source.read_bytes()
    try: payload.decode("utf-8")
    except UnicodeDecodeError as exc: raise PromotionError("source is not UTF-8") from exc
    if any(pattern.search(payload) for pattern in SECRET_PATTERNS): raise PromotionError("privacy scan rejected source")

def preflight(manifest: dict, queue: dict, *, apply: bool) -> list[tuple[Path, Path, dict]]:
    required = {"schema_version", "queue_id", "catalog_sha256", "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest", "task_id", "slice_id", "source_root", "target_root", "targets"}
    if manifest.get("schema_version") != SCHEMA or not required <= set(manifest): raise PromotionError("manifest schema mismatch")
    if not isinstance(manifest["targets"], list) or not manifest["targets"]: raise PromotionError("at least one frozen target is required")
    for key in ("queue_id", "catalog_sha256", "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest"):
        if queue.get(key) != manifest[key]: raise PromotionError(f"queue {key} drift")
    task = (queue.get("tasks") or {}).get(manifest["task_id"])
    expected = "RUNNING" if apply else "READY"
    if not isinstance(task, dict) or task.get("status") != expected or not isinstance(task.get("approval"), dict): raise PromotionError("A3 task is not approved for this operation")
    if apply and not isinstance(task.get("lease"), dict): raise PromotionError("A3 task is not Queue-claimed")
    slices = [item for item in queue.get("phase_slice_bindings", []) if item.get("slice_id") == manifest["slice_id"] and item.get("phase") == "A3"]
    if len(slices) != 1: raise PromotionError("A3 slice binding is unavailable")
    live, portable = safe_root(manifest["source_root"], "live root"), safe_root(manifest["target_root"], "portable root")
    frozen, frozen_targets = slices[0].get("current_pre_hashes"), slices[0].get("target_realpaths")
    if not isinstance(frozen, dict) or not isinstance(frozen_targets, list) or not frozen_targets: raise PromotionError("A3 frozen targets are unavailable")
    if any(not isinstance(target, str) for target in frozen_targets) or len(frozen_targets) != len(set(frozen_targets)):
        raise PromotionError("A3 frozen targets are invalid")
    rows, target_paths, targets = [], set(), []
    for row in manifest["targets"]:
        if not isinstance(row, dict): raise PromotionError("target row is invalid")
        relative = safe_relative(row.get("relative_path")); source, target = live / relative, portable / relative
        target_text = str(target)
        if target_text in target_paths or frozen.get(target_text) != "missing": raise PromotionError("target pre-hash is not frozen as missing")
        target_paths.add(target_text)
        if target.exists() or target.is_symlink(): raise PromotionError("target must remain absent")
        privacy_check(source, row)
        if row.get("source_sha256") != digest(source): raise PromotionError("source hash drift")
        rows.append((source, target, row)); targets.append(target)
    if target_paths != set(frozen_targets): raise PromotionError("manifest targets do not exactly match the A3 slice")
    created_parent = planned_target_parent(manifest, portable, targets)
    for target in targets:
        if target.parent == created_parent: continue
        existing_non_symlink_directory(portable, target.parent, "target parent")
    return rows

def create_target_parent(parent: Path, target_root: Path | None = None) -> None:
    if parent.exists() or parent.is_symlink(): raise PromotionError("target parent directory appeared during apply")
    root = target_root or parent.parent
    if root.is_symlink() or not root.is_dir(): raise PromotionError("target parent directory parent is not an existing non-symlink directory")
    existing_non_symlink_directory(root, parent.parent, "target parent directory parent")
    try: os.mkdir(parent, TARGET_PARENT_DIRECTORY_MODE)
    except FileExistsError as exc: raise PromotionError("target parent directory appeared during apply") from exc
    if parent.is_symlink() or not parent.is_dir(): raise PromotionError("created target parent directory is unsafe")
    os.chmod(parent, TARGET_PARENT_DIRECTORY_MODE)

def atomic_copy(entries: list[tuple[Path, Path, dict]], *, target_parent_directory: Path | None = None, target_root: Path | None = None) -> list[dict]:
    if target_parent_directory is not None: create_target_parent(target_parent_directory, target_root)
    staged = []
    for source, target, row in entries:
        fd, raw_temp = tempfile.mkstemp(prefix=".paishu-promote-", dir=target.parent); temp = Path(raw_temp)
        with os.fdopen(fd, "wb") as out, source.open("rb") as inp:
            for chunk in iter(lambda: inp.read(1024 * 1024), b""): out.write(chunk)
            out.flush(); os.fsync(out.fileno())
        os.chmod(temp, stat.S_IMODE(source.stat().st_mode)); staged.append((temp, target, row))
    promoted = []
    for temp, target, row in staged:
        if target.exists() or target.is_symlink(): raise PromotionError("target appeared during staging")
        os.replace(temp, target)
        if digest(target) != row["source_sha256"]: raise PromotionError("post-copy hash mismatch")
        promoted.append({"relative_path": row["relative_path"], "sha256": row["source_sha256"]})
    return promoted

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(); parser.add_argument("--manifest", required=True); parser.add_argument("--queue", required=True); parser.add_argument("--apply", action="store_true"); args = parser.parse_args(argv)
    manifest, queue = load_json(Path(args.manifest)), load_json(Path(args.queue))
    entries = preflight(manifest, queue, apply=args.apply)
    target_root = safe_root(manifest["target_root"], "portable root")
    target_parent_directory = planned_target_parent(manifest, target_root, [target for _, target, _ in entries])
    result = {"schema_version": "paishu-ceo-agent/live-to-portable-memory-promotion-result-v1", "queue_id": manifest["queue_id"], "task_id": manifest["task_id"], "validated_targets": len(entries), "mutation_performed": False}
    if args.apply:
        result.update(mutation_performed=True, promoted=atomic_copy(entries, target_parent_directory=target_parent_directory, target_root=target_root))
        if target_parent_directory is not None: result["created_target_parent_directory"] = str(target_parent_directory)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True)); return 0

if __name__ == "__main__":
    try: raise SystemExit(main())
    except PromotionError as exc: print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr); raise SystemExit(2)
