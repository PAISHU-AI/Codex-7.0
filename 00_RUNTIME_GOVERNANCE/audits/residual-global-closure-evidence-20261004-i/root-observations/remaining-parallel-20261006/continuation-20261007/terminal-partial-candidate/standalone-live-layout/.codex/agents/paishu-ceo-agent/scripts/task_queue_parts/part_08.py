

def validate_fixed_task_and_stage_shape(
    queue: dict[str, Any], catalog: dict[str, Any], summary: dict[str, Any],
    path: Path | None = None, _legacy_cancel_marker: dict[str, Any] | None = None,
    _approval_engine_sha256: str | None = None,
    _allow_historical_terminal_engine: bool = False,
) -> None:
    if _legacy_cancel_marker is not None:
        _validate_legacy_cancel_stage_shape(queue, catalog, _legacy_cancel_marker)
        return
    if queue.get("termination") is not None:
        validate_termination_marker(
            queue, catalog, summary, path,
            allow_historical_engine_identity=_allow_historical_terminal_engine,
        )
        return
    continuation = queue.get("continuation")
    if continuation is not None:
        validate_continuation_marker(
            queue, catalog, summary, path, _approval_engine_sha256,
        )
        return
    link = queue.get("predecessor")
    if (
        isinstance(link, dict)
        and link.get("schema_version") == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
    ):
        fixed_ids = {
            task_id for task_id, record in queue["tasks"].items()
            if not record["definition"].get("dynamic")
        }
        if fixed_ids != set(summary["tasks"]):
            raise QueueError(
                "partial-closeout successor must rebuild all 104 fixed catalog tasks"
            )
        names = [entry["stage"] for entry in queue["stage_history"]]
        successor_path = ["REMEDIATE", "VERIFY", "CLOSEOUT"]
        if (
            names != successor_path[:len(names)]
            or names[-1] != queue.get("current_stage")
        ):
            raise QueueError(
                "partial-closeout successor stage history is not a REMEDIATE/VERIFY/CLOSEOUT prefix"
            )
        if (
            not queue["events"]
            or queue["events"][0].get("event")
            != PARTIAL_CLOSEOUT_SUCCESSOR_EVENT
        ):
            raise QueueError("partial-closeout successor event lineage drifted")
        return
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if not record["definition"].get("dynamic")
    }
    expected = set(catalog_task_ids(catalog, queue["target_mode"]))
    if fixed_ids != expected:
        raise QueueError("queue fixed task set does not match its target mode")
    if any(event["event"] == CONTINUATION_EVENT for event in queue["events"]):
        raise QueueError("unmarked continuation event is forbidden")
    if any(event["event"] in {SUPERSEDE_EVENT, "QUEUE_CANCELLED"} for event in queue["events"]):
        # Historical STATUS cancellations remain valid only when their direct
        # stage path is intact; every newly written global cancellation carries
        # queue-termination-v1.
        names = [entry["stage"] for entry in queue["stage_history"]]
        if not (
            queue.get("target_mode") == "STATUS"
            and queue.get("state") == "CANCELLED"
            and names == ["STATUS", "CLOSEOUT"]
            and queue["events"][-1]["event"] == "QUEUE_CANCELLED"
        ):
            raise QueueError("unmarked termination event is forbidden")
    names = [entry["stage"] for entry in queue["stage_history"]]
    direct = DIRECT_STAGE_PATHS[queue["target_mode"]]
    if names != list(direct[:len(names)]) or names[-1] != queue["current_stage"]:
        raise QueueError("queue stage history is not a direct target-path prefix")


