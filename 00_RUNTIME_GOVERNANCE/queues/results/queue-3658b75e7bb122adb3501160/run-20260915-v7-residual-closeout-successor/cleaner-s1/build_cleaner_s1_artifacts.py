#!/usr/bin/env python3
"""Build an exact-scope Cleaner S1 report and frozen deletion candidates."""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import os
import stat
import sys
from pathlib import Path
from typing import Any


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
HANDOFF = PROJECT / (
    "00_RUNTIME_GOVERNANCE/queues/results/queue-3658b75e7bb122adb3501160/"
    "run-20260915-v7-residual-closeout-successor/residual-closeout-plan/"
    "CLEANER-HANDOFF.json"
)
OUTPUT = Path(__file__).resolve().parent
ENGINE_PATH = Path(
    "/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py"
)
EXPECTED_HANDOFF_DIGEST = (
    "987b73b6e3cd69a485dd5533add08e367c0e101eab13ae00a91e4b337cfc297c"
)
RUN_ID = "run-20260915-v7-residual-cleaner-s1-current"
SESSION_ID = "session-20260915-v7-residual-cleaner-s1"
BATCH_ID = "batch-20260915-v7-residual-cleaner-s1"


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    ).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def file_sha(path: Path) -> str:
    with path.open("rb") as handle:
        value = hashlib.sha256()
        while chunk := handle.read(1024 * 1024):
            value.update(chunk)
    return value.hexdigest()


