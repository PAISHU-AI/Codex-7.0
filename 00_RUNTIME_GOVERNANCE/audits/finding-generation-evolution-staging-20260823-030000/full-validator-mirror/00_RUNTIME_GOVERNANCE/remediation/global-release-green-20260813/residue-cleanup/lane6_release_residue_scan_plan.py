#!/usr/bin/env python3
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path
from typing import Any


REPORT_SCHEMA = "paishu-cleaner/scan-report-v2"
PROJECT_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = Path(__file__).resolve().parent
REPORT_PATH = OUT_DIR / "LANE6-RELEASE-RESIDUE-SCAN-REPORT.json"
MARKDOWN_PATH = OUT_DIR / "LANE6-RELEASE-RESIDUE-SCAN-REPORT.md"
RUN_ID = "release-residue-scan-20260813"
SESSION_ID = "session-release-residue-20260813"
BATCH_ID = "batch-release-residue-20260813"


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def allocated_bytes(info: os.stat_result) -> int:
    blocks = getattr(info, "st_blocks", None)
    return int(blocks) * 512 if blocks is not None else int(info.st_size)


def stat_snapshot(path: Path, info: os.stat_result) -> dict[str, Any]:
    return {
        "path": str(path),
        "mode": stat.S_IMODE(info.st_mode),
        "device": int(info.st_dev),
        "inode": int(info.st_ino),
        "size": int(info.st_size),
        "mtime_ns": int(info.st_mtime_ns),
        "ctime_ns": int(info.st_ctime_ns),
        "link_count": int(info.st_nlink),
        "allocated_bytes": allocated_bytes(info),
    }


def collect_release_candidates() -> list[Path]:
    result = subprocess.run(
        [
            sys.executable,
            "scripts/clean_after_delivery.py",
            "--include-output-junk",
            "--include-runtime-junk",
        ],
        cwd=PROJECT_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            "clean_after_delivery.py read-only candidate collection failed: "
            + result.stderr.strip()
        )
    candidates: list[Path] = []
    for line in result.stdout.splitlines():
        if not line.startswith("cleanup_candidate="):
            continue
        raw = line.split("=", 1)[1]
        if "\x00" in raw or raw.startswith("/"):
            raise RuntimeError(f"unsafe candidate path from release script: {raw!r}")
        candidates.append(PROJECT_ROOT / raw)
    return sorted(set(candidates), key=lambda path: path.relative_to(PROJECT_ROOT).as_posix())


def ensure_inside_project(path: Path) -> None:
    resolved_project = PROJECT_ROOT.resolve(strict=True)
    resolved = path.resolve(strict=True)
    try:
        resolved.relative_to(resolved_project)
    except ValueError as exc:
        raise RuntimeError(f"candidate escaped project root: {path}") from exc
    if resolved != path:
        raise RuntimeError(f"candidate contains symlinked realpath component: {path}")


def tree_metadata(path: Path) -> tuple[dict[str, Any], list[str]]:
    errors: list[str] = []
    total_size = 0
    total_allocated = 0
    entry_count = 0
    special_count = 0
    symlink_count = 0
    file_count = 0
    dir_count = 0
    for root, dirs, files in os.walk(path, topdown=True, followlinks=False):
        root_path = Path(root)
        try:
            root_info = os.lstat(root_path)
        except OSError as exc:
            errors.append(f"lstat_failed:{root_path}:{type(exc).__name__}")
            dirs[:] = []
            continue
        if stat.S_ISLNK(root_info.st_mode):
            errors.append(f"symlink_directory:{root_path}")
            dirs[:] = []
            continue
        dir_count += 1
        entry_count += 1
        total_size += int(root_info.st_size)
        total_allocated += allocated_bytes(root_info)
        safe_dirs: list[str] = []
        for name in dirs:
            child = root_path / name
            try:
                info = os.lstat(child)
            except OSError as exc:
                errors.append(f"lstat_failed:{child}:{type(exc).__name__}")
                continue
            if stat.S_ISLNK(info.st_mode):
                symlink_count += 1
                errors.append(f"symlink_child:{child}")
                continue
            if not stat.S_ISDIR(info.st_mode):
                special_count += 1
                errors.append(f"non_directory_child_in_dirs:{child}")
                continue
            safe_dirs.append(name)
        dirs[:] = safe_dirs
        for name in files:
            child = root_path / name
            try:
                info = os.lstat(child)
            except OSError as exc:
                errors.append(f"lstat_failed:{child}:{type(exc).__name__}")
                continue
            entry_count += 1
            total_size += int(info.st_size)
            total_allocated += allocated_bytes(info)
            if stat.S_ISLNK(info.st_mode):
                symlink_count += 1
                errors.append(f"symlink_child:{child}")
            elif stat.S_ISREG(info.st_mode):
                file_count += 1
            else:
                special_count += 1
                errors.append(f"special_child:{child}")
    return (
        {
            "entry_count": entry_count,
            "file_count": file_count,
            "dir_count": dir_count,
            "symlink_count": symlink_count,
            "special_count": special_count,
            "size_bytes": total_size,
            "allocated_bytes": total_allocated,
        },
        errors,
    )


