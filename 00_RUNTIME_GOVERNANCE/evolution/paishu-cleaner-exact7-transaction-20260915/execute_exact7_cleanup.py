#!/usr/bin/env python3
"""Execute one hash-bound Cleaner exact-seven cleanup transaction."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import sys
import uuid
from pathlib import Path
from typing import Any


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
AUTH_SCHEMA = "paishu-cleaner/exact7-execution-authorization-v1"
RECEIPT_SCHEMA = "paishu-cleaner/exact7-transaction-receipt-v1"


class TransactionError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def canonical_digest(value: Any, *, exclude: str | None = None) -> str:
    body = dict(value) if isinstance(value, dict) else value
    if exclude is not None and isinstance(body, dict):
        body.pop(exclude, None)
    payload = json.dumps(
        body, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def read_regular_json(path: Path, *, expected_sha256: str | None = None) -> dict[str, Any]:
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise TransactionError("input must be an absolute regular non-symlink file")
    if expected_sha256 is not None and sha256_file(path) != expected_sha256:
        raise TransactionError("input SHA-256 drift")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TransactionError("input JSON must be an object")
    return value


def load_engine(path: Path, expected_sha256: str) -> Any:
    if sha256_file(path) != expected_sha256:
        raise TransactionError("Cleaner engine SHA-256 drift")
    spec = importlib.util.spec_from_file_location("paishu_exact7_cleaner_engine", path)
    if spec is None or spec.loader is None:
        raise TransactionError("Cleaner engine import unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def validate_queue_binding(auth: dict[str, Any]) -> None:
    binding = auth["queue"]
    path = Path(binding["path"])
    queue = read_regular_json(path, expected_sha256=binding["sha256"])
    if any(
        (
            queue.get("queue_id") != binding["queue_id"],
            queue.get("run_id") != binding["run_id"],
            queue.get("revision") != binding["revision"],
            any(row.get("lease") is not None for row in queue.get("tasks", {}).values()),
        )
    ):
        raise TransactionError("Queue binding or lease drift")


def validate_exact_targets(plan: dict[str, Any]) -> None:
    targets = plan.get("targets")
    order = plan.get("target_order")
    if not isinstance(targets, list) or len(targets) != 7:
        raise TransactionError("exact-seven target list is invalid")
    if not isinstance(order, list) or order != [row.get("path") for row in targets]:
        raise TransactionError("exact-seven target order drift")
    if len(set(order)) != 7:
        raise TransactionError("duplicate cleanup target")
    if canonical_digest(order) != plan.get("target_set_digest"):
        raise TransactionError("target-set digest drift")
    for row in targets:
        path = Path(row["path"])
        if not path.is_absolute() or not path.is_relative_to(PROJECT):
            raise TransactionError("cleanup target escaped project root")
        info = path.lstat()
        frozen = row["lstat"]
        observed = {
            "device": int(info.st_dev),
            "inode": int(info.st_ino),
            "mode": int(info.st_mode),
            "size": int(info.st_size),
            "nlink": int(info.st_nlink),
            "mtime_ns": int(info.st_mtime_ns),
        }
        for key, value in observed.items():
            if int(frozen[key]) != value:
                raise TransactionError("cleanup target lstat drift")
        if row["type"] == "file":
            if not stat.S_ISREG(info.st_mode) or path.is_symlink():
                raise TransactionError("cleanup file type drift")
            if sha256_file(path) != row["pre_hash"]:
                raise TransactionError("cleanup file content drift")
        elif row["type"] == "directory":
            if not stat.S_ISDIR(info.st_mode) or path.is_symlink():
                raise TransactionError("cleanup directory type drift")
        else:
            raise TransactionError("unsupported cleanup target type")


def documents(engine: Any, pycache_plan: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    common = {
        "approved": True,
        "run_id": pycache_plan["run_id"],
        "batch_id": pycache_plan["batch_id"],
        "plan_sha256": pycache_plan["plan_sha256"],
        "target_order": list(pycache_plan["target_order"]),
        "approved_roots": [row["path"] for row in pycache_plan["approved_roots"]],
    }
    return (
        {"schema": engine.PYCACHE_APPROVAL_SCHEMA, **common},
        {"schema": engine.PYCACHE_PERMISSION_SCHEMA, **common},
    )


def validate_all(
    auth_path: Path,
) -> tuple[dict[str, Any], Any, dict[str, Any], dict[str, Any], dict[str, Any]]:
    auth = read_regular_json(auth_path)
    if auth.get("schema_version") != AUTH_SCHEMA:
        raise TransactionError("authorization schema mismatch")
    if auth.get("approved") is not True or auth.get("platform_permission") is not True:
        raise TransactionError("user authorization or platform permission absent")
    if auth.get("plan_digest") != canonical_digest(auth, exclude="plan_digest"):
        raise TransactionError("authorization digest drift")
    executor_binding = auth["executor"]
    executor_path = Path(executor_binding["path"])
    if executor_path != Path(__file__).resolve():
        raise TransactionError("executor path binding drift")
    if sha256_file(executor_path) != executor_binding["sha256"]:
        raise TransactionError("executor SHA-256 binding drift")
    validate_queue_binding(auth)
    frozen = auth["frozen_plan"]
    frozen_value = read_regular_json(
        Path(frozen["path"]), expected_sha256=frozen["sha256"]
    )
    if frozen_value.get("plan_digest") != frozen["semantic_digest"]:
        raise TransactionError("frozen residual plan drift")
    report_binding = auth["scan_report"]
    report = read_regular_json(
        Path(report_binding["path"]), expected_sha256=report_binding["sha256"]
    )
    exact_binding = auth["exact_plan"]
    exact_plan = read_regular_json(
        Path(exact_binding["path"]), expected_sha256=exact_binding["sha256"]
    )
    if any(
        (
            exact_plan.get("plan_digest") != exact_binding["plan_digest"],
            exact_plan.get("target_set_digest") != exact_binding["target_set_digest"],
            exact_plan.get("target_order") != exact_binding["target_order"],
        )
    ):
        raise TransactionError("exact deletion plan binding drift")
    engine_binding = auth["cleaner_engine"]
    engine = load_engine(Path(engine_binding["path"]), engine_binding["sha256"])
    engine._validate_report(report)
    validate_exact_targets(exact_plan)
    pycache_plan = exact_plan["formal_subplans"]["approved_pycache_candidate"]
    if pycache_plan.get("plan_sha256") != auth["pycache_plan_sha256"]:
        raise TransactionError("pycache plan binding drift")
    approval, permission = documents(engine, pycache_plan)
    engine._validate_pycache_plan(report, pycache_plan, approval, permission)
    fresh_pycache = engine.freeze_approved_pycache_plan(
        report,
        approved_roots=[row["path"] for row in pycache_plan["approved_roots"]],
        file_paths=[row["path"] for row in pycache_plan["files"]],
        directory_paths=[row["path"] for row in pycache_plan["directories"]],
    )
    if fresh_pycache.get("plan_sha256") != pycache_plan.get("plan_sha256"):
        raise TransactionError("pycache current-state plan drift")
    p0_plan, item_by_id = engine._validate_report(report)
    contexts = engine._validate_roots([str(row["path"]) for row in report["roots"]])
    context_by_path = {context.path: context for context in contexts}
    keep_roots = engine._validate_keep_roots(
        report.get("settings", {}).get("keep_roots", []), contexts
    )
    for target in p0_plan["fixed_targets"]:
        outcome = engine._preflight_target(
            target,
            item_by_id[target["id"]],
            context_by_path[target["root_path"]],
            keep_roots,
            engine._default_open_checker,
        )
        if outcome.get("status") != "valid":
            raise TransactionError("P0 target preflight blocked")
    return auth, engine, report, exact_plan, pycache_plan


def observed_targets(exact_plan: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {"path": path, "present": os.path.lexists(path)}
        for path in exact_plan["target_order"]
    ]


def verify_retained_ancestor_bindings(opened: Any) -> None:
    """Recheck every retained directory name-to-inode edge without the final file name."""

    for (
        parent_descriptor,
        component,
        child_descriptor,
        expected_device,
        expected_inode,
        expected_type,
    ) in opened.ancestor_bindings:
        child = os.fstat(child_descriptor)
        named = os.stat(
            component,
            dir_fd=parent_descriptor,
            follow_symlinks=False,
        )
        expected = (expected_device, expected_inode, expected_type)
        if (
            (
                int(child.st_dev),
                int(child.st_ino),
                stat.S_IFMT(child.st_mode),
            )
            != expected
            or (
                int(named.st_dev),
                int(named.st_ino),
                stat.S_IFMT(named.st_mode),
            )
            != expected
        ):
            raise TransactionError("retained ancestor binding drift")


def verify_opened_content_after_rename(opened: Any, frozen: dict[str, Any]) -> None:
    """Rehash the retained inode after quarantine rename and before unlink."""

    verify_retained_ancestor_bindings(opened)
    before = os.fstat(opened.descriptor)
    os.lseek(opened.descriptor, 0, os.SEEK_SET)
    content = hashlib.sha256()
    while block := os.read(opened.descriptor, 1024 * 1024):
        content.update(block)
    after = os.fstat(opened.descriptor)
    expected_core = (
        int(frozen["device"]),
        int(frozen["inode"]),
        int(frozen["mode"]),
        int(frozen["size"]),
        int(frozen["nlink"]),
        str(frozen["content_sha256"]),
    )
    for observed in (before, after):
        value_core = (
            int(observed.st_dev),
            int(observed.st_ino),
            int(observed.st_mode),
            int(observed.st_size),
            int(observed.st_nlink),
            content.hexdigest(),
        )
        if value_core != expected_core:
            raise TransactionError("P0 quarantined content or inode drift")
    def stable_snapshot(value: os.stat_result) -> tuple[int, ...]:
        return (
            int(value.st_dev),
            int(value.st_ino),
            int(value.st_mode),
            int(value.st_size),
            int(value.st_nlink),
            int(value.st_mtime_ns),
        )

    if stable_snapshot(before) != stable_snapshot(after):
        raise TransactionError("quarantined inode changed during verification")
    if "mtime_ns" in frozen and int(after.st_mtime_ns) != int(frozen["mtime_ns"]):
        raise TransactionError("quarantined mtime drift")


def verify_retained_directory_parent_bindings(opened: Any) -> None:
    """Verify a renamed directory's retained parent chain and inode."""

    for (
        parent_descriptor,
        component,
        child_descriptor,
        expected_device,
        expected_inode,
        expected_type,
    ) in opened.ancestor_bindings[:-1]:
        child = os.fstat(child_descriptor)
        named = os.stat(
            component,
            dir_fd=parent_descriptor,
            follow_symlinks=False,
        )
        expected = (expected_device, expected_inode, expected_type)
        if (
            (int(child.st_dev), int(child.st_ino), stat.S_IFMT(child.st_mode))
            != expected
            or (int(named.st_dev), int(named.st_ino), stat.S_IFMT(named.st_mode))
            != expected
        ):
            raise TransactionError("retained directory ancestor binding drift")
    current = os.fstat(opened.descriptor)
    expected_final = (
        int(opened.initial.st_dev),
        int(opened.initial.st_ino),
        int(opened.initial.st_mode),
    )
    observed_final = (int(current.st_dev), int(current.st_ino), int(current.st_mode))
    if observed_final != expected_final:
        raise TransactionError("retained directory inode drift")


