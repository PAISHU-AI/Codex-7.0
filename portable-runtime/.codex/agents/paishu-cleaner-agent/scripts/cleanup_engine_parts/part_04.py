

def scan_roots(
    roots: Sequence[str],
    *,
    log_age_days: int = DEFAULT_LOG_AGE_DAYS,
    office_lock_age_hours: int = DEFAULT_OFFICE_LOCK_AGE_HOURS,
    abnormal_size_bytes: int = DEFAULT_ABNORMAL_SIZE_BYTES,
    duplicate_min_size: int = 1,
    keep_roots: Sequence[str] = (),
    open_checker: OpenChecker | None = None,
    run_id: str | None = None,
    session_id: str | None = None,
    batch_id: str | None = None,
    scan_tier: str = FAST_SCAN_TIER,
    max_entries: int | None = None,
    time_budget_seconds: int | None = None,
    clock: Callable[[], float] | None = None,
    now: dt.datetime | None = None,
) -> tuple[dict[str, Any], str]:
    """Scan bounded roots and return a JSON report object plus Markdown."""

    if log_age_days < 1:
        raise CleanupSafetyError("log_age_days must be at least 1")
    if office_lock_age_hours < 1:
        raise CleanupSafetyError("office_lock_age_hours must be at least 1")
    if abnormal_size_bytes < 1 or duplicate_min_size < 1:
        raise CleanupSafetyError("size thresholds must be positive")
    if scan_tier not in SCAN_TIERS:
        raise CleanupSafetyError(f"scan_tier must be one of {SCAN_TIERS}")
    contexts = _validate_roots(roots)
    if scan_tier == DEEP_SCAN_TIER and len(contexts) != 1:
        raise CleanupSafetyError(
            "S2_DEEP requires exactly one bounded root per independently approved batch"
        )
    actual_run_id = _bounded_slug(run_id or str(uuid.uuid4()), field="run_id")
    actual_session_id = _bounded_slug(
        session_id or f"session-{actual_run_id}", field="session_id"
    )
    actual_batch_id = _bounded_slug(
        batch_id or f"batch-{actual_run_id}", field="batch_id"
    )
    actual_max_entries = (
        DEFAULT_FAST_MAX_ENTRIES
        if scan_tier == FAST_SCAN_TIER
        else DEFAULT_DEEP_MAX_ENTRIES
    ) if max_entries is None else max_entries
    actual_time_budget = (
        DEFAULT_FAST_TIME_BUDGET_SECONDS
        if scan_tier == FAST_SCAN_TIER
        else DEFAULT_DEEP_TIME_BUDGET_SECONDS
    ) if time_budget_seconds is None else time_budget_seconds
    if actual_max_entries < 1 or actual_time_budget < 1:
        raise CleanupSafetyError("scan budgets must be positive")
    validated_keep_roots = _validate_keep_roots(keep_roots, contexts)
    current = now or dt.datetime.now(dt.timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=dt.timezone.utc)
    checker = open_checker or _default_open_checker
    builder = _ScanBuilder(
        contexts,
        keep_roots=validated_keep_roots,
        log_age_days=log_age_days,
        office_lock_age_hours=office_lock_age_hours,
        abnormal_size_bytes=abnormal_size_bytes,
        duplicate_min_size=duplicate_min_size,
        scan_tier=scan_tier,
        max_entries=actual_max_entries,
        time_budget_seconds=actual_time_budget,
        clock=clock or time.monotonic,
        now=current,
        open_checker=checker,
    )
    builder.scan()
    items = sorted(
        builder.items,
        key=lambda item: (PRIORITIES.index(item["priority"]), item.get("path", ""), item["id"]),
    )
    scan_incomplete = bool(builder.errors) or builder.budget_exhausted
    if scan_incomplete:
        for item in items:
            if item.get("priority") == "P0":
                item["priority"] = "P3"
                item["action_allowed"] = False
                item["reason"] = (
                    "scan_incomplete: budget ended before the fixed batch completed"
                    if builder.budget_exhausted
                    else "scan_incomplete: traversal/hash/permission evidence is incomplete"
                )
                item["recommendation"] = "skip; finish or restart the exact batch before approval"
        items.sort(
            key=lambda item: (
                PRIORITIES.index(item["priority"]),
                item.get("path", ""),
                item["id"],
            )
        )
    p0_items = [item for item in items if item["priority"] == "P0"]
    root_rows = [context.to_dict() for context in contexts]
    zone_rows = [
        {
            "zone_id": "zone-"
            + _sha256_bytes(
                _canonical_json(
                    {
                        "path": context.path,
                        "device": context.device,
                        "inode": context.inode,
                    }
                ).encode("utf-8")
            )[:20],
            "root_path": context.path,
            "status": "partial" if scan_incomplete else "complete",
        }
        for context in contexts
    ]
    zone_ids = [row["zone_id"] for row in zone_rows]
    fixed_targets = [_fixed_target_from_item(item) for item in p0_items]
    digest_payload = _plan_payload(
        actual_run_id,
        root_rows,
        fixed_targets,
        scan_tier=scan_tier,
        session_id=actual_session_id,
        batch_id=actual_batch_id,
        zone_ids=zone_ids,
    )
    plan_digest = _plan_sha256(digest_payload)
    counts = {priority: sum(1 for item in items if item["priority"] == priority) for priority in PRIORITIES}

    p1_preview_bytes = 0
    for item in items:
        if item["priority"] != "P1":
            continue
        p1_preview_bytes += int(
            item.get("estimated_reclaimable_bytes", item.get("allocated_bytes", 0))
        )
    p2_manual_bytes = 0
    for item in items:
        if item["priority"] != "P2":
            continue
        if item["type"] == "duplicate_group":
            p2_manual_bytes += int(item.get("estimated_reclaimable_bytes", 0))
        else:
            p2_manual_bytes += int(item.get("allocated_bytes", 0))

    report: dict[str, Any] = {
        "schema": REPORT_SCHEMA,
        "run_id": actual_run_id,
        "session_id": actual_session_id,
        "batch_id": actual_batch_id,
        "scan_tier": scan_tier,
        "created_at": current.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
        "mode": "SCAN",
        "priority_schema": PRIORITY_SCHEMA,
        "priority_is_authority": False,
        "mutation_authority": False,
        "high_risk_channel": "separate_outside_p0_p4",
        "cleanup_writes_performed": False,
        "writes_performed": False,
        "roots": root_rows,
        "zones": zone_rows,
        "settings": {
            "log_age_days": log_age_days,
            "office_lock_age_hours": office_lock_age_hours,
            "abnormal_size_bytes": abnormal_size_bytes,
            "duplicate_min_size": duplicate_min_size,
            "duplicate_scan_enabled": scan_tier == DEEP_SCAN_TIER,
            "reference_audit_enabled": scan_tier == DEEP_SCAN_TIER,
            "max_entries": actual_max_entries,
            "time_budget_seconds": actual_time_budget,
            "keep_roots": list(validated_keep_roots),
            "follow_symlinks": False,
            "cross_mounts": False,
        },
        "summary": {
            "candidate_counts": counts,
            "priority_definitions": {
                "P0": "fixed_safe_high_confidence_candidate_plan_only",
                "P1": "grouped_consolidation_or_move_preview_only",
                "P2": "per_item_owner_review_no_batch_authority",
                "P3": "deferred_unknown_incomplete_evidence_report_only",
                "P4": "protected_prohibited_preserve_never_actionable",
            },
            "total_candidates": len(items),
            "excluded_counts": dict(sorted(builder.exclusions.items())),
            "scan_error_count": len(builder.errors),
            "scan_incomplete": scan_incomplete,
            "budget": {
                "status": "partial" if builder.budget_exhausted else "complete",
                "reason": builder.budget_reason,
                "entries_seen": builder.entries_seen,
                "completed_roots": builder.completed_roots,
                "pending_roots": (
                    builder.pending_roots
                    if builder.pending_roots
                    else ([context.path for context in contexts] if builder.budget_exhausted else [])
                ),
            },
            "deep_scan_recommended": bool(builder.deep_scan_queue)
            or builder.budget_exhausted,
            "duplicate_scan_deferred_count": builder.duplicate_scan_deferred_count,
            "estimated_space": {
                "P0_fixed_plan_bytes": sum(int(item["allocated_bytes"]) for item in p0_items),
                "P1_preview_bytes": p1_preview_bytes,
                "P2_manual_review_bytes": p2_manual_bytes,
                "P3_actionable_bytes": 0,
                "P4_actionable_bytes": 0,
                "label": "estimated_before_apply",
            },
        },
        "schema_migration": {
            "from": LEGACY_REPORT_SCHEMA,
            "to": REPORT_SCHEMA,
            "legacy_read_only": True,
            "priority_schema": PRIORITY_SCHEMA,
            "item_id_schema": ITEM_ID_SCHEMA,
            "legacy_p3_split": ["P3", "P4"],
            "legacy_duplicate_p2_maps_to": "P1",
            "id_migrations": sorted(
                (
                    {
                        "legacy_v1_id": str(item["legacy_v1_id"]),
                        "v2_id": str(item["id"]),
                    }
                    for item in items
                    if isinstance(item.get("legacy_v1_id"), str)
                ),
                key=lambda row: (row["v2_id"], row["legacy_v1_id"]),
            ),
        },
        "p0_plan": {
            "schema": "paishu-cleaner/p0-plan-v2",
            "run_id": actual_run_id,
            "session_id": actual_session_id,
            "batch_id": actual_batch_id,
            "scan_tier": scan_tier,
            "zone_ids": zone_ids,
            "plan_sha256": plan_digest,
            "confirm_token": f"DELETE-P0:{actual_run_id}:{plan_digest}",
            "fixed_targets": fixed_targets,
            "approval_scope": (
                "one whole-batch approval; exact targets only; mutation disabled"
            ),
        },
        "items": items,
        "duplicate_groups": builder.duplicate_groups,
        "deep_scan_queue": builder.deep_scan_queue,
        "reference_audit": builder.reference_audit,
        "scan_errors": builder.errors,
    }
    markdown = render_markdown(report)
    return report, markdown