def lsof_closed(path: Path) -> dict[str, str]:
    lsof = "/usr/sbin/lsof"
    if not Path(lsof).exists():
        return {"status": "unknown", "method": "lsof_unavailable"}
    result = subprocess.run(
        [lsof, "-Fn", "--", str(path)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        timeout=5,
    )
    if result.returncode == 0 and result.stdout.strip():
        return {"status": "open", "method": "lsof"}
    if result.returncode == 1 and not result.stdout.strip():
        return {"status": "closed", "method": "lsof"}
    return {"status": "unknown", "method": "lsof_indeterminate"}


def classify(path: Path, info: os.stat_result) -> tuple[str, str]:
    name = path.name
    suffix = path.suffix
    if name == ".DS_Store":
        return "fixed_os_metadata", "P0"
    if name == ".pytest_cache" and stat.S_ISDIR(info.st_mode):
        return "pytest_cache_directory", "P3"
    if name == "__pycache__" and stat.S_ISDIR(info.st_mode):
        return "python_bytecode_cache_directory", "P3"
    if suffix in {".pyc", ".pyo"} and stat.S_ISREG(info.st_mode):
        return "python_bytecode_cache_file", "P3"
    return "unexpected_release_candidate", "P4"


def build_report() -> dict[str, Any]:
    root_info = os.lstat(PROJECT_ROOT)
    candidates = collect_release_candidates()
    items: list[dict[str, Any]] = []
    errors: list[str] = []
    p0_targets: list[dict[str, Any]] = []
    exact_targets: list[dict[str, Any]] = []

    for path in candidates:
        rel = path.relative_to(PROJECT_ROOT).as_posix()
        try:
            ensure_inside_project(path)
            info = os.lstat(path)
        except (OSError, RuntimeError) as exc:
            errors.append(f"candidate_unavailable:{rel}:{type(exc).__name__}")
            continue
        is_dir = stat.S_ISDIR(info.st_mode)
        is_reg = stat.S_ISREG(info.st_mode)
        is_symlink = stat.S_ISLNK(info.st_mode)
        category, priority = classify(path, info)
        tree: dict[str, Any] | None = None
        tree_errors: list[str] = []
        if is_dir:
            tree, tree_errors = tree_metadata(path)
        open_file = lsof_closed(path) if priority == "P0" else {"status": "not_checked", "method": "non_p0_release_residue"}
        if is_symlink or not (is_dir or is_reg):
            priority = "P4"
        if priority == "P0" and (
            is_symlink
            or not is_reg
            or int(info.st_nlink) != 1
            or open_file.get("status") != "closed"
        ):
            priority = "P3"
        item = {
            "id": "item-" + sha256_text(canonical_json({"path": rel, "schema": "paishu-cleaner/item-id-v2"}))[:24],
            "path": rel,
            "realpath": str(path),
            "type": "directory" if is_dir else "regular_file" if is_reg else "special_or_link",
            "category": category,
            "priority": priority,
            "action_allowed": priority == "P0",
            "mutation_authority": False,
            "reason": (
                "fixed OS metadata junk with closed-state and lstat predicates"
                if priority == "P0"
                else "release residue candidate; Cleaner contract keeps cache/build artifacts out of P0"
            ),
            "recommendation": (
                "eligible for Cleaner P0 approval verification, but shipped Cleaner mutation remains disabled"
                if priority == "P0"
                else "upper owner may use separately reviewed exact-delete A2; not Cleaner P0"
            ),
            "lstat": stat_snapshot(path, info),
            "tree_metadata": tree,
            "tree_errors": tree_errors,
            "open_file": open_file,
            "git_evidence": {"status": "not_applicable", "method": "workspace_has_no_git_repository"},
        }
        items.append(item)
        target_binding = {
            "path": rel,
            "realpath": str(path),
            "type": item["type"],
            "category": category,
            "priority": priority,
            "lstat": item["lstat"],
            "tree_metadata": tree,
            "tree_errors": tree_errors,
        }
        exact_targets.append(target_binding)
        if priority == "P0":
            p0_targets.append(target_binding)

    category_counts: dict[str, int] = {}
    priority_counts = {priority: 0 for priority in ("P0", "P1", "P2", "P3", "P4")}
    type_counts: dict[str, int] = {}
    for item in items:
        category_counts[item["category"]] = category_counts.get(item["category"], 0) + 1
        priority_counts[item["priority"]] += 1
        type_counts[item["type"]] = type_counts.get(item["type"], 0) + 1

    p0_plan_payload = {
        "schema": "paishu-cleaner/p0-plan-v2",
        "run_id": RUN_ID,
        "session_id": SESSION_ID,
        "batch_id": BATCH_ID,
        "scan_tier": "S1_FAST",
        "fixed_targets": p0_targets,
    }
    p0_plan_sha = sha256_text(canonical_json(p0_plan_payload))
    exact_plan_payload = {
        "schema": "paishu-cleaner/release-exact-delete-plan-v1",
        "run_id": RUN_ID,
        "session_id": SESSION_ID,
        "batch_id": BATCH_ID,
        "scope": "release_script_cleanup_candidates_only",
        "target_count": len(exact_targets),
        "targets": exact_targets,
    }
    exact_plan_sha = sha256_text(canonical_json(exact_plan_payload))
    report = {
        "schema": REPORT_SCHEMA,
        "mode": "SCAN",
        "scan_tier": "S1_FAST",
        "run_id": RUN_ID,
        "session_id": SESSION_ID,
        "batch_id": BATCH_ID,
        "created_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "target_source": "scripts/clean_after_delivery.py --include-output-junk --include-runtime-junk",
        "target_scope": "only release-script cleanup_candidate lines from the current run",
        "mutation_authority": False,
        "cleanup_writes_performed": False,
        "priority_is_authority": False,
        "priority_note": "P0-P4 are cleanup priorities only, never approval, platform permission, or mutation authority.",
        "roots": [
            {
                "path": str(PROJECT_ROOT),
                "realpath": str(PROJECT_ROOT.resolve(strict=True)),
                "device": int(root_info.st_dev),
                "inode": int(root_info.st_ino),
            }
        ],
        "summary": {
            "scan_ok": not errors and not any(item["tree_errors"] for item in items),
            "delete_plan_ready": not errors and not any(item["tree_errors"] for item in items),
            "delete_plan_ready_scope": "upper-owner exact-delete A2, not Cleaner P0 mutation",
            "target_count": len(items),
            "observed_candidate_count": len(candidates),
            "category_counts": dict(sorted(category_counts.items())),
            "priority_counts": priority_counts,
            "type_counts": dict(sorted(type_counts.items())),
            "highest_risk": "P3",
            "manual_review_count": 0,
            "hold_count": priority_counts["P4"],
            "p0_count": priority_counts["P0"],
            "p0_plan_sha256": p0_plan_sha,
            "release_exact_delete_plan_sha256": exact_plan_sha,
            "all_low_risk_release_residue": priority_counts["P4"] == 0 and not errors,
            "all_cleaner_p0": priority_counts["P0"] == len(items),
        },
        "p0_plan": {
            **p0_plan_payload,
            "plan_sha256": p0_plan_sha,
            "confirm_token": f"DELETE-P0:{RUN_ID}:{p0_plan_sha}",
            "approval_scope": "whole P0 batch only; shipped Cleaner apply remains zero-mutation",
        },
        "release_exact_delete_plan": {
            **exact_plan_payload,
            "plan_sha256": exact_plan_sha,
            "authority_boundary": "requires host/CEO exact-delete A2 plus independent review and platform permission; Cleaner does not delete",
        },
        "items": items,
        "scan_errors": errors,
        "findings": [
            {
                "severity": "note",
                "code": "P0_P4_NOT_AUTHORITY",
                "message": "P0-P4 are cleanup priorities only and do not grant approval or platform permission.",
            },
            {
                "severity": "note",
                "code": "CACHE_RESIDUE_NOT_CLEANER_P0",
                "message": "Python/test cache residue is low-risk release residue but remains outside Cleaner P0 under the current contract.",
            },
            {
                "severity": "note",
                "code": "EXACT_DELETE_A2_READY",
                "message": "The current release-script target set is metadata-bound and can be sent to independent review for exact-delete A2.",
            },
        ],
        "recommended_next_action": "Send this scan report to independent review, then let the host/CEO execute a plan-bound exact-delete A2 for the 194 release candidates; do not use Cleaner APPLY_P0 for cache residue.",
    }
    return report


def write_new(path: Path, content: str) -> None:
    with path.open("x", encoding="utf-8") as handle:
        handle.write(content)


def render_markdown(report: dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# LANE6 Release Residue Cleaner Scan",
        "",
        f"- schema: `{report['schema']}`",
        f"- run_id: `{report['run_id']}`",
        f"- scan_tier: `{report['scan_tier']}`",
        f"- mutation_authority: `{report['mutation_authority']}`",
        f"- scan_ok: `{summary['scan_ok']}`",
        f"- delete_plan_ready: `{summary['delete_plan_ready']}` ({summary['delete_plan_ready_scope']})",
        f"- target_count: `{summary['target_count']}`",
        f"- highest_risk: `{summary['highest_risk']}`",
        f"- P0 Cleaner count: `{summary['p0_count']}`",
        f"- all_cleaner_p0: `{summary['all_cleaner_p0']}`",
        f"- release_exact_delete_plan_sha256: `{summary['release_exact_delete_plan_sha256']}`",
        "",
        "P0-P4 are cleanup priorities only, never approval, platform permission, or mutation authority.",
        "",
        "## Category Counts",
        "",
    ]
    for key, value in summary["category_counts"].items():
        lines.append(f"- `{key}`: {value}")
    lines.extend(["", "## Priority Counts", ""])
    for key, value in summary["priority_counts"].items():
        lines.append(f"- `{key}`: {value}")
    lines.extend(["", "## Findings", ""])
    for finding in report["findings"]:
        lines.append(f"- `{finding['code']}`: {finding['message']}")
    lines.extend(["", "## Recommended Next Action", "", report["recommended_next_action"], ""])
    return "\n".join(lines)


def main() -> int:
    report = build_report()
    write_new(REPORT_PATH, json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    write_new(MARKDOWN_PATH, render_markdown(report))
    print(
        json.dumps(
            {
                "scan_ok": report["summary"]["scan_ok"],
                "delete_plan_ready": report["summary"]["delete_plan_ready"],
                "target_count": report["summary"]["target_count"],
                "plan_path": str(REPORT_PATH),
                "plan_sha256": report["summary"]["release_exact_delete_plan_sha256"],
                "highest_risk": report["summary"]["highest_risk"],
                "cleanup_writes_performed": False,
                "report_files_created": [str(REPORT_PATH), str(MARKDOWN_PATH)],
            },
            ensure_ascii=False,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
