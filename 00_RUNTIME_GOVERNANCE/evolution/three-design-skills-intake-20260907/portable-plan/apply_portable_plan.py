#!/usr/bin/env python3
"""Check or apply the exact eight-target three-design-Skill Portable plan."""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import shutil
import stat
import tempfile
from pathlib import Path, PurePosixPath


PROJECT = Path(__file__).resolve().parents[4]
ROOT = Path(__file__).resolve().parent
AUTH_SCHEMA = "paishu-portable-skill-install-authorization/v1"
ALLOWED = {
    "portable-runtime/.codex/skills/logo-designer",
    "portable-runtime/.codex/skills/vi-system-designer",
    "portable-runtime/.codex/skills/graphic-design-rules",
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
}
SKILL_NAMES = {"logo-designer", "vi-system-designer", "graphic-design-rules"}
CANDIDATE_ROOT = ROOT.parent / "candidates"
POSTIMAGE_ROOT = ROOT / "postimages"


class PlanError(RuntimeError):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def mode(path: Path) -> str:
    return f"0o{stat.S_IMODE(path.stat(follow_symlinks=False).st_mode):03o}"


def safe_relative(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or any(part in {"", ".", ".."} for part in path.parts):
        raise PlanError("unsafe target")
    return path.as_posix()


def tree_inventory(root: Path) -> list[dict[str, object]]:
    if not root.is_dir() or root.is_symlink():
        raise PlanError("invalid tree")
    rows: list[dict[str, object]] = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise PlanError("symlink rejected")
        if path.is_dir():
            continue
        if not path.is_file() or path.name == ".DS_Store" or "__pycache__" in path.parts:
            raise PlanError("special or residue entry rejected")
        rows.append({
            "path": path.relative_to(root).as_posix(),
            "sha256": sha_file(path),
            "bytes": path.stat().st_size,
            "mode": mode(path),
        })
    return rows


def tree_hash(root: Path) -> str:
    rows = tree_inventory(root)
    payload = "".join(f"{row['sha256']}  ./{row['path']}\n" for row in rows).encode("utf-8")
    return "sha256:" + sha_bytes(payload)


def reviewed_tree_digest(root: Path) -> str:
    rows = [
        {"path": row["path"], "sha256": row["sha256"], "bytes": row["bytes"]}
        for row in tree_inventory(root)
    ]
    return sha_bytes(canonical(rows))


def require_realpath_under(path: Path, root: Path, *, leaf_may_be_absent: bool = False) -> Path:
    absolute = Path(os.path.abspath(path))
    root_absolute = Path(os.path.abspath(root))
    try:
        relative = absolute.relative_to(root_absolute)
    except ValueError as exc:
        raise PlanError("path escapes approved root") from exc
    cursor = root_absolute
    if cursor.is_symlink() or not cursor.is_dir():
        raise PlanError("approved root unavailable or symlinked")
    for index, part in enumerate(relative.parts):
        cursor = cursor / part
        is_leaf = index == len(relative.parts) - 1
        if is_leaf and leaf_may_be_absent and not cursor.exists() and not cursor.is_symlink():
            break
        if cursor.is_symlink():
            raise PlanError("symlinked path component")
        if not cursor.exists():
            raise PlanError("path component unavailable")
    return absolute


def expected_source(row: dict) -> Path:
    if row.get("kind") == "skill-tree" and row.get("name") in SKILL_NAMES:
        expected = CANDIDATE_ROOT / str(row["name"])
        if row.get("source") != f"../candidates/{row['name']}":
            raise PlanError("candidate source binding drift")
        return require_realpath_under(expected, CANDIDATE_ROOT)
    if row.get("kind") == "derived-file":
        target = safe_relative(str(row.get("target")))
        expected = POSTIMAGE_ROOT / target
        if row.get("source") != f"postimages/{target}":
            raise PlanError("postimage source binding drift")
        return require_realpath_under(expected, POSTIMAGE_ROOT)
    raise PlanError("target kind or source binding invalid")


def checked_target(relative: str, *, leaf_may_be_absent: bool) -> Path:
    clean = safe_relative(relative)
    if clean not in ALLOWED:
        raise PlanError("target not allowlisted")
    target = PROJECT / clean
    return require_realpath_under(target, PROJECT, leaf_may_be_absent=leaf_may_be_absent)


def load_plan(path: Path) -> dict:
    if path.is_symlink() or mode(path) != "0o600":
        raise PlanError("plan mode or path invalid")
    plan = json.loads(path.read_text(encoding="utf-8"))
    embedded = plan.get("plan_sha256")
    subject = dict(plan)
    subject.pop("plan_sha256", None)
    if embedded != sha_bytes(canonical(subject)):
        raise PlanError("plan digest drift")
    targets = plan.get("targets")
    if not isinstance(targets, list) or len(targets) != 8 or plan.get("logical_target_count") != 8:
        raise PlanError("target count drift")
    if plan.get("target_set_sha256") != sha_bytes(canonical(targets)):
        raise PlanError("target-set drift")
    if {safe_relative(row["target"]) for row in targets} != ALLOWED:
        raise PlanError("target allowlist drift")
    if len({row["target"] for row in targets}) != 8:
        raise PlanError("duplicate target")
    if plan.get("mutation_authority") is not False or plan.get("apply_performed") is not False:
        raise PlanError("plan authority drift")
    return plan


def check(plan: dict) -> None:
    handler = ROOT / plan["handler"]["path"]
    if handler.resolve() != Path(__file__).resolve() or sha_file(handler) != plan["handler"]["sha256"]:
        raise PlanError("handler binding drift")
    for row in plan["targets"]:
        source = expected_source(row)
        if row["kind"] == "skill-tree":
            target = checked_target(row["target"], leaf_may_be_absent=True)
            if target.exists() or target.is_symlink():
                raise PlanError("create target no longer absent")
            if (
                tree_hash(source) != row["acceptance_tree_sha256"]
                or reviewed_tree_digest(source) != row["reviewed_tree_digest"]
                or tree_inventory(source) != row["post_inventory"]
            ):
                raise PlanError("candidate tree drift")
        else:
            target = checked_target(row["target"], leaf_may_be_absent=False)
            if not target.is_file() or target.is_symlink():
                raise PlanError("derived target unavailable")
            if sha_file(target) != row["pre_sha256"] or mode(target) != row["pre_mode"]:
                raise PlanError("derived preimage drift")
            if not source.is_file() or source.is_symlink():
                raise PlanError("postimage unavailable")
            if sha_file(source) != row["post_sha256"] or mode(source) != row["post_mode"]:
                raise PlanError("postimage drift")


def verify_authorization(path: Path, plan: dict) -> None:
    expected = {
        "schema": AUTH_SCHEMA,
        "user_approved": True,
        "apply": True,
        "plan_sha256": plan["plan_sha256"],
        "target_set_sha256": plan["target_set_sha256"],
        "exact_targets": sorted(ALLOWED),
        "mutation_authority": False,
    }
    if path.is_symlink() or mode(path) != "0o600" or json.loads(path.read_text(encoding="utf-8")) != expected:
        raise PlanError("authorization mismatch")


def publish_tree_no_replace(source: Path, destination: Path) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    if os.uname().sysname == "Darwin" and hasattr(libc, "renamex_np"):
        result = libc.renamex_np(os.fsencode(source), os.fsencode(destination), 0x4)
    elif hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, os.fsencode(source), -100, os.fsencode(destination), 1)
    else:
        raise PlanError("atomic no-replace directory publish unavailable")
    if result != 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code))