def _escape_markdown(value: Any) -> str:
    text = str(value).replace("\n", " ").replace("\r", " ").replace("|", "\\|")
    return text if len(text) <= 320 else text[:317] + "..."


def _human_bytes(value: int) -> str:
    number = float(value)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(number) < 1024 or unit == "TiB":
            return f"{number:.1f} {unit}"
        number /= 1024
    return f"{value} B"


def _item_evidence_summary(item: Mapping[str, Any]) -> str:
    reference = item.get("reference_check", {})
    open_file = item.get("open_file", {})
    ignored = item.get("gitignore_evidence", {}).get("ignored")
    return (
        f"{item.get('reason')}; ref={reference.get('status')}; "
        f"ignored={ignored}; open={open_file.get('status')}; "
        f"mtime={item.get('mtime')}; allocated={item.get('allocated_bytes')}"
    )


def render_markdown(report: Mapping[str, Any]) -> str:
    """Render ordered P0-P4 tables and the fixed-plan confirmation token."""

    if report.get("schema") not in READ_ONLY_REPORT_SCHEMAS:
        raise ReportValidationError("cannot render unknown report schema")
    report_schema = str(report["schema"])
    render_priorities = PRIORITIES if report_schema == REPORT_SCHEMA else LEGACY_PRIORITIES
    summary = report["summary"]
    plan = report["p0_plan"]
    lines = [
        "# PAISHU Cleaner Scan Report",
        "",
        f"- Run ID: `{_escape_markdown(report['run_id'])}`",
        f"- Session ID: `{_escape_markdown(report['session_id'])}`",
        f"- Batch ID: `{_escape_markdown(report['batch_id'])}`",
        f"- 扫描层级: `{_escape_markdown(report['scan_tier'])}`",
        f"- Plan SHA-256: `{_escape_markdown(plan['plan_sha256'])}`",
        f"- P0 whole-batch token: `{_escape_markdown(plan['confirm_token'])}`",
        f"- Report schema: `{_escape_markdown(report_schema)}`",
        "- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）",
        "- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。",
        f"- 预计 P0 可释放: {_human_bytes(summary['estimated_space']['P0_fixed_plan_bytes'])}",
        f"- 预计 P1 分组合并/移动预览: {_human_bytes(summary['estimated_space']['P1_preview_bytes'])}",
        f"- P2 人工复核空间: {_human_bytes(summary['estimated_space']['P2_manual_review_bytes'])}",
        "",
        "## P0 固定审批清单（删除能力禁用）",
        "",
    ]
    fixed = plan["fixed_targets"]
    if fixed:
        for position, target in enumerate(fixed, start=1):
            lines.append(
                f"{position}. `{_escape_markdown(target['path'])}` "
                f"(`{_escape_markdown(target['fingerprint_sha256'])}`)"
            )
    else:
        lines.append("无 P0 目标；不得执行 apply-p0。")

    items = report.get("items", [])
    if report_schema == LEGACY_REPORT_SCHEMA:
        lines.extend(
            ["", "> legacy scan-report-v1 仅可读取/预览，不可用于 apply-p0。"]
        )
    for priority in render_priorities:
        lines.extend(
            [
                "",
                f"## {priority}",
                "",
                "| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |",
                "|---|---|---|---|---|---|",
            ]
        )
        selected = [item for item in items if item.get("priority") == priority]
        if not selected:
            lines.append(f"| - | - | 无 {priority} 项 | - | {priority} | - |")
            if priority == "P1":
                lines.extend(["", "### P1 分组合并/移动预览", "", "```sh"])
                lines.extend(_p1_preview_lines(selected))
                lines.append("```")
            continue
        for item in selected:
            path_display = "<br>".join(item.get("paths", [item.get("path", "")]))
            lines.append(
                "| {path} | {kind} | {evidence} | {confidence} | {priority} | {suggestion} |".format(
                    path=_escape_markdown(path_display),
                    kind=_escape_markdown(item.get("type")),
                    evidence=_escape_markdown(_item_evidence_summary(item)),
                    confidence=_escape_markdown(item.get("confidence")),
                    priority=priority,
                    suggestion=_escape_markdown(item.get("recommendation")),
                )
            )
        if priority == "P1":
            lines.extend(["", "### P1 分组合并/移动预览", "", "```sh"])
            lines.extend(_p1_preview_lines(selected))
            lines.append("```")
    lines.extend(
        [
            "",
            "## 计数与边界",
            "",
            f"- 候选计数: `{_escape_markdown(summary['candidate_counts'])}`",
            f"- 排除计数: `{_escape_markdown(summary['excluded_counts'])}`",
            f"- 扫描异常: `{summary['scan_error_count']}`（异常不提升为可执行项）",
            f"- 预算状态: `{_escape_markdown(summary['budget'])}`",
            f"- 建议进入 S2_DEEP: `{summary['deep_scan_recommended']}`",
            f"- S1 延后重复候选数: `{summary['duplicate_scan_deferred_count']}`",
            f"- 深扫队列: `{_escape_markdown(report.get('deep_scan_queue', []))}`",
            f"- 引用审计: `{_escape_markdown(report.get('reference_audit', {}))}`",
            "- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。",
            "- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。",
            "- 空间释放结果只在执行后的独立回执中计算。",
            "",
        ]
    )
    return "\n".join(lines)


