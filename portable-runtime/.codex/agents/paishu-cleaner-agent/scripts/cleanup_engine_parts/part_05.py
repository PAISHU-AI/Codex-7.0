

def _delete_manifest(
    path: str,
    records: Sequence[Mapping[str, Any]],
    context: RootContext,
    *,
    direct_pycache_action: str | None = None,
    approved_parent_fd: int | None = None,
) -> dict[str, Any]:
    """Delete one exact regular file through a same-directory recovery rename.

    The recovery name is intentionally in the source directory, so rename is
    same-device and atomic.  The moved name is opened without following links,
    and both the descriptor and name binding must match the frozen manifest
    before unlink.  The function never handles directories or multi-entry
    manifests.
    """

    if direct_pycache_action is not None:
        if direct_pycache_action not in {"unlink", "rmdir"} or approved_parent_fd is None:
            raise CleanupSafetyError("invalid direct pycache mutation request")
        basename = os.path.basename(path)
        if direct_pycache_action == "unlink":
            os.unlink(basename, dir_fd=approved_parent_fd)
        else:
            os.rmdir(basename, dir_fd=approved_parent_fd)
        return {
            "schema": "paishu-cleaner/approved-pycache-mutation-outcome-v1",
            "path": path,
            "status": "deleted" if direct_pycache_action == "unlink" else "removed",
            "action": direct_pycache_action,
            "writes_performed": True,
        }

    base = {
        "schema": "paishu-cleaner/mutation-outcome-v2",
        "path": path,
        "root_path": context.path,
        "writes_performed": False,
        "manifest_entry_count": len(records),
        "deleted_inodes": [],
        "partial_child_deletions": [],
        "actual_released_allocated_bytes": 0,
        "transaction_state": "not_started",
        "path_recreated": False,
        "quarantine_path": None,
    }
    if len(records) != 1 or records[0].get("relative") != ".":
        return {**base, "status": "blocked", "reason": "file_only_manifest_required"}

    expected = records[0]
    expected_identity = (int(expected["device"]), int(expected["inode"]))
    if int(expected.get("nlink", 0)) != 1 or not stat.S_ISREG(int(expected["mode"])):
        return {**base, "status": "blocked", "reason": "single_link_regular_file_required"}

    parent_path = os.path.dirname(path)
    original_name = os.path.basename(path)
    quarantine_name = f".paishu-cleaner-txn-{uuid.uuid4().hex}"
    quarantine_path = os.path.join(parent_path, quarantine_name)
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_CLOEXEC", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    parent_fd = os.open(parent_path, flags)

    def named_stat(name: str) -> os.stat_result | None:
        try:
            return os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:
            return None

    def stable_snapshot_matches(info: os.stat_result) -> bool:
        return all(
            (
                stat.S_ISREG(info.st_mode),
                (int(info.st_dev), int(info.st_ino)) == expected_identity,
                int(info.st_nlink) == 1,
                int(info.st_mode) == int(expected["mode"]),
                int(info.st_size) == int(expected["size"]),
                int(info.st_mtime_ns) == int(expected["mtime_ns"]),
            )
        )

    def named_content_matches(name: str) -> tuple[bool, os.stat_result | None]:
        open_flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NONBLOCK", 0)
        if hasattr(os, "O_NOFOLLOW"):
            open_flags |= os.O_NOFOLLOW
        try:
            descriptor = os.open(name, open_flags, dir_fd=parent_fd)
        except OSError:
            return False, None
        try:
            before = os.fstat(descriptor)
            digest = hashlib.sha256()
            while True:
                block = os.read(descriptor, 1024 * 1024)
                if not block:
                    break
                digest.update(block)
            after = os.fstat(descriptor)
            expected_content = expected.get("content_sha256")
            return (
                stable_snapshot_matches(before)
                and stable_snapshot_matches(after)
                and (int(before.st_dev), int(before.st_ino), int(before.st_size), int(before.st_mtime_ns))
                == (int(after.st_dev), int(after.st_ino), int(after.st_size), int(after.st_mtime_ns))
                and isinstance(expected_content, str)
                and digest.hexdigest() == expected_content,
                after,
            )
        finally:
            os.close(descriptor)

    def restore(reason: str) -> dict[str, Any]:
        isolated = named_stat(quarantine_name)
        if isolated is None or (int(isolated.st_dev), int(isolated.st_ino)) != expected_identity:
            return {
                **base,
                "status": "blocked",
                "reason": f"{reason}:isolated_identity_mismatch",
                "writes_performed": True,
                "transaction_state": "isolated_preserved",
                "quarantine_path": quarantine_path if isolated is not None else None,
            }
        original = named_stat(original_name)
        if original is not None:
            return {
                **base,
                "status": "blocked",
                "reason": f"{reason}:restore_conflict",
                "writes_performed": True,
                "transaction_state": "isolated_preserved",
                "path_recreated": True,
                "quarantine_path": quarantine_path,
            }
        try:
            os.rename(quarantine_name, original_name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        except OSError as exc:
            return {
                **base,
                "status": "blocked",
                "reason": f"{reason}:restore_failed:{type(exc).__name__}",
                "writes_performed": True,
                "transaction_state": "isolated_preserved",
                "quarantine_path": quarantine_path,
            }
        restored = named_stat(original_name)
        if restored is None or (int(restored.st_dev), int(restored.st_ino)) != expected_identity:
            return {
                **base,
                "status": "blocked",
                "reason": f"{reason}:restore_identity_mismatch",
                "writes_performed": True,
                "transaction_state": "restore_unverified",
                "quarantine_path": quarantine_path if named_stat(quarantine_name) else None,
            }
        return {
            **base,
            "status": "blocked",
            "reason": f"{reason}:restored",
            "writes_performed": True,
            "transaction_state": "restored",
            "quarantine_path": None,
        }

    try:
        parent_info = os.fstat(parent_fd)
        if not stat.S_ISDIR(parent_info.st_mode) or int(parent_info.st_dev) != context.device:
            return {**base, "status": "blocked", "reason": "parent_binding_drift"}
        source = named_stat(original_name)
        if source is None:
            return {**base, "status": "missing", "reason": "missing_idempotent"}
        if not stable_snapshot_matches(source):
            return {**base, "status": "blocked", "reason": "pre_rename_identity_drift"}
        if named_stat(quarantine_name) is not None:
            return {**base, "status": "blocked", "reason": "quarantine_name_collision"}

        os.rename(original_name, quarantine_name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        if named_stat(original_name) is not None:
            return restore("original_name_recreated_after_rename")
        matches, moved = named_content_matches(quarantine_name)
        named = named_stat(quarantine_name)
        if (
            not matches
            or moved is None
            or named is None
            or (int(named.st_dev), int(named.st_ino)) != expected_identity
            or (int(moved.st_dev), int(moved.st_ino)) != expected_identity
        ):
            return restore("moved_inode_or_fingerprint_mismatch")

        # Recheck the name-to-inode binding immediately before unlink.  The
        # unpredictable recovery name and retained parent descriptor minimize
        # the remaining name race without broadening the deletion surface.
        final_named = named_stat(quarantine_name)
        if final_named is None or (int(final_named.st_dev), int(final_named.st_ino)) != expected_identity:
            return restore("pre_unlink_name_binding_mismatch")
        os.unlink(quarantine_name, dir_fd=parent_fd)
        if named_stat(quarantine_name) is not None:
            return {
                **base,
                "status": "blocked",
                "reason": "post_unlink_name_still_present",
                "writes_performed": True,
                "transaction_state": "unlink_unverified",
                "quarantine_path": quarantine_path,
            }
        return {
            **base,
            "status": "deleted",
            "reason": "same_directory_quarantine_verified_then_unlinked",
            "writes_performed": True,
            "deleted_inodes": [{"device": expected_identity[0], "inode": expected_identity[1]}],
            "actual_released_allocated_bytes": _allocated_bytes(source),
            "transaction_state": "committed",
        }
    except OSError as exc:
        if named_stat(quarantine_name) is not None:
            return restore(f"transaction_error:{type(exc).__name__}")
        return {**base, "status": "blocked", "reason": f"transaction_error:{type(exc).__name__}"}
    finally:
        os.close(parent_fd)


def apply_p0(
    report_or_path: Mapping[str, Any] | str,
    *,
    confirm_token: str,
    apply: bool,
    mutation_authority: bool = False,
    open_checker: OpenChecker | None = None,
) -> dict[str, Any]:
    """Apply only the fixed P0 subset after token and full-batch preflight."""

    if not apply:
        raise CleanupSafetyError("apply-p0 requires --apply")
    report = _load_report(report_or_path) if isinstance(report_or_path, str) else dict(report_or_path)
    plan, item_by_id = _validate_report(report)
    if confirm_token != plan["confirm_token"]:
        raise CleanupSafetyError("confirmation token mismatch")
    if not plan["fixed_targets"]:
        raise CleanupSafetyError("P0 plan is empty; nothing is authorized")

    current_contexts = _validate_roots([str(root["path"]) for root in report["roots"]])
    context_map = {context.path: context for context in current_contexts}
    for root in report["roots"]:
        context = context_map.get(str(root["path"]))
        if (
            context is None
            or context.realpath != root.get("realpath")
            or context.device != int(root.get("device"))
            or context.inode != int(root.get("inode"))
        ):
            raise CleanupSafetyError("scan root realpath/device/inode drift cancels the apply")
    settings = report.get("settings", {})
    keep_roots = _validate_keep_roots(settings.get("keep_roots", []), current_contexts)
    checker = open_checker or _default_open_checker

    if not mutation_authority:
        return {
            "schema": RECEIPT_SCHEMA,
            "run_id": report["run_id"],
            "plan_sha256": plan["plan_sha256"],
            "priority_schema": PRIORITY_SCHEMA,
            "priority_is_authority": False,
            "mutation_authority": False,
            "status": "blocked",
            "writes_performed": False,
            "deleted": [],
            "skipped": [
                {"id": row["id"], "path": row["path"], "status": "blocked", "reason": "mutation_authority_required"}
                for row in plan["fixed_targets"]
            ],
            "mutation_outcomes": [],
            "mutation_capability": {"enabled": False, "reason": "mutation_authority_required", "platform_policy": "fail_closed"},
            "actual_released_allocated_bytes": 0,
            "actual_release_method": "no deletion performed; mutation authority absent",
            "plan_expanded": False,
        }

    preflight: list[dict[str, Any]] = []
    for target in plan["fixed_targets"]:
        context = context_map[str(target["root_path"])]
        item = item_by_id[str(target["id"])]
        preflight.append(_preflight_target(target, item, context, keep_roots, checker))

    mutation_outcomes: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    deleted: list[dict[str, Any]] = []
    for target, first_check in zip(plan["fixed_targets"], preflight):
        if first_check["status"] != "valid":
            outcome = {
                "schema": "paishu-cleaner/mutation-outcome-v1",
                "path": target["path"],
                "root_path": target["root_path"],
                "status": "skipped",
                "reason": first_check["reason"],
                "writes_performed": False,
                "deleted_inodes": [],
                "partial_child_deletions": [],
                "actual_released_allocated_bytes": 0,
                "transaction_state": "not_started",
                "path_recreated": "not_applicable",
            }
            mutation_outcomes.append(outcome)
            skipped.append(
                {
                    "id": target["id"],
                    "path": target["path"],
                    "status": "missing" if first_check["reason"] == "missing" else "blocked",
                    "reason": first_check["reason"],
                }
            )
            continue
        context = context_map[str(target["root_path"])]
        outcome = _delete_manifest(
            str(target["path"]),
            first_check["manifest"],
            context,
        )
        mutation_outcomes.append(outcome)
        if outcome["status"] == "deleted":
            deleted.append(
                {
                    "id": target["id"],
                    "path": target["path"],
                    "status": "deleted",
                    "reason": outcome["reason"],
                    "deleted_inodes": outcome["deleted_inodes"],
                    "actual_released_allocated_bytes": outcome["actual_released_allocated_bytes"],
                }
            )
        elif outcome["status"] == "missing":
            skipped.append({"id": target["id"], "path": target["path"], "status": "missing", "reason": "missing_idempotent"})
        else:
            skipped.append({"id": target["id"], "path": target["path"], "status": "blocked", "reason": outcome["reason"]})

    blocking = [row for row in skipped if row["status"] == "blocked"]
    if blocking and deleted:
        receipt_status = "partial"
    elif blocking:
        receipt_status = "blocked"
    else:
        receipt_status = "complete"
    released = sum(int(row["actual_released_allocated_bytes"]) for row in deleted)

    return {
        "schema": RECEIPT_SCHEMA,
        "run_id": report["run_id"],
        "plan_sha256": plan["plan_sha256"],
        "priority_schema": PRIORITY_SCHEMA,
        "priority_is_authority": False,
        "mutation_authority": True,
        "status": receipt_status,
        "writes_performed": any(bool(row["writes_performed"]) for row in mutation_outcomes),
        "deleted": deleted,
        "skipped": skipped,
        "mutation_outcomes": mutation_outcomes,
        "mutation_capability": {
            "enabled": True,
            "reason": "same_directory_quarantine_inode_fingerprint_verification",
            "platform_policy": "fail_closed",
        },
        "actual_released_allocated_bytes": released,
        "actual_release_method": "sum of frozen allocated bytes for verified unlinked inodes",
        "plan_expanded": False,
    }


def _literal_absolute_path(value: Any, *, field: str) -> str:
    """Accept one already-resolved absolute path and reject shell-like syntax."""

    if not isinstance(value, str) or not value or "\x00" in value:
        raise CleanupSafetyError(f"{field} must be a non-empty path string")
    if any(character in value for character in ("~", "$", "*", "?", "[", "]", "{", "}")):
        raise CleanupSafetyError(f"{field} may not contain expansion or glob syntax")
    if not os.path.isabs(value) or os.path.normpath(value) != value:
        raise CleanupSafetyError(f"{field} must be an absolute normalized literal path")
    return value


def _pycache_stat_record(info: os.stat_result) -> dict[str, int]:
    return {
        "device": int(info.st_dev),
        "inode": int(info.st_ino),
        "mode": int(info.st_mode),
        "size": int(info.st_size),
        "nlink": int(info.st_nlink),
    }


def _pycache_plan_digest(plan: Mapping[str, Any]) -> str:
    body = dict(plan)
    body.pop("plan_sha256", None)
    return _sha256_bytes(_canonical_json(body).encode("utf-8"))


def _validate_pycache_source_report(report: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Mapping[str, Any]]]:
    if report.get("schema") != REPORT_SCHEMA:
        raise ReportValidationError("approved pycache apply requires current scan-report-v2")
    plan, items = _validate_report(report)
    summary = report.get("summary", {})
    if summary.get("scan_incomplete") is not False or report.get("scan_errors"):
        raise ReportValidationError("incomplete scan report cannot bind approved pycache apply")
    if report.get("mutation_authority") is not False:
        raise ReportValidationError("source scan report must remain mutation_authority=false")
    return plan, items


def freeze_approved_pycache_plan(
    report_or_path: Mapping[str, Any] | str,
    *,
    approved_roots: Sequence[str],
    file_paths: Sequence[str],
    directory_paths: Sequence[str],
    open_checker: OpenChecker | None = None,
) -> dict[str, Any]:
    """Freeze a narrow exact-target plan without granting mutation authority."""

    report = _load_report(report_or_path) if isinstance(report_or_path, str) else dict(report_or_path)
    source_plan, _ = _validate_pycache_source_report(report)
    if not approved_roots or not file_paths or not directory_paths:
        raise CleanupSafetyError("approved roots, .pyc files, and __pycache__ directories are required")
    roots = [_literal_absolute_path(path, field="approved_root") for path in approved_roots]
    files = [_literal_absolute_path(path, field="file_path") for path in file_paths]
    directories = [_literal_absolute_path(path, field="directory_path") for path in directory_paths]
    if len(roots) != len(set(roots)):
        raise CleanupSafetyError("duplicate approved root")
    if len(files) != len(set(files)) or len(directories) != len(set(directories)):
        raise CleanupSafetyError("duplicate pycache target")
    if set(files) & set(directories):
        raise CleanupSafetyError("a path cannot be both a file and directory target")
    if files != sorted(files) or directories != sorted(directories):
        raise CleanupSafetyError("targets must be supplied in canonical sorted order")

    report_roots = {str(row["path"]): row for row in report.get("roots", [])}
    if any(root not in report_roots for root in roots):
        raise CleanupSafetyError("unapproved root is absent from the current scan report")
    contexts = _validate_roots(roots)
    context_by_path = {context.path: context for context in contexts}
    for root in roots:
        row = report_roots[root]
        context = context_by_path[root]
        if any(
            (
                row.get("realpath") != context.realpath,
                int(row.get("device", -1)) != context.device,
                int(row.get("inode", -1)) != context.inode,
            )
        ):
            raise CleanupSafetyError("approved root binding drifted from the scan report")

    def owning_context(path: str) -> RootContext:
        matches = [context for context in contexts if _is_within(path, context.path, allow_equal=False)]
        if len(matches) != 1:
            raise CleanupSafetyError("target must be inside exactly one approved root")
        return matches[0]

    checker = open_checker or _default_open_checker
    directory_rows: list[dict[str, Any]] = []
    for path in directories:
        if os.path.basename(path) != "__pycache__":
            raise CleanupSafetyError("only directories named __pycache__ are supported")
        context = owning_context(path)
        info = os.lstat(path)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
            raise CleanupSafetyError("pycache directory must be a non-symlink directory")
        if int(info.st_dev) != context.device or os.path.ismount(path) or os.path.realpath(path) != path:
            raise CleanupSafetyError("pycache directory device, mount, or realpath is unsafe")
        protected = _protected_path_reason(path, context, (), is_dir=True)
        if protected:
            raise CleanupSafetyError(f"pycache directory is protected: {protected}")
        if _open_evidence(checker, path)["status"] != "closed":
            raise CleanupSafetyError("pycache directory has an open or unknown handle state")
        directory_rows.append({"path": path, "root_path": context.path, **_pycache_stat_record(info)})

    directory_set = set(directories)
    file_rows: list[dict[str, Any]] = []
    for path in files:
        if Path(path).suffix != ".pyc" or os.path.basename(os.path.dirname(path)) != "__pycache__":
            raise CleanupSafetyError("only .pyc files directly inside __pycache__ are supported")
        if os.path.dirname(path) not in directory_set:
            raise CleanupSafetyError("every .pyc parent directory must be explicitly approved")
        context = owning_context(path)
        info = os.lstat(path)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or int(info.st_nlink) != 1:
            raise CleanupSafetyError("pycache file must be a single-link non-symlink regular file")
        if int(info.st_dev) != context.device or os.path.realpath(path) != path:
            raise CleanupSafetyError("pycache file device or realpath is unsafe")
        protected = _protected_path_reason(path, context, (), is_dir=False)
        if protected:
            raise CleanupSafetyError(f"pycache file is protected: {protected}")
        if _open_evidence(checker, path)["status"] != "closed":
            raise CleanupSafetyError("pycache file has an open or unknown handle state")
        file_rows.append(
            {
                "path": path,
                "root_path": context.path,
                "content_sha256": _sha256_file(path),
                **_pycache_stat_record(info),
            }
        )

    expected_children: dict[str, set[str]] = {path: set() for path in directories}
    for path in files:
        expected_children[os.path.dirname(path)].add(os.path.basename(path))
    for path in directories:
        if set(os.listdir(path)) != expected_children[path]:
            raise CleanupSafetyError("pycache directory contains an unapproved extra entry")

    target_order = files + directories
    root_rows = [
        {
            "path": context.path,
            "realpath": context.realpath,
            "device": context.device,
            "inode": context.inode,
        }
        for context in contexts
    ]
    frozen: dict[str, Any] = {
        "schema": PYCACHE_PLAN_SCHEMA,
        "run_id": str(report["run_id"]),
        "session_id": str(report["session_id"]),
        "batch_id": str(report["batch_id"]),
        "source_report_sha256": _sha256_bytes(_canonical_json(report).encode("utf-8")),
        "source_p0_plan_sha256": str(source_plan["plan_sha256"]),
        "approved_roots": root_rows,
        "files": file_rows,
        "directories": directory_rows,
        "target_order": target_order,
        "action": "apply-approved-pycache-v1",
        "approved": False,
        "mutation_authority": False,
        "platform_permission": False,
    }
    frozen["plan_sha256"] = _pycache_plan_digest(frozen)
    return frozen


def _validate_pycache_plan(
    report: Mapping[str, Any],
    plan: Mapping[str, Any],
    approval: Mapping[str, Any],
    platform_permission: Mapping[str, Any],
) -> None:
    source_plan, _ = _validate_pycache_source_report(report)
    if plan.get("schema") != PYCACHE_PLAN_SCHEMA or plan.get("action") != "apply-approved-pycache-v1":
        raise CleanupSafetyError("unsupported approved pycache plan")
    if plan.get("plan_sha256") != _pycache_plan_digest(plan):
        raise CleanupSafetyError("approved pycache plan SHA-256 mismatch")
    if plan.get("approved") is not False or plan.get("mutation_authority") is not False:
        raise CleanupSafetyError("frozen plan must not manufacture approval or mutation authority")
    if plan.get("platform_permission") is not False:
        raise CleanupSafetyError("frozen plan must not manufacture platform permission")
    expected_report_hash = _sha256_bytes(_canonical_json(report).encode("utf-8"))
    if any(
        (
            plan.get("run_id") != report.get("run_id"),
            plan.get("session_id") != report.get("session_id"),
            plan.get("batch_id") != report.get("batch_id"),
            plan.get("source_report_sha256") != expected_report_hash,
            plan.get("source_p0_plan_sha256") != source_plan.get("plan_sha256"),
        )
    ):
        raise CleanupSafetyError("scan report, run, batch, or plan binding drift")
    files = plan.get("files")
    directories = plan.get("directories")
    roots = plan.get("approved_roots")
    if not isinstance(files, list) or not isinstance(directories, list) or not isinstance(roots, list):
        raise CleanupSafetyError("approved pycache target lists are invalid")
    file_paths = [row.get("path") for row in files if isinstance(row, Mapping)]
    directory_paths = [row.get("path") for row in directories if isinstance(row, Mapping)]
    root_paths = [row.get("path") for row in roots if isinstance(row, Mapping)]
    if len(file_paths) != len(files) or len(directory_paths) != len(directories) or len(root_paths) != len(roots):
        raise CleanupSafetyError("approved pycache plan contains malformed target rows")
    if any(len(values) != len(set(values)) for values in (file_paths, directory_paths, root_paths)):
        raise CleanupSafetyError("approved pycache plan contains duplicate targets")
    if file_paths != sorted(file_paths) or directory_paths != sorted(directory_paths):
        raise CleanupSafetyError("approved pycache target order is non-canonical")
    if plan.get("target_order") != file_paths + directory_paths:
        raise CleanupSafetyError("approved pycache target order drift")
    for path in root_paths + file_paths + directory_paths:
        _literal_absolute_path(path, field="frozen_target")
    if any(Path(path).suffix != ".pyc" or os.path.basename(os.path.dirname(path)) != "__pycache__" for path in file_paths):
        raise CleanupSafetyError("approved pycache plan contains a wrong file extension or parent")
    if any(os.path.basename(path) != "__pycache__" for path in directory_paths):
        raise CleanupSafetyError("approved pycache plan contains a wrong directory name")
    for document, schema, label in (
        (approval, PYCACHE_APPROVAL_SCHEMA, "user approval"),
        (platform_permission, PYCACHE_PERMISSION_SCHEMA, "platform permission"),
    ):
        if document.get("schema") != schema or document.get("approved") is not True:
            raise CleanupSafetyError(f"{label} is absent or invalid")
        if any(
            (
                document.get("run_id") != plan.get("run_id"),
                document.get("batch_id") != plan.get("batch_id"),
                document.get("plan_sha256") != plan.get("plan_sha256"),
                document.get("target_order") != plan.get("target_order"),
                document.get("approved_roots") != root_paths,
            )
        ):
            raise CleanupSafetyError(f"{label} binding drift")


def _verify_pycache_file_opened(opened: OpenedRegularPath, frozen: Mapping[str, Any]) -> None:
    before = _verify_open_regular_binding(opened)
    digest = hashlib.sha256()
    os.lseek(opened.descriptor, 0, os.SEEK_SET)
    while True:
        block = os.read(opened.descriptor, 1024 * 1024)
        if not block:
            break
        digest.update(block)
    after = _verify_open_regular_binding(opened)
    expected = (
        int(frozen["device"]), int(frozen["inode"]), int(frozen["mode"]),
        int(frozen["size"]), int(frozen["nlink"]), str(frozen["content_sha256"]),
    )
    observed_before = (
        int(before.st_dev), int(before.st_ino), int(before.st_mode),
        int(before.st_size), int(before.st_nlink), digest.hexdigest(),
    )
    observed_after = (
        int(after.st_dev), int(after.st_ino), int(after.st_mode),
        int(after.st_size), int(after.st_nlink), digest.hexdigest(),
    )
    if observed_before != expected or observed_after != expected or int(after.st_nlink) != 1:
        raise CleanupSafetyError("pycache file device/inode/mode/size/hash/link drift")


def _validate_prior_pycache_receipt(prior: Mapping[str, Any] | None, plan: Mapping[str, Any]) -> set[str]:
    if prior is None:
        return set()
    if prior.get("schema") != PYCACHE_RECEIPT_SCHEMA or prior.get("plan_sha256") != plan.get("plan_sha256"):
        raise CleanupSafetyError("prior pycache receipt does not bind the frozen plan")
    completed = prior.get("completed_targets")
    if not isinstance(completed, list) or any(path not in plan["target_order"] for path in completed):
        raise CleanupSafetyError("prior pycache receipt completed-target set is invalid")
    if completed != plan["target_order"][: len(completed)] or len(completed) != len(set(completed)):
        raise CleanupSafetyError("prior pycache receipt does not preserve exact target order")
    return set(completed)


def apply_approved_pycache_v1(
    report_or_path: Mapping[str, Any] | str,
    plan_or_path: Mapping[str, Any] | str,
    approval_or_path: Mapping[str, Any] | str,
    permission_or_path: Mapping[str, Any] | str,
    *,
    prior_receipt: Mapping[str, Any] | None = None,
    open_checker: OpenChecker | None = None,
    failure_injector: Callable[[str, int], None] | None = None,
) -> dict[str, Any]:
    """Apply only exact approved .pyc files, then their exact empty directories."""

    def load(value: Mapping[str, Any] | str) -> dict[str, Any]:
        if isinstance(value, str):
            return json.loads(_read_text_nofollow(value, max_bytes=MAX_REPORT_BYTES))
        return dict(value)

    report, plan, approval, permission = map(load, (report_or_path, plan_or_path, approval_or_path, permission_or_path))
    _validate_pycache_plan(report, plan, approval, permission)
    completed = _validate_prior_pycache_receipt(prior_receipt, plan)
    checker = open_checker or _default_open_checker
    target_order = list(plan["target_order"])
    completed_order = [path for path in target_order if path in completed]
    if len(completed_order) == len(target_order):
        return {
            "schema": PYCACHE_RECEIPT_SCHEMA, "status": "already_applied",
            "run_id": plan["run_id"], "batch_id": plan["batch_id"],
            "plan_sha256": plan["plan_sha256"], "writes_performed": False,
            "completed_targets": completed_order, "deleted_files": [], "removed_directories": [],
            "remaining_targets": [], "compensation_state": "not_required",
            "approved": True, "platform_permission": True, "plan_expanded": False,
        }

    root_contexts = _validate_roots([str(row["path"]) for row in plan["approved_roots"]])
    contexts = {context.path: context for context in root_contexts}
    keep_roots = _validate_keep_roots(
        report.get("settings", {}).get("keep_roots", []),
        root_contexts,
    )
    for row in plan["approved_roots"]:
        context = contexts[str(row["path"])]
        if any((row.get("realpath") != context.realpath, int(row.get("device", -1)) != context.device, int(row.get("inode", -1)) != context.inode)):
            raise CleanupSafetyError("approved root pre-state drift")

    file_rows = {str(row["path"]): row for row in plan["files"]}
    directory_rows = {str(row["path"]): row for row in plan["directories"]}
    opened_files: dict[str, OpenedRegularPath] = {}
    opened_directories: dict[str, OpenedDirectoryPath] = {}
    try:
        # Phase A: check the complete plan for external open handles before this
        # process retains any target or ancestor descriptor.  In particular,
        # lsof +D on a later __pycache__ directory must not observe descriptors
        # that this same apply call opened while checking earlier .pyc files.
        for path in target_order:
            frozen = file_rows.get(path) or directory_rows.get(path)
            assert frozen is not None
            context = contexts[str(frozen["root_path"])]
            if not _is_within(path, context.path, allow_equal=False) or os.path.realpath(path) != path:
                if path in completed and not os.path.lexists(path):
                    continue
                raise CleanupSafetyError("approved pycache target escaped its root or realpath drifted")
            if path in completed:
                if os.path.lexists(path):
                    raise CleanupSafetyError("prior receipt target was recreated")
                continue
            if not os.path.lexists(path):
                raise CleanupSafetyError("approved pycache target is missing without a prior receipt")
            protected = _protected_path_reason(
                path,
                context,
                keep_roots,
                is_dir=path in directory_rows,
            )
            if protected:
                raise CleanupSafetyError(f"approved pycache target became protected: {protected}")
            if _open_evidence(checker, path)["status"] != "closed":
                raise CleanupSafetyError("approved pycache target is open or open-state is unknown")

        # Phase B: only after every open-state check is conclusively closed,
        # retain no-follow descriptors and revalidate every frozen identity and
        # exact directory membership.  There are deliberately no open-checker
        # calls in this phase: self-held descriptors are binding evidence, not
        # permission to ignore external handles detected by Phase A.
        for path in target_order:
            frozen = file_rows.get(path) or directory_rows.get(path)
            assert frozen is not None
            context = contexts[str(frozen["root_path"])]
            if path in completed:
                continue
            if path in file_rows:
                opened = _open_regular_path_nofollow(path)
                _verify_pycache_file_opened(opened, frozen)
                if int(opened.initial.st_dev) != context.device:
                    raise CleanupSafetyError("approved pycache file crossed a mount")
                opened_files[path] = opened
            else:
                opened = _open_directory_path_nofollow(path)
                info = _verify_open_directory_binding(opened)
                expected = (int(frozen["device"]), int(frozen["inode"]), int(frozen["mode"]))
                observed = (int(info.st_dev), int(info.st_ino), int(info.st_mode))
                if observed != expected or int(info.st_dev) != context.device or os.path.ismount(path):
                    raise CleanupSafetyError("approved pycache directory device/inode/mode/size drift")
                opened_directories[path] = opened

        expected_children: dict[str, set[str]] = {path: set() for path in directory_rows if path not in completed}
        for path in file_rows:
            parent = os.path.dirname(path)
            if parent in expected_children and path not in completed:
                expected_children[parent].add(os.path.basename(path))
        for path, expected in expected_children.items():
            if set(os.listdir(opened_directories[path].descriptor)) != expected:
                raise CleanupSafetyError("approved pycache directory has an extra or missing entry")

        deleted_files: list[dict[str, Any]] = []
        removed_directories: list[dict[str, Any]] = []
        operation_index = len(completed_order)

        def partial_receipt(reason: str) -> dict[str, Any]:
            remaining = target_order[len(completed_order):]
            return {
                "schema": PYCACHE_RECEIPT_SCHEMA, "status": "partial_failure",
                "reason": reason, "run_id": plan["run_id"], "batch_id": plan["batch_id"],
                "plan_sha256": plan["plan_sha256"], "writes_performed": bool(completed_order),
                "completed_targets": list(completed_order), "deleted_files": deleted_files,
                "removed_directories": removed_directories, "remaining_targets": remaining,
                "compensation_state": "irreversible_exact_deletions_recorded_resume_requires_this_receipt",
                "approved": True, "platform_permission": True, "plan_expanded": False,
            }

        for path in target_order:
            if path in completed:
                continue
            try:
                if failure_injector is not None:
                    failure_injector(path, operation_index)
                if path in file_rows:
                    opened = opened_files[path]
                    _verify_pycache_file_opened(opened, file_rows[path])
                    _delete_manifest(
                        path,
                        (),
                        contexts[str(file_rows[path]["root_path"])],
                        direct_pycache_action="unlink",
                        approved_parent_fd=opened.parent_descriptor,
                    )
                    try:
                        os.stat(opened.basename, dir_fd=opened.parent_descriptor, follow_symlinks=False)
                    except FileNotFoundError:
                        pass
                    else:
                        raise CleanupSafetyError("post-unlink name still exists")
                    deleted_files.append({"path": path, "device": int(opened.initial.st_dev), "inode": int(opened.initial.st_ino)})
                else:
                    opened = opened_directories[path]
                    _verify_open_directory_binding(opened)
                    if os.listdir(opened.descriptor):
                        raise CleanupSafetyError("approved pycache directory is not empty after file deletion")
                    parent = _open_directory_path_nofollow(os.path.dirname(path))
                    try:
                        named = os.stat(os.path.basename(path), dir_fd=parent.descriptor, follow_symlinks=False)
                        frozen = directory_rows[path]
                        if (int(named.st_dev), int(named.st_ino), int(named.st_mode)) != (
                            int(frozen["device"]), int(frozen["inode"]), int(frozen["mode"])
                        ):
                            raise CleanupSafetyError("pre-rmdir directory binding drift")
                        _delete_manifest(
                            path,
                            (),
                            contexts[str(directory_rows[path]["root_path"])],
                            direct_pycache_action="rmdir",
                            approved_parent_fd=parent.descriptor,
                        )
                    finally:
                        _close_open_directory(parent)
                    removed_directories.append({"path": path, "device": int(frozen["device"]), "inode": int(frozen["inode"])})
                completed.add(path)
                completed_order.append(path)
                operation_index += 1
            except Exception as exc:
                return partial_receipt(f"{type(exc).__name__}:{exc}")

        return {
            "schema": PYCACHE_RECEIPT_SCHEMA, "status": "complete",
            "run_id": plan["run_id"], "batch_id": plan["batch_id"],
            "plan_sha256": plan["plan_sha256"], "writes_performed": True,
            "completed_targets": completed_order, "deleted_files": deleted_files,
            "removed_directories": removed_directories, "remaining_targets": [],
            "compensation_state": "not_required", "approved": True,
            "platform_permission": True, "plan_expanded": False,
        }
    finally:
        for opened in opened_files.values():
            _close_open_regular(opened)
        for opened in opened_directories.values():
            _close_open_directory(opened)


def _p1_preview_lines(items: Sequence[Mapping[str, Any]]) -> list[str]:
    lines = [
        "# CLEANUP_PENDING: P1 grouped consolidation/move preview only.",
        "# No shipped P1 apply/move path exists; current approval cannot activate one.",
        "# P1 is a cleanup priority only, never approval, permission, or mutation authority.",
    ]
    if not items:
        lines.append("# no P1 items")
    for item in items:
        if item.get("type") == "duplicate_group":
            lines.append(
                f"# grouped-consolidation-preview -- {shlex.quote(str(item['id']))}"
            )
            for member in item.get("paths", []):
                lines.append(f"# member -- {shlex.quote(str(member))}")
            continue
        candidate = item.get("replacement_candidate")
        replacement = candidate.get("path") if isinstance(candidate, Mapping) else None
        lines.append(
            f"# move-preview -- {shlex.quote(str(item['path']))}"
            + (
                f"  # replacement candidate only: {shlex.quote(str(replacement))}"
                if replacement
                else ""
            )
        )
    return lines


def preview_p1(report_or_path: Mapping[str, Any] | str) -> str:
    """Return shell-quoted comments only; this function never mutates anything."""

    report = _load_report(report_or_path) if isinstance(report_or_path, str) else dict(report_or_path)
    _validate_report(report, allow_legacy_readonly=True)
    p1 = [item for item in report["items"] if item.get("priority") == "P1"]
    return "\n".join(_p1_preview_lines(p1)) + "\n"


def _positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("value must be positive")
    return parsed
