

class _ScanBuilder:
    def __init__(
        self,
        contexts: Sequence[RootContext],
        *,
        keep_roots: Sequence[str],
        log_age_days: int,
        office_lock_age_hours: int,
        abnormal_size_bytes: int,
        duplicate_min_size: int,
        scan_tier: str,
        max_entries: int,
        time_budget_seconds: int,
        clock: Callable[[], float],
        now: dt.datetime,
        open_checker: OpenChecker,
    ) -> None:
        self.contexts = contexts
        self.keep_roots = keep_roots
        self.log_age_days = log_age_days
        self.office_lock_age_hours = office_lock_age_hours
        self.abnormal_size_bytes = abnormal_size_bytes
        self.duplicate_min_size = duplicate_min_size
        self.scan_tier = scan_tier
        self.max_entries = max_entries
        self.time_budget_seconds = time_budget_seconds
        self.clock = clock
        self.deadline = clock() + time_budget_seconds
        self.now = now
        self.open_checker = open_checker
        self.items: list[dict[str, Any]] = []
        self.duplicate_candidates: list[tuple[str, os.stat_result, RootContext]] = []
        self.duplicate_groups: list[dict[str, Any]] = []
        self.reference_sources: list[tuple[str, os.stat_result, RootContext]] = []
        self.reference_audit: dict[str, Any] = {
            "status": "disabled_fast_tier" if scan_tier == FAST_SCAN_TIER else "pending",
            "method": "s2_single_pass_bounded_text_index",
            "source_files_scanned": 0,
            "source_bytes_scanned": 0,
            "scope_blockers": [],
            "errors": [],
        }
        self.deep_scan_queue: list[dict[str, Any]] = []
        self.duplicate_scan_deferred_count = 0
        self.entries_seen = 0
        self.budget_exhausted = False
        self.budget_reason: str | None = None
        self.completed_roots: list[str] = []
        self.pending_roots: list[str] = []
        self.exclusions: dict[str, int] = {}
        self.errors: list[dict[str, str]] = []

    def exclude(self, reason: str) -> None:
        self.exclusions[reason] = self.exclusions.get(reason, 0) + 1

    def _time_available(self) -> bool:
        if self.budget_exhausted:
            return False
        if self.clock() >= self.deadline:
            self.budget_exhausted = True
            self.budget_reason = "time_budget_exhausted"
            return False
        return True

    def _consume_entry_budget(self) -> bool:
        if not self._time_available():
            return False
        if self.entries_seen >= self.max_entries:
            self.budget_exhausted = True
            self.budget_reason = "entry_budget_exhausted"
            return False
        self.entries_seen += 1
        return True

    def scan(self) -> None:
        for position, context in enumerate(self.contexts):
            complete = self._walk(context.path, context)
            if complete:
                self.completed_roots.append(context.path)
                continue
            self.pending_roots.extend(item.path for item in self.contexts[position:])
            break
        if self.scan_tier == DEEP_SCAN_TIER and not self.budget_exhausted:
            self._group_duplicates()
            if not self.budget_exhausted:
                self._audit_references()
        elif self.scan_tier == FAST_SCAN_TIER:
            self.reference_audit["status"] = "disabled_fast_tier"

    def _walk(self, directory: str, context: RootContext) -> bool:
        try:
            entries = sorted(os.scandir(directory), key=lambda entry: entry.name)
        except OSError as exc:
            self.errors.append({"path": directory, "error": f"scandir:{type(exc).__name__}"})
            return True
        for entry in entries:
            if not self._consume_entry_budget():
                return False
            path = os.path.abspath(entry.path)
            try:
                info = os.lstat(path)
            except OSError as exc:
                self.errors.append({"path": path, "error": f"lstat:{type(exc).__name__}"})
                continue

            if stat.S_ISLNK(info.st_mode):
                self._add_nonactionable(
                    path,
                    context,
                    info,
                    category="symlink_skipped",
                    reason="symlink is never followed or acted on",
                )
                continue
            if int(info.st_dev) != context.device or (stat.S_ISDIR(info.st_mode) and os.path.ismount(path)):
                self._add_nonactionable(
                    path,
                    context,
                    info,
                    category="boundary_skipped",
                    reason="device or mount boundary crossing",
                )
                continue
            if not _is_within(os.path.realpath(path), context.realpath, allow_equal=False):
                self._add_nonactionable(
                    path,
                    context,
                    info,
                    category="realpath_skipped",
                    reason="realpath leaves the bounded scan root",
                )
                continue

            is_directory = stat.S_ISDIR(info.st_mode)
            is_regular = stat.S_ISREG(info.st_mode)
            if not (is_directory or is_regular):
                self._add_nonactionable(
                    path,
                    context,
                    info,
                    category="special_file_skipped",
                    reason="device/socket/FIFO/special file is never actionable",
                )
                continue

            protected = _protected_path_reason(
                path, context, self.keep_roots, is_dir=is_directory
            )
            if (
                self.scan_tier == DEEP_SCAN_TIER
                and is_regular
                and _reference_source_eligible(path, info, protected)
            ):
                self.reference_sources.append((path, info, context))
            if protected:
                if (
                    self.scan_tier == DEEP_SCAN_TIER
                    and is_directory
                    and os.path.basename(path).lower() in {"config", "configs"}
                ):
                    self.reference_audit["scope_blockers"].append(
                        {"path": path, "reason": "protected_configuration_directory_not_descended"}
                    )
                if protected == "recovery_transaction_hold":
                    self._add_nonactionable(
                        path,
                        context,
                        info,
                        category="recovery_transaction_hold",
                        reason=(
                            "preserved recovery transaction; do not descend or auto-clean"
                        ),
                    )
                elif protected == "protected_env_example":
                    self._add_nonactionable(
                        path,
                        context,
                        info,
                        category="protected_env_example",
                        reason=".env.example is recognized but never deleted",
                    )
                else:
                    self.exclude(protected)
                continue

            age_days = max(0.0, (self.now.timestamp() - info.st_mtime) / 86400.0)
            category = (
                _category_for_dir(path)
                if is_directory
                else _category_for_file(path, age_days, self.log_age_days)
            )
            if category:
                self._add_candidate(path, context, info, category[0], category[1], age_days)
                # Candidate directories are represented as a single frozen tree so
                # nested candidates cannot be double-counted.
                if is_directory:
                    continue

            if is_directory:
                if not self._walk(path, context):
                    return False
            elif is_regular and info.st_size >= self.duplicate_min_size:
                if self.scan_tier == DEEP_SCAN_TIER:
                    self.duplicate_candidates.append((path, info, context))
                else:
                    self.duplicate_scan_deferred_count += 1
        return True

    def _base_fields(
        self,
        path: str,
        context: RootContext,
        info: os.stat_result,
        *,
        item_type: str,
        category: str,
        reason: str,
    ) -> dict[str, Any]:
        abnormal = int(info.st_size) >= self.abnormal_size_bytes
        return {
            "path": path,
            "realpath": os.path.realpath(path),
            "root_path": context.path,
            "type": item_type,
            "category": category,
            "mtime": _utc_iso(info.st_mtime),
            "mtime_ns": int(info.st_mtime_ns),
            "size_bytes": int(info.st_size),
            "allocated_bytes": _allocated_bytes(info),
            "abnormal_size": {
                "is_abnormal": abnormal,
                "threshold_bytes": self.abnormal_size_bytes,
            },
            "reference_check": {"status": "unknown", "method": "not_evaluated"},
            "git_tracking": _tracked_evidence(path, context),
            "gitignore_evidence": _gitignore_evidence(
                path, context, is_dir=stat.S_ISDIR(info.st_mode)
            ),
            "regenerable_evidence": {
                "reproducible": False,
                "proof": [],
                "reason": "not_applicable",
            },
            "evidence_bindings": [],
            "open_file": _not_checked_open(),
            "stat": _stat_snapshot(info),
            "fingerprint": None,
            "reason": reason,
            "replacement_candidate": None,
            "action_allowed": False,
        }

    def _add_nonactionable(
        self,
        path: str,
        context: RootContext,
        info: os.stat_result,
        *,
        category: str,
        reason: str,
    ) -> None:
        item = self._base_fields(
            path,
            context,
            info,
            item_type=("directory" if stat.S_ISDIR(info.st_mode) else "file"),
            category=category,
            reason=reason,
        )
        item.update(
            {
                "id": _stable_item_id(category, path),
                "id_schema": ITEM_ID_SCHEMA,
                "legacy_v1_id": _legacy_v1_nonactionable_id(category, path),
                "priority": "P4",
                "confidence": "high",
                "recommendation": "preserve; Cleaner action is prohibited",
            }
        )
        self.items.append(item)

    def _add_candidate(
        self,
        path: str,
        context: RootContext,
        info: os.stat_result,
        category: str,
        reason: str,
        age_days: float,
    ) -> None:
        is_directory = stat.S_ISDIR(info.st_mode)
        item = self._base_fields(
            path,
            context,
            info,
            item_type="directory" if is_directory else "file",
            category=category,
            reason=reason,
        )
        item["age_days"] = round(age_days, 3)
        item["scan_tier"] = self.scan_tier
        item["deep_scan_required"] = False
        item["measurement_complete"] = not is_directory

        if is_directory and self.scan_tier == DEEP_SCAN_TIER:
            raw_tree_fingerprint = _path_fingerprint(
                path,
                context,
                self.keep_roots,
                include_file_content=False,
            )
            tree_fingerprint = dict(raw_tree_fingerprint)
            tree_fingerprint.pop("records", None)
            item["fingerprint"] = tree_fingerprint
            item["size_bytes"] = int(tree_fingerprint["size_bytes"])
            item["allocated_bytes"] = int(tree_fingerprint["allocated_bytes"])
            item["abnormal_size"] = {
                "is_abnormal": max(
                    item["size_bytes"], item["allocated_bytes"]
                )
                >= self.abnormal_size_bytes,
                "threshold_bytes": self.abnormal_size_bytes,
                "basis": "complete_tree_logical_or_allocated_bytes",
                "measurement_complete": bool(tree_fingerprint["safe"]),
            }
            item["measurement_complete"] = bool(tree_fingerprint["safe"])
            if _fingerprint_has_operational_error(
                tree_fingerprint.get("unsafe_reason")
            ):
                self.errors.append(
                    {
                        "path": path,
                        "error": f"fingerprint:{tree_fingerprint['unsafe_reason']}",
                    }
                )
        elif is_directory:
            item["fingerprint"] = None
            item["size_bytes"] = 0
            item["allocated_bytes"] = 0
            item["abnormal_size"] = {
                "is_abnormal": False,
                "threshold_bytes": self.abnormal_size_bytes,
                "basis": "deferred_to_s2_deep",
                "measurement_complete": False,
            }
            item["deep_scan_required"] = True

        priority = "P3"
        confidence = "high"
        recommendation = "skip; no action"
        replacement_candidate = (
            _find_replacement_candidate(path) if category == "version_residue" else None
        )

        if category in {"overage_backup", "backup_directory", "long_lived_log"}:
            if category == "backup_directory" and age_days < self.log_age_days:
                priority = "P4"
                reason = "backup directory is not beyond the configured age threshold"
                recommendation = "preserve; age policy does not permit Cleaner action"
            elif category == "overage_backup" and age_days < self.log_age_days:
                priority = "P4"
                reason = "backup is not beyond the configured age threshold"
                recommendation = "preserve; age policy does not permit Cleaner action"
            else:
                priority = "P2"
                confidence = "medium"
                recommendation = "review item individually; never batch delete"
        elif category == "recent_backup":
            priority = "P4"
            recommendation = "preserve; recent backup is explicitly retained"
        elif category == "version_residue":
            priority = "P3"
            confidence = "low"
            reason = (
                "version/replacement keyword is only a candidate; bounded code, config, "
                "and document reference audit is not affirmative"
            )
            recommendation = "retain; obtain affirmative bounded reference audit before P1"
            item["deep_scan_required"] = True
        elif category == "office_lock":
            item["open_file"] = _open_evidence(self.open_checker, path)
            stale = age_days * 24 >= self.office_lock_age_hours
            reason = (
                "Office lock is stale and closed but remains nonactionable editor residue"
                if stale and item["open_file"]["status"] == "closed"
                else "Office lock is recent, open, or open state is unknown"
            )
            priority = "P4"
            recommendation = "preserve; open/editor state is prohibited from Cleaner action"
        elif category in {"temporary_or_editor_residue"}:
            priority = "P4"
            recommendation = "preserve; no fixed-safe Cleaner rule exists for this residue"
            if is_directory:
                item["deep_scan_required"] = True
        elif category in {"system_junk", "build_or_cache"}:
            item["open_file"] = _open_evidence(self.open_checker, path)
            item["reference_check"] = {
                "status": "not_referenced" if category == "system_junk" else "unknown",
                "method": "fixed_os_metadata_rule" if category == "system_junk" else "pending_rebuild_evidence",
            }
            if category == "build_or_cache":
                item["deep_scan_required"] = True
                item["regenerable_evidence"] = _reproducibility_evidence(
                    path, context, item["gitignore_evidence"]
                )
                if item["regenerable_evidence"]["reproducible"]:
                    item["reference_check"] = {
                        "status": "unknown",
                        "method": "rebuild proof exists but bounded code/config/document reference audit is absent",
                    }
                    proof_paths = [
                        proof
                        for proof in item["regenerable_evidence"]["proof"]
                        if isinstance(proof, str) and os.path.isabs(proof)
                    ]
                    source = item["gitignore_evidence"].get("source")
                    if isinstance(source, str) and os.path.isabs(source):
                        proof_paths.append(source)
                    item["evidence_bindings"] = _evidence_bindings(proof_paths)

            if is_directory and self.scan_tier == FAST_SCAN_TIER:
                fingerprint = {
                    "safe": False,
                    "unsafe_reason": "s1_fast_defers_directory_tree_fingerprint",
                }
            elif is_directory:
                fingerprint = item["fingerprint"]
            else:
                raw_fingerprint = _path_fingerprint(
                    path,
                    context,
                    self.keep_roots,
                    include_file_content=True,
                )
                fingerprint = dict(raw_fingerprint)
                fingerprint.pop("records", None)
                item["fingerprint"] = fingerprint
                if _fingerprint_has_operational_error(
                    fingerprint.get("unsafe_reason")
                ):
                    self.errors.append(
                        {
                            "path": path,
                            "error": f"fingerprint:{fingerprint['unsafe_reason']}",
                        }
                    )
            tracked_ok = item["git_tracking"]["status"] in {"untracked", "not_applicable"}
            p0_predicates = {
                "bounded_realpath": item["realpath"] == path
                and _is_within(path, context.path, allow_equal=False),
                "same_device_and_safe_tree": bool(fingerprint["safe"]),
                "closed": item["open_file"]["status"] == "closed",
                "untracked_or_not_applicable": tracked_ok,
                "not_abnormal": not item["abnormal_size"]["is_abnormal"],
                "single_link": is_directory or int(info.st_nlink) == 1,
                "reference_affirmative": item["reference_check"]["status"]
                in {"not_referenced", "regenerable"},
                "p0_class_supported": category == "system_junk",
            }
            item["p0_predicates"] = p0_predicates
            if all(p0_predicates.values()):
                priority = "P0"
                confidence = "high"
                recommendation = (
                    "eligible for the fixed P0 approval plan; shipped mutation is disabled"
                )
                item["action_allowed"] = True
                item["size_bytes"] = fingerprint["size_bytes"]
                item["allocated_bytes"] = fingerprint["allocated_bytes"]
            else:
                failed = sorted(key for key, value in p0_predicates.items() if not value)
                reason = f"P0 predicates failed: {', '.join(failed)}"
                incomplete = (
                    category == "build_or_cache"
                    or item["open_file"]["status"] == "unknown"
                    or fingerprint.get("unsafe_reason")
                    == "s1_fast_defers_directory_tree_fingerprint"
                    or item["reference_check"]["status"] == "unknown"
                )
                priority = "P3" if incomplete else "P4"
                recommendation = (
                    "report only; obtain complete bounded evidence in a fresh scan"
                    if incomplete
                    else "preserve; a current safety predicate prohibits Cleaner action"
                )

        if (
            is_directory
            and isinstance(item.get("fingerprint"), Mapping)
            and not bool(item["fingerprint"].get("safe"))
        ):
            unsafe_reason = str(item["fingerprint"].get("unsafe_reason"))
            priority = (
                "P3"
                if unsafe_reason == "s1_fast_defers_directory_tree_fingerprint"
                or _fingerprint_has_operational_error(unsafe_reason)
                else "P4"
            )
            item["action_allowed"] = False
            reason = f"directory fingerprint unsafe: {unsafe_reason}"
            recommendation = (
                "report only; directory evidence is incomplete"
                if priority == "P3"
                else "preserve; protected or unsafe directory tree"
            )

        item["reason"] = reason
        item["replacement_candidate"] = replacement_candidate
        item["priority"] = priority
        item["confidence"] = confidence
        item["recommendation"] = recommendation
        _bind_v2_item_identity(item)
        self.items.append(item)
        if item["deep_scan_required"]:
            self.deep_scan_queue.append(
                {
                    "id": item["id"],
                    "path": item["path"],
                    "category": item["category"],
                    "reason": (
                        "s1_fast_deferred_expensive_evidence"
                        if self.scan_tier == FAST_SCAN_TIER
                        else "bounded_reference_or_owner_evidence_required"
                    ),
                    "recommended_scan_tier": DEEP_SCAN_TIER,
                }
            )

    def _group_duplicates(self) -> None:
        by_size: dict[int, list[tuple[str, os.stat_result, RootContext]]] = {}
        for candidate in self.duplicate_candidates:
            by_size.setdefault(int(candidate[1].st_size), []).append(candidate)
        for size, members in sorted(by_size.items()):
            if len(members) < 2:
                continue
            quick_by_inode: dict[tuple[int, int], str] = {}
            quick_groups: dict[str, list[tuple[str, os.stat_result, RootContext]]] = {}
            for path, info, context in members:
                if not self._time_available():
                    return
                inode_key = (int(info.st_dev), int(info.st_ino))
                quick = quick_by_inode.get(inode_key)
                if quick is None:
                    try:
                        quick = _quick_file_fingerprint(path)
                    except (OSError, CleanupSafetyError) as exc:
                        self.errors.append(
                            {"path": path, "error": f"quick_hash:{type(exc).__name__}"}
                        )
                        continue
                    quick_by_inode[inode_key] = quick
                quick_groups.setdefault(quick, []).append((path, info, context))

            inode_hash: dict[tuple[int, int], str] = {}
            hashed: dict[str, list[tuple[str, os.stat_result, RootContext]]] = {}
            for quick_members in quick_groups.values():
                if len(quick_members) < 2:
                    continue
                for path, info, context in quick_members:
                    if not self._time_available():
                        return
                    inode_key = (int(info.st_dev), int(info.st_ino))
                    digest = inode_hash.get(inode_key)
                    if digest is None:
                        try:
                            digest = _sha256_file(path)
                        except (OSError, CleanupSafetyError) as exc:
                            self.errors.append(
                                {"path": path, "error": f"hash:{type(exc).__name__}"}
                            )
                            continue
                        inode_hash[inode_key] = digest
                    hashed.setdefault(digest, []).append((path, info, context))
            for digest, group in sorted(hashed.items()):
                if len(group) < 2:
                    continue
                paths = sorted(member[0] for member in group)
                physical: dict[tuple[int, int], list[str]] = {}
                allocated_by_inode: dict[tuple[int, int], int] = {}
                for member_path, info, _ in group:
                    key = (int(info.st_dev), int(info.st_ino))
                    physical.setdefault(key, []).append(member_path)
                    allocated_by_inode[key] = _allocated_bytes(info)
                hardlink_only = len(physical) == 1
                unique_allocated = list(allocated_by_inode.values())
                reclaimable = 0 if hardlink_only else max(0, sum(unique_allocated) - max(unique_allocated))
                priority = "P4" if hardlink_only else "P1"
                group_id = _sha256_bytes(
                    _canonical_json({"sha256": digest, "paths": paths}).encode("utf-8")
                )[:24]
                group_record = {
                    "id": group_id,
                    "content_sha256": digest,
                    "paths": paths,
                    "size_per_file_bytes": size,
                    "physical_copies": len(physical),
                    "hardlink_alias_sets": [sorted(value) for value in physical.values() if len(value) > 1],
                    "hardlink_only": hardlink_only,
                    "estimated_reclaimable_bytes": reclaimable,
                    "priority": priority,
                    "automatic_delete": False,
                }
                self.duplicate_groups.append(group_record)
                first_path, first_info, first_context = group[0]
                item = self._base_fields(
                    first_path,
                    first_context,
                    first_info,
                    item_type="duplicate_group",
                    category="hardlink_group" if hardlink_only else "duplicate_content_group",
                    reason=(
                        "hardlink aliases share one physical allocation"
                        if hardlink_only
                        else "content hashes match; no canonical original is inferred"
                    ),
                )
                item.update(
                    {
                        "id": group_id,
                        "id_schema": ITEM_ID_SCHEMA,
                        "legacy_v1_id": group_id,
                        "paths": paths,
                        "priority": priority,
                        "confidence": "high",
                        "recommendation": (
                            "preserve; hard-link aliases are one allocation"
                            if hardlink_only
                            else "grouped consolidation preview only; never auto-delete"
                        ),
                        "size_bytes": size * len(group),
                        "allocated_bytes": sum(unique_allocated),
                        "estimated_reclaimable_bytes": reclaimable,
                        "content_sha256": digest,
                        "hardlink_only": hardlink_only,
                        "action_allowed": False,
                    }
                )
                self.items.append(item)

    def _audit_references(self) -> None:
        eligible = [
            item
            for item in self.items
            if item.get("type") != "duplicate_group"
            and item.get("category") != "system_junk"
        ]
        auditable = eligible[:REFERENCE_AUDIT_MAX_CANDIDATES]
        deferred = eligible[REFERENCE_AUDIT_MAX_CANDIDATES:]
        tokens: dict[str, tuple[str, ...]] = {}
        for item in auditable:
            path = str(item["path"])
            root = str(item["root_path"])
            relative = os.path.relpath(path, root).replace(os.sep, "/")
            values = {os.path.basename(path), relative}
            tokens[str(item["id"])] = tuple(
                sorted(value for value in values if len(value) >= 3)
            )

        matches: dict[str, list[str]] = {item_id: [] for item_id in tokens}
        total_bytes = 0
        source_count = 0
        audit_errors: list[dict[str, str]] = []
        for source_path, info, _context in self.reference_sources:
            if not self._time_available():
                break
            size = int(info.st_size)
            if total_bytes + size > REFERENCE_AUDIT_MAX_BYTES:
                audit_errors.append(
                    {"path": source_path, "error": "reference_audit_byte_budget_exhausted"}
                )
                break
            try:
                content = _read_text_nofollow(
                    source_path,
                    max_bytes=REFERENCE_SOURCE_MAX_BYTES,
                ).replace(os.sep, "/")
            except (OSError, CleanupSafetyError, UnicodeError) as exc:
                audit_errors.append(
                    {"path": source_path, "error": f"reference_read:{type(exc).__name__}"}
                )
                continue
            source_count += 1
            total_bytes += size
            for item in auditable:
                if source_path == item["path"]:
                    continue
                item_id = str(item["id"])
                if any(token in content for token in tokens[item_id]):
                    if len(matches[item_id]) < 20:
                        matches[item_id].append(source_path)

        blockers = list(self.reference_audit["scope_blockers"])
        source_complete = not blockers and not audit_errors and not self.budget_exhausted
        complete = source_complete and not deferred
        promoted_ids: set[str] = set()
        self.reference_audit.update(
            {
                "status": "complete" if complete else "partial",
                "source_files_scanned": source_count,
                "source_bytes_scanned": total_bytes,
                "candidate_limit": REFERENCE_AUDIT_MAX_CANDIDATES,
                "candidate_items_total": len(eligible),
                "candidate_items_audited": len(auditable),
                "candidate_items_deferred": len(deferred),
                "errors": audit_errors,
            }
        )
        for item in auditable:
            item_id = str(item["id"])
            referenced_by = sorted(set(matches[item_id]))
            if referenced_by:
                status = "referenced"
            elif source_complete:
                status = "not_referenced"
            else:
                status = "unknown"
            item["reference_check"] = {
                "status": status,
                "method": "s2_single_pass_bounded_text_index",
                "referenced_by": referenced_by,
                "source_files_scanned": source_count,
                "source_bytes_scanned": total_bytes,
                "audit_complete": source_complete,
            }
            if item.get("category") == "build_or_cache":
                regenerable = item.get("regenerable_evidence", {}).get("reproducible") is True
                fingerprint_safe = (
                    isinstance(item.get("fingerprint"), Mapping)
                    and item["fingerprint"].get("safe") is True
                )
                grouped_preview_ready = all(
                    (
                        status == "not_referenced",
                        source_complete,
                        regenerable,
                        fingerprint_safe,
                        item.get("gitignore_evidence", {}).get("ignored") is True,
                        item.get("git_tracking", {}).get("status")
                        in {"untracked", "not_applicable"},
                        item.get("open_file", {}).get("status") == "closed",
                        item.get("abnormal_size", {}).get("is_abnormal") is False,
                    )
                )
                if grouped_preview_ready:
                    item["priority"] = "P1"
                    item["confidence"] = "high"
                    item["recommendation"] = (
                        "grouped consolidation or move preview only; no mutation authority"
                    )
                    item["action_allowed"] = False
                    item["deep_scan_required"] = False
                    _bind_v2_item_identity(item)
                    promoted_ids.add(str(item["id"]))
                else:
                    item["deep_scan_required"] = True
            elif item.get("category") == "version_residue":
                # An affirmative non-reference result does not verify the proposed
                # replacement. Version-name inference therefore stays P3.
                item["deep_scan_required"] = True
        for item in deferred:
            item["reference_check"] = {
                "status": "unknown",
                "method": "s2_candidate_budget_deferred",
                "referenced_by": [],
                "source_files_scanned": source_count,
                "source_bytes_scanned": total_bytes,
                "audit_complete": False,
            }
            item["deep_scan_required"] = True
            self.deep_scan_queue.append(
                {
                    "id": item["id"],
                    "path": item["path"],
                    "category": item["category"],
                    "reason": "s2_reference_candidate_budget_exhausted",
                    "recommended_scan_tier": DEEP_SCAN_TIER,
                }
            )
        if promoted_ids:
            self.deep_scan_queue = [
                row
                for row in self.deep_scan_queue
                if str(row.get("id")) not in promoted_ids
            ]