def _validate_new_output_path(path: str) -> str:
    destination = os.path.abspath(os.path.expanduser(path))
    parent = os.path.dirname(destination)
    if os.path.lexists(destination):
        raise CleanupSafetyError(f"output already exists; overwrite is forbidden: {destination}")
    if not os.path.isdir(parent) or os.path.islink(parent) or os.path.realpath(parent) != parent:
        raise CleanupSafetyError(f"output parent must be an existing non-symlink directory: {parent}")
    return destination


def _reserve_output(path: str) -> OutputReservation:
    destination = _validate_new_output_path(path)
    if not hasattr(os, "O_DIRECTORY") or not hasattr(os, "O_NOFOLLOW"):
        raise CleanupSafetyError("platform lacks safe output reservation primitives")
    if os.open not in os.supports_dir_fd:
        raise CleanupSafetyError("platform lacks dir_fd output reservation support")
    parent = os.path.dirname(destination)
    basename = os.path.basename(destination)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    opened_parent = _open_directory_path_nofollow(parent)
    keep_parent_open = False
    descriptor: int | None = None
    try:
        _verify_open_directory_binding(opened_parent)
        try:
            descriptor = os.open(
                basename,
                flags,
                0o600,
                dir_fd=opened_parent.descriptor,
            )
        except FileExistsError as exc:
            raise CleanupSafetyError(
                f"output appeared concurrently; overwrite is forbidden: {destination}"
            ) from exc
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode):
            os.close(descriptor)
            raise CleanupSafetyError("reserved output is not a regular file")
        reservation = OutputReservation(
            path=destination,
            descriptor=descriptor,
            parent=opened_parent,
            device=int(info.st_dev),
            inode=int(info.st_ino),
        )
        try:
            _verify_open_directory_binding(opened_parent)
        except (CleanupSafetyError, OSError) as exc:
            descriptor = None
            keep_parent_open = True
            recovery = _cancel_output_reservation(reservation)
            raise OutputReservationError(
                "output parent binding drifted during reservation; pathname was left untouched",
                recovery=recovery,
            ) from exc
        keep_parent_open = True
        return reservation
    except Exception:
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError:
                pass
        raise
    finally:
        if not keep_parent_open:
            _close_open_directory(opened_parent)


