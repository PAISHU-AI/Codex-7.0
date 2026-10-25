#!/usr/bin/env python3
"""Plan, preview, and atomically publish one reviewed manifest-defined Skill tree."""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile
from pathlib import Path, PurePosixPath


PLAN_SCHEMA = "paishu-ceo-agent/portable-skill-tree-plan-v2"
AUTH_SCHEMA = "paishu-ceo-agent/portable-skill-tree-authorization-v1"
ALLOWED_ROOT_FILES = {"SKILL.md", "LICENSE", "LICENSE.md", "MANIFEST.md", "SOURCES.md"}
ALLOWED_DIRS = {"agents", "references", "scripts", "assets", "tests"}
ALLOWED_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".py", ".txt", ".html", ".js", ".mjs", ".css"}
SECRET_ADJACENT = re.compile(r"(?i)(^|[-_.])(token|secret|password|passwd|credential|cookie|session|api[-_.]?key|private[-_.]?key)([-_.]|$)")
MAX_FILES = 64
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TREE_BYTES = 8 * 1024 * 1024
MAX_DEPTH = 5


class PromotionError(RuntimeError):
    """The exact no-overwrite Skill-tree contract was violated."""


def canon(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def fsha(path: Path) -> str:
    return sha(path.read_bytes())


def _root(path: Path, exists: bool = True) -> Path:
    path = Path(os.path.abspath(path))
    if path.is_symlink() or (exists and (not path.exists() or not path.is_dir())):
        raise PromotionError("root unavailable or symlink")
    return path


def _rel(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or "." in path.parts or not path.parts:
        raise PromotionError("unsafe member path")
    if len(path.parts) > MAX_DEPTH or "\\" in value or path.as_posix() != value:
        raise PromotionError("unsafe member path")
    if any(part.startswith(".") for part in path.parts):
        raise PromotionError("hidden member path")
    if any(SECRET_ADJACENT.search(part) for part in path.parts):
        raise PromotionError("secret-adjacent member path")
    if len(path.parts) == 1:
        if value not in ALLOWED_ROOT_FILES:
            raise PromotionError("unsupported root member")
    else:
        if path.parts[0] not in ALLOWED_DIRS:
            raise PromotionError("unsupported Skill directory")
        if path.suffix.casefold() not in ALLOWED_SUFFIXES:
            raise PromotionError("unsupported Skill file type")
    return path.as_posix()


def inventory(root: Path) -> list[dict[str, object]]:
    root = _root(root)
    rows: list[dict[str, object]] = []
    total = 0
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise PromotionError("symlink rejected")
        relative = path.relative_to(root).as_posix()
        if path.is_dir():
            parts = PurePosixPath(relative).parts
            if any(part.startswith(".") for part in parts) or parts[0] not in ALLOWED_DIRS:
                raise PromotionError("unsafe directory")
            continue
        if not path.is_file():
            raise PromotionError("special entry rejected")
        relative = _rel(relative)
        size = path.stat().st_size
        mode = stat.S_IMODE(path.stat().st_mode)
        if size > MAX_FILE_BYTES or mode not in (0o644, 0o755):
            raise PromotionError("unsafe size or mode")
        total += size
        rows.append({"path": relative, "sha256": fsha(path), "bytes": size, "mode": mode})
    rows.sort(key=lambda row: str(row["path"]))
    if not rows or len(rows) > MAX_FILES or total > MAX_TREE_BYTES:
        raise PromotionError("unsafe tree bounds")
    paths = {row["path"] for row in rows}
    if "SKILL.md" not in paths or len({str(item).casefold() for item in paths}) != len(paths):
        raise PromotionError("SKILL.md missing or case conflict")
    return rows


def tree_digest(rows: list[dict[str, object]]) -> str:
    compact = [{"path": row["path"], "sha256": row["sha256"], "bytes": row["bytes"]} for row in rows]
    return sha(canon(compact))


def directories_for(rows: list[dict[str, object]]) -> list[str]:
    directories: set[str] = set()
    for row in rows:
        parent = PurePosixPath(str(row["path"])).parent
        while parent.as_posix() not in {".", ""}:
            directories.add(parent.as_posix())
            parent = parent.parent
    return sorted(directories, key=lambda item: (len(PurePosixPath(item).parts), item))


def validate_manifest(value, root: Path) -> list[dict[str, object]]:
    if not isinstance(value, dict) or set(value) != {"rights_scope", "mutation_authority", "tree_digest", "files"}:
        raise PromotionError("manifest shape")
    if value.get("rights_scope") != "personal-only" or value.get("mutation_authority") is not False:
        raise PromotionError("rights boundary")
    rows = value.get("files")
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_FILES:
        raise PromotionError("manifest rows")
    seen: set[str] = set()
    seen_casefold: set[str] = set()
    normalized: list[dict[str, object]] = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"path", "sha256", "bytes", "mode"}:
            raise PromotionError("manifest fields")
        relative = _rel(row["path"])
        folded = relative.casefold()
        if relative in seen or folded in seen_casefold or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
            raise PromotionError("manifest entry")
        if not isinstance(row["bytes"], int) or isinstance(row["bytes"], bool) or row["bytes"] < 0:
            raise PromotionError("manifest entry")
        if row["mode"] not in (0o644, 0o755):
            raise PromotionError("manifest entry")
        seen.add(relative)
        seen_casefold.add(folded)
        normalized.append({**row, "path": relative})
    normalized.sort(key=lambda row: str(row["path"]))
    actual = inventory(root)
    if actual != normalized:
        raise PromotionError("manifest content drift")
    if value.get("tree_digest") != tree_digest(actual):
        raise PromotionError("tree digest drift")
    return actual


def build_plan(candidate: Path, target: Path, manifest: Path) -> dict[str, object]:
    candidate = _root(candidate)
    target = Path(os.path.abspath(target))
    parent = _root(target.parent)
    if target.exists() or target.is_symlink():
        raise PromotionError("target not absent")
    if os.stat(candidate).st_dev != os.stat(parent).st_dev:
        raise PromotionError("cross-filesystem candidate")
    rows = validate_manifest(json.loads(Path(manifest).read_text()), candidate)
    core = {
        "schema_version": PLAN_SCHEMA,
        "candidate_root": str(candidate),
        "candidate_tree_digest": tree_digest(rows),
        "target_root": str(target),
        "target_pre_sha256": "missing",
        "target_parent": str(parent),
        "directories": directories_for(rows),
        "files": rows,
        "rights_scope": "personal-only",
        "mutation_authority": False,
    }
    core["plan_id"] = "tree-promotion-" + sha(canon(core))[:16]
    core["plan_digest"] = sha(canon(core))
    return core


def validate_plan(plan: dict[str, object]) -> str:
    digest = plan.get("plan_digest")
    core = dict(plan)
    core.pop("plan_digest", None)
    if plan.get("schema_version") != PLAN_SCHEMA or digest != sha(canon(core)):
        raise PromotionError("plan digest")
    candidate = _root(Path(str(plan["candidate_root"])))
    target = Path(str(plan["target_root"]))
    parent = _root(Path(str(plan["target_parent"])))
    if target.parent != parent or target.is_symlink():
        return "drifted"
    if target.exists():
        return "already_applied" if target.is_dir() and tree_digest(inventory(target)) == plan["candidate_tree_digest"] else "drifted"
    rows = inventory(candidate)
    if rows != plan["files"] or directories_for(rows) != plan["directories"] or tree_digest(rows) != plan["candidate_tree_digest"]:
        return "drifted"
    return "ready"


def _publish(source: Path, destination: Path) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    source_bytes = os.fsencode(source)
    destination_bytes = os.fsencode(destination)
    if sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        result = libc.renamex_np(source_bytes, destination_bytes, 0x4)
    elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, source_bytes, -100, destination_bytes, 1)
    else:
        raise PromotionError("atomic no-replace unavailable")
    if result != 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code))