def restore_quarantine(
    parent_descriptor: int, original_name: str, quarantine_name: str
) -> dict[str, Any]:
    """Attempt a same-parent restore and always return structured evidence."""

    try:
        os.stat(original_name, dir_fd=parent_descriptor, follow_symlinks=False)
    except FileNotFoundError:
        try:
            os.rename(
                quarantine_name,
                original_name,
                src_dir_fd=parent_descriptor,
                dst_dir_fd=parent_descriptor,
            )
        except Exception as exc:
            return {
                "restored": False,
                "transaction_state": "isolated_preserved",
                "restore_error_class": type(exc).__name__,
            }
        return {
            "restored": True,
            "transaction_state": "restored",
            "restore_error_class": None,
        }
    except Exception as exc:
        return {
            "restored": False,
            "transaction_state": "isolated_preserved",
            "restore_error_class": type(exc).__name__,
        }
    return {
        "restored": False,
        "transaction_state": "isolated_preserved",
        "restore_error_class": "original_name_recreated",
    }


def apply_p0_with_retained_ancestors(
    engine: Any, report: dict[str, Any]
) -> dict[str, Any]:
    """Delete the exact P0 files through retained no-follow ancestor handles."""

    plan, items = engine._validate_report(report)
    contexts = engine._validate_roots([str(row["path"]) for row in report["roots"]])
    context_by_path = {context.path: context for context in contexts}
    keep_roots = engine._validate_keep_roots(
        report.get("settings", {}).get("keep_roots", []), contexts
    )
    preflight_rows: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for target in plan["fixed_targets"]:
        outcome = engine._preflight_target(
            target,
            items[target["id"]],
            context_by_path[target["root_path"]],
            keep_roots,
            engine._default_open_checker,
        )
        if outcome.get("status") != "valid":
            raise TransactionError("P0 target preflight blocked")
        preflight_rows.append((target, outcome))
    opened_rows: list[tuple[dict[str, Any], Any, dict[str, Any]]] = []
    try:
        for target, preflight in preflight_rows:
            item = items[target["id"]]
            if item.get("category") != "system_junk":
                raise TransactionError("non-system-junk target entered P0 execution")
            records = preflight.get("manifest")
            if (
                not isinstance(records, list)
                or len(records) != 1
                or records[0].get("relative") != "."
            ):
                raise TransactionError("P0 file manifest is not exact")
            frozen = records[0]
            opened = engine._open_regular_path_nofollow(target["path"])
            engine._verify_pycache_file_opened(opened, frozen)
            opened_rows.append((target, opened, frozen))

        deleted: list[dict[str, Any]] = []
        outcomes: list[dict[str, Any]] = []
        for target, opened, frozen in opened_rows:
            quarantine = f".paishu-cleaner-txn-{uuid.uuid4().hex}"
            renamed = False
            try:
                engine._verify_pycache_file_opened(opened, frozen)
                os.rename(
                    opened.basename,
                    quarantine,
                    src_dir_fd=opened.parent_descriptor,
                    dst_dir_fd=opened.parent_descriptor,
                )
                renamed = True
                try:
                    os.stat(
                        opened.basename,
                        dir_fd=opened.parent_descriptor,
                        follow_symlinks=False,
                    )
                except FileNotFoundError:
                    pass
                else:
                    raise TransactionError("P0 original name still exists after quarantine")
                isolated = os.stat(
                    quarantine,
                    dir_fd=opened.parent_descriptor,
                    follow_symlinks=False,
                )
                expected = (
                    int(frozen["device"]),
                    int(frozen["inode"]),
                    int(frozen["mode"]),
                    int(frozen["size"]),
                    int(frozen["nlink"]),
                    int(frozen["mtime_ns"]),
                )
                observed = (
                    int(isolated.st_dev),
                    int(isolated.st_ino),
                    int(isolated.st_mode),
                    int(isolated.st_size),
                    int(isolated.st_nlink),
                    int(isolated.st_mtime_ns),
                )
                if observed != expected:
                    raise TransactionError("P0 quarantined inode binding drift")
                verify_opened_content_after_rename(opened, frozen)
                os.unlink(quarantine, dir_fd=opened.parent_descriptor)
                renamed = False
                released = int(getattr(isolated, "st_blocks", 0)) * 512
                row = {
                    "id": target["id"],
                    "path": target["path"],
                    "status": "deleted",
                    "reason": "retained_ancestor_quarantine_verified_then_unlinked",
                    "deleted_inodes": [
                        {"device": int(isolated.st_dev), "inode": int(isolated.st_ino)}
                    ],
                    "actual_released_allocated_bytes": released,
                }
                deleted.append(row)
                outcomes.append({**row, "writes_performed": True})
                try:
                    os.stat(
                        quarantine,
                        dir_fd=opened.parent_descriptor,
                        follow_symlinks=False,
                    )
                except FileNotFoundError:
                    pass
                else:
                    raise TransactionError("P0 quarantined name survived unlink")
            except Exception as exc:
                restored = False
                restore_error: str | None = None
                if renamed:
                    try:
                        os.stat(
                            opened.basename,
                            dir_fd=opened.parent_descriptor,
                            follow_symlinks=False,
                        )
                    except FileNotFoundError:
                        try:
                            os.rename(
                                quarantine,
                                opened.basename,
                                src_dir_fd=opened.parent_descriptor,
                                dst_dir_fd=opened.parent_descriptor,
                            )
                        except Exception as restore_exc:
                            restore_error = type(restore_exc).__name__
                        else:
                            restored = True
                            renamed = False
                    else:
                        restore_error = "original_name_recreated"
                outcomes.append({
                    "id": target["id"],
                    "path": target["path"],
                    "status": "blocked",
                    "reason": type(exc).__name__,
                    "writes_performed": renamed or restored,
                    "restored": restored,
                    "restore_error_class": restore_error,
                    "transaction_state": (
                        "restored"
                        if restored
                        else "isolated_preserved"
                        if renamed
                        else "not_started"
                    ),
                    "quarantine_path": (
                        str(Path(target["path"]).parent / quarantine)
                        if renamed
                        else None
                    ),
                })
                status = "partial" if deleted else "blocked"
                return {
                    "schema": engine.RECEIPT_SCHEMA,
                    "run_id": report["run_id"],
                    "plan_sha256": plan["plan_sha256"],
                    "mutation_authority": True,
                    "status": status,
                    "writes_performed": any(row["writes_performed"] for row in outcomes),
                    "deleted": deleted,
                    "skipped": [outcomes[-1]],
                    "mutation_outcomes": outcomes,
                    "actual_released_allocated_bytes": sum(
                        row["actual_released_allocated_bytes"] for row in deleted
                    ),
                    "plan_expanded": False,
                }
        return {
            "schema": engine.RECEIPT_SCHEMA,
            "run_id": report["run_id"],
            "plan_sha256": plan["plan_sha256"],
            "mutation_authority": True,
            "status": "complete",
            "writes_performed": bool(deleted),
            "deleted": deleted,
            "skipped": [],
            "mutation_outcomes": outcomes,
            "actual_released_allocated_bytes": sum(
                row["actual_released_allocated_bytes"] for row in deleted
            ),
            "plan_expanded": False,
        }
    finally:
        for _, opened, _ in opened_rows:
            engine._close_open_regular(opened)


