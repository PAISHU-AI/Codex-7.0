#!/usr/bin/env python3
"""Exact no-backup removal of the two approved hatch-pet trees."""

import hashlib
import json
import os
import stat
import zipfile
from pathlib import Path


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
LIVE = Path("/Users/hinchamtsang/.codex/skills/hatch-pet")
STAGING = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s8-hatch-pet-intake-blocker/staging/hatch-pet"
RECEIPT = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s8-hatch-pet-intake-blocker/REMOVAL-RECEIPT.json"
EXPECTED_TREE = "sha256:63365aa2c61847edd32d7c23faeb1d6478ba35f9341892ace0a3f8a504473067"
EXPECTED_FILES = 29
EXPECTED_DIRS = 4
PLAN_SHA = "sha256:793c8b0078acdbf0bb1fecf6d7b576e899116dea1c785b977a8451ddf8584ad2"
PLAN_DIGEST = "sha256:f40e474cc09903738d7566da33b02904677d7bb8ade9ea3cb86c1502cd7b5381"
EVALUATION_SHA = "sha256:fa904247ecef929aca057076af093cd57327f7d52e0192c5e93e6c7d71b9d62b"


def tree_state(root: Path) -> tuple[str, int, int]:
    info = os.lstat(root)
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        raise RuntimeError("unsafe_root")
    rows = []
    directories = 0
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        item = os.lstat(path)
        if stat.S_ISLNK(item.st_mode):
            raise RuntimeError("symlink_rejected")
        if stat.S_ISDIR(item.st_mode):
            directories += 1
        elif stat.S_ISREG(item.st_mode):
            data = path.read_bytes()
            rows.append({
                "relative_path": relative,
                "sha256": "sha256:" + hashlib.sha256(data).hexdigest(),
                "mode": stat.S_IMODE(item.st_mode),
                "size": len(data),
            })
        else:
            raise RuntimeError("special_entry_rejected")
    digest = "sha256:" + hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return digest, len(rows), directories


def verify_tree(root: Path) -> None:
    digest, files, directories = tree_state(root)
    if (digest, files, directories) != (EXPECTED_TREE, EXPECTED_FILES, EXPECTED_DIRS):
        raise RuntimeError("tree_binding_mismatch")


def contains_reference(root: Path, excluded: Path | None = None) -> bool:
    if not root.exists():
        return False
    for path in root.rglob("*"):
        if excluded is not None:
            try:
                path.resolve(strict=False).relative_to(excluded.resolve(strict=False))
                continue
            except ValueError:
                pass
        try:
            item = os.lstat(path)
        except OSError:
            continue
        if stat.S_ISLNK(item.st_mode) or not stat.S_ISREG(item.st_mode) or item.st_size > 2 * 1024 * 1024:
            continue
        if b"hatch-pet" in path.read_bytes():
            return True
    return False


def verify_no_references() -> None:
    portable_target = PROJECT / "portable-runtime/.codex/skills/hatch-pet"
    if portable_target.exists() or portable_target.is_symlink():
        raise RuntimeError("portable_target_exists")
    live_skills = Path("/Users/hinchamtsang/.codex/skills")
    for child in live_skills.iterdir():
        if child.name == "hatch-pet":
            continue
        if contains_reference(child):
            raise RuntimeError("external_live_reference")
    for relative in ("portable-runtime", "00_RUNTIME_GOVERNANCE/manifests", "scripts", "docs"):
        if contains_reference(PROJECT / relative, excluded=PROJECT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s8-hatch-pet-intake-blocker"):
            raise RuntimeError("project_reference")
    archive = PROJECT / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
    with zipfile.ZipFile(archive) as bundle:
        if any("hatch-pet" in name.split("/") for name in bundle.namelist()):
            raise RuntimeError("current_zip_reference")


def remove_tree(root: Path) -> None:
    verify_tree(root)
    paths = sorted(root.rglob("*"), key=lambda path: len(path.parts), reverse=True)
    for path in paths:
        item = os.lstat(path)
        if stat.S_ISREG(item.st_mode) and not stat.S_ISLNK(item.st_mode):
            os.unlink(path)
        elif stat.S_ISDIR(item.st_mode) and not stat.S_ISLNK(item.st_mode):
            os.rmdir(path)
        else:
            raise RuntimeError("entry_changed_during_removal")
    os.rmdir(root)
    if root.exists() or root.is_symlink():
        raise RuntimeError("root_removal_failed")


def write_receipt() -> None:
    if RECEIPT.exists() or RECEIPT.is_symlink():
        raise RuntimeError("receipt_exists")
    payload = {
        "schema_version": "paishu-skill-health/live-only-skill-exact-removal-receipt-v1",
        "state": "REMOVED",
        "plan_sha256": PLAN_SHA,
        "plan_digest": PLAN_DIGEST,
        "intake_evaluation_sha256": EVALUATION_SHA,
        "tree_digest": EXPECTED_TREE,
        "live_root_removed": True,
        "staging_root_removed": True,
        "archive_created": False,
        "backup_created": False,
        "trash_used": False,
        "quarantine_created": False,
        "rollback_available": False,
        "other_live_skills_mutated": 0,
        "portable_writes": 0,
        "current_writes": 0,
    }
    descriptor = os.open(RECEIPT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        data = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        os.write(descriptor, data)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def main() -> None:
    verify_tree(LIVE)
    verify_tree(STAGING)
    verify_no_references()
    remove_tree(LIVE)
    verify_tree(STAGING)
    remove_tree(STAGING)
    write_receipt()
    print(json.dumps({"state": "REMOVED", "live_root_removed": True, "staging_root_removed": True, "rollback_available": False}, sort_keys=True))


if __name__ == "__main__":
    main()