def stage_tree(source: Path, target: Path) -> Path:
    stage = Path(tempfile.mkdtemp(prefix=f".{target.name}-", dir=target.parent))
    stage.rmdir()
    shutil.copytree(source, stage, copy_function=shutil.copy2)
    return stage


def stage_file(source: Path, target: Path, post_mode: str) -> Path:
    descriptor, name = tempfile.mkstemp(prefix=f".{target.name}-", dir=target.parent)
    os.close(descriptor)
    stage = Path(name)
    shutil.copy2(source, stage)
    os.chmod(stage, int(post_mode, 8))
    return stage


def apply(plan: dict) -> dict:
    staged: list[tuple[dict, Path, Path]] = []
    committed: list[str] = []
    try:
        for row in plan["targets"]:
            target = checked_target(row["target"], leaf_may_be_absent=row["kind"] == "skill-tree")
            source = expected_source(row)
            stage = stage_tree(source, target) if row["kind"] == "skill-tree" else stage_file(source, target, row["post_mode"])
            staged.append((row, stage, target))
        check(plan)
        for row, stage, target in staged:
            if row["kind"] == "skill-tree":
                if target.exists() or target.is_symlink():
                    raise PlanError("tree target drift before publish")
                if tree_hash(stage) != row["acceptance_tree_sha256"] or reviewed_tree_digest(stage) != row["reviewed_tree_digest"]:
                    raise PlanError("staged tree drift before publish")
                publish_tree_no_replace(stage, target)
            else:
                if sha_file(target) != row["pre_sha256"] or mode(target) != row["pre_mode"]:
                    raise PlanError("derived target drift before publish")
                if sha_file(stage) != row["post_sha256"] or mode(stage) != row["post_mode"]:
                    raise PlanError("staged postimage drift before publish")
                os.replace(stage, target)
            committed.append(row["target"])
            if row["kind"] == "skill-tree":
                if tree_hash(target) != row["acceptance_tree_sha256"] or reviewed_tree_digest(target) != row["reviewed_tree_digest"]:
                    raise PlanError("post-publish tree drift")
            elif sha_file(target) != row["post_sha256"] or mode(target) != row["post_mode"]:
                raise PlanError("post-publish file drift")
        return {
            "status": "applied",
            "plan_sha256": plan["plan_sha256"],
            "target_set_sha256": plan["target_set_sha256"],
            "target_count": 8,
            "rollback_copy_created": False,
            "live_touched": False,
            "current_touched": False,
        }
    except Exception as exc:
        return {
            "status": "partial_failure" if committed else "failed_before_publish",
            "error_class": type(exc).__name__,
            "committed_targets": committed,
            "committed_target_count": len(committed),
            "pending_targets": [row["target"] for row in plan["targets"] if row["target"] not in committed],
            "staged_residuals": [str(stage) for _, stage, _ in staged if stage.exists()],
            "rollback_copy_created": False,
            "rollback_performed": False,
            "live_touched": False,
            "current_touched": False,
        }
    finally:
        pass


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    if args.check == args.apply:
        raise SystemExit("choose exactly one of --check or --apply")
    plan = load_plan(args.plan)
    check(plan)
    if args.check:
        print(json.dumps({"status":"ready","plan_sha256":plan["plan_sha256"],"target_set_sha256":plan["target_set_sha256"],"target_count":8}, indent=2))
        return 0
    if args.authorization is None or args.receipt is None:
        raise PlanError("apply requires authorization and receipt")
    receipt = ROOT / "APPLY-RECEIPT.json"
    if args.receipt.resolve(strict=False) != receipt.resolve(strict=False) or receipt.exists():
        raise PlanError("receipt binding")
    verify_authorization(args.authorization, plan)
    result = apply(plan)
    descriptor = os.open(receipt, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(descriptor, json.dumps(result, indent=2).encode("utf-8") + b"\n")
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "applied" else 1


if __name__ == "__main__":
    raise SystemExit(main())
