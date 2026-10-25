#!/usr/bin/env python3
"""Exact successor transaction handler; check-only unless exact authorization is supplied."""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

AUTH_SCHEMA = "paishu-skill-runtime-health-successor-authorization/v1"
PLAN_SCHEMA = "paishu-skill-runtime-health-successor-plan/v1"
RECEIPT_SCHEMA = "paishu-skill-runtime-health-successor-apply-receipt/v1"
TREE_TARGET = "portable-runtime/.codex/skills/skill-runtime-health-workbench"
DERIVED_TARGETS = (
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
    "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-live.json",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/custom-agents-live.json",
    "00_RUNTIME_GOVERNANCE/manifests/custom-agents-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
    "00_RUNTIME_GOVERNANCE/manifests/prompts-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/rules-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/memories-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
    "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Engineering/README.md",
    "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Content Creative/README.md",
    "00_RUNTIME_GOVERNANCE/README.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md",
)
TARGETS = (TREE_TARGET, *DERIVED_TARGETS)
EXCLUSIONS = (
    "Live", "Current", "cleanup", "delete", "provider", "network", "credential",
    "permission-change", "background", "daemon", "historical-s2b-receipts",
    "successor-v1/shadow", "successor-v1/preimages", "successor-v1/postimages",
    "successor-v1/artifacts", "successor-v1/__pycache__",
    "successor-v1/shadow-final", "successor-v1/preimages-final",
    "successor-v1/postimages-final", "successor-v1/artifacts-final",
)
POSTGATES = (
    ("/opt/anaconda3/bin/python3", "-B", "/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py", TREE_TARGET),
    ("python3", "-B", "scripts/audit_skill_frontmatter_yaml.py"),
    ("python3", "-B", "scripts/audit_skill_execution_tiers.py"),
    ("python3", "-B", "scripts/generate_skill_source_review.py", "--check"),
)


class HandlerError(RuntimeError):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def file_mode(path: Path) -> int:
    return stat.S_IMODE(path.stat(follow_symlinks=False).st_mode)