def load_engine() -> Any:
    spec = importlib.util.spec_from_file_location("paishu_cleanup_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cleaner engine import spec unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_new_json(path: Path, value: Any) -> None:
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", closefd=False) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
    finally:
        os.close(fd)


def current_row(path: Path) -> dict[str, Any]:
    info = path.lstat()
    if stat.S_ISREG(info.st_mode):
        kind = "file"
        content_sha256 = file_sha(path)
    elif stat.S_ISDIR(info.st_mode):
        kind = "directory"
        content_sha256 = None
    else:
        kind = "other"
        content_sha256 = None
    return {
        "absolute_path": str(path),
        "relative_path": str(path.relative_to(PROJECT)),
        "kind": kind,
        "mode": stat.S_IMODE(info.st_mode),
        "size": int(info.st_size),
        "sha256": content_sha256,
        "device": int(info.st_dev),
        "inode": int(info.st_ino),
        "mtime_ns": int(info.st_mtime_ns),
        "nlink": int(info.st_nlink),
        "realpath": os.path.realpath(path),
    }


def diff_rows(expected: list[dict[str, Any]], current: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_path = {row["absolute_path"]: row for row in current}
    fields = ("kind", "mode", "size", "sha256", "device", "inode", "mtime_ns")
    result: list[dict[str, Any]] = []
    for old in expected:
        path = old["absolute_path"]
        now = by_path.get(path)
        if now is None:
            result.append({"path": path, "changes": {"state": ["present", "missing"]}})
            continue
        changes = {
            field: [old.get(field), now.get(field)]
            for field in fields
            if old.get(field) != now.get(field)
        }
        if changes:
            result.append({"path": path, "changes": changes})
    return result


def main() -> None:
    engine = load_engine()
    handoff = json.loads(HANDOFF.read_text(encoding="utf-8"))
    declared_digest = handoff.get("handoff_digest")
    core = dict(handoff)
    core.pop("handoff_digest", None)
    computed_digest = digest(core)
    if declared_digest != EXPECTED_HANDOFF_DIGEST or computed_digest != EXPECTED_HANDOFF_DIGEST:
        raise SystemExit("Cleaner handoff semantic digest drift")
    if handoff.get("route_contract") != "CLEANER_SCOPE_V1":
        raise SystemExit("Cleaner route contract mismatch")
    if handoff.get("mode") != "SCAN" or handoff.get("scan_tier") != "S1_FAST":
        raise SystemExit("Cleaner mode/tier mismatch")
    if handoff.get("mutation_authority") is not False:
        raise SystemExit("handoff unexpectedly carries mutation authority")

    root = Path(handoff["scope"]["root"])
    if root != PROJECT:
        raise SystemExit("bounded root mismatch")
    expected_rows = handoff["scope"]["exact_candidates"]
    expected_paths = [Path(row["absolute_path"]) for row in expected_rows]
    if len(expected_paths) != 7 or len(set(expected_paths)) != 7:
        raise SystemExit("exact candidate set must contain seven unique input rows")
    if any(not path.is_relative_to(PROJECT) for path in expected_paths):
        raise SystemExit("candidate escaped bounded root")

    current_rows = [current_row(path) for path in expected_paths]
    drift = diff_rows(expected_rows, current_rows)
    pycache = PROJECT / "tests/__pycache__"
    pycache_files = sorted(
        path for path in expected_paths if path.parent == pycache and path.suffix == ".pyc"
    )
    current_children = sorted(path.name for path in pycache.iterdir())
    if current_children != [path.name for path in pycache_files]:
        raise SystemExit("pycache membership drifted beyond the authorized candidate set")

    effective_paths = [
        PROJECT / ".DS_Store",
        PROJECT / "PAISHU标识/.DS_Store",
        pycache,
    ]
    effective_set = set(effective_paths)

    original_scan = engine._ScanBuilder.scan

    def exact_scope_scan(builder: Any) -> None:
        context = builder.contexts[0]
        for path in effective_paths:
            info = os.lstat(path)
            if stat.S_ISDIR(info.st_mode):
                category = engine._category_for_dir(str(path))
            else:
                age_days = max(0.0, (builder.now.timestamp() - info.st_mtime) / 86400.0)
                category = engine._category_for_file(
                    str(path), age_days, builder.log_age_days
                )
            if category is None:
                raise engine.CleanupSafetyError(f"exact candidate lost Cleaner category: {path}")
            age_days = max(0.0, (builder.now.timestamp() - info.st_mtime) / 86400.0)
            builder._add_candidate(
                str(path), context, info, category[0], category[1], age_days
            )
        builder.entries_seen = len(current_rows)
        builder.completed_roots = [context.path]
        builder.reference_audit["status"] = "disabled_fast_tier"

    engine._ScanBuilder.scan = exact_scope_scan
    try:
        report, _ = engine.scan_roots(
            [str(PROJECT)],
            run_id=RUN_ID,
            session_id=SESSION_ID,
            batch_id=BATCH_ID,
            scan_tier="S1_FAST",
            max_entries=50_000,
            time_budget_seconds=60,
            now=dt.datetime.now(dt.timezone.utc),
        )
    finally:
        engine._ScanBuilder.scan = original_scan

    if {Path(item["path"]) for item in report["items"]} != effective_set:
        raise SystemExit("formal report did not preserve the exact effective candidate set")
    report["scope_binding"] = {
        "schema": "paishu-cleaner/exact-scope-binding-v1",
        "handoff_path": str(HANDOFF),
        "handoff_file_sha256": file_sha(HANDOFF),
        "handoff_semantic_digest": computed_digest,
        "bounded_root": str(PROJECT),
        "input_candidate_count": len(current_rows),
        "effective_candidate_count": len(effective_paths),
        "exact_input_rows": current_rows,
        "parent_child_deduplication": {
            "applied": True,
            "parent": str(pycache),
            "children": [str(path) for path in pycache_files],
            "report_representation": "one logical build/cache candidate; children are not double-counted as scan items",
        },
        "handoff_drift": {
            "detected": bool(drift),
            "stale_rows": drift,
            "handling": "fresh_current_state_reaudit; old candidate hashes were not inherited",
        },
        "scan_method": "formal Cleaner engine with exact candidate walker; no whole-root traversal",
    }
    report["cleanup_writes_performed"] = False
    report["writes_performed"] = False
    report["mutation_authority"] = False
    engine._validate_report(report)
    markdown = engine.render_markdown(report)
    markdown += (
        "\n## 精确范围绑定\n\n"
        f"- 输入候选: `{len(current_rows)}`；父子去重后逻辑候选: `{len(effective_paths)}`。\n"
        f"- Handoff 语义摘要: `{computed_digest}`。\n"
        f"- 输入漂移: `{'detected_and_reaudited' if drift else 'none'}`。\n"
        "- 本次未遍历整个项目，只核验 handoff 的精确候选及必要安全证据。\n"
        "- 写入仅限本报告与冻结计划；未删除、移动、改名或改写候选。\n"
    )

    report_path = OUTPUT / "SCAN-REPORT.json"
    markdown_path = OUTPUT / "SCAN-REPORT.md"
    engine._write_output(
        str(report_path), json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    engine._write_output(str(markdown_path), markdown)

    pycache_plan = engine.freeze_approved_pycache_plan(
        report,
        approved_roots=[str(PROJECT)],
        file_paths=sorted(str(path) for path in pycache_files),
        directory_paths=[str(pycache)],
    )
    if pycache_plan["plan_sha256"] != engine._pycache_plan_digest(pycache_plan):
        raise SystemExit("pycache plan digest validation failed")

    report_items = {item["path"]: item for item in report["items"]}
    pycache_file_rows = {row["path"]: row for row in pycache_plan["files"]}
    pycache_dir_rows = {row["path"]: row for row in pycache_plan["directories"]}

    def target_evidence(path: Path) -> dict[str, Any]:
        info = os.lstat(path)
        is_dir = stat.S_ISDIR(info.st_mode)
        context = engine._validate_roots([str(PROJECT)])[0]
        protected_reason = engine._protected_path_reason(
            str(path), context, (), is_dir=is_dir
        )
        open_state = engine._open_evidence(engine._default_open_checker, str(path))
        if str(path) in pycache_file_rows:
            frozen = pycache_file_rows[str(path)]
            fingerprint = {
                "schema": "paishu-cleaner/exact-pycache-file-fingerprint-v1",
                "sha256": digest(frozen),
                "content_sha256": frozen["content_sha256"],
            }
            reference = {
                "status": "derived_bytecode_exact_narrow_candidate",
                "method": "approved-pycache-plan-v1 type and parent binding",
            }
            priority = "P3"
            category = "build_or_cache_child"
        elif str(path) in pycache_dir_rows:
            frozen = pycache_dir_rows[str(path)]
            child_bindings = [
                {
                    "path": row["path"],
                    "content_sha256": row["content_sha256"],
                    "device": row["device"],
                    "inode": row["inode"],
                    "size": row["size"],
                }
                for row in pycache_plan["files"]
            ]
            fingerprint = {
                "schema": "paishu-cleaner/exact-pycache-membership-fingerprint-v1",
                "sha256": digest({"directory": frozen, "children": child_bindings}),
                "s1_tree_fingerprint": "deferred",
                "membership_exact": True,
            }
            reference = report_items[str(path)].get("reference_check")
            priority = report_items[str(path)].get("priority")
            category = report_items[str(path)].get("category")
        else:
            item = report_items[str(path)]
            fingerprint = item.get("fingerprint")
            reference = item.get("reference_check")
            priority = item.get("priority")
            category = item.get("category")
        return {
            "path": str(path),
            "realpath": os.path.realpath(path),
            "root_path": str(PROJECT),
            "type": "directory" if is_dir else "file",
            "category": category,
            "priority": priority,
            "lstat": engine._stat_snapshot(info),
            "mode_octal": format(stat.S_IMODE(info.st_mode), "04o"),
            "size_bytes": int(info.st_size),
            "allocated_bytes": engine._allocated_bytes(info),
            "pre_hash": file_sha(path) if not is_dir else fingerprint["sha256"],
            "fingerprint": fingerprint,
            "protection": {
                "status": "clear" if protected_reason is None else "protected",
                "reason": protected_reason,
            },
            "reference": reference,
            "open_file": open_state,
            "same_device": int(info.st_dev) == int(context.device),
            "bounded_realpath": engine._is_within(
                os.path.realpath(path), context.realpath, allow_equal=False
            ),
        }

    ds_targets = [PROJECT / ".DS_Store", PROJECT / "PAISHU标识/.DS_Store"]
    target_order = [
        *(str(path) for path in ds_targets),
        *pycache_plan["target_order"],
    ]
    target_rows = [target_evidence(Path(path)) for path in target_order]
    effective_allocated = sum(
        row["allocated_bytes"] for row in target_rows if row["type"] == "file"
    )
    exact_plan: dict[str, Any] = {
        "schema": "paishu-cleaner/exact-target-deletion-plan-candidate-v1",
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
        "run_id": report["run_id"],
        "session_id": report["session_id"],
        "batch_id": report["batch_id"],
        "scan_tier": report["scan_tier"],
        "bounded_root": str(PROJECT),
        "source_report": {
            "path": str(report_path),
            "file_sha256": file_sha(report_path),
            "canonical_sha256": digest(report),
            "formal_schema_validation": "pass",
        },
        "input_handoff": {
            "path": str(HANDOFF),
            "file_sha256": file_sha(HANDOFF),
            "semantic_digest": computed_digest,
            "drift": report["scope_binding"]["handoff_drift"],
        },
        "deduplication": {
            "input_candidate_count": 7,
            "logical_target_group_count": 3,
            "exact_execution_target_count": len(target_order),
            "rule": "pycache children precede its directory; directory inode allocation is not double-counted as reclaimable file content",
        },
        "target_order": target_order,
        "targets": target_rows,
        "target_set_digest": digest(target_order),
        "estimated_reclaimable_allocated_bytes": effective_allocated,
        "formal_subplans": {
            "fixed_os_junk_p0": report["p0_plan"],
            "approved_pycache_candidate": pycache_plan,
        },
        "authorization_gate": {
            "status": "WAITING_APPROVAL",
            "user_approval": False,
            "platform_permission": False,
            "mutation_authority": False,
            "writes_performed": False,
            "regular_p0_runtime_capability": "capability_blocked_zero_write_under_active_Agent_contract",
            "pycache_runtime_capability": "frozen_candidate_requires_separate_review_and_promotion_before_any apply",
        },
        "exclusions": [
            "no target deletion, move, rename, or modification",
            "no Queue mutation",
            "no Host memory, Portable, Live, or Current mutation",
            "no provider, installation, or publication",
        ],
    }
    exact_plan["plan_digest"] = digest(exact_plan)
    plan_path = OUTPUT / "EXACT-TARGET-DELETION-PLAN-CANDIDATE.json"
    write_new_json(plan_path, exact_plan)

    validation = {
        "schema": "paishu-cleaner/scan-freeze-validation-v1",
        "status": "pass",
        "formal_report_schema": report["schema"],
        "formal_report_validated_by": "cleanup_engine._validate_report",
        "formal_p0_plan_digest_valid": True,
        "pycache_plan_schema": pycache_plan["schema"],
        "pycache_plan_digest_valid": True,
        "handoff_semantic_digest_valid": True,
        "candidate_drift_detected_and_reaudited": bool(drift),
        "scan_incomplete": report["summary"]["scan_incomplete"],
        "scan_error_count": report["summary"]["scan_error_count"],
        "input_candidate_count": 7,
        "effective_candidate_count": 3,
        "exact_execution_target_count": len(target_order),
        "priority_counts": report["summary"]["candidate_counts"],
        "report_files_created": [
            {"path": str(report_path), "sha256": file_sha(report_path)},
            {"path": str(markdown_path), "sha256": file_sha(markdown_path)},
            {"path": str(plan_path), "sha256": file_sha(plan_path)},
        ],
        "plan_digest": exact_plan["plan_digest"],
        "target_set_digest": exact_plan["target_set_digest"],
        "authorization_gate": exact_plan["authorization_gate"],
        "cleanup_writes_performed": False,
        "runtime_mutation_performed": False,
    }
    validation_path = OUTPUT / "VALIDATION.json"
    write_new_json(validation_path, validation)
    print(
        json.dumps(
            {
                "ok": True,
                "report": str(report_path),
                "report_sha256": file_sha(report_path),
                "markdown": str(markdown_path),
                "markdown_sha256": file_sha(markdown_path),
                "plan": str(plan_path),
                "plan_sha256": file_sha(plan_path),
                "plan_digest": exact_plan["plan_digest"],
                "validation": str(validation_path),
                "validation_sha256": file_sha(validation_path),
                "priority_counts": report["summary"]["candidate_counts"],
                "effective_candidate_count": 3,
                "exact_execution_target_count": len(target_order),
                "cleanup_writes_performed": False,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