def apply_pycache_with_committed_journal(
    engine: Any, report: dict[str, Any], plan: dict[str, Any]
) -> dict[str, Any]:
    """Apply one validated pycache plan while journaling each successful syscall."""

    approval, permission = documents(engine, plan)
    engine._validate_pycache_plan(report, plan, approval, permission)
    target_order = list(plan["target_order"])
    file_rows = {row["path"]: row for row in plan["files"]}
    directory_rows = {row["path"]: row for row in plan["directories"]}
    root_contexts = engine._validate_roots(
        [row["path"] for row in plan["approved_roots"]]
    )
    contexts = {context.path: context for context in root_contexts}
    keep_roots = engine._validate_keep_roots(
        report.get("settings", {}).get("keep_roots", []), root_contexts
    )

    for row in plan["approved_roots"]:
        context = contexts[row["path"]]
        if (
            row["realpath"] != context.realpath
            or int(row["device"]) != context.device
            or int(row["inode"]) != context.inode
        ):
            raise TransactionError("pycache root binding drift")

    for path in target_order:
        frozen = file_rows.get(path) or directory_rows.get(path)
        if frozen is None:
            raise TransactionError("pycache target missing from frozen rows")
        context = contexts[frozen["root_path"]]
        if (
            not engine._is_within(path, context.path, allow_equal=False)
            or os.path.realpath(path) != path
            or not os.path.lexists(path)
        ):
            raise TransactionError("pycache target path or realpath drift")
        protected = engine._protected_path_reason(
            path,
            context,
            keep_roots,
            is_dir=path in directory_rows,
        )
        if protected:
            raise TransactionError("pycache target became protected")
        if engine._open_evidence(engine._default_open_checker, path)["status"] != "closed":
            raise TransactionError("pycache target open state is not closed")

    opened_files: dict[str, Any] = {}
    opened_directories: dict[str, Any] = {}
    try:
        for path in target_order:
            frozen = file_rows.get(path) or directory_rows.get(path)
            assert frozen is not None
            context = contexts[frozen["root_path"]]
            if path in file_rows:
                opened = engine._open_regular_path_nofollow(path)
                engine._verify_pycache_file_opened(opened, frozen)
                if int(opened.initial.st_dev) != context.device:
                    raise TransactionError("pycache file crossed a device")
                opened_files[path] = opened
            else:
                opened = engine._open_directory_path_nofollow(path)
                info = engine._verify_open_directory_binding(opened)
                expected = (
                    int(frozen["device"]),
                    int(frozen["inode"]),
                    int(frozen["mode"]),
                )
                observed = (int(info.st_dev), int(info.st_ino), int(info.st_mode))
                if observed != expected or int(info.st_dev) != context.device:
                    raise TransactionError("pycache directory binding drift")
                opened_directories[path] = opened

        expected_children = {path: set() for path in directory_rows}
        for path in file_rows:
            expected_children[os.path.dirname(path)].add(os.path.basename(path))
        for path, expected in expected_children.items():
            if set(os.listdir(opened_directories[path].descriptor)) != expected:
                raise TransactionError("pycache directory membership drift")

        completed: list[str] = []
        deleted_files: list[dict[str, Any]] = []
        removed_directories: list[dict[str, Any]] = []
        postcheck_warnings: list[dict[str, str]] = []
        failure_outcome: dict[str, Any] | None = None

        def partial(error_class: str) -> dict[str, Any]:
            return {
                "schema": engine.PYCACHE_RECEIPT_SCHEMA,
                "status": "partial_failure" if completed else "blocked",
                "reason": error_class,
                "run_id": plan["run_id"],
                "batch_id": plan["batch_id"],
                "plan_sha256": plan["plan_sha256"],
                "writes_performed": bool(completed),
                "completed_targets": list(completed),
                "deleted_files": deleted_files,
                "removed_directories": removed_directories,
                "remaining_targets": target_order[len(completed):],
                "postcheck_warnings": postcheck_warnings,
                "failure_outcome": failure_outcome,
                "approved": True,
                "platform_permission": True,
                "plan_expanded": False,
            }

        for path in target_order:
            try:
                if path in file_rows:
                    opened = opened_files[path]
                    frozen = file_rows[path]
                    quarantine = f".paishu-cleaner-txn-{uuid.uuid4().hex}"
                    renamed = False
                    try:
                        engine._verify_pycache_file_opened(opened, frozen)
                        os.rename(
                            opened.basename,
                            quarantine,
                            src_dir_fd=opened.parent_descriptor,
                            dst_dir_fd=opened.parent_descriptor,
                        )
                        renamed = True
                        try:
                            os.stat(
                                opened.basename,
                                dir_fd=opened.parent_descriptor,
                                follow_symlinks=False,
                            )
                        except FileNotFoundError:
                            pass
                        else:
                            raise TransactionError("pycache original name survived quarantine")
                        isolated = os.stat(
                            quarantine,
                            dir_fd=opened.parent_descriptor,
                            follow_symlinks=False,
                        )
                        expected = (
                            int(frozen["device"]),
                            int(frozen["inode"]),
                            int(frozen["mode"]),
                            int(frozen["size"]),
                            int(frozen["nlink"]),
                        )
                        observed = (
                            int(isolated.st_dev),
                            int(isolated.st_ino),
                            int(isolated.st_mode),
                            int(isolated.st_size),
                            int(isolated.st_nlink),
                        )
                        if observed != expected:
                            raise TransactionError("pycache quarantined inode drift")
                        verify_opened_content_after_rename(opened, frozen)
                        os.unlink(quarantine, dir_fd=opened.parent_descriptor)
                        renamed = False
                        completed.append(path)
                        deleted_files.append({
                            "path": path,
                            "device": int(isolated.st_dev),
                            "inode": int(isolated.st_ino),
                        })
                        try:
                            os.stat(
                                quarantine,
                                dir_fd=opened.parent_descriptor,
                                follow_symlinks=False,
                            )
                        except FileNotFoundError:
                            pass
                        except Exception as exc:
                            postcheck_warnings.append({
                                "path": path,
                                "error_class": type(exc).__name__,
                                "state": "unlink_committed_postcheck_unavailable",
                            })
                        else:
                            return partial("post_unlink_name_still_present")
                    except Exception as exc:
                        recovery = (
                            restore_quarantine(
                                opened.parent_descriptor,
                                opened.basename,
                                quarantine,
                            )
                            if renamed
                            else {
                                "restored": False,
                                "transaction_state": "not_started",
                                "restore_error_class": None,
                            }
                        )
                        failure_outcome = {
                            "path": path,
                            "error_class": type(exc).__name__,
                            "quarantine_path": (
                                str(Path(path).parent / quarantine)
                                if renamed and not recovery["restored"]
                                else None
                            ),
                            **recovery,
                        }
                        return partial(type(exc).__name__)
                else:
                    opened = opened_directories[path]
                    frozen = directory_rows[path]
                    parent_descriptor = opened.ancestor_bindings[-1][0]
                    basename = os.path.basename(path)
                    quarantine = f".paishu-cleaner-txn-{uuid.uuid4().hex}"
                    renamed = False
                    try:
                        engine._verify_open_directory_binding(opened)
                        if os.listdir(opened.descriptor):
                            return partial("pycache_directory_not_empty")
                        os.rename(
                            basename,
                            quarantine,
                            src_dir_fd=parent_descriptor,
                            dst_dir_fd=parent_descriptor,
                        )
                        renamed = True
                        try:
                            os.stat(
                                basename,
                                dir_fd=parent_descriptor,
                                follow_symlinks=False,
                            )
                        except FileNotFoundError:
                            pass
                        else:
                            raise TransactionError("pycache directory name survived quarantine")
                        isolated = os.stat(
                            quarantine,
                            dir_fd=parent_descriptor,
                            follow_symlinks=False,
                        )
                        expected = (
                            int(frozen["device"]),
                            int(frozen["inode"]),
                            int(frozen["mode"]),
                        )
                        observed = (
                            int(isolated.st_dev),
                            int(isolated.st_ino),
                            int(isolated.st_mode),
                        )
                        if observed != expected:
                            raise TransactionError("pycache quarantined directory drift")
                        verify_retained_directory_parent_bindings(opened)
                        if os.listdir(opened.descriptor):
                            raise TransactionError("quarantined pycache directory is not empty")
                        os.rmdir(quarantine, dir_fd=parent_descriptor)
                        renamed = False
                        completed.append(path)
                        removed_directories.append({
                            "path": path,
                            "device": int(isolated.st_dev),
                            "inode": int(isolated.st_ino),
                        })
                        try:
                            os.stat(
                                quarantine,
                                dir_fd=parent_descriptor,
                                follow_symlinks=False,
                            )
                        except FileNotFoundError:
                            pass
                        except Exception as exc:
                            postcheck_warnings.append({
                                "path": path,
                                "error_class": type(exc).__name__,
                                "state": "rmdir_committed_postcheck_unavailable",
                            })
                        else:
                            return partial("post_rmdir_name_still_present")
                    except Exception as exc:
                        recovery = (
                            restore_quarantine(
                                parent_descriptor,
                                basename,
                                quarantine,
                            )
                            if renamed
                            else {
                                "restored": False,
                                "transaction_state": "not_started",
                                "restore_error_class": None,
                            }
                        )
                        failure_outcome = {
                            "path": path,
                            "error_class": type(exc).__name__,
                            "quarantine_path": (
                                str(Path(path).parent / quarantine)
                                if renamed and not recovery["restored"]
                                else None
                            ),
                            **recovery,
                        }
                        return partial(type(exc).__name__)
            except Exception as exc:
                return partial(type(exc).__name__)

        return {
            "schema": engine.PYCACHE_RECEIPT_SCHEMA,
            "status": "complete",
            "run_id": plan["run_id"],
            "batch_id": plan["batch_id"],
            "plan_sha256": plan["plan_sha256"],
            "writes_performed": bool(completed),
            "completed_targets": completed,
            "deleted_files": deleted_files,
            "removed_directories": removed_directories,
            "remaining_targets": [],
            "postcheck_warnings": postcheck_warnings,
            "approved": True,
            "platform_permission": True,
            "plan_expanded": False,
        }
    finally:
        for opened in opened_files.values():
            engine._close_open_regular(opened)
        for opened in opened_directories.values():
            engine._close_open_directory(opened)