def validate_partial_closeout_successor_scope(
    queue: dict[str, Any], catalog_summary: dict[str, Any],
) -> None:
    link = queue.get("predecessor")
    if not isinstance(link, dict) or link.get("schema_version") != PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA:
        return
    if queue.get("target_mode") != "REMEDIATE" or queue.get("termination") is not None:
        raise QueueError("partial-closeout successor target or terminal state drifted")
    if (
        queue.get("audit_lineage", {}).get("artifact_set_sha256")
        != link.get("predecessor_audit_artifact_set_sha256")
        or queue.get("finding_snapshot_sha256")
        != link.get("predecessor_finding_snapshot_sha256")
    ):
        raise QueueError("partial-closeout successor immutable Audit/Finding lineage drifted")
    plan_record = queue["tasks"].get("REMEDIATE-PLAN") or {}
    plan_result = plan_record.get("result")
    fresh_plan = plan_record.get("status") == "SUCCEEDED"
    expected_plan = (
        sha256_bytes(canonical_json(plan_result))
        if fresh_plan and isinstance(plan_result, dict)
        else link.get("predecessor_plan_digest")
    )
    if queue.get("plan_digest") != expected_plan:
        raise QueueError("partial-closeout successor fresh plan receipt drifted")
    target_record = queue["tasks"].get("REMEDIATE-TARGET-BINDINGS") or {}
    target_result = target_record.get("result")
    fresh_targets = target_record.get("status") == "SUCCEEDED"
    expected_targets = (
        sha256_bytes(canonical_json(target_result.get("finding_bindings")))
        if fresh_targets
        and isinstance(target_result, dict)
        and isinstance(target_result.get("finding_bindings"), list)
        else link.get("predecessor_target_bindings_digest")
    )
    if queue.get("target_bindings_digest") != expected_targets:
        raise QueueError("partial-closeout successor fresh target receipt drifted")
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if record["definition"].get("dynamic") is not True
    }
    if fixed_ids != set(catalog_summary["tasks"]):
        raise QueueError("partial-closeout successor fixed task set drifted")
    active = partial_closeout_active_fixed_task_ids(catalog_summary)
    out_of_scope = fixed_ids - active
    for task_id in sorted(fixed_ids):
        record = queue["tasks"][task_id]
        receipt = record.get("not_applicable_receipt")
        if task_id in out_of_scope:
            if (
                record.get("status") != "SKIPPED"
                or receipt != required_task_not_applicable_receipt(task_id)
                or record.get("attempts") != 0
                or record.get("approval") is not None
                or record.get("lease") is not None
                or record.get("result") is not None
                or record.get("command_evidence") is not None
                or record.get("dynamic_depends_on") != []
            ):
                raise QueueError(
                    f"required task not_applicable receipt drifted: {task_id}"
                )
        elif receipt is not None:
            raise QueueError(f"active successor task cannot be not_applicable: {task_id}")
    g08_task_id, g08 = _source_dynamic_finding_record(
        queue, PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
    )
    g15_task_id, g15 = _source_dynamic_finding_record(
        queue, PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
    )
    dynamic_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if record["definition"].get("dynamic") is True
    }
    g08_receipt = g08.get("successor_report_only_receipt")
    if (
        g08.get("status") != "SKIPPED"
        or g08.get("approval") is not None
        or g08.get("lease") is not None
        or g08_receipt != {
            "schema_version": SUCCESSOR_REPORT_ONLY_SCHEMA,
            "finding_id": PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
            "scope_disposition": "report_only_unbound",
            "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
            "runtime_mutation": False,
        }
    ):
        raise QueueError("G08 successor scope must remain report_only_unbound")
    bindings = queue.get("phase_slice_bindings")
    phase_digest = sha256_bytes(canonical_json(bindings)) if isinstance(bindings, list) else None
    barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"].get("dynamic_depends_on")
    slice_records = [
        (task_id, record)
        for task_id, record in queue["tasks"].items()
        if (record.get("definition", {}).get("phase_slice_binding") or {}).get(
            "parent_finding_id"
        ) == PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID
    ]
    if not fresh_targets:
        if (
            len(slice_records) != 1
            or dynamic_ids != {g08_task_id, g15_task_id, slice_records[0][0]}
            or queue.get("phase_slice_bindings_digest")
            != link.get("predecessor_phase_slice_bindings_digest")
            or queue.get("phase_slices_digest")
            != link.get("predecessor_phase_slice_bindings_digest")
            or g15.get("status") != "SKIPPED"
            or g15.get("approval") is not None
            or g15.get("lease") is not None
            or g15.get("successor_phase_sliced_receipt") != {
                "schema_version": SUCCESSOR_PHASE_SLICED_SCHEMA,
                "finding_id": PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
                "slice_task_id": slice_records[0][0],
                "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
                "runtime_mutation": False,
            }
            or barrier != [slice_records[0][0]]
        ):
            raise QueueError("G15 inherited successor phase-slice scope drifted")
    elif not bindings:
        if (
            slice_records
            or dynamic_ids != {g08_task_id, g15_task_id}
            or queue.get("phase_slice_bindings_digest")
            != sha256_bytes(canonical_json([]))
            or queue.get("phase_slices_digest") is not None
            or g15.get("status") not in {"PENDING", "WAITING_APPROVAL"}
            or g15.get("approval") is not None
            or g15.get("lease") is not None
            or g15.get("successor_phase_sliced_receipt") is not None
            or barrier != [g15_task_id]
        ):
            raise QueueError("G15 fresh target pre-phase state drifted")
    else:
        if (
            len(bindings) != 1
            or len(slice_records) != 1
            or dynamic_ids != {g08_task_id, g15_task_id, slice_records[0][0]}
            or queue.get("phase_slice_bindings_digest") != phase_digest
            or queue.get("phase_slices_digest") != phase_digest
            or g15.get("status") != "SKIPPED"
            or g15.get("approval") is not None
            or g15.get("lease") is not None
            or barrier != [slice_records[0][0]]
        ):
            raise QueueError("G15 fresh phase receipt drifted")
    if queue.get("revision") == 0:
        permitted_fresh_results = {g08_task_id}
        for task_id, record in queue["tasks"].items():
            if task_id in out_of_scope or task_id in {g08_task_id, g15_task_id}:
                continue
            if (
                record.get("attempts") != 0
                or record.get("approval") is not None
                or record.get("lease") is not None
                or record.get("result") is not None
                or record.get("command_evidence") is not None
            ):
                raise QueueError("revision-zero successor inherited task authority or state")
        if g08.get("result") is None or g08_task_id not in permitted_fresh_results:
            raise QueueError("revision-zero successor lacks fresh G08 report-only result")
        if slice_records[0][1].get("status") != "PENDING":
            raise QueueError("revision-zero G15 slice must await fresh plan/approval/prehash")