def _close_reservation_descriptor(reservation: OutputReservation) -> None:
    try:
        os.close(reservation.descriptor)
    except OSError:
        pass
    _close_open_directory(reservation.parent)


def _inspect_output_binding(reservation: OutputReservation) -> dict[str, Any]:
    """Describe whether the requested path still names the reserved inode."""

    parent_chain_bound = True
    binding_error: str | None = None
    try:
        _verify_open_directory_binding(reservation.parent)
    except (CleanupSafetyError, OSError) as exc:
        parent_chain_bound = False
        binding_error = type(exc).__name__

    name_still_bound: bool | None
    try:
        descriptor_info = os.fstat(reservation.descriptor)
        named_info = os.stat(
            os.path.basename(reservation.path),
            dir_fd=reservation.parent.descriptor,
            follow_symlinks=False,
        )
    except FileNotFoundError:
        name_still_bound = False
    except OSError as exc:
        name_still_bound = None
        if binding_error is None:
            binding_error = type(exc).__name__
    else:
        expected_identity = (reservation.device, reservation.inode)
        name_still_bound = (
            stat.S_ISREG(descriptor_info.st_mode)
            and stat.S_ISREG(named_info.st_mode)
            and (int(descriptor_info.st_dev), int(descriptor_info.st_ino))
            == expected_identity
            and (int(named_info.st_dev), int(named_info.st_ino))
            == expected_identity
        )

    if not parent_chain_bound:
        status = "parent_ancestor_binding_changed"
    elif name_still_bound is True:
        status = "reserved_inode_still_named"
    elif name_still_bound is False:
        status = "name_binding_changed"
    else:
        status = "name_binding_unknown"

    outcome: dict[str, Any] = {
        "status": status,
        "binding_status": status,
        "parent_chain_bound": parent_chain_bound,
        "name_still_bound_in_open_parent": name_still_bound,
        "requested_path_reliable": parent_chain_bound,
        "recovery_path": (
            reservation.path if status == "reserved_inode_still_named" else None
        ),
    }
    if binding_error is not None:
        outcome["binding_error"] = binding_error
    return outcome