def _fixed_target_from_item(item: Mapping[str, Any]) -> dict[str, Any]:
    fingerprint = item.get("fingerprint")
    if not isinstance(fingerprint, Mapping) or not isinstance(fingerprint.get("sha256"), str):
        raise CleanupSafetyError(f"P0 item lacks a safe fingerprint: {item.get('path')}")
    return {
        "id": item["id"],
        "path": item["path"],
        "realpath": item["realpath"],
        "root_path": item["root_path"],
        "type": item["type"],
        "category": item["category"],
        "fingerprint_sha256": fingerprint["sha256"],
        "evidence_bindings": item.get("evidence_bindings", []),
    }


def _plan_payload(
    run_id: str,
    roots: Sequence[Mapping[str, Any]],
    targets: Sequence[Mapping[str, Any]],
    *,
    scan_tier: str,
    session_id: str,
    batch_id: str,
    zone_ids: Sequence[str],
) -> dict[str, Any]:
    normalized_roots = sorted(
        (
            {
                "path": str(root["path"]),
                "realpath": str(root["realpath"]),
                "device": int(root["device"]),
                "inode": int(root["inode"]),
            }
            for root in roots
        ),
        key=lambda row: row["path"],
    )
    normalized_targets = sorted(
        (
            {
                "id": str(target["id"]),
                "path": str(target["path"]),
                "realpath": str(target["realpath"]),
                "root_path": str(target["root_path"]),
                "type": str(target["type"]),
                "category": str(target["category"]),
                "fingerprint_sha256": str(target["fingerprint_sha256"]),
                "evidence_bindings": sorted(
                    (
                        {"path": str(binding["path"]), "sha256": str(binding["sha256"])}
                        for binding in target.get("evidence_bindings", [])
                    ),
                    key=lambda row: row["path"],
                ),
            }
            for target in targets
        ),
        key=lambda row: (row["path"], row["id"]),
    )
    return {
        "schema": "paishu-cleaner/p0-plan-v2",
        "run_id": run_id,
        "session_id": session_id,
        "batch_id": batch_id,
        "scan_tier": scan_tier,
        "zone_ids": sorted(str(zone_id) for zone_id in zone_ids),
        "roots": normalized_roots,
        "fixed_targets": normalized_targets,
    }


def _plan_sha256(payload: Mapping[str, Any]) -> str:
    return _sha256_bytes(_canonical_json(payload).encode("utf-8"))