def validate_queue_data(
    queue: Any, *, path: Path | None = None, verify_catalog: bool = True,
    _legacy_cancel_marker: dict[str, Any] | None = None,
    _approval_engine_sha256: str | None = None,
    _allow_legacy_catalog: bool = False,
    _allow_historical_approval_targets: bool = False,
    _successor_engine_sha256: str | None = None,
    _allow_historical_terminal_engine: bool = False,
    _allow_historical_command_pseudosuccess: bool = False,
    _catalog_drift_engine_sha256: str | None = None,
    _historical_command_argv: dict[str, list[str]] | None = None,
    _historical_predecessor_result_hashes: dict[str, str] | None = None,
    _terminal_v8_argv_context: tuple | None = None,
) -> dict[str, Any]:
    if not isinstance(queue, dict) or queue.get("schema_version") != QUEUE_SCHEMA:
        raise QueueError("queue schema_version mismatch")
    _string(queue.get("queue_id"), "queue_id", pattern=SLUG)
    _string(queue.get("run_id"), "run_id", pattern=SLUG)
    if queue.get("target_mode") not in TARGETS or queue.get("current_stage") not in STAGES or queue.get("state") not in QUEUE_STATES:
        raise QueueError("queue target, stage, or state is invalid")
    _int(queue.get("revision"), "revision", 0, 2**63 - 1)
    approval_contract_version = queue.get(
        "approval_contract_version", APPROVAL_CONTRACT_LEGACY,
    )
    if approval_contract_version not in {
        APPROVAL_CONTRACT_LEGACY, APPROVAL_CONTRACT_PHASE_SLICES,
        APPROVAL_CONTRACT_CURRENT,
    }:
        raise QueueError("queue approval contract version is invalid")
    transitions = queue.get("engine_transitions", [])
    if not isinstance(transitions, list) or len(transitions) > 2:
        raise QueueError("queue engine transition ledger is invalid")
    for index, marker in enumerate(transitions):
        if not isinstance(marker, dict):
            raise QueueError(f"queue engine transition fields mismatch: {index}")
        if marker.get("schema_version") == ENGINE_RESUME_SCHEMA:
            if index != 0 or set(marker) != ENGINE_RESUME_FIELDS:
                raise QueueError(f"queue engine transition fields mismatch: {index}")
            if (
                marker.get("operation") != "compatible-resume"
                or marker.get("old_engine_sha256")
                not in COMPATIBLE_ENGINE_PREDECESSORS
            ):
                raise QueueError("queue engine transition operation drifted")
            sha_fields = (
                "queue_pre_sha256", "old_engine_sha256", "new_engine_sha256",
                "approval_evidence_sha256", "authorization_sha256",
            )
        elif marker.get("schema_version") == "paishu/root-source-profile-engine-handover-v1":
            late_pair = (len(transitions) == 2 and transitions[1].get("schema_version") == "paishu/root-late-current-v8-claim-correction-v1")
            if index != 0 or (len(transitions) != 1 and not late_pair) or path is None:
                raise QueueError("V8 scope handover must be the unique exact-path transition")
            v8_scope_marker_old_engine(queue, path, marker)
            continue
        elif marker.get("schema_version") == "paishu/root-late-current-v8-claim-correction-v1":
            if index != 1 or len(transitions) != 2 or path is None:
                raise QueueError("late correction must be the exact second marker")
            _late_claim_module().proof(sys.modules[__name__], queue, path)
            continue
        elif marker.get("schema_version") == PID_PREHASH_ENGINE_RECOVERY_SCHEMA:
            if index != 1 or len(transitions) != 2 or set(marker) != PID_PREHASH_ENGINE_RECOVERY_FIELDS:
                raise QueueError(f"queue PID-prehash recovery transition fields mismatch: {index}")
            prior = transitions[0]
            if (
                marker.get("operation") != "recover-pid-prehash-engine"
                or marker.get("queue_id") != PID_PREHASH_ENGINE_RECOVERY_QUEUE_ID
                or marker.get("queue_revision")
                != PID_PREHASH_ENGINE_RECOVERY_SOURCE_REVISION
                or marker.get("old_engine_sha256")
                != PID_PREHASH_ENGINE_RECOVERY_PREDECESSOR_SHA256
                or marker.get("old_engine_sha256") != prior.get("new_engine_sha256")
                or marker.get("new_engine_sha256")
                != (_catalog_drift_engine_sha256 or engine_sha256())
                or marker.get("prior_transition_sha256")
                != sha256_bytes(canonical_json(prior))
                or marker.get("target_bindings_digest") != queue.get("target_bindings_digest")
                or marker.get("phase_slice_bindings_digest")
                != queue.get("phase_slice_bindings_digest")
                or marker.get("failed_task_id") != "REMEDIATE-PREHASH-CHECK"
            ):
                raise QueueError("queue PID-prehash recovery transition chain drifted")
            sha_fields = (
                "queue_pre_sha256", "old_engine_sha256", "new_engine_sha256",
                "prior_transition_sha256", "preserved_prefix_sha256",
                "expected_launchd_state_sha256", "current_launchd_state_sha256",
                "postgresql_state_sha256", "approval_evidence_sha256",
                "authorization_sha256",
            )
        else:
            raise QueueError(f"queue engine transition schema mismatch: {index}")
        if (
            marker.get("decision") != "approved"
            or marker.get("queue_id") != queue.get("queue_id")
            or not isinstance(marker.get("queue_path"), str)
            or not Path(marker["queue_path"]).is_absolute()
            or os.path.realpath(marker["queue_path"]) != marker["queue_path"]
            or (path is not None and marker.get("queue_path") != str(path.resolve()))
            or not isinstance(marker.get("queue_revision"), int)
            or isinstance(marker.get("queue_revision"), bool)
            or marker.get("queue_revision") >= queue.get("revision")
            or marker.get("catalog_sha256") != queue.get("catalog_sha256")
            or marker.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
            or marker.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
            or marker.get("plan_digest") != queue.get("plan_digest")
            or marker.get("excluded_actions") != ENGINE_RESUME_EXCLUSIONS
            or marker.get("expires_on_drift") is not True
            or marker.get("sensitive_data_included") is not False
            or marker.get("raw_session_content_included") is not False
        ):
            raise QueueError("queue engine transition lineage or scope drifted")
        for field in sha_fields:
            _sha_or_none(marker.get(field), f"engine transition {field}")
        parse_time(marker.get("issued_at"), "engine transition issued_at")
    if _approval_engine_sha256 is not None:
        _sha_or_none(_approval_engine_sha256, "approval engine override")
    if _successor_engine_sha256 is not None:
        _sha_or_none(_successor_engine_sha256, "successor engine override")
    if _catalog_drift_engine_sha256 is not None:
        _sha_or_none(_catalog_drift_engine_sha256, "catalog-drift engine override")
        if (
            verify_catalog
            or path is None
            or _approval_engine_sha256 != _catalog_drift_engine_sha256
            or not _allow_historical_approval_targets
        ):
            raise QueueError("catalog-drift engine context is invalid")
    if _historical_command_argv is not None and (
        verify_catalog
        or path is None
        or _catalog_drift_engine_sha256 is None
        or not _allow_historical_approval_targets
        or not all(
            isinstance(task_id, str)
            and isinstance(argv, list)
            and all(isinstance(item, str) and item for item in argv)
            for task_id, argv in _historical_command_argv.items()
        )
    ):
        raise QueueError("historical command argv context is invalid")
    if _historical_predecessor_result_hashes is not None and (
        _historical_command_argv is None
        or verify_catalog
        or not all(
            isinstance(task_id, str)
            and isinstance(digest, str)
            and SHA256.fullmatch(digest)
            for task_id, digest in _historical_predecessor_result_hashes.items()
        )
    ):
        raise QueueError("historical predecessor target-receipt context is invalid")
    if _terminal_v8_argv_context is not None:
        expected_context = _terminal_v8_argv_replay_context(queue, path)
        if (not _allow_historical_terminal_engine or not _allow_historical_approval_targets
            or expected_context is None or _terminal_v8_argv_context != expected_context):
            raise QueueError("terminal V8 argv context is invalid or drifted")
    legacy_profile = LEGACY_COMPLETE_CATALOGS.get(queue.get("catalog_sha256", ""))
    if _allow_legacy_catalog and (
        _approval_engine_sha256 is None
        or legacy_profile is None
        or _approval_engine_sha256 != legacy_profile["engine_sha256"]
    ):
        raise QueueError("legacy catalog replay context is invalid")
    if approval_contract_version == APPROVAL_CONTRACT_LEGACY:
        if "phase_slice_bindings" in queue or "phase_slice_bindings_digest" in queue:
            raise QueueError("legacy queue cannot carry phase-slice-binding-v1 data")
    else:
        bindings = queue.get("phase_slice_bindings")
        if not isinstance(bindings, list) or any(not isinstance(item, dict) for item in bindings):
            raise QueueError("phase_slice_bindings must be an append-only array")
        if queue.get("phase_slice_bindings_digest") != sha256_bytes(canonical_json(bindings)):
            raise QueueError("phase_slice_bindings_digest drifted")
    project = Path(_string(queue.get("project_root"), "project_root", limit=4096))
    catalog_path = Path(_string(queue.get("catalog_path"), "catalog_path", limit=4096))
    if not project.is_absolute() or not catalog_path.is_absolute() or not SHA256.fullmatch(str(queue.get("catalog_sha256", ""))):
        raise QueueError("queue authority paths or catalog hash are invalid")
    if verify_catalog:
        raw_tasks = queue.get("tasks")
        legacy_engines = {
            profile["engine_sha256"] for profile in LEGACY_COMPLETE_CATALOGS.values()
        }
        legacy_engine_context = (
            _approval_engine_sha256 in legacy_engines
            or _allow_legacy_catalog
            or (_legacy_cancel_marker or {}).get("engine_sha256")
            in legacy_engines
            or (_legacy_cancel_marker or {}).get("legacy_engine_sha256")
            in legacy_engines
        )
        frozen_terminal_legacy = (
            (
                queue.get("state") == "COMPLETE"
                and queue.get("cancel_requested") is False
            )
            or (
                queue.get("state") == "CANCELLED"
                and queue.get("cancel_requested") is True
                and isinstance(queue.get("termination"), dict)
            )
        ) and (
            queue.get("current_stage") == "CLOSEOUT"
            and isinstance(raw_tasks, dict)
            and bool(raw_tasks)
            and all(
                isinstance(record, dict)
                and record.get("status") in TERMINAL
                and record.get("lease") is None
                for record in raw_tasks.values()
            )
        )
        allow_complete_legacy = frozen_terminal_legacy or legacy_engine_context
        catalog, digest, summary = load_queue_bound_catalog(
            catalog_path, queue["catalog_sha256"],
            allow_complete_legacy=allow_complete_legacy,
        )
    else:
        catalog = None
        summary = None
    if queue["target_mode"] in {"AUDIT", "REMEDIATE"}:
        audit = Path(_string(queue.get("audit_directory"), "audit_directory", limit=4096))
        if not audit.is_absolute() or not AUDIT_DIR.fullmatch(audit.name):
            raise QueueError("bound audit directory is invalid")
    post_audit_value = queue.get("post_audit_directory")
    if queue["target_mode"] == "REMEDIATE":
        post_audit = Path(_string(post_audit_value, "post_audit_directory", limit=4096))
        if not post_audit.is_absolute() or not AUDIT_DIR.fullmatch(post_audit.name) or post_audit == Path(queue["audit_directory"]):
            raise QueueError("bound post-remediation audit directory is invalid or not distinct")
    elif post_audit_value is not None:
        raise QueueError("post_audit_directory is REMEDIATE-only")
    phase_slices_digest = queue.get("phase_slices_digest")
    if phase_slices_digest is not None and (
        not isinstance(phase_slices_digest, str)
        or not SHA256.fullmatch(phase_slices_digest)
    ):
        raise QueueError("phase_slices_digest is invalid")
    if queue["target_mode"] != "REMEDIATE" and phase_slices_digest is not None:
        raise QueueError("phase_slices_digest is REMEDIATE-only")
    tasks = queue.get("tasks")
    if not isinstance(tasks, dict) or not tasks:
        raise QueueError("queue tasks must be a non-empty object")
    validate_successor_link(
        queue,
        expected_successor_engine_sha256=_successor_engine_sha256,
    )
    if verify_catalog:
        validate_partial_closeout_successor_scope(queue, summary)
    dynamic_ids: set[str] = set()
    graph: dict[str, list[str]] = {}
    for task_id, record in tasks.items():
        _string(task_id, "task id", pattern=SLUG)
        if not isinstance(record, dict) or record.get("status") not in TASK_STATES or not isinstance(record.get("definition"), dict):
            raise QueueError(f"invalid task record: {task_id}")
        definition = record["definition"]
        if definition.get("id") != task_id or definition.get("stage") not in STAGES:
            raise QueueError(f"invalid immutable definition: {task_id}")
        _int(record.get("attempts"), f"{task_id}.attempts", 0, definition.get("max_attempts", 0))
        dynamic_dependencies = _str_list(record.get("dynamic_depends_on", []), f"{task_id}.dynamic_depends_on")
        dependencies = definition.get("depends_on", []) + dynamic_dependencies
        graph[task_id] = dependencies
        for dependency in dependencies:
            if dependency not in tasks:
                raise QueueError(f"queue task {task_id} has missing dependency {dependency}")
        if verify_catalog and not definition.get("dynamic"):
            if task_id not in summary["tasks"]:
                raise QueueError(f"unexpected fixed task: {task_id}")
            expected = effective_task(summary["tasks"][task_id], catalog["default_task_policy"])
            if definition != expected:
                raise QueueError(f"fixed task definition drift: {task_id}")
        elif definition.get("dynamic"):
            dynamic_ids.add(task_id)
            phase_slice = definition.get("phase_slice_binding")
            if phase_slice is not None:
                expected_slice_kind = (
                    "finding-remediation-slice"
                    if approval_contract_version == APPROVAL_CONTRACT_CURRENT
                    else "finding-remediation"
                )
                if (
                    definition.get("finding_binding") is not None
                    or not isinstance(phase_slice, dict)
                    or definition.get("kind") != expected_slice_kind
                    or definition.get("handler") is not None
                    or definition.get("stage") != "REMEDIATE"
                    or definition.get("applies_to") != ["REMEDIATE"]
                    or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]
                ):
                    raise QueueError(f"unsafe dynamic phase slice task: {task_id}")
            else:
                binding = definition.get("finding_binding")
                if not isinstance(binding, dict) or task_id != f"REMEDIATE-FINDING-{binding.get('finding_id')}":
                    raise QueueError(f"invalid dynamic Finding definition: {task_id}")
                if definition.get("kind") != "finding-remediation" or definition.get("handler") is not None or definition.get("stage") != "REMEDIATE" or definition.get("applies_to") != ["REMEDIATE"]:
                    raise QueueError(f"unsafe dynamic Finding task: {task_id}")
                action = binding.get("finding_action")
                expected_action = "A2" if action in {"auto_fix_safe", "manual_only"} else "A3"
                if action not in FINDING_ACTIONS or definition.get("action_class") != expected_action or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]:
                    raise QueueError(f"invalid dynamic Finding lifecycle: {task_id}")
                expected_key = sha256_bytes(canonical_json([queue["queue_id"], binding.get("finding_id"), queue["catalog_sha256"], binding.get("finding_snapshot_sha256")]))
                expected_plan = sha256_bytes(canonical_json(finding_plan_payload(binding)))
                expected_prehash = sha256_bytes(canonical_json(binding_prehash_payload(binding)))
                if binding.get("idempotency_key") != expected_key or binding.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id") or binding.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256") or binding.get("finding_plan_digest") != expected_plan or binding.get("prehash_digest") != expected_prehash:
                    raise QueueError(f"dynamic Finding lineage mismatch: {task_id}")
        evidence = record.get("command_evidence")
        if definition.get("kind") == "command" and record["status"] in {"SUCCEEDED", "MANUAL_CHECK"}:
            if not isinstance(evidence, dict) or evidence.get("exit_code") not in definition.get("accepted_exit_codes", [0]) or evidence.get("handler") != definition.get("handler"):
                raise QueueError(f"terminal command lacks canonical execution evidence: {task_id}")
            expected_argv = (
                _historical_command_argv.get(task_id)
                if _historical_command_argv is not None
                else handler_argv(
                    queue, task_id, path,
                    _terminal_v8_argv_context=(
                        _terminal_v8_argv_context
                        if task_id == "VERIFY-PACKAGE-FRESHNESS" else None
                    ),
                )
            )
            if expected_argv is None:
                raise QueueError(f"unsupported historical successful command: {task_id}")
            if evidence.get("argv") != expected_argv:
                raise QueueError(f"successful command argv drift: {task_id}")
            for field in ("stdout_sha256", "stderr_sha256"):
                if not isinstance(evidence.get(field), str) or not SHA256.fullmatch(evidence[field]):
                    raise QueueError(f"invalid command evidence hash: {task_id}.{field}")
            for field in ("stdout_bytes", "stderr_bytes"):
                _int(evidence.get(field), f"{task_id}.{field}", 0, 2**63 - 1)
            expected_signal = (
                definition.get("command_semantics") == "collector"
                and evidence.get("exit_code") != 0
            )
            if (
                record["status"] == "SUCCEEDED"
                and evidence.get("exit_code") != 0
                and not _allow_historical_command_pseudosuccess
            ):
                raise QueueError(f"successful command has nonzero exit code: {task_id}")
            if record["status"] == "MANUAL_CHECK" and not expected_signal:
                raise QueueError(f"manual-check command lacks an accepted collector finding: {task_id}")
            # New executions always persist this redacted signal.  Historical
            # valid success ledgers may omit a false signal; a non-zero collector
            # receipt must still be MANUAL_CHECK rather than pseudo-success.
            if (
                "finding_signal" in evidence
                and evidence.get("finding_signal") is not expected_signal
            ):
                raise QueueError(f"command finding signal drift: {task_id}")
        if definition.get("kind") == "command" and record["status"] == "FAILED":
            if not isinstance(evidence, dict) or set(evidence) != {
                "handler", "exit_code", "stdout_bytes", "stderr_bytes",
                "stdout_sha256", "stderr_sha256", "error_class", "error_code",
            }:
                raise QueueError(f"failed command evidence is not redacted: {task_id}")
            if evidence.get("handler") != definition.get("handler"):
                raise QueueError(f"failed command handler drift: {task_id}")
            _int(evidence.get("exit_code"), f"{task_id}.exit_code", 0, 255)
            for field in ("stdout_sha256", "stderr_sha256"):
                if not isinstance(evidence.get(field), str) or not SHA256.fullmatch(evidence[field]):
                    raise QueueError(f"invalid failed command evidence hash: {task_id}.{field}")
            for field in ("stdout_bytes", "stderr_bytes"):
                _int(evidence.get(field), f"{task_id}.{field}", 0, 2**63 - 1)
            _string(evidence.get("error_class"), f"{task_id}.error_class", pattern=ERROR_CLASS)
            _string(evidence.get("error_code"), f"{task_id}.error_code", pattern=ERROR_CODE)
        stored_result = record.get("result")
        a3_no_overwrite_post_hash_settled = False
        delegated_prerequisite = None
        if stored_result is not None:
            if not isinstance(stored_result, dict) or stored_result.get("task_id") != task_id or stored_result.get("schema_version") != RESULT_SCHEMA or stored_result.get("outcome") != record["status"]:
                raise QueueError(f"stored task result mismatch: {task_id}")
            _string(stored_result.get("redacted_summary"), f"{task_id}.redacted_summary")
            if stored_result.get("sensitive_data_included") is not False or stored_result.get("raw_session_content_included") is not False:
                raise QueueError(f"stored task result leaks governed content: {task_id}")
            if definition.get("kind") not in {"command", "approval-gate"} and task_id != "REMEDIATE-INGEST-FINDINGS":
                validate_result(stored_result, task_id, record, queue, _terminal_v8_argv_context=_terminal_v8_argv_context)
            delegated_prerequisite = stored_result.get("delegated_fixed_task_prerequisite")
            if isinstance(delegated_prerequisite, dict):
                a3_no_overwrite_post_hash_settled = delegated_prerequisite.get("finding_closed") is True
            if (
                record["status"] == "SUCCEEDED"
                and approval_requires_persisted_plan_bundle(queue, definition)
                # The approval gate only freezes authority.  The post-hash
                # receipt belongs to the later claimed A3 write task.
                and definition.get("kind") != "approval-gate"
                and not has_verified_legacy_invalid_a3_termination(queue)
                and not isinstance(delegated_prerequisite, dict)
            ):
                if path is None:
                    raise QueueError("A3 post-hash receipt requires a bound Queue path")
                if _historical_predecessor_result_hashes is not None:
                    if _historical_predecessor_result_hashes.get(task_id) != sha256_bytes(
                        canonical_json(stored_result)
                    ):
                        raise QueueError(
                            f"historical predecessor result hash drift: {task_id}"
                        )
                    a3_no_overwrite_post_hash_settled = True
                else:
                    a3_no_overwrite_post_hash_settled = (
                        validate_legacy_a3_no_overwrite_reclaim(
                            queue, task_id, record, stored_result, path,
                            require_active_lease=False,
                        )
                        if "legacy_a3_no_overwrite_reclaim" in stored_result
                        else validate_a3_no_overwrite_post_hash_receipt(
                            queue, task_id, record, stored_result, path,
                            require_active_lease=False,
                        )
                    )
        approval = record.get("approval")
        if approval is not None:
            if not isinstance(approval, dict) or approval.get("schema_version") != APPROVAL_SCHEMA or approval.get("task_id") != task_id or approval.get("sensitive_data_included") is not False or approval.get("raw_session_content_included") is not False:
                raise QueueError(f"stored approval is invalid: {task_id}")
            if (
                approval_contract_version == APPROVAL_CONTRACT_CURRENT
                and queue["target_mode"] == "REMEDIATE"
                and definition.get("action_class") in {"A3", "A4"}
            ):
                stored_engine = approval.get("engine_sha256")
                legacy_engine = (
                    stored_engine
                    if stored_engine == engine_sha256()
                    or stored_engine in COMPATIBLE_ENGINE_PREDECESSORS
                    else _approval_engine_sha256 or _catalog_drift_engine_sha256
                )
                transitions = queue.get("engine_transitions", [])
                if (len(transitions) == 2
                    and transitions[0].get("schema_version") == "paishu/root-source-profile-engine-handover-v1"
                    and transitions[1].get("schema_version") == "paishu/root-late-current-v8-claim-correction-v1"
                    and stored_engine != engine_sha256()):
                    legacy_engine = late_historic_approval_engine(queue, task_id, approval)
                termination = queue.get("termination")
                if isinstance(termination, dict) and termination.get("legacy_cancel_recovery") is True:
                    marker_engine = termination.get("legacy_engine_sha256")
                    if legacy_engine is not None and legacy_engine != marker_engine:
                        raise QueueError("legacy approval engine override drifted")
                    legacy_engine = marker_engine
                elif isinstance(termination, dict):
                    marker_engine = termination.get("engine_sha256")
                    if (
                        legacy_engine is not None
                        and legacy_engine != marker_engine
                        and not _allow_historical_terminal_engine
                    ):
                        raise QueueError("termination approval engine override drifted")
                    legacy_engine = (
                        stored_remediation_approval_engine_sha256(queue)
                        or marker_engine
                    )
                elif _legacy_cancel_marker is not None:
                    marker_engine = _legacy_cancel_marker.get("legacy_engine_sha256")
                    if legacy_engine is not None and legacy_engine != marker_engine:
                        raise QueueError("legacy approval engine override drifted")
                    legacy_engine = marker_engine
                elif (
                    legacy_engine is None
                    and queue.get("catalog_sha256") in LEGACY_COMPLETE_CATALOGS
                    and queue.get("state") == "COMPLETE"
                ):
                    legacy_engine = LEGACY_COMPLETE_CATALOGS[
                        queue["catalog_sha256"]
                    ]["engine_sha256"]
                elif (
                    legacy_engine is None
                    and isinstance(queue.get("predecessor"), dict)
                    and queue["predecessor"].get("schema_version")
                    == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
                    and approval.get("engine_sha256")
                    in PARTIAL_CLOSEOUT_SUCCESSOR_ENGINE_PREDECESSORS
                ):
                    legacy_engine = approval.get("engine_sha256")
                validate_remediation_approval_engine_binding(
                    approval, queue, expected_engine_sha256=legacy_engine,
                )
            if (
                approval_requires_persisted_plan_bundle(queue, definition)
                # The approval gate freezes authority before A3 writes.  Its
                # source bundle must not keep requiring missing targets after
                # the later claimed A3 slice has created them.
                and definition.get("kind") != "approval-gate"
                and not has_verified_legacy_invalid_a3_termination(queue)
            ):
                bundle_path = approval.get("plan_authorization_bundle_path")
                bundle_sha256 = approval.get("plan_authorization_bundle_sha256")
                if not isinstance(bundle_path, str):
                    raise QueueError("stored approval bundle path is invalid")
                if path is None:
                    raise QueueError("stored approval bundle requires a bound Queue path")
                require_current_target_state = not (
                    _allow_historical_approval_targets
                    or isinstance(queue.get("termination"), dict)
                )
                # A settled no-overwrite A3 receipt proves the formerly absent
                # target now exists.  Historical/terminal validation must
                # accept that exact post-state, including the bound direct
                # parent which the original apply created, while retaining the
                # normal fail-closed path for every unproved target.
                allow_claimed_a3_target_parent_directory = (
                    a3_no_overwrite_post_hash_settled
                    or task_id
                    in double_expired_terminal_historical_a3_task_ids(queue)
                )
                if require_current_target_state:
                    active_claim = None
                    try:
                        active_claim = validate_a3_no_overwrite_active_lease(
                            queue, task_id, record, path,
                        )
                    except QueueError:
                        # A single historical A3 task lost only its claim metadata.
                        # Do not admit it unless the complete hash-bound reclaim can
                        # already be derived from the frozen targets and live lease.
                        if not legacy_a3_no_overwrite_reclaim_pre_mutation_allowed(
                            queue, task_id, record, path,
                        ):
                            raise
                        require_current_target_state = False
                        allow_claimed_a3_target_parent_directory = True
                    if active_claim is not None:
                        require_current_target_state = False
                        allow_claimed_a3_target_parent_directory = True
                    elif a3_no_overwrite_post_hash_settled:
                        require_current_target_state = False
                        allow_claimed_a3_target_parent_directory = True
                validate_persisted_plan_bundle(
                    Path(bundle_path), bundle_sha256, queue, path,
                    require_current_queue_binding=False,
                    require_current_target_state=require_current_target_state,
                    allow_claimed_a3_target_parent_directory=(
                        allow_claimed_a3_target_parent_directory
                    ),
                )
    if queue.get("audit_lineage"):
        validate_current_lineage(queue)
    if queue.get("post_audit_lineage"):
        current_post = _audit_lineage(Path(queue["post_audit_directory"]).resolve())
        if current_post != queue["post_audit_lineage"]:
            raise QueueError("bound post-remediation audit artifacts drifted")
    validate_audit_supplements(queue)
    validate_manual_check_supplements(queue, path)
    prebinding_scope = validate_prebinding_finding_scope(
        queue, engine_digest=(
            _approval_engine_sha256 or _catalog_drift_engine_sha256
        ),
    )
    phase_sliced_parents = validate_phase_slice_state(queue)
    barrier_dynamic = set(tasks.get("REMEDIATE-APPLY-BARRIER", {}).get("dynamic_depends_on", []))
    omitted_scope_tasks = {
        f"REMEDIATE-FINDING-{finding_id}"
        for finding_id in (prebinding_scope or {}).get("omitted_finding_ids", [])
    }
    if dynamic_ids - phase_sliced_parents - omitted_scope_tasks != barrier_dynamic or any(record.get("dynamic_depends_on") for task_id, record in tasks.items() if task_id != "REMEDIATE-APPLY-BARRIER"):
        raise QueueError("dynamic dependencies must exactly bind Finding tasks to the apply barrier")
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise QueueError(f"queue dependency cycle at {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in graph[task_id]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)
    for task_id in graph:
        visit(task_id)
    events = queue.get("events")
    if not isinstance(events, list) or any(not isinstance(event, dict) or set(event) != {"seq", "timestamp", "event", "task_id", "detail"} or event.get("seq") != index or not isinstance(event.get("event"), str) or not event["event"] or (event.get("task_id") is not None and event["task_id"] not in tasks) or not isinstance(event.get("detail"), str) or len(event["detail"]) > 500 for index, event in enumerate(events, 1)):
        raise QueueError("queue event sequence is invalid")
    for index, event in enumerate(events):
        parse_time(event["timestamp"], f"events[{index}].timestamp")
    failure_summary = queue.get("failure_summary")
    if failure_summary is not None:
        if not isinstance(failure_summary, dict) or set(failure_summary) != {
            "error_class", "error_code", "last_failed_task", "event_window",
        }:
            raise QueueError("failure summary fields mismatch")
        _string(failure_summary.get("error_class"), "failure error_class", pattern=ERROR_CLASS)
        _string(failure_summary.get("error_code"), "failure error_code", pattern=ERROR_CODE)
        last_failed_task = _string(
            failure_summary.get("last_failed_task"), "failure last_failed_task", pattern=SLUG,
        )
        if last_failed_task not in tasks:
            raise QueueError("failure summary task is unknown")
        window = failure_summary.get("event_window")
        if not isinstance(window, list) or len(window) > 5:
            raise QueueError("failure event window must contain at most five events")
        for item in window:
            if not isinstance(item, dict) or set(item) != {
                "seq", "timestamp", "event", "task_id",
            }:
                raise QueueError("failure event window fields mismatch")
            _int(item.get("seq"), "failure event seq", 1, len(events))
            parse_time(item.get("timestamp"), "failure event timestamp")
            _string(item.get("event"), "failure event name", pattern=EVENT_NAME)
            if item.get("task_id") is not None and item["task_id"] not in tasks:
                raise QueueError("failure event task is unknown")
    history = queue.get("stage_history")
    partial_closeout_successor = (
        isinstance(queue.get("predecessor"), dict)
        and queue["predecessor"].get("schema_version")
        == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
    )
    expected_initial_stage = "REMEDIATE" if partial_closeout_successor else "STATUS"
    if (
        not isinstance(history, list)
        or not history
        or history[0].get("stage") != expected_initial_stage
    ):
        raise QueueError("queue stage_history must begin with STATUS")
    previous_revision = -1
    for index, entry in enumerate(history):
        if not isinstance(entry, dict) or set(entry) != {"stage", "entered_at", "revision"} or entry.get("stage") not in STAGES:
            raise QueueError(f"invalid stage_history entry {index}")
        parse_time(entry.get("entered_at"), f"stage_history[{index}].entered_at")
        revision = _int(entry.get("revision"), f"stage_history[{index}].revision", 0, queue["revision"])
        if revision <= previous_revision:
            raise QueueError("stage_history revisions must be strictly ordered")
        if index and entry["stage"] == history[index - 1]["stage"]:
            raise QueueError("stage_history cannot contain adjacent duplicates")
        previous_revision = revision
    if verify_catalog:
        validate_fixed_task_and_stage_shape(
            queue, catalog, summary, path, _legacy_cancel_marker,
            _approval_engine_sha256,
            _allow_historical_terminal_engine,
        )
    if path is not None:
        if not path.is_absolute() or path.is_symlink() or not path.is_file() or stat.S_IMODE(path.stat().st_mode) != 0o600:
            raise QueueError("queue must be an absolute mode-0600 regular non-symlink file")
    clone = json.loads(json.dumps(queue))
    refresh(clone)
    for field in ("state", "current_stage", "counts"):
        if clone[field] != queue.get(field):
            raise QueueError(f"queue derived field is stale: {field}")
    return {"ok": True, "task_count": len(tasks), "revision": queue["revision"], "state": queue["state"]}


def atomic_write(path: Path, value: dict[str, Any], *, create: bool = False) -> None:
    if not path.is_absolute():
        raise QueueError("queue path must be absolute")
    if create and path.exists():
        raise QueueError(f"queue output already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        payload = canonical_json(value)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        if create:
            # Hard-link creation is an atomic O_EXCL-style publish.  Unlike
            # os.replace it cannot overwrite a writer that won the init race.
            try:
                os.link(name, path, follow_symlinks=False)
            except FileExistsError as exc:
                raise QueueError(f"queue output already exists: {path}") from exc
            os.unlink(name)
        else:
            os.replace(name, path)
        os.chmod(path, 0o600)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(name)


@contextlib.contextmanager
def locked(queue_path: Path) -> Iterator[None]:
    lock_path = queue_path.with_name(queue_path.name + ".lock")
    descriptor = os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)