def apply(plan_path: Path, authorization_path: Path) -> dict[str, object]:
    plan_path = Path(plan_path).resolve()
    authorization_path = Path(authorization_path).resolve()
    if authorization_path.is_symlink() or stat.S_IMODE(authorization_path.stat().st_mode) != 0o600:
        raise PromotionError("authorization mode")
    plan = json.loads(plan_path.read_text())
    authorization = json.loads(authorization_path.read_text())
    expected = {
        "schema_version": AUTH_SCHEMA,
        "approved": True,
        "plan_id": plan.get("plan_id"),
        "plan_sha256": fsha(plan_path),
        "target_root": plan.get("target_root"),
        "rights_scope": "personal-only",
    }
    if authorization != expected:
        raise PromotionError("authorization binding")
    if validate_plan(plan) != "ready":
        raise PromotionError("plan not ready")
    candidate = Path(str(plan["candidate_root"]))
    target = Path(str(plan["target_root"]))
    parent = Path(str(plan["target_parent"]))
    stage = Path(tempfile.mkdtemp(prefix=".tree-promotion-", dir=parent))
    published = False
    try:
        for relative in plan["directories"]:
            (stage / str(relative)).mkdir(mode=0o755)
        for row in plan["files"]:
            source = candidate / str(row["path"])
            destination = stage / str(row["path"])
            descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, int(row["mode"]))
            try:
                os.write(descriptor, source.read_bytes())
                os.fchmod(descriptor, int(row["mode"]))
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        fsync_dirs = [stage / item for item in reversed(plan["directories"])] + [stage]
        for directory in fsync_dirs:
            descriptor = os.open(directory, os.O_RDONLY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        if inventory(stage) != plan["files"] or tree_digest(inventory(stage)) != plan["candidate_tree_digest"]:
            raise PromotionError("staging drift")
        _publish(stage, target)
        published = True
        if inventory(target) != plan["files"] or tree_digest(inventory(target)) != plan["candidate_tree_digest"]:
            raise PromotionError("post-publish drift")
        return {
            "status": "applied",
            "target_root": str(target),
            "tree_digest": plan["candidate_tree_digest"],
            "file_count": len(plan["files"]),
            "preexisting_deleted": False,
        }
    finally:
        if not published and stage.exists():
            shutil.rmtree(stage)


def main() -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    plan_parser = commands.add_parser("plan")
    plan_parser.add_argument("--candidate-root", type=Path, required=True)
    plan_parser.add_argument("--target-root", type=Path, required=True)
    plan_parser.add_argument("--manifest", type=Path, required=True)
    plan_parser.add_argument("--output", type=Path, required=True)
    preview_parser = commands.add_parser("preview")
    preview_parser.add_argument("--plan", type=Path, required=True)
    apply_parser = commands.add_parser("apply")
    apply_parser.add_argument("--plan", type=Path, required=True)
    apply_parser.add_argument("--authorization", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "plan":
            plan = build_plan(args.candidate_root, args.target_root, args.manifest)
            descriptor = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            try:
                os.write(descriptor, json.dumps(plan, ensure_ascii=False, indent=2).encode() + b"\n")
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
            output = {"status": "planned", "plan_id": plan["plan_id"], "plan_digest": plan["plan_digest"]}
        elif args.command == "preview":
            output = {"status": validate_plan(json.loads(args.plan.read_text()))}
        else:
            output = apply(args.plan, args.authorization)
        print(json.dumps(output, sort_keys=True))
        return 0
    except (PromotionError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "blocked", "error": type(exc).__name__}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
