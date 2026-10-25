#!/usr/bin/env python3
"""Apply the exact, pre-hash-bound five-Skill Live retirement plan."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import uuid


PROJECT = Path(__file__).resolve().parents[3]
PLAN = Path(__file__).with_name("LIVE-RETIREMENT-PLAN.json")
PORTABLE_SKILLS = PROJECT / "portable-runtime/.codex/skills"
PORTABLE_AGENTS = PROJECT / "portable-runtime/.codex/agents"
LIVE_SKILLS = Path.home() / ".codex/skills"
LIVE_AGENTS = Path.home() / ".codex/agents"
EXPECTED_DIGEST = "0a6d146be59555576dfdc58a45311814a23bd86068e68384d2c9e3cb6c65d724"
OLD_NAMES = {
    "skill-forge",
    "single-file-skill-forge",
    "anthropic-skill-creator",
    "superpowers-writing-skills",
    "37-skill-distillation-pro",
}


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_info(root: Path) -> dict[str, object]:
    digest = hashlib.sha256()
    count = 0
    symlinks: list[str] = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            symlinks.append(str(path.relative_to(root)))
            continue
        if path.is_file():
            count += 1
            relative = path.relative_to(root).as_posix().encode()
            content = path.read_bytes()
            digest.update(len(relative).to_bytes(8, "big"))
            digest.update(relative)
            digest.update(len(content).to_bytes(8, "big"))
            digest.update(content)
    return {"sha256": digest.hexdigest(), "file_count": count, "symlinks": symlinks}


def atomic_copy(source: Path, target: Path, expected_pre: str | None = None) -> None:
    if target.is_symlink():
        raise ValueError(f"symlink target: {target}")
    if expected_pre is not None and (not target.is_file() or file_hash(target) != expected_pre):
        raise ValueError(f"target drift: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.parent / f".{target.name}.retire-{uuid.uuid4().hex}"
    try:
        temporary.write_bytes(source.read_bytes())
        if file_hash(temporary) != file_hash(source):
            raise ValueError(f"temporary copy mismatch: {target}")
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> None:
    plan = json.loads(PLAN.read_text())
    digest = plan.pop("digest_sha256")
    canonical = json.dumps(plan, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    if digest != EXPECTED_DIGEST or hashlib.sha256(canonical).hexdigest() != digest:
        raise ValueError("plan digest drift")
    factory = plan["factory"]
    source_factory = Path(factory["source"])
    target_factory = Path(factory["target"])
    if source_factory != PORTABLE_SKILLS / "professional-skill-factory" or target_factory != LIVE_SKILLS / "professional-skill-factory":
        raise ValueError("factory path mismatch")
    if tree_info(source_factory) != factory["source_tree"] or tree_info(target_factory) != factory["target_pre_tree"]:
        raise ValueError("factory prestate drift")
    source_files = {path.relative_to(source_factory): path for path in source_factory.rglob("*") if path.is_file()}
    target_files = {path.relative_to(target_factory): path for path in target_factory.rglob("*") if path.is_file()}
    if not set(target_files) <= set(source_files):
        raise ValueError("factory update would remove an existing file")
    if len(plan["file_replacements"]) != 8:
        raise ValueError("unexpected replacement count")
    for item in plan["file_replacements"]:
        source = Path(item["source"])
        target = Path(item["target"])
        valid_pair = (
            source.is_relative_to(PORTABLE_SKILLS) and target.is_relative_to(LIVE_SKILLS)
        ) or (
            source.is_relative_to(PORTABLE_AGENTS) and target.is_relative_to(LIVE_AGENTS)
        )
        if not valid_pair or source.is_symlink() or target.is_symlink():
            raise ValueError(f"path boundary or symlink: {item}")
        if file_hash(source) != item["source_sha256"] or file_hash(target) != item["target_pre_sha256"]:
            raise ValueError(f"file prestate drift: {target}")
    deletions = plan["directory_deletions"]
    if len(deletions) != 5 or {item["name"] for item in deletions} != OLD_NAMES:
        raise ValueError("unexpected deletion set")
    for item in deletions:
        target = Path(item["target"])
        if target != LIVE_SKILLS / item["name"] or tree_info(target) != item["pre"] or item["pre"]["symlinks"]:
            raise ValueError(f"deletion prestate drift: {target}")

    factory_written = 0
    for relative, source in source_files.items():
        target = target_factory / relative
        if not target.is_file() or source.read_bytes() != target.read_bytes():
            atomic_copy(source, target)
            factory_written += 1
    if tree_info(target_factory) != factory["source_tree"]:
        raise ValueError("factory poststate mismatch")
    for item in plan["file_replacements"]:
        source = Path(item["source"])
        target = Path(item["target"])
        atomic_copy(source, target, item["target_pre_sha256"])
        if file_hash(target) != item["source_sha256"]:
            raise ValueError(f"file poststate mismatch: {target}")
    for item in deletions:
        target = Path(item["target"])
        if tree_info(target) != item["pre"]:
            raise ValueError(f"deletion drift before apply: {target}")
        shutil.rmtree(target)
    if any((LIVE_SKILLS / name).exists() for name in OLD_NAMES):
        raise ValueError("old Skill remains after deletion")
    print(json.dumps({"ok": True, "plan_digest_sha256": digest, "factory_files_written": factory_written, "files_replaced": len(plan["file_replacements"]), "old_skill_directories_deleted": len(deletions)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
