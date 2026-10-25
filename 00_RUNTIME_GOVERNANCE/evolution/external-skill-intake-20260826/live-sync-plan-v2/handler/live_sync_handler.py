#!/usr/bin/env python3
"""Hash-bound successor handler for one exact three-target A2 Live sync.

The successor closes the v1 self-observation defect: transaction staging is
removed before the full Live residual audit runs.  If that after-cleanup audit
fails, rollback material is reconstructed only from the frozen preimages and
the three owned targets are restored before the temporary rollback stage is
removed.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
from typing import Callable


HANDLER_SCHEMA = "paishu-live-skill-sync-handler/v2"
AUTH_SCHEMA = "paishu-live-skill-sync-authorization/v1"
MUTATION_AUTHORITY = False
ALLOWED_TARGETS = {
    "paishu-srt-whiteboard-animation",
    "37-skill-distillation-pro",
    "yonghu-preferences/user-skills/installed-professional-skills-index.md",
}
CANONICAL_LIVE_ROOT = Path("/Users/hinchamtsang/.codex/skills")


class HandlerError(RuntimeError):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def mode(path: Path) -> int:
    return stat.S_IMODE(path.stat(follow_symlinks=False).st_mode)


def safe_relative(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or "." in path.parts or ".." in path.parts:
        raise HandlerError(f"unsafe relative path: {value}")
    return path.as_posix()


def normalized_tree_hash(root: Path) -> str | None:
    if not root.is_dir() or root.is_symlink():
        return None
    rows: list[tuple[str, str]] = []
    for path in root.rglob("*"):
        if path.is_symlink():
            raise HandlerError(f"symlink rejected in tree: {path}")
        if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            relative = path.relative_to(root).as_posix()
            rows.append((relative, f"{sha_file(path)}  ./{relative}\n"))
        elif not path.is_dir() and not path.is_file():
            raise HandlerError(f"special entry rejected: {path}")
    return "sha256:" + sha_bytes("".join(line for _, line in sorted(rows)).encode("utf-8"))


def tree_inventory(root: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    if root.is_symlink() or not root.is_dir():
        raise HandlerError(f"tree unavailable: {root}")
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise HandlerError(f"symlink rejected in tree: {path}")
        if path.is_dir():
            if mode(path) != 0o755:
                raise HandlerError(f"directory mode drift: {path}")
            continue
        if not path.is_file():
            raise HandlerError(f"special entry rejected: {path}")
        if path.name == ".DS_Store" or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            raise HandlerError(f"excluded residue rejected in transaction tree: {path}")
        rows.append({
            "path": path.relative_to(root).as_posix(),
            "sha256": sha_file(path),
            "bytes": path.stat().st_size,
            "mode": f"0o{mode(path):03o}",
        })
    return rows


def resolve_under(base: Path, relative: str, *, must_exist: bool) -> Path:
    base = base.resolve(strict=True)
    rel = safe_relative(relative)
    candidate = base / rel
    parent = candidate.parent.resolve(strict=True)
    parent.relative_to(base)
    if candidate.is_symlink():
        raise HandlerError(f"symlink target rejected: {candidate}")
    if must_exist:
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(base)
        return resolved
    if candidate.exists():
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(base)
    return candidate


def confirmation_token(plan_sha256: str) -> str:
    if len(plan_sha256) != 64 or any(char not in "0123456789abcdef" for char in plan_sha256):
        raise HandlerError("invalid plan digest for confirmation token")
    return "APPLY_EXACT_PLAN_" + plan_sha256.upper()


def load_bound_plan(plan_path: Path) -> dict[str, object]:
    if plan_path.is_symlink() or not plan_path.is_file():
        raise HandlerError("plan unavailable or symlink")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    embedded = plan.get("plan_sha256")
    subject = dict(plan)
    subject.pop("plan_sha256", None)
    if not isinstance(embedded, str) or embedded != sha_bytes(canonical(subject)):
        raise HandlerError("embedded plan digest drift")
    targets = plan.get("targets")
    if not isinstance(targets, list) or plan.get("logical_target_count") != len(targets):
        raise HandlerError("plan target count drift")
    if not isinstance(plan.get("target_set_sha256"), str) or sha_bytes(canonical(targets)) != plan.get("target_set_sha256"):
        raise HandlerError("target-set digest drift")
    if plan.get("mutation_authority") is not False or plan.get("apply_performed") is not False:
        raise HandlerError("plan authority boundary drift")
    return plan


def validate_handler_binding(plan: dict[str, object], handler_path: Path, plan_root: Path) -> None:
    handler_path = handler_path.resolve(strict=True)
    binding = plan.get("handler")
    required = {"path", "sha256", "authorization_schema", "authorization_schema_sha256", "mutation_authority"}
    if not isinstance(binding, dict) or set(binding) != required:
        raise HandlerError("plan handler binding missing or malformed")
    if binding.get("mutation_authority") is not False or binding.get("sha256") != sha_file(handler_path):
        raise HandlerError("plan handler drift")
    bound_handler = resolve_under(plan_root, binding["path"], must_exist=True)
    auth_schema = resolve_under(plan_root, binding["authorization_schema"], must_exist=True)
    if bound_handler != handler_path or sha_file(auth_schema) != binding["authorization_schema_sha256"]:
        raise HandlerError("plan handler path/schema drift")


def validate_scope(plan: dict[str, object], live_root: Path) -> None:
    targets = plan["targets"]
    kinds = [target.get("kind") for target in targets]
    if len(targets) != 3 or kinds.count("skill-tree") != 2 or kinds.count("derived-file") != 1:
        raise HandlerError("transaction must contain exactly two trees plus one index file")
    for target in targets:
        text = str(target.get("target", ""))
        safe_relative(text)
        if text not in ALLOWED_TARGETS:
            raise HandlerError(f"non-allowlisted Live target: {text}")
        if target.get("absolute_target") != str(live_root / text):
            raise HandlerError(f"absolute Live target binding drift: {text}")
    names = {target.get("name") for target in targets if target.get("kind") == "skill-tree"}
    if names != {"paishu-srt-whiteboard-animation", "skill-distillation-pro"}:
        raise HandlerError("unexpected tree target set")


def verify_evidence(plan: dict[str, object], plan_root: Path) -> None:
    for record in plan.get("source_evidence", {}).values():
        evidence = resolve_under(plan_root, record["path"], must_exist=True)
        if sha_file(evidence) != record["sha256"]:
            raise HandlerError(f"source evidence drift: {evidence}")


def validate_validation_assets(plan: dict[str, object], project_root: Path) -> None:
    records = plan.get("validation_assets")
    if not isinstance(records, list) or not records:
        raise HandlerError("validation assets missing")
    bound: dict[tuple[str, str], Path] = {}
    for record in records:
        if not isinstance(record, dict) or set(record) != {"path", "path_scope", "sha256"}:
            raise HandlerError("validation asset record malformed")
        scope = record["path_scope"]
        raw_path = record["path"]
        if scope == "project":
            normalized = safe_relative(raw_path)
            asset = resolve_under(project_root, normalized, must_exist=True)
        elif scope == "absolute":
            candidate = Path(raw_path)
            if not candidate.is_absolute() or candidate.is_symlink():
                raise HandlerError("absolute validation asset path/symlink rejected")
            asset = candidate.resolve(strict=True)
            normalized = str(asset)
        else:
            raise HandlerError("validation asset scope rejected")
        key = (scope, normalized)
        if key in bound or asset.is_symlink() or not asset.is_file() or sha_file(asset) != record["sha256"]:
            raise HandlerError("validation asset duplicate/type/hash drift")
        bound[key] = asset

    required: set[tuple[str, str]] = set()
    for field in ("check_argv", "postgate_argv_precleanup", "postgate_argv_after_cleanup"):
        gates = plan.get(field, [])
        if not isinstance(gates, list):
            raise HandlerError(f"{field} malformed")
        for gate in gates:
            if field == "check_argv":
                argv = gate
            else:
                if not isinstance(gate, dict):
                    raise HandlerError(f"{field} entry malformed")
                argv = gate.get("argv")
            if not isinstance(argv, list):
                raise HandlerError(f"{field} entry malformed")
            for token in argv:
                if not isinstance(token, str):
                    raise HandlerError(f"{field} token malformed")
                if Path(token).suffix.lower() not in {".py", ".sh", ".mjs", ".js", ".bash"}:
                    continue
                if any(character in token for character in "*?[]"):
                    continue
                if Path(token).is_absolute():
                    required.add(("absolute", str(Path(token).resolve(strict=True))))
                else:
                    required.add(("project", safe_relative(token)))
    missing = required - set(bound)
    if missing:
        raise HandlerError("validation asset coverage missing")


def expected_inventory(binding: dict[str, object], key: str) -> list[dict[str, object]]:
    rows = binding.get(key)
    if not isinstance(rows, list):
        raise HandlerError(f"missing inventory: {key}")
    return [{"path": row["path"], "sha256": row["sha256"], "bytes": row["bytes"], "mode": row["mode"]} for row in rows]


def load_preimages(plan: dict[str, object], plan_root: Path) -> dict[str, dict[str, object]]:
    binding = plan.get("preimages")
    required = {"manifest", "manifest_sha256", "record_count", "mutation_authority"}
    if not isinstance(binding, dict) or set(binding) != required or binding.get("mutation_authority") is not False:
        raise HandlerError("preimages binding missing or malformed")
    manifest_path = resolve_under(plan_root, binding["manifest"], must_exist=True)
    if manifest_path.is_symlink() or sha_file(manifest_path) != binding["manifest_sha256"]:
        raise HandlerError("preimages manifest drift")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != "paishu-live-sync-preimages/v1" or manifest.get("mutation_authority") is not False or manifest.get("live_root") != plan.get("live_root"):
        raise HandlerError("preimages manifest schema/authority drift")
    records = manifest.get("records")
    if not isinstance(records, list) or len(records) != binding["record_count"] or len(records) != manifest.get("record_count"):
        raise HandlerError("preimages record count drift")
    by_target: dict[str, dict[str, object]] = {}
    for record in records:
        target = safe_relative(record.get("target", ""))
        if target in by_target:
            raise HandlerError("duplicate preimage target")
        kind = record.get("kind")
        if kind == "absent":
            if set(record) != {"kind", "target", "absolute_target", "preimage"} or record.get("preimage") is not None:
                raise HandlerError("invalid absent preimage record")
        elif kind == "file":
            if set(record) != {"kind", "target", "absolute_target", "preimage", "sha256", "bytes", "mode"}:
                raise HandlerError("invalid file preimage record")
            preimage = resolve_under(plan_root, record["preimage"], must_exist=True)
            if preimage.is_symlink() or not preimage.is_file() or mode(preimage) != int(record["mode"], 8):
                raise HandlerError("frozen file preimage type/mode drift")
            if preimage.stat().st_size != record["bytes"] or sha_file(preimage) != record["sha256"]:
                raise HandlerError("frozen file preimage hash/size drift")
        elif kind == "tree":
            if set(record) != {"kind", "target", "absolute_target", "preimage", "tree_sha256", "files"}:
                raise HandlerError("invalid tree preimage record")
            preimage = resolve_under(plan_root, record["preimage"], must_exist=True)
            planned = [{"path": row["path"], "sha256": row["sha256"], "bytes": row["bytes"], "mode": row["mode"]} for row in record["files"]]
            if tree_inventory(preimage) != planned or normalized_tree_hash(preimage) != record["tree_sha256"]:
                raise HandlerError("frozen tree preimage drift")
        else:
            raise HandlerError("unknown preimage kind")
        if record.get("absolute_target") != str(Path(plan["live_root"]) / target):
            raise HandlerError("preimage absolute target drift")
        by_target[target] = record
    plan_targets = {safe_relative(item["target"]) for item in plan["targets"]}
    if set(by_target) != plan_targets:
        raise HandlerError("preimage target set drift")
    return by_target


def preflight(plan: dict[str, object], plan_root: Path, project_root: Path) -> dict[str, object]:
    plan_root = plan_root.resolve(strict=True)
    project_root = project_root.resolve(strict=True)
    if str(project_root) != plan.get("live_root") or project_root != CANONICAL_LIVE_ROOT:
        raise HandlerError("Live root binding drift")
    validate_scope(plan, project_root)
    verify_evidence(plan, plan_root)
    validate_validation_assets(plan, project_root)
    preimages = load_preimages(plan, plan_root)
    checked = []
    for binding in plan["targets"]:
        source = resolve_under(plan_root, binding["source"], must_exist=True)
        target_rel = safe_relative(binding["target"])
        target = project_root / target_rel
        target_parent = target.parent.resolve(strict=True)
        target_parent.relative_to(project_root)
        if target.is_symlink():
            raise HandlerError(f"target symlink rejected: {target}")
        if binding["kind"] == "skill-tree":
            if tree_inventory(source) != expected_inventory(binding, "post_inventory"):
                raise HandlerError(f"candidate inventory drift: {binding['name']}")
            if normalized_tree_hash(source) != binding["post_tree_sha256"]:
                raise HandlerError(f"candidate tree hash drift: {binding['name']}")
            if binding["operation"] == "create-exact-tree":
                if preimages[target_rel].get("kind") != "absent" or binding.get("preimage") is not None:
                    raise HandlerError("Whiteboard absent preimage binding drift")
                if target.exists() or target.is_symlink() or binding.get("precondition") != "absent":
                    raise HandlerError(f"absent target precondition failed: {target}")
            elif binding["operation"] == "replace-exact-tree":
                frozen = preimages[target_rel]
                if frozen.get("kind") != "tree" or binding.get("preimage") != frozen.get("preimage") or binding.get("preimage_tree_sha256") != frozen.get("tree_sha256"):
                    raise HandlerError("replacement frozen preimage binding drift")
                if not target.is_dir() or mode(target) != 0o755:
                    raise HandlerError(f"replacement tree preimage unavailable/mode drift: {target}")
                if tree_inventory(target) != expected_inventory(binding, "pre_inventory"):
                    raise HandlerError(f"preimage inventory drift: {binding['name']}")
                if normalized_tree_hash(target) != binding["pre_tree_sha256"]:
                    raise HandlerError(f"preimage tree hash drift: {binding['name']}")
            else:
                raise HandlerError("unsupported tree operation")
        else:
            frozen = preimages[target_rel]
            if frozen.get("kind") != "file" or binding.get("preimage") != frozen.get("preimage") or binding.get("preimage_sha256") != frozen.get("sha256"):
                raise HandlerError(f"derived frozen preimage binding drift: {target_rel}")
            if source.is_symlink() or not source.is_file() or target.is_symlink() or not target.is_file():
                raise HandlerError(f"derived path/type drift: {target_rel}")
            if mode(source) != 0o644 or mode(target) != 0o644:
                raise HandlerError(f"derived mode drift: {target_rel}")
            if source.stat().st_size != binding["bytes"] or sha_file(source) != binding["post_sha256"]:
                raise HandlerError(f"derived postimage drift: {target_rel}")
            if sha_file(target) != binding["pre_sha256"]:
                raise HandlerError(f"derived preimage drift: {target_rel}")
        checked.append(target_rel)
    return {"status": "ready", "checked_targets": checked, "target_count": len(checked), "mutation_authority": False}


def copy_file_exact(source: Path, destination: Path, file_mode: int) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
    descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), file_mode)
    try:
        data = source.read_bytes()
        os.write(descriptor, data)
        os.fchmod(descriptor, file_mode)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def copy_tree_exact(source: Path, destination: Path, inventory_rows: list[dict[str, object]]) -> None:
    destination.mkdir(parents=True, mode=0o755)
    for row in inventory_rows:
        rel = safe_relative(row["path"])
        parent = destination / Path(rel).parent
        parent.mkdir(parents=True, exist_ok=True, mode=0o755)
        for directory in [parent, *parent.parents]:
            if directory == destination.parent:
                break
            if destination == directory or destination in directory.parents:
                os.chmod(directory, 0o755)
        copy_file_exact(source / rel, destination / rel, int(str(row["mode"]), 8))
    if tree_inventory(destination) != inventory_rows:
        raise HandlerError(f"staged tree inventory mismatch: {destination}")


def fsync_tree(root: Path) -> None:
    for directory in sorted((path for path in root.rglob("*") if path.is_dir()), reverse=True):
        descriptor = os.open(directory, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    descriptor = os.open(root, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def rename_noreplace(source: Path, target: Path) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        result = libc.renamex_np(os.fsencode(source), os.fsencode(target), 0x4)
    elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, os.fsencode(source), -100, os.fsencode(target), 1)
    else:
        raise HandlerError("atomic no-replace unavailable")
    if result != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))


def rename_exchange(left: Path, right: Path) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        result = libc.renamex_np(os.fsencode(left), os.fsencode(right), 0x2)
    elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, os.fsencode(left), -100, os.fsencode(right), 2)
    else:
        raise HandlerError("atomic exchange unavailable")
    if result != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))


def validate_authorization(auth_path: Path, plan_path: Path, plan: dict[str, object], project_root: Path, handler_path: Path, flag: str) -> None:
    expected_flag = confirmation_token(plan["plan_sha256"])
    if flag != expected_flag:
        raise HandlerError("authorization flag mismatch")
    if auth_path.is_symlink() or not auth_path.is_file() or mode(auth_path) != 0o600:
        raise HandlerError("authorization artifact missing, symlinked, or wrong mode")
    auth = json.loads(auth_path.read_text(encoding="utf-8"))
    expected = {
        "schema": AUTH_SCHEMA,
        "user_approved": True,
        "platform_permission_confirmed": True,
        "apply": True,
        "plan_id": plan["plan_id"],
        "plan_file_sha256": sha_file(plan_path),
        "plan_sha256": plan["plan_sha256"],
        "target_set_sha256": plan["target_set_sha256"],
        "handler_sha256": sha_file(handler_path),
        "live_root": str(project_root),
        "authorization_flag": expected_flag,
    }
    if auth != expected:
        raise HandlerError("authorization artifact binding mismatch")


def prepare_stage(plan: dict[str, object], plan_root: Path, project_root: Path, stage: Path) -> dict[str, object]:
    pre = stage / "preimages"
    post = stage / "postimages"
    pre.mkdir(mode=0o700)
    post.mkdir(mode=0o700)
    frozen_preimages = load_preimages(plan, plan_root)
    items = []
    for index, binding in enumerate(plan["targets"]):
        source = resolve_under(plan_root, binding["source"], must_exist=True)
        target = project_root / safe_relative(binding["target"])
        item = {"binding": binding, "target": target, "index": index}
        if binding["kind"] == "skill-tree":
            postimage = post / f"tree-{index}"
            copy_tree_exact(source, postimage, expected_inventory(binding, "post_inventory"))
            fsync_tree(postimage)
            item["postimage"] = postimage
            if binding["operation"] == "replace-exact-tree":
                preimage = pre / f"tree-{index}"
                frozen = frozen_preimages[binding["target"]]
                frozen_root = resolve_under(plan_root, frozen["preimage"], must_exist=True)
                copy_tree_exact(frozen_root, preimage, expected_inventory(binding, "pre_inventory"))
                fsync_tree(preimage)
                item["preimage"] = preimage
        else:
            preimage = pre / f"file-{index}"
            postimage = post / f"file-{index}"
            frozen = frozen_preimages[binding["target"]]
            frozen_file = resolve_under(plan_root, frozen["preimage"], must_exist=True)
            copy_file_exact(frozen_file, preimage, int(frozen["mode"], 8))
            copy_file_exact(source, postimage, 0o644)
            item.update({"preimage": preimage, "postimage": postimage})
        items.append(item)
    if any(item["target"].parent.stat().st_dev != stage.stat().st_dev for item in items):
        raise HandlerError("cross-filesystem staging rejected")
    fsync_tree(stage)
    return {"items": items}


def postflight(plan: dict[str, object], project_root: Path) -> None:
    for binding in plan["targets"]:
        target = project_root / safe_relative(binding["target"])
        if binding["kind"] == "skill-tree":
            if normalized_tree_hash(target) != binding["post_tree_sha256"] or tree_inventory(target) != expected_inventory(binding, "post_inventory"):
                raise HandlerError(f"tree postgate failed: {binding['target']}")
        elif target.is_symlink() or mode(target) != 0o644 or sha_file(target) != binding["post_sha256"]:
            raise HandlerError(f"derived postgate failed: {binding['target']}")


def run_plan_postgates(plan: dict[str, object], project_root: Path, field: str) -> list[dict[str, object]]:
    if field not in {"postgate_argv_precleanup", "postgate_argv_after_cleanup"}:
        raise HandlerError("unknown postgate phase")
    gates = plan.get(field)
    if not isinstance(gates, list) or not gates:
        raise HandlerError("plan postgate argv missing")
    results = []
    for index, gate in enumerate(gates):
        if not isinstance(gate, dict) or set(gate) != {"argv", "timeout_seconds"}:
            raise HandlerError("postgate contract malformed")
        argv = gate["argv"]
        timeout = gate["timeout_seconds"]
        if not isinstance(argv, list) or not argv or not all(isinstance(item, str) and item for item in argv):
            raise HandlerError("postgate argv malformed")
        if not isinstance(timeout, int) or timeout < 1 or timeout > 900:
            raise HandlerError("postgate timeout malformed")
        try:
            completed = subprocess.run(argv, cwd=project_root, capture_output=True, timeout=timeout, check=False)
        except subprocess.TimeoutExpired as exc:
            raise HandlerError(f"postgate timeout: {index}") from exc
        output = completed.stdout + completed.stderr
        result = {"phase": field, "index": index, "returncode": completed.returncode, "output_sha256": sha_bytes(output), "output_bytes": len(output)}
        results.append(result)
        if completed.returncode != 0:
            raise HandlerError(f"postgate failed: {index}")
    return results


def rollback(committed: list[dict[str, object]]) -> None:
    errors = []
    for item in reversed(committed):
        binding = item["binding"]
        target = item["target"]
        try:
            if binding["kind"] == "derived-file":
                os.replace(item["preimage"], target)
                os.chmod(target, 0o644)
            elif binding["operation"] == "replace-exact-tree":
                rename_exchange(item["postimage"], target)
            else:
                if normalized_tree_hash(target) != binding["post_tree_sha256"]:
                    raise HandlerError("new Whiteboard target drifted before rollback")
                shutil.rmtree(target)
        except Exception as exc:  # rollback must attempt every owned target
            errors.append(f"{binding['target']}:{type(exc).__name__}")
    if errors:
        raise HandlerError("rollback incomplete: " + ",".join(errors))


def reconstruct_rollback_material(plan: dict[str, object], plan_root: Path, stage: Path, committed: list[dict[str, object]]) -> None:
    """Rebuild only rollback inputs after the primary staging tree was removed."""
    frozen = load_preimages(plan, plan_root)
    rollback_root = stage / "rollback"
    rollback_root.mkdir(mode=0o700)
    for item in committed:
        binding = item["binding"]
        record = frozen[binding["target"]]
        if binding["kind"] == "derived-file":
            source = resolve_under(plan_root, record["preimage"], must_exist=True)
            destination = rollback_root / f"file-{item['index']}"
            copy_file_exact(source, destination, int(record["mode"], 8))
            item["preimage"] = destination
        elif binding["operation"] == "replace-exact-tree":
            source = resolve_under(plan_root, record["preimage"], must_exist=True)
            destination = rollback_root / f"tree-{item['index']}"
            copy_tree_exact(source, destination, expected_inventory(binding, "pre_inventory"))
            fsync_tree(destination)
            item["postimage"] = destination
    fsync_tree(rollback_root)


def apply_transaction(plan: dict[str, object], plan_root: Path, project_root: Path, *, authorization_validated: bool = False, postgate: Callable[[], None] | None = None, test_fail_after: int | None = None) -> dict[str, object]:
    if not authorization_validated:
        raise HandlerError("apply transaction requires validated authorization")
    preflight(plan, plan_root, project_root)
    stage = Path(tempfile.mkdtemp(prefix=".paishu-promotion-", dir=project_root))
    committed: list[dict[str, object]] = []
    preserve_stage = False
    primary_stage_removed = False
    try:
        prepared = prepare_stage(plan, plan_root, project_root, stage)
        derived = [item for item in prepared["items"] if item["binding"]["kind"] == "derived-file"]
        replacement = next(item for item in prepared["items"] if item["binding"].get("operation") == "replace-exact-tree")
        creation = next(item for item in prepared["items"] if item["binding"].get("operation") == "create-exact-tree")
        commit_order = [*derived, replacement, creation]
        for count, item in enumerate(commit_order, start=1):
            binding = item["binding"]
            if binding["kind"] == "derived-file":
                os.replace(item["postimage"], item["target"])
                os.chmod(item["target"], 0o644)
            elif binding["operation"] == "replace-exact-tree":
                rename_exchange(item["postimage"], item["target"])
            else:
                rename_noreplace(item["postimage"], item["target"])
            committed.append(item)
            if test_fail_after == count:
                raise HandlerError("injected commit failure")
        postflight(plan, project_root)
        precleanup_results = run_plan_postgates(plan, project_root, "postgate_argv_precleanup")
        shutil.rmtree(stage, ignore_errors=False)
        primary_stage_removed = True
        after_cleanup_results = run_plan_postgates(plan, project_root, "postgate_argv_after_cleanup")
        if postgate is not None:
            postgate()
        return {"status": "applied", "target_count": len(committed), "postgates": [*precleanup_results, *after_cleanup_results], "rollback_performed": False, "live_touched": True, "current_touched": False}
    except Exception:
        try:
            if primary_stage_removed:
                stage = Path(tempfile.mkdtemp(prefix=".paishu-rollback-", dir=project_root))
                reconstruct_rollback_material(plan, plan_root, stage, committed)
            rollback(committed)
            preflight(plan, plan_root, project_root)
        except Exception:
            preserve_stage = True
            raise
        raise
    finally:
        if not preserve_stage and stage.exists():
            shutil.rmtree(stage, ignore_errors=False)


def require_handler_metadata(handler_path: Path) -> None:
    metadata_path = handler_path.with_name("handler-metadata.json")
    if metadata_path.is_symlink() or not metadata_path.is_file():
        raise HandlerError("handler metadata unavailable")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if metadata.get("schema") != HANDLER_SCHEMA or metadata.get("mutation_authority") is not False:
        raise HandlerError("handler metadata boundary drift")
    if metadata.get("handler_sha256") != sha_file(handler_path):
        raise HandlerError("handler file drift")


def main() -> int:
    parser = argparse.ArgumentParser()
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--check", action="store_true", help="read-only preflight; default")
    mode_group.add_argument("--apply", action="store_true", help="apply only with exact external authorization")
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--live-root", type=Path, required=True)
    parser.add_argument("--authorization", type=Path)
    parser.add_argument("--authorization-flag")
    args = parser.parse_args()
    try:
        project_root = args.live_root.resolve(strict=True)
        plan_path = args.plan.resolve(strict=True)
        handler_path = Path(__file__).resolve(strict=True)
        require_handler_metadata(handler_path)
        plan = load_bound_plan(plan_path)
        validate_handler_binding(plan, handler_path, plan_path.parent)
        result = preflight(plan, plan_path.parent, project_root)
        if args.apply:
            if args.authorization is None or args.authorization_flag is None:
                raise HandlerError("apply requires authorization artifact and flag")
            validate_authorization(args.authorization, plan_path, plan, project_root, handler_path, args.authorization_flag)
            result = apply_transaction(plan, plan_path.parent, project_root, authorization_validated=True)
        elif args.authorization is not None or args.authorization_flag is not None:
            raise HandlerError("authorization inputs are invalid in check mode")
        result.update({"mode": "apply" if args.apply else "check", "plan_sha256": plan["plan_sha256"], "handler_mutation_authority": False})
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (HandlerError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "blocked", "error_class": type(exc).__name__, "mode": "apply" if args.apply else "check", "handler_mutation_authority": False}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