def safe_relative(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or any(part in {"", ".", ".."} for part in path.parts):
        raise HandlerError("unsafe relative path")
    return path.as_posix()


def no_symlink_components(path: Path, stop: Path | None = None) -> None:
    absolute = Path(os.path.abspath(path))
    current = Path(absolute.anchor)
    stop_abs = Path(os.path.abspath(stop)) if stop else None
    for part in absolute.parts[1:]:
        current /= part
        try:
            mode = os.lstat(current).st_mode
        except FileNotFoundError:
            return
        if stat.S_ISLNK(mode):
            raise HandlerError("symlink component rejected")
        if stop_abs is not None and current == stop_abs:
            continue


def resolve_under(root: Path, relative: str, *, must_exist: bool = True) -> Path:
    root = Path(os.path.abspath(root))
    no_symlink_components(root)
    base = root.resolve(strict=True)
    candidate = root / safe_relative(relative)
    no_symlink_components(candidate)
    resolved = candidate.resolve(strict=must_exist)
    try:
        resolved.relative_to(base)
    except ValueError as exc:
        raise HandlerError("resolved path escape") from exc
    return resolved


def tree_inventory(root: Path) -> list[dict[str, object]]:
    no_symlink_components(root)
    if not root.is_dir() or root.is_symlink():
        raise HandlerError("tree root rejected")
    rows: list[dict[str, object]] = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise HandlerError("tree symlink rejected")
        if path.is_dir():
            continue
        if not path.is_file() or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            raise HandlerError("tree special or residue rejected")
        rows.append({
            "path": path.relative_to(root).as_posix(),
            "realpath": str(path.resolve(strict=True)),
            "sha256": sha_file(path),
            "bytes": path.stat().st_size,
            "mode": f"0o{file_mode(path):03o}",
        })
    return rows


def normalized_inventory(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    return [{key: value for key, value in row.items() if key != "realpath"} for row in rows]


def tree_hash(root: Path) -> str:
    return "sha256:" + sha_bytes(canonical(normalized_inventory(tree_inventory(root))))


def verify_tree(path: Path, binding: dict, prefix: str) -> None:
    observed = tree_inventory(path)
    expected = binding[f"{prefix}_inventory"]
    if normalized_inventory(observed) != normalized_inventory(expected) or tree_hash(path) != binding[f"{prefix}_tree_sha256"]:
        raise HandlerError(f"{prefix} tree drift")


def verify_file(path: Path, binding: dict, prefix: str) -> None:
    no_symlink_components(path)
    if path.is_symlink() or not path.is_file():
        raise HandlerError(f"{prefix} file type drift")
    if str(path.resolve(strict=True)) != binding[f"{prefix}_realpath"]:
        raise HandlerError(f"{prefix} resolved identity drift")
    if file_mode(path) != int(binding[f"{prefix}_mode"], 8):
        raise HandlerError(f"{prefix} mode drift")
    if path.stat().st_size != binding[f"{prefix}_bytes"] or sha_file(path) != binding[f"{prefix}_sha256"]:
        raise HandlerError(f"{prefix} file drift")


def load_plan(plan_path: Path, handler_path: Path) -> dict:
    no_symlink_components(plan_path)
    if plan_path.is_symlink() or not plan_path.is_file():
        raise HandlerError("plan rejected")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    subject = dict(plan)
    embedded = subject.pop("plan_sha256", None)
    if embedded != sha_bytes(canonical(subject)):
        raise HandlerError("plan digest drift")
    if plan.get("schema") != PLAN_SCHEMA or plan.get("mutation_authority") is not False or plan.get("apply_performed") is not False or plan.get("approved") is not False:
        raise HandlerError("plan authority drift")
    if tuple(row.get("target") for row in plan.get("targets", [])) != TARGETS:
        raise HandlerError("target set drift")
    if tuple(plan.get("exclusions", [])) != EXCLUSIONS or plan.get("logical_target_count") != len(TARGETS):
        raise HandlerError("closed scope drift")
    if plan.get("target_set_sha256") != sha_bytes(canonical(plan["targets"])):
        raise HandlerError("target binding drift")
    handler = plan.get("handler", {})
    root = plan_path.parent
    resolved_handler = resolve_under(root, handler.get("path", ""))
    if resolved_handler != handler_path.resolve(strict=True) or handler.get("sha256") != sha_file(handler_path) or handler.get("mode") != f"0o{file_mode(handler_path):03o}":
        raise HandlerError("handler binding drift")
    return plan


def preflight(plan: dict, plan_root: Path, project_root: Path) -> dict:
    project = Path(os.path.abspath(project_root))
    no_symlink_components(project)
    project = project.resolve(strict=True)
    states: list[str] = []
    for binding in plan["targets"]:
        pre = resolve_under(plan_root, binding["preimage"])
        post = resolve_under(plan_root, binding["postimage"])
        target = resolve_under(project, binding["target"])
        if binding["kind"] == "tree":
            verify_tree(pre, binding, "pre")
            verify_tree(post, binding, "post")
            try:
                verify_tree(target, binding, "pre")
                state = "pre"
            except HandlerError:
                verify_tree(target, binding, "post")
                state = "post"
        else:
            verify_file(pre, binding, "pre")
            verify_file(post, binding, "post")
            try:
                verify_file(target, binding, "target_pre")
                state = "pre"
            except HandlerError:
                verify_file(target, binding, "target_post")
                state = "post"
        if binding["mutates"]:
            states.append(state)
    if not states or len(set(states)) != 1:
        raise HandlerError("partial or empty publish state rejected")
    return {"status": "ready" if states[0] == "pre" else "noop", "target_count": len(TARGETS), "mutating_target_count": sum(row["mutates"] for row in plan["targets"])}


def confirmation_token(plan_sha256: str) -> str:
    if len(plan_sha256) != 64 or any(char not in "0123456789abcdef" for char in plan_sha256):
        raise HandlerError("invalid plan digest")
    return "APPLY_SKILL_RUNTIME_HEALTH_SUCCESSOR_" + plan_sha256.upper()


def validate_authorization(path: Path, plan_path: Path, plan: dict, handler_path: Path, project_root: Path, flag: str) -> None:
    no_symlink_components(path)
    if path.is_symlink() or not path.is_file() or file_mode(path) != 0o600:
        raise HandlerError("authorization type or mode rejected")
    expected_flag = confirmation_token(plan["plan_sha256"])
    expected = {
        "schema": AUTH_SCHEMA,
        "approved": True,
        "apply": True,
        "plan_id": plan["plan_id"],
        "plan_file_sha256": sha_file(plan_path),
        "plan_sha256": plan["plan_sha256"],
        "handler_sha256": sha_file(handler_path),
        "target_set_sha256": plan["target_set_sha256"],
        "targets": list(TARGETS),
        "exclusions": list(EXCLUSIONS),
        "project_root_realpath": str(project_root.resolve(strict=True)),
        "authorization_flag": expected_flag,
        "mutation_authority": False,
    }
    actual = json.loads(path.read_text(encoding="utf-8"))
    if flag != expected_flag or actual != expected:
        raise HandlerError("authorization binding mismatch")


def copy_file(source: Path, destination: Path, mode: int) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), mode)
    try:
        data = source.read_bytes()
        offset = 0
        while offset < len(data):
            written = os.write(fd, data[offset:])
            if written <= 0:
                raise HandlerError("short write")
            offset += written
        os.fchmod(fd, mode)
        os.fsync(fd)
    finally:
        os.close(fd)