def execute(
    auth: dict[str, Any],
    engine: Any,
    report: dict[str, Any],
    exact_plan: dict[str, Any],
    pycache_plan: dict[str, Any],
) -> dict[str, Any]:
    p0_receipt: dict[str, Any] | None = None
    pycache_receipt: dict[str, Any] | None = None
    execution_error: str | None = None
    try:
        p0_receipt = apply_p0_with_retained_ancestors(engine, report)
        if p0_receipt.get("status") == "complete":
            pycache_receipt = apply_pycache_with_committed_journal(
                engine, report, pycache_plan
            )
    except Exception as exc:
        execution_error = type(exc).__name__
    observed = observed_targets(exact_plan)
    remaining = [row["path"] for row in observed if row["present"]]
    complete = (
        p0_receipt is not None
        and p0_receipt.get("status") == "complete"
        and pycache_receipt is not None
        and pycache_receipt.get("status") == "complete"
        and not remaining
    )
    return {
        "schema_version": RECEIPT_SCHEMA,
        "status": "COMPLETE" if complete else "PARTIAL",
        "authorization_plan_digest": auth["plan_digest"],
        "exact_plan_digest": exact_plan["plan_digest"],
        "target_set_digest": exact_plan["target_set_digest"],
        "p0_receipt": p0_receipt,
        "pycache_receipt": pycache_receipt,
        "execution_error_class": execution_error,
        "observed_targets": observed,
        "remaining_targets": remaining,
        "writes_performed": bool(p0_receipt and p0_receipt.get("writes_performed"))
        or bool(pycache_receipt and pycache_receipt.get("writes_performed")),
        "plan_expanded": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--platform-permission-confirmed", action="store_true")
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    if args.validate_only == args.execute:
        raise SystemExit("choose exactly one of --validate-only or --execute")
    auth, engine, report, exact_plan, pycache_plan = validate_all(
        args.authorization.resolve()
    )
    if args.validate_only:
        print(json.dumps({
            "ok": True,
            "target_count": len(exact_plan["target_order"]),
            "authorization_plan_digest": auth["plan_digest"],
            "runtime_mutation": False,
        }, sort_keys=True))
        return 0
    if not args.platform_permission_confirmed or args.receipt is None:
        raise SystemExit("execution requires platform permission and a receipt path")
    receipt_path = args.receipt.resolve()
    receipt_binding = auth["receipt"]
    if (
        receipt_path != Path(receipt_binding["path"])
        or receipt_binding.get("prestate") != "missing"
        or receipt_path.exists()
        or receipt_path.is_symlink()
    ):
        raise SystemExit("receipt path or prestate binding drift")
    reservation = engine._reserve_output(str(receipt_path))
    try:
        receipt = execute(auth, engine, report, exact_plan, pycache_plan)
        engine._write_reserved_output(
            reservation,
            json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        )
    except Exception:
        engine._cancel_output_reservation(reservation)
        raise
    print(json.dumps({
        "ok": receipt["status"] == "COMPLETE",
        "status": receipt["status"],
        "remaining_target_count": len(receipt["remaining_targets"]),
        "receipt": str(receipt_path),
        "receipt_sha256": sha256_file(receipt_path),
    }, ensure_ascii=False, sort_keys=True))
    return 0 if receipt["status"] == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