def _reservation_name_matches(reservation: OutputReservation) -> bool:
    return _inspect_output_binding(reservation)["status"] == "reserved_inode_still_named"


def _cancel_output_reservation(reservation: OutputReservation) -> dict[str, Any]:
    """Close descriptors and deliberately leave every pathname untouched."""

    binding = _inspect_output_binding(reservation)
    outcome: dict[str, Any] = {
        "schema": "paishu-cleaner/output-recovery-v1",
        "status": binding["status"],
        "binding_status": binding["binding_status"],
        "path": reservation.path,
        "requested_path": reservation.path,
        "requested_path_reliable": binding["requested_path_reliable"],
        "path_touched": False,
        "cleanup_performed": False,
        "recovery_path": binding["recovery_path"],
        "parent_chain_bound": binding["parent_chain_bound"],
        "name_still_bound_in_open_parent": binding[
            "name_still_bound_in_open_parent"
        ],
        "reserved_device": reservation.device,
        "reserved_inode": reservation.inode,
    }
    if "binding_error" in binding:
        outcome["binding_error"] = binding["binding_error"]
    _close_reservation_descriptor(reservation)
    return outcome


def _write_reserved_output(reservation: OutputReservation, content: str) -> None:
    try:
        if not _reservation_name_matches(reservation):
            raise CleanupSafetyError(
                "reserved output ancestor/name binding drifted before write"
            )
        writer_descriptor = os.dup(reservation.descriptor)
        with os.fdopen(writer_descriptor, "w", encoding="utf-8", closefd=True) as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        if not _reservation_name_matches(reservation):
            raise CleanupSafetyError(
                "reserved output ancestor/name binding drifted after write"
            )
    except Exception as exc:
        recovery = _cancel_output_reservation(reservation)
        raise OutputReservationError(
            "output write failed; pathname was left untouched",
            recovery=recovery,
        ) from exc
    _close_reservation_descriptor(reservation)