def copy_tree(source: Path, destination: Path, inventory: list[dict]) -> None:
    destination.mkdir(mode=0o755)
    for row in normalized_inventory(inventory):
        target = destination / row["path"]
        target.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
        copy_file(source / row["path"], target, int(row["mode"], 8))
    if normalized_inventory(tree_inventory(destination)) != normalized_inventory(inventory):
        raise HandlerError("staged tree drift")


def exchange(left: Path, right: Path) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        result = libc.renamex_np(os.fsencode(left), os.fsencode(right), 0x2)
    elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, os.fsencode(left), -100, os.fsencode(right), 2)
    else:
        raise HandlerError("atomic exchange unavailable")
    if result:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code))


def stage_items(plan: dict, plan_root: Path, project: Path, stage: Path) -> list[dict]:
    items: list[dict] = []
    for index, binding in enumerate(plan["targets"]):
        if not binding["mutates"]:
            continue
        pre_source = resolve_under(plan_root, binding["preimage"])
        post_source = resolve_under(plan_root, binding["postimage"])
        pre = stage / f"pre-{index}"
        post = stage / f"post-{index}"
        if binding["kind"] == "tree":
            copy_tree(pre_source, pre, binding["pre_inventory"])
            copy_tree(post_source, post, binding["post_inventory"])
        else:
            copy_file(pre_source, pre, int(binding["pre_mode"], 8))
            copy_file(post_source, post, int(binding["post_mode"], 8))
        target = resolve_under(project, binding["target"])
        if target.parent.stat().st_dev != stage.stat().st_dev:
            raise HandlerError("cross-filesystem staging rejected")
        items.append({"binding": binding, "target": target, "pre": pre, "post": post})
    return items


def rollback(items: list[dict], committed: int) -> None:
    errors: list[str] = []
    for item in reversed(items[:committed]):
        try:
            if item["binding"]["kind"] == "tree":
                exchange(item["post"], item["target"])
            else:
                os.replace(item["pre"], item["target"])
                os.chmod(item["target"], int(item["binding"]["pre_mode"], 8))
        except Exception as exc:  # rollback must report every failure class
            errors.append(type(exc).__name__)
    if errors:
        raise HandlerError("rollback incomplete:" + ",".join(errors))


def run_postgates(project: Path) -> list[dict]:
    receipts: list[dict] = []
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    for argv in POSTGATES:
        completed = subprocess.run(argv, cwd=project, env=env, capture_output=True, timeout=180, check=False)
        output = completed.stdout + completed.stderr
        if completed.returncode:
            raise HandlerError("fixed postgate failed")
        receipts.append({"argv": list(argv), "returncode": 0, "output_sha256": sha_bytes(output), "output_bytes": len(output)})
    return receipts


def apply_transaction(plan: dict, plan_root: Path, project_root: Path, *, authorization_validated: bool = False, test_fail_after: int | None = None, run_external_postgates: bool = True) -> dict:
    if not authorization_validated:
        raise HandlerError("validated authorization required")
    state = preflight(plan, plan_root, project_root)
    if state["status"] == "noop":
        return {"status": "noop", "rollback_performed": False, **state}
    project = project_root.resolve(strict=True)
    stage = Path(tempfile.mkdtemp(prefix=".skill-runtime-health-successor-", dir=project))
    items: list[dict] = []
    committed = 0
    try:
        items = stage_items(plan, plan_root, project, stage)
        for index, item in enumerate(items, 1):
            if item["binding"]["kind"] == "tree":
                exchange(item["post"], item["target"])
            else:
                os.replace(item["post"], item["target"])
                os.chmod(item["target"], int(item["binding"]["post_mode"], 8))
            committed = index
            if test_fail_after == index:
                raise HandlerError("injected publish failure")
        if preflight(plan, plan_root, project)["status"] != "noop":
            raise HandlerError("postimage verification failed")
        postgates = run_postgates(project) if run_external_postgates else [{"test_surface": True}]
        return {"status": "applied", "target_count": len(TARGETS), "mutating_target_count": len(items), "rollback_performed": False, "postgates": postgates}
    except Exception:
        rollback(items, committed)
        if preflight(plan, plan_root, project)["status"] != "ready":
            raise HandlerError("rollback verification failed")
        raise
    finally:
        shutil.rmtree(stage)


def write_receipt(path: Path, payload: dict) -> None:
    no_symlink_components(path.parent)
    if path.exists() or path.is_symlink():
        raise HandlerError("receipt already exists")
    body = {"schema": RECEIPT_SCHEMA, **payload}
    body["receipt_body_sha256"] = sha_bytes(canonical(body))
    copy = json.dumps(body, ensure_ascii=False, sort_keys=True, indent=2).encode() + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        os.write(fd, copy)
        os.fchmod(fd, 0o600)
        os.fsync(fd)
    finally:
        os.close(fd)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--authorization-flag")
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    try:
        if args.check == args.apply:
            raise HandlerError("choose exactly one mode")
        handler = Path(__file__).resolve(strict=True)
        plan_path = args.plan.resolve(strict=True)
        plan = load_plan(plan_path, handler)
        result = preflight(plan, plan_path.parent, args.project_root)
        if args.apply:
            if not args.authorization or not args.authorization_flag or not args.receipt:
                raise HandlerError("apply authorization or receipt missing")
            fixed_receipt = plan_path.parent / "APPLY-RECEIPT.json"
            if args.receipt.resolve(strict=False) != fixed_receipt.resolve(strict=False):
                raise HandlerError("receipt path drift")
            validate_authorization(args.authorization, plan_path, plan, handler, args.project_root, args.authorization_flag)
            result = apply_transaction(plan, plan_path.parent, args.project_root, authorization_validated=True)
            write_receipt(fixed_receipt, {**result, "plan_sha256": plan["plan_sha256"], "target_set_sha256": plan["target_set_sha256"], "handler_sha256": sha_file(handler)})
        elif args.authorization or args.authorization_flag or args.receipt:
            raise HandlerError("authorization rejected in check mode")
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (HandlerError, OSError, ValueError, json.JSONDecodeError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "blocked", "error_class": type(exc).__name__}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