def _write_output(path: str, content: str) -> None:
    reservation = _reserve_output(path)
    _write_reserved_output(reservation, content)


def _load_report(path: str) -> dict[str, Any]:
    try:
        info = os.lstat(path)
    except OSError as exc:
        raise ReportValidationError(f"cannot lstat report: {exc}") from exc
    if not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode):
        raise ReportValidationError("report must be a regular non-symlink file")
    if info.st_size > MAX_REPORT_BYTES:
        raise ReportValidationError("report exceeds maximum allowed size")
    try:
        value = json.loads(_read_text_nofollow(path, max_bytes=MAX_REPORT_BYTES))
    except (OSError, CleanupSafetyError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReportValidationError(f"cannot parse report: {exc}") from exc
    if not isinstance(value, dict):
        raise ReportValidationError("report root must be an object")
    return value


def _validate_report(
    report: Mapping[str, Any],
    *,
    allow_legacy_readonly: bool = False,
) -> tuple[dict[str, Any], dict[str, Mapping[str, Any]]]:
    report_schema = report.get("schema")
    if report_schema not in READ_ONLY_REPORT_SCHEMAS:
        raise ReportValidationError(
            f"report schema must be one of {READ_ONLY_REPORT_SCHEMAS}"
        )
    if report_schema == LEGACY_REPORT_SCHEMA and not allow_legacy_readonly:
        raise ReportValidationError(
            "legacy scan-report-v1 is read-only; a fresh scan-report-v2 is required"
        )
    scan_errors = report.get("scan_errors")
    if not isinstance(scan_errors, list) or scan_errors:
        raise ReportValidationError("scan_errors must be an empty list before apply/preview")
    summary = report.get("summary")
    if not isinstance(summary, Mapping) or bool(summary.get("scan_incomplete")):
        raise ReportValidationError("incomplete or budget-limited scan cannot be applied")
    run_id = report.get("run_id")
    if not isinstance(run_id, str):
        raise ReportValidationError("report run_id is missing")
    roots = report.get("roots")
    items = report.get("items")
    plan = report.get("p0_plan")
    if not isinstance(roots, list) or not isinstance(items, list) or not isinstance(plan, Mapping):
        raise ReportValidationError("report roots/items/p0_plan are invalid")
    fixed = plan.get("fixed_targets")
    if not isinstance(fixed, list):
        raise ReportValidationError("fixed_targets must be a list")
    if plan.get("run_id") != run_id:
        raise ReportValidationError("P0 plan Run ID mismatch")
    scan_tier = report.get("scan_tier")
    session_id = report.get("session_id")
    batch_id = report.get("batch_id")
    zones = report.get("zones")
    if (
        scan_tier not in SCAN_TIERS
        or not isinstance(session_id, str)
        or not isinstance(batch_id, str)
        or not isinstance(zones, list)
    ):
        raise ReportValidationError("scan tier/session/batch/zones are invalid")
    zone_ids = [
        zone.get("zone_id")
        for zone in zones
        if isinstance(zone, Mapping) and isinstance(zone.get("zone_id"), str)
    ]
    if len(zone_ids) != len(zones):
        raise ReportValidationError("zone identifiers are invalid")
    if (
        plan.get("schema") != "paishu-cleaner/p0-plan-v2"
        or plan.get("session_id") != session_id
        or plan.get("batch_id") != batch_id
        or plan.get("scan_tier") != scan_tier
        or sorted(plan.get("zone_ids", [])) != sorted(zone_ids)
    ):
        raise ReportValidationError("P0 plan tier/session/batch/zone binding mismatch")
    try:
        payload = _plan_payload(
            run_id,
            roots,
            fixed,
            scan_tier=scan_tier,
            session_id=session_id,
            batch_id=batch_id,
            zone_ids=zone_ids,
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ReportValidationError(f"invalid P0 plan fields: {exc}") from exc
    digest = _plan_sha256(payload)
    if plan.get("plan_sha256") != digest:
        raise ReportValidationError("P0 plan SHA-256 mismatch")
    expected_token = f"DELETE-P0:{run_id}:{digest}"
    if plan.get("confirm_token") != expected_token:
        raise ReportValidationError("P0 confirmation token field mismatch")

    item_by_id: dict[str, Mapping[str, Any]] = {}
    allowed_priorities = PRIORITIES if report_schema == REPORT_SCHEMA else LEGACY_PRIORITIES
    for item in items:
        if not isinstance(item, Mapping) or not isinstance(item.get("id"), str):
            raise ReportValidationError("report contains an invalid item")
        if item.get("priority") not in allowed_priorities:
            raise ReportValidationError("report contains an invalid priority")
        if item.get("priority") != "P0" and bool(item.get("action_allowed")):
            raise ReportValidationError("only P0 may be planner-eligible")
        if item["id"] in item_by_id:
            raise ReportValidationError("report contains duplicate item IDs")
        item_by_id[item["id"]] = item
    if report_schema == REPORT_SCHEMA:
        if (
            report.get("priority_schema") != PRIORITY_SCHEMA
            or report.get("priority_is_authority") is not False
            or report.get("mutation_authority") is not False
            or report.get("high_risk_channel") != "separate_outside_p0_p4"
        ):
            raise ReportValidationError("v2 priority/authority boundary is invalid")
        expected_counts = {
            priority: sum(1 for item in items if item.get("priority") == priority)
            for priority in PRIORITIES
        }
        if summary.get("candidate_counts") != expected_counts:
            raise ReportValidationError("v2 candidate_counts do not match P0-P4 items")
        migration = report.get("schema_migration")
        if not isinstance(migration, Mapping) or any(
            (
                migration.get("from") != LEGACY_REPORT_SCHEMA,
                migration.get("to") != REPORT_SCHEMA,
                migration.get("legacy_read_only") is not True,
                migration.get("priority_schema") != PRIORITY_SCHEMA,
                migration.get("item_id_schema") != ITEM_ID_SCHEMA,
            )
        ):
            raise ReportValidationError("v2 schema migration metadata is invalid")
        expected_migrations: list[dict[str, str]] = []
        for item in items:
            if item.get("id_schema") != ITEM_ID_SCHEMA:
                raise ReportValidationError("v2 item ID schema is invalid")
            if item.get("type") == "duplicate_group":
                expected_id = _sha256_bytes(
                    _canonical_json(
                        {
                            "sha256": item.get("content_sha256"),
                            "paths": sorted(item.get("paths", [])),
                        }
                    ).encode("utf-8")
                )[:24]
            else:
                expected_id = _stable_item_id(str(item["category"]), str(item["path"]))
            if item["id"] != expected_id:
                raise ReportValidationError("v2 item ID is not stable")
            if not isinstance(item.get("legacy_v1_id"), str):
                raise ReportValidationError("v2 item lacks legacy ID mapping")
            expected_migrations.append(
                {
                    "legacy_v1_id": str(item["legacy_v1_id"]),
                    "v2_id": str(item["id"]),
                }
            )
        expected_migrations.sort(
            key=lambda row: (row["v2_id"], row["legacy_v1_id"])
        )
        if migration.get("id_migrations") != expected_migrations:
            raise ReportValidationError("v2 ID migration map does not match items")
    p0_ids = {item["id"] for item in items if item.get("priority") == "P0"}
    fixed_ids = {target.get("id") for target in fixed if isinstance(target, Mapping)}
    if len(fixed_ids) != len(fixed) or p0_ids != fixed_ids:
        raise ReportValidationError("fixed P0 target set must equal every and only P0 item")
    for target in fixed:
        item = item_by_id[str(target["id"])]
        if not bool(item.get("action_allowed")):
            raise ReportValidationError("P0 item is not marked action_allowed")
        expected = _fixed_target_from_item(item)
        if _canonical_json(expected) != _canonical_json(target):
            raise ReportValidationError("fixed target differs from its P0 item")
    return dict(plan), item_by_id


def _verify_evidence_bindings(bindings: Any) -> str | None:
    if not isinstance(bindings, list):
        return "invalid_evidence_bindings"
    for binding in bindings:
        if not isinstance(binding, Mapping):
            return "invalid_evidence_binding"
        path = binding.get("path")
        expected = binding.get("sha256")
        if not isinstance(path, str) or not isinstance(expected, str):
            return "invalid_evidence_binding_fields"
        if not os.path.isfile(path) or os.path.islink(path):
            return f"evidence_missing_or_linked:{path}"
        try:
            current = _sha256_file(path)
        except (OSError, CleanupSafetyError):
            return f"evidence_unreadable:{path}"
        if current != expected:
            return f"evidence_drift:{path}"
    return None


def _preflight_target(
    target: Mapping[str, Any],
    item: Mapping[str, Any],
    context: RootContext,
    keep_roots: Sequence[str],
    checker: OpenChecker,
) -> dict[str, Any]:
    path = str(target["path"])
    result: dict[str, Any] = {"id": target["id"], "path": path, "status": "skipped"}
    if target.get("root_path") != context.path:
        result["reason"] = "root_binding_mismatch"
        return result
    if not _is_within(path, context.path, allow_equal=False):
        result["reason"] = "path_outside_or_equal_to_root"
        return result
    if not os.path.lexists(path):
        result["reason"] = "missing"
        return result
    try:
        info = os.lstat(path)
    except OSError:
        result["reason"] = "lstat_failed"
        return result
    if stat.S_ISLNK(info.st_mode):
        result["reason"] = "symlink"
        return result
    if int(info.st_dev) != context.device or (stat.S_ISDIR(info.st_mode) and os.path.ismount(path)):
        result["reason"] = "device_or_mount_drift"
        return result
    current_realpath = os.path.realpath(path)
    if current_realpath != target.get("realpath") or not _is_within(
        current_realpath, context.realpath, allow_equal=False
    ):
        result["reason"] = "realpath_drift"
        return result
    is_directory = stat.S_ISDIR(info.st_mode)
    if not (is_directory or stat.S_ISREG(info.st_mode)):
        result["reason"] = "special_file"
        return result
    protected = _protected_path_reason(
        path, context, keep_roots, is_dir=is_directory
    )
    if protected:
        result["reason"] = f"protected_or_held:{protected}"
        return result
    open_state = _open_evidence(checker, path)
    if open_state["status"] != "closed":
        result["reason"] = f"open_state:{open_state['status']}"
        return result
    fingerprint = _path_fingerprint(
        path,
        context,
        keep_roots,
        include_file_content=not is_directory,
    )
    if not fingerprint["safe"]:
        result["reason"] = f"unsafe_tree:{fingerprint['unsafe_reason']}"
        return result
    if fingerprint["sha256"] != target.get("fingerprint_sha256"):
        result["reason"] = "fingerprint_drift"
        return result
    binding_error = _verify_evidence_bindings(target.get("evidence_bindings", []))
    if binding_error:
        result["reason"] = binding_error
        return result

    tracked = _tracked_evidence(path, context)
    if tracked["status"] not in {"untracked", "not_applicable"}:
        result["reason"] = f"git_tracking_drift:{tracked['status']}"
        return result
    category = item.get("category")
    if category == "system_junk":
        name = os.path.basename(path)
        if name not in SYSTEM_JUNK_NAMES and name not in SYSTEM_JUNK_DIR_NAMES and not name.startswith("._"):
            result["reason"] = "system_junk_rule_drift"
            return result
    elif category == "build_or_cache":
        result["reason"] = "build_cache_p0_not_supported_without_bounded_reference_audit"
        return result
    else:
        result["reason"] = "category_not_allowed_for_p0"
        return result
    if fingerprint["root_snapshot"] and int(fingerprint["root_snapshot"]["nlink"]) > 1 and not is_directory:
        result["reason"] = "hardlink_count_drift"
        return result
    result.update(
        {
            "status": "valid",
            "reason": "all_p0_predicates_current",
            "allocated_bytes": int(fingerprint["allocated_bytes"]),
            "manifest": fingerprint["records"],
        }
    )
    return result
