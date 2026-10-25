

def has_verified_legacy_invalid_a3_termination(queue: dict[str, Any]) -> bool:
    """Recognize only the immutable r104 invalid-A3 terminal disposition."""
    marker = queue.get("termination")
    task_id = LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID
    record = queue.get("tasks", {}).get(task_id)
    return (
        isinstance(marker, dict)
        and isinstance(record, dict)
        and queue.get("queue_id") == LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_ID
        and queue.get("revision") == LEGACY_A3_INVALID_TERMINATION_REVISION
        and queue.get("state") == "CANCELLED"
        and queue.get("current_stage") == "CLOSEOUT"
        and queue.get("cancel_requested") is True
        and record.get("status") == "CANCELLED"
        and record.get("lease") is None
        and marker.get("schema_version") == TERMINATION_SCHEMA
        and marker.get("operation") == "terminate-queue"
        and marker.get("disposition") == "superseded"
        and marker.get("reason_code") == INVALID_LEASE_SUPERSEDE_REASON
        and marker.get("invalid_termination_contract")
        == INVALID_LEASE_SUPERSEDE_CONTRACT
        and marker.get("source_revision")
        == LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION
        and marker.get("termination_revision")
        == LEGACY_A3_INVALID_TERMINATION_REVISION
        and marker.get("source_queue_pre_sha256")
        == LEGACY_A3_INVALID_TERMINATION_SOURCE_QUEUE_SHA256
        and marker.get("invalid_termination_task_id") == task_id
        and marker.get("invalid_termination_lease_token_sha256")
        == LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256
        and marker.get("authorization_sha256")
        == LEGACY_A3_INVALID_TERMINATION_AUTHORIZATION_SHA256
        and marker.get("engine_sha256") == LEGACY_A3_INVALID_TERMINATION_ENGINE_SHA256
    )


def double_expired_terminal_historical_a3_task_ids(
    queue: dict[str, Any],
) -> set[str]:
    marker = queue.get("termination")
    if (
        not isinstance(marker, dict)
        or marker.get("invalid_termination_contract")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
    ):
        return set()
    evidence = marker.get("double_expired_a3_terminal_evidence")
    if not isinstance(evidence, dict):
        return set()
    claims = evidence.get("expired_a3_claims")
    stale = evidence.get("ready_a3_stale_parent")
    if not isinstance(claims, list) or not isinstance(stale, dict):
        return set()
    task_ids = {
        item.get("task_id") for item in claims if isinstance(item, dict)
    }
    task_ids.add(stale.get("task_id"))
    return {
        task_id for task_id in task_ids
        if isinstance(task_id, str) and SLUG.fullmatch(task_id)
    }


def _terminal_v8_argv_replay_context(queue, path):
    """Bind one eligible historical argv replay; never authorize active work."""
    if not isinstance(queue, dict):
        return None
    tasks = queue.get("tasks")
    if (not isinstance(tasks, dict) or not tasks
        or any(not isinstance(record, dict) for record in tasks.values())):
        return None
    result = tasks.get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT", {}).get("result")
    if not isinstance(result, dict):
        return None
    value = result.get("memory_settlement")
    if not isinstance(value, dict) or value.get("schema_version") != FRESH_MEMORY_SETTLEMENT_SCHEMA_V8:
        return None
    if (
        queue.get("current_stage") != "CLOSEOUT"
        or not isinstance(tasks, dict)
        or not tasks
        or any(not isinstance(record, dict) or record.get("lease") is not None
               for record in tasks.values())
    ):
        return None
    marker = queue.get("termination")
    partial = (
        queue.get("state") == "PARTIAL"
        and queue.get("cancel_requested") is False
        and marker is None
        and all(record.get("status") in TERMINAL for record in tasks.values())
    )
    cancelled = (
        queue.get("state") == "CANCELLED"
        and queue.get("cancel_requested") is True
        and isinstance(marker, dict)
        and marker.get("schema_version") == TERMINATION_SCHEMA
        and marker.get("operation") == "terminate-queue"
        and marker.get("disposition") == "superseded"
        and marker.get("reason_code") == "approved-supersede"
        and marker.get("source_state") == "PARTIAL"
        and marker.get("source_current_stage") == "CLOSEOUT"
        and marker.get("queue_id") == queue.get("queue_id")
        and marker.get("run_id") == queue.get("run_id")
        and marker.get("queue_path") == str(path)
        and type(marker.get("source_revision")) is int
        and queue.get("revision") == marker["source_revision"] + 1
        and marker.get("termination_revision") == queue.get("revision")
        and all(record.get("status") in TERMINAL for record in tasks.values())
    )
    if not (partial or cancelled):
        return None
    if (not isinstance(path, Path) or not path.is_absolute()
        or path.resolve() != path or path.is_symlink() or not path.is_file()
        or stat.S_IMODE(path.stat().st_mode) != 0o600):
        raise QueueError("terminal V8 argv replay requires its exact canonical Queue path")
    return (
        "terminal-v8-argv-replay-v1", str(path), queue.get("queue_id"),
        queue.get("run_id"), queue.get("revision"),
        sha256_bytes(canonical_json(queue)), sha256_bytes(canonical_json(result)),
    )


def validate_queue_termination_source(
    queue: dict[str, Any],
    path: Path,
    *,
    verify_catalog: bool = True,
) -> None:
    """Validate a source Queue for terminal supersede/cancel replay only."""
    # A complete-audit successor carries the engine identity that created its
    # immutable predecessor link.  A later, reviewed Portable engine repair
    # must not make that *historical terminal source* unverifiable.  This
    # override is deliberately confined to supersede/cancel source validation;
    # ordinary active-queue validation, claims, approvals, and applies still
    # require the current engine identity.
    predecessor = queue.get("predecessor")
    historical_successor_engine_sha256 = (
        predecessor.get("successor_engine_sha256")
        if isinstance(predecessor, dict)
        and predecessor.get("schema_version") == COMPLETE_AUDIT_SUCCESSOR_LINK_SCHEMA
        else None
    )
    validate_queue_data(
        queue,
        path=path,
        verify_catalog=verify_catalog,
        _approval_engine_sha256=stored_remediation_approval_engine_sha256(queue),
        _allow_historical_approval_targets=True,
        _successor_engine_sha256=historical_successor_engine_sha256,
        _allow_historical_terminal_engine=True,
        _terminal_v8_argv_context=_terminal_v8_argv_replay_context(queue, path),
    )


def successor_link_detail(link: dict[str, Any]) -> str:
    return (
        f"predecessor_revision={link['predecessor_revision']}; "
        f"predecessor_sha256={link['predecessor_queue_sha256']}; target=AUDIT"
    )


def complete_audit_successor_link_detail(link: dict[str, Any]) -> str:
    return (
        f"predecessor_revision={link['predecessor_revision']}; "
        f"predecessor_sha256={link['predecessor_queue_sha256']}; "
        f"audit_artifact_set_sha256={link['predecessor_audit_lineage']['artifact_set_sha256']}; "
        "target=AUDIT"
    )


def partial_closeout_successor_link_detail(link: dict[str, Any]) -> str:
    return (
        f"predecessor_revision={link['predecessor_revision']}; "
        f"predecessor_sha256={link['predecessor_queue_sha256']}; "
        f"finding_snapshot_sha256={link['predecessor_finding_snapshot_sha256']}; "
        "scope=G15-exact14; target=REMEDIATE"
    )


def partial_closeout_active_fixed_task_ids(
    catalog_summary: dict[str, Any],
) -> set[str]:
    """Derive the immutable G15 remediation chain from catalog dependencies."""
    tasks = catalog_summary["tasks"]
    reverse: dict[str, set[str]] = {task_id: set() for task_id in tasks}
    for task_id, definition in tasks.items():
        for dependency in definition.get("depends_on", []):
            reverse[dependency].add(task_id)
    active = {"REMEDIATE-PLAN"}
    pending = ["REMEDIATE-PLAN"]
    while pending:
        current = pending.pop()
        for dependent in reverse[current]:
            if dependent not in active:
                active.add(dependent)
                pending.append(dependent)
    return active


def required_task_not_applicable_receipt(task_id: str) -> dict[str, Any]:
    return {
        "schema_version": REQUIRED_TASK_NOT_APPLICABLE_SCHEMA,
        "task_id": task_id,
        "reason_code": "outside-g15-exact14-remediation-successor-scope",
        "dependency_disposition": "satisfied-only-for-successor-scope",
        "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
        "engine_generated": True,
        "runtime_mutation": False,
    }


def _source_dynamic_finding_record(
    source: dict[str, Any], finding_id: str,
) -> tuple[str, dict[str, Any]]:
    matches = [
        (task_id, record)
        for task_id, record in source.get("tasks", {}).items()
        if (record.get("definition", {}).get("finding_binding") or {}).get(
            "finding_id"
        ) == finding_id
    ]
    if len(matches) != 1:
        raise QueueError(f"predecessor Finding scope is not exact: {finding_id}")
    return matches[0]


def _source_g15_slice_record(
    source: dict[str, Any],
) -> tuple[str, dict[str, Any]]:
    matches = [
        (task_id, record)
        for task_id, record in source.get("tasks", {}).items()
        if (record.get("definition", {}).get("phase_slice_binding") or {}).get(
            "parent_finding_id"
        ) == PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID
    ]
    if len(matches) != 1:
        raise QueueError("predecessor must contain exactly one G15 phase slice")
    return matches[0]


def validate_partial_closeout_successor_source(
    source: dict[str, Any], source_path: Path,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Validate the immutable PARTIAL/CLOSEOUT predecessor without reviving it."""
    source_engine = stored_remediation_approval_engine_sha256(source)
    source_predecessor = source.get("predecessor")
    historical_successor_engine = (
        source_predecessor.get("successor_engine_sha256")
        if isinstance(source_predecessor, dict)
        else None
    )
    if source_engine is None or historical_successor_engine is None:
        raise QueueError("partial-closeout predecessor lacks immutable engine lineage")
    validate_queue_data(
        source,
        path=source_path,
        verify_catalog=False,
        _approval_engine_sha256=source_engine,
        _allow_historical_approval_targets=True,
        _successor_engine_sha256=historical_successor_engine,
        _allow_historical_terminal_engine=True,
        _catalog_drift_engine_sha256=source_engine,
    )
    if (
        source.get("state") != "PARTIAL"
        or source.get("current_stage") != "CLOSEOUT"
        or source.get("cancel_requested") is not False
        or source.get("revision", 0) < 1
        or source.get("audit_lineage", {}).get("artifact_set_sha256") is None
        or source.get("finding_snapshot_sha256") is None
        or source.get("plan_digest") is None
        or source.get("target_bindings_digest") is None
        or source.get("phase_slice_bindings_digest") is None
        or any(record.get("lease") is not None for record in source["tasks"].values())
    ):
        raise QueueError("successor requires immutable PARTIAL/CLOSEOUT/no-lease source")
    g08_task_id, g08 = _source_dynamic_finding_record(
        source, PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
    )
    g15_task_id, g15 = _source_dynamic_finding_record(
        source, PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
    )
    slice_task_id, slice_record = _source_g15_slice_record(source)
    g08_binding = g08["definition"]["finding_binding"]
    g15_binding = g15["definition"]["finding_binding"]
    slice_binding = slice_record["definition"]["phase_slice_binding"]
    if (
        g08_binding.get("scope_disposition") != "report_only_unbound"
        or g08_binding.get("targets_bound") is not False
        or g08_binding.get("target_realpaths") != []
        or g08_binding.get("current_pre_hashes") != {}
        or g15_binding.get("targets_bound") is not True
        or len(g15_binding.get("target_realpaths", [])) != 14
        or slice_binding.get("target_realpaths") != g15_binding.get("target_realpaths")
        or slice_binding.get("current_pre_hashes") != g15_binding.get("current_pre_hashes")
        or slice_binding.get("phase") != "A3"
        or slice_binding.get("user_action_class") != "A1"
        or source.get("phase_slice_bindings") != [slice_binding]
        or source.get("phase_slices_digest")
        != source.get("phase_slice_bindings_digest")
    ):
        raise QueueError("predecessor G08/G15 exact14 scope drifted")
    allowed_dynamic = {g08_task_id, g15_task_id, slice_task_id}
    actual_dynamic = {
        task_id for task_id, record in source["tasks"].items()
        if record.get("definition", {}).get("dynamic") is True
    }
    if actual_dynamic != allowed_dynamic:
        raise QueueError("predecessor carries additional Finding or dynamic targets")
    return g08["definition"], g15["definition"], slice_record["definition"]


def validate_complete_audit_successor_source(
    source: dict[str, Any], source_path: Path,
) -> dict[str, Any]:
    """Accept only one immutable, successfully closed AUDIT ledger as a source."""
    if (
        source.get("target_mode") != "AUDIT"
        or source.get("state") != "COMPLETE"
        or source.get("current_stage") != "CLOSEOUT"
        or source.get("cancel_requested") is not False
        or source.get("termination") is not None
        or source.get("continuation") is not None
    ):
        raise QueueError("complete-audit successor requires an immutable COMPLETE AUDIT/CLOSEOUT source")
    if (
        source.get("plan_digest") is not None
        or source.get("target_bindings_digest") is not None
        or source.get("phase_slices_digest") is not None
    ):
        raise QueueError("complete-audit successor source cannot carry remediation bindings")
    if any(
        record.get("status") not in TERMINAL or record.get("lease") is not None
        for record in source["tasks"].values()
    ):
        raise QueueError("complete-audit successor source must be terminal and lease-free")
    if (
        source["tasks"].get("AUDIT-VALIDATE-ARTIFACTS", {}).get("status") != "SUCCEEDED"
        or source["tasks"].get("AUDIT-CLOSEOUT", {}).get("status") != "SUCCEEDED"
    ):
        raise QueueError("complete-audit successor source requires validated audit closeout")
    validate_current_lineage(source)
    lineage = source.get("audit_lineage")
    if not isinstance(lineage, dict) or set(lineage) != {
        "audit_id", "artifact_hashes", "artifact_set_sha256"
    }:
        raise QueueError("complete-audit successor source audit lineage is invalid")
    return lineage


def has_exact_termination_marker_fields(marker: Any) -> bool:
    if not isinstance(marker, dict):
        return False
    fields = set(marker)
    contract = marker.get("invalid_termination_contract")
    if fields == LEGACY_TERMINATION_MARKER_FIELDS:
        return contract != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
    if fields != TERMINATION_MARKER_FIELDS:
        return False
    evidence = marker.get("double_expired_a3_terminal_evidence")
    if contract == DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT:
        return isinstance(evidence, dict)
    return evidence is None


def validate_successor_link(
    queue: dict[str, Any], *, expected_successor_engine_sha256: str | None = None,
) -> None:
    """Validate immutable linkage from a fresh AUDIT ledger to its exact source."""
    link = queue.get("predecessor")
    if link is None:
        if any(
            event.get("event") in {
                SUCCESSOR_EVENT, COMPLETE_AUDIT_SUCCESSOR_EVENT,
                PARTIAL_CLOSEOUT_SUCCESSOR_EVENT,
            }
            for event in queue["events"]
        ):
            raise QueueError("ordinary Queue cannot carry a successor event")
        return
    if not isinstance(link, dict):
        raise QueueError("successor predecessor linkage fields mismatch")
    predecessor_path = Path(_string(
        link.get("predecessor_queue_path"), "predecessor queue path", limit=4096,
    ))
    if (
        not predecessor_path.is_absolute()
        or os.path.realpath(predecessor_path) != str(predecessor_path)
    ):
        raise QueueError("successor predecessor Queue path is not canonical")
    _sha_or_none(link.get("predecessor_queue_sha256"), "predecessor Queue SHA-256")
    predecessor_revision = _int(
        link.get("predecessor_revision"), "predecessor revision", 1, 2**63 - 1,
    )
    schema = link.get("schema_version")
    if schema == SUCCESSOR_LINK_SCHEMA:
        if set(link) != SUCCESSOR_LINK_FIELDS:
            raise QueueError("successor predecessor linkage fields mismatch")
        marker = link.get("termination_marker")
        if not has_exact_termination_marker_fields(marker):
            raise QueueError("successor predecessor termination marker is invalid")
        if (
            marker.get("schema_version") != TERMINATION_SCHEMA
            or marker.get("operation") != "terminate-queue"
            or marker.get("disposition") != "superseded"
            or marker.get("queue_id") != queue.get("queue_id")
            or marker.get("queue_path") != str(predecessor_path)
            or marker.get("termination_revision") != predecessor_revision
        ):
            raise QueueError("successor predecessor termination binding drifted")
        predecessor_run_id = marker.get("run_id")
        expected_event = SUCCESSOR_EVENT
        expected_detail = successor_link_detail(link)
    elif schema == COMPLETE_AUDIT_SUCCESSOR_LINK_SCHEMA:
        if set(link) != COMPLETE_AUDIT_SUCCESSOR_LINK_FIELDS:
            raise QueueError("complete-audit successor linkage fields mismatch")
        if (
            link.get("predecessor_queue_id") != queue.get("queue_id")
            or link.get("predecessor_state") != "COMPLETE"
            or link.get("predecessor_current_stage") != "CLOSEOUT"
            or not isinstance(link.get("predecessor_run_id"), str)
            or link.get("successor_engine_sha256")
            != (expected_successor_engine_sha256 or engine_sha256())
        ):
            raise QueueError("complete-audit successor identity binding drifted")
        source = load_queue(predecessor_path)
        lineage = validate_complete_audit_successor_source(source, predecessor_path)
        catalog, digest, _ = load_catalog(Path(source["catalog_path"]))
        if (
            link.get("predecessor_queue_sha256") != sha256_file(predecessor_path)
            or predecessor_revision != source.get("revision")
            or link.get("predecessor_queue_id") != source.get("queue_id")
            or link.get("predecessor_run_id") != source.get("run_id")
            or link.get("predecessor_catalog_sha256") != digest
            or link.get("predecessor_capability_registry_sha256")
            != capability_registry_sha256(catalog)
            or link.get("predecessor_audit_lineage") != lineage
            or link.get("predecessor_audit_lineage_sha256")
            != sha256_bytes(canonical_json(lineage))
            or link.get("predecessor_finding_snapshot_sha256")
            != source.get("finding_snapshot_sha256")
        ):
            raise QueueError("complete-audit successor source binding drifted")
        predecessor_run_id = source["run_id"]
        expected_event = COMPLETE_AUDIT_SUCCESSOR_EVENT
        expected_detail = complete_audit_successor_link_detail(link)
    elif schema == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA:
        if set(link) != PARTIAL_CLOSEOUT_SUCCESSOR_LINK_FIELDS:
            raise QueueError("partial-closeout successor linkage fields mismatch")
        source, source_sha256 = read_private_json_with_sha(predecessor_path)
        validate_partial_closeout_successor_source(source, predecessor_path)
        catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
        if (
            link.get("predecessor_queue_sha256") != source_sha256
            or predecessor_revision != source.get("revision")
            or link.get("predecessor_queue_id") != source.get("queue_id")
            or link.get("predecessor_queue_id") != queue.get("queue_id")
            or link.get("predecessor_run_id") != source.get("run_id")
            or link.get("predecessor_catalog_sha256") != source.get("catalog_sha256")
            or link.get("predecessor_catalog_sha256") != digest
            or link.get("predecessor_capability_registry_sha256")
            != capability_registry_sha256(catalog)
            or link.get("successor_engine_sha256") not in {
                engine_sha256(), *PARTIAL_CLOSEOUT_SUCCESSOR_ENGINE_PREDECESSORS,
            }
            or link.get("predecessor_audit_artifact_set_sha256")
            != source.get("audit_lineage", {}).get("artifact_set_sha256")
            or link.get("predecessor_finding_snapshot_sha256")
            != source.get("finding_snapshot_sha256")
            or link.get("predecessor_plan_digest") != source.get("plan_digest")
            or link.get("predecessor_target_bindings_digest")
            != source.get("target_bindings_digest")
            or link.get("predecessor_phase_slice_bindings_digest")
            != source.get("phase_slice_bindings_digest")
            or link.get("predecessor_state") != "PARTIAL"
            or link.get("predecessor_current_stage") != "CLOSEOUT"
            or link.get("active_finding_ids")
            != [PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID]
            or link.get("report_only_finding_ids")
            != [PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID]
            or link.get("scope_algorithm")
            != "catalog-descendants-from-REMEDIATE-PLAN-v1"
        ):
            raise QueueError("partial-closeout successor source binding drifted")
        predecessor_run_id = source["run_id"]
        expected_event = PARTIAL_CLOSEOUT_SUCCESSOR_EVENT
        expected_detail = partial_closeout_successor_link_detail(link)
    else:
        raise QueueError("successor predecessor linkage schema mismatch")
    target_mode = queue.get("target_mode")
    if schema == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA:
        if target_mode != "REMEDIATE" or queue.get("continuation") is not None:
            raise QueueError("partial-closeout successor must enter REMEDIATE directly")
    elif target_mode == "AUDIT":
        if queue.get("continuation") is not None:
            raise QueueError("AUDIT successor cannot carry a continuation marker")
    elif target_mode == "REMEDIATE":
        continuation = queue.get("continuation")
        # The full continuation marker, including authorization, predecessor,
        # catalog, lineage, and prefix hashes, is validated after catalog load.
        # This early gate only prevents an unmarked successor from skipping AUDIT.
        if (
            not isinstance(continuation, dict)
            or continuation.get("schema_version") != CONTINUATION_MARKER_SCHEMA
            or continuation.get("operation") != CONTINUATION_OPERATION
            or continuation.get("source_target_mode") != "AUDIT"
            or continuation.get("target_mode") != "REMEDIATE"
        ):
            raise QueueError(
                "successor REMEDIATE Queue requires a continuation marker"
            )
    else:
        raise QueueError("successor Queue must retain its AUDIT target")
    initial_successor = queue.get("revision") == 0
    if (
        initial_successor
        and schema != PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
        and queue.get("current_stage") != "STATUS"
    ):
        raise QueueError(
            "successor Queue must initialize at STATUS when its AUDIT target is revision zero"
        )
    if queue.get("run_id") == predecessor_run_id:
        raise QueueError("successor Queue requires a new run ID")
    forbidden = (
        "audit_lineage", "post_audit_lineage", "finding_snapshot_sha256",
        "plan_digest", "target_bindings_digest", "phase_slices_digest",
    )
    if initial_successor and schema != PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA:
        if any(queue.get(field) is not None for field in forbidden):
            raise QueueError("successor Queue cannot carry predecessor execution bindings")
        if (
            queue.get("phase_slice_bindings") != []
            or queue.get("phase_slice_bindings_digest") != sha256_bytes(canonical_json([]))
        ):
            raise QueueError("successor Queue cannot carry predecessor phase slices")
        for record in queue["tasks"].values():
            if (
                record.get("approval") is not None
                or record.get("lease") is not None
                or record.get("result") is not None
                or record.get("command_evidence") is not None
                or record.get("attempts") != 0 and record["definition"]["id"] != "QUEUE-INIT"
            ):
                raise QueueError("successor Queue cannot carry predecessor task state")
    events = queue["events"]
    if (
        not events
        or events[0].get("event") != expected_event
        or events[0].get("task_id")
        != (None if schema == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA else "QUEUE-INIT")
        or events[0].get("detail") != expected_detail
    ):
        raise QueueError("successor Queue creation event is invalid")


def supersede_authorization_bindings(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Freeze the exact valid Queue state required by one supersede decision."""
    if (
        not queue_path.is_absolute()
        or queue_path.resolve() != queue_path
        or queue_path.is_symlink()
        or not queue_path.is_file()
    ):
        raise QueueError("supersede Queue path must be absolute and canonical")
    validate_queue_termination_source(queue, queue_path)
    catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
    if digest != queue["catalog_sha256"]:
        raise QueueError("supersede catalog drift")
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "binding_revision": queue["revision"],
        "queue_pre_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"],
        "capability_registry_sha256": capability_registry_sha256(catalog),
        "engine_sha256": engine_sha256(),
        **_queue_audit_bindings(queue),
        "preserved_successful_result_hashes": successful_result_hashes(queue),
    }


def validate_supersede_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != SUPERSEDE_AUTH_FIELDS:
        raise QueueError("supersede authorization fields mismatch")
    if value.get("schema_version") != SUPERSEDE_AUTH_SCHEMA:
        raise QueueError("supersede authorization schema mismatch")
    if value.get("operation") != SUPERSEDE_OPERATION or value.get("decision") != "approved":
        raise QueueError("supersede authorization decision is invalid")
    _string(value.get("approver"), "supersede approver", pattern=SLUG)
    _string(value.get("rationale"), "supersede rationale")
    summary = _string(value.get("approval_evidence_summary"), "approval evidence summary")
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("supersede approval evidence hash mismatch")
    parse_time(value.get("issued_at"), "supersede issued_at")
    if value.get("expires_on_drift") is not True:
        raise QueueError("supersede authorization must expire on drift")
    for field in (
        "external_side_effect", "data_leaves_device", "sensitive_data_included",
        "raw_session_content_included",
    ):
        if value.get(field) is not False:
            raise QueueError(f"supersede authorization forbids {field}")
    expected = supersede_authorization_bindings(queue, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"supersede authorization binding mismatch: {field}")
    _validate_successful_result_hashes(
        value["preserved_successful_result_hashes"], queue,
    )
    return value


def catalog_drift_successor_termination_bindings(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Freeze the sole catalog-drift terminal path: one clean successor only."""
    validate_catalog_drift_successor_source(queue, queue_path)
    current_catalog, current_digest, _ = load_catalog(Path(queue["catalog_path"]))
    if current_digest == queue.get("catalog_sha256"):
        raise QueueError("catalog-drift successor termination requires current catalog hash mismatch")
    link = queue["predecessor"]
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "binding_revision": queue["revision"],
        "queue_pre_sha256": sha256_file(queue_path),
        "queue_catalog_sha256": queue["catalog_sha256"],
        "current_catalog_sha256": current_digest,
        "predecessor_queue_path": link["predecessor_queue_path"],
        "predecessor_queue_sha256": link["predecessor_queue_sha256"],
        "predecessor_revision": link["predecessor_revision"],
        "predecessor_termination_marker_sha256": sha256_bytes(
            canonical_json(link["termination_marker"])
        ),
        "receipt_hashes": catalog_drift_receipt_hashes(queue),
    }


def catalog_drift_receipt_hashes(queue: dict[str, Any]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for task_id in sorted(queue["tasks"]):
        record = queue["tasks"][task_id]
        result = record.get("result")
        if result is None:
            continue
        if not isinstance(result, dict):
            raise QueueError("catalog-drift successor termination task result is invalid")
        if result.get("runtime_mutation") is not False and not (
            settled_catalog_drift_manifest_receipt(task_id, record)
            or settled_catalog_drift_current_slice_receipt(queue, task_id, record)
        ):
            raise QueueError(
                "catalog-drift successor termination forbids unsettled runtime mutation"
            )
        rows.append({"task_id": task_id, "result_sha256": sha256_bytes(canonical_json(result))})
    return rows


def settled_catalog_drift_common_result(
    result: Any, task_id: str, *, verification: bool,
) -> bool:
    required = {
        "schema_version", "task_id", "outcome", "redacted_summary",
        "evidence_refs", "sensitive_data_included",
        "raw_session_content_included", "runtime_mutation",
    }
    allowed = required | ({"verification_evidence"} if verification else set())
    return (
        isinstance(result, dict)
        and set(result) == allowed
        and result.get("schema_version") == RESULT_SCHEMA
        and result.get("task_id") == task_id
        and result.get("outcome") == "SUCCEEDED"
        and isinstance(result.get("redacted_summary"), str)
        and bool(result["redacted_summary"])
        and isinstance(result.get("evidence_refs"), list)
        and all(isinstance(item, str) for item in result["evidence_refs"])
        and result.get("sensitive_data_included") is False
        and result.get("raw_session_content_included") is False
        and result.get("runtime_mutation") is True
    )


def settled_catalog_drift_record(record: Any) -> bool:
    return (
        isinstance(record, dict)
        and record.get("status") == "SUCCEEDED"
        and record.get("lease") is None
    )


def settled_catalog_drift_manifest_receipt(
    task_id: str, record: dict[str, Any],
) -> bool:
    definition = record.get("definition") or {}
    return (
        task_id == "REMEDIATE-REFRESH-MANIFESTS"
        and settled_catalog_drift_record(record)
        and definition.get("id") == task_id
        and definition.get("handler") == "generate-runtime-governance-manifests"
        and definition.get("kind") == "command"
        and settled_catalog_drift_common_result(
            record.get("result"), task_id, verification=False,
        )
    )


def settled_catalog_drift_current_slice_receipt(
    queue: dict[str, Any], task_id: str, record: dict[str, Any],
) -> bool:
    definition = record.get("definition") or {}
    binding = definition.get("phase_slice_binding") or {}
    result = record.get("result")
    expected_targets = {
        str((Path(queue["project_root"]) / relative).resolve())
        for relative in CURRENT_PACKAGE_TARGETS
    }
    targets = binding.get("target_realpaths")
    verification = result.get("verification_evidence") if isinstance(result, dict) else None
    expected_labels = {
        "zip-sha256", "zip-sidecar-sha256", "installer-sha256",
        "installer-sidecar-sha256", "prompt-sha256", "prompt-sidecar-sha256",
    }
    parsed: dict[str, str] = {}
    if isinstance(verification, list):
        for item in verification:
            if not isinstance(item, str) or ":" not in item:
                return False
            label, digest = item.split(":", 1)
            if label in parsed or label not in expected_labels or not SHA256.fullmatch(digest):
                return False
            parsed[label] = digest
    return (
        task_id.startswith("REMEDIATE-SLICE-")
        and settled_catalog_drift_record(record)
        and definition.get("id") == task_id
        and definition.get("kind") == "finding-remediation-slice"
        and definition.get("action_class") == "A4"
        and binding.get("phase") == "A4"
        and binding.get("user_action_class") == "A2"
        and binding.get("parent_finding_id") == "G15-CURRENT-PACKAGE-FRESHNESS"
        and isinstance(targets, list)
        and len(targets) == len(expected_targets)
        and len(set(targets)) == len(targets)
        and set(targets) == expected_targets
        and settled_catalog_drift_common_result(result, task_id, verification=True)
        and set(parsed) == expected_labels
    )


def settled_catalog_drift_historical_engine_sha256(queue: dict[str, Any]) -> str:
    engines = {
        record["approval"]["engine_sha256"]
        for record in queue["tasks"].values()
        if isinstance(record.get("approval"), dict)
        and record.get("definition", {}).get("action_class") in {"A3", "A4"}
        and isinstance(record["approval"].get("engine_sha256"), str)
        and SHA256.fullmatch(record["approval"]["engine_sha256"])
    }
    if len(engines) != 1:
        raise QueueError("catalog-drift approvals do not bind one historical engine")
    return next(iter(engines))


def validate_marker_bound_historical_terminal_predecessor(
    queue: dict[str, Any], queue_path: Path,
) -> None:
    """Validate a terminal predecessor without consulting its drifted catalog."""
    marker = queue.get("termination")
    if not isinstance(marker, dict):
        raise QueueError("catalog-drift successor predecessor requires a terminal marker")
    profile = HISTORICAL_PREDECESSOR_PROFILE
    terminal = profile["terminal_predecessor"]
    exact_profile = (
        queue.get("queue_id") == profile["queue_id"]
        and queue.get("catalog_sha256") == profile["catalog_sha256"]
        and queue.get("revision") in {profile["revision"], terminal["revision"]}
    )
    if not exact_profile:
        validate_queue_data(
            queue,
            path=queue_path,
            verify_catalog=False,
            _allow_historical_command_pseudosuccess=True,
        )
        if (
            queue.get("state") != "CANCELLED"
            or queue.get("current_stage") != "CLOSEOUT"
            or queue.get("cancel_requested") is not True
            or marker.get("disposition") != "superseded"
        ):
            raise QueueError(
                "catalog-drift successor predecessor is not a superseded terminal Queue"
            )
        validate_termination_marker(
            queue, None, None, queue_path,
            allow_marker_bound_historical=True,
        )
        return
    historical_engine, historical_argv = historical_predecessor_command_argv(
        queue, queue_path,
    )
    historical_results = {
        row["task_id"]: row["result_sha256"]
        for row in marker.get("preserved_successful_result_hashes", [])
        if isinstance(row, dict)
        and set(row) == {"task_id", "result_sha256"}
    }
    validate_queue_data(
        queue,
        path=queue_path,
        verify_catalog=False,
        _approval_engine_sha256=historical_engine,
        _allow_historical_approval_targets=True,
        _catalog_drift_engine_sha256=historical_engine,
        _allow_historical_command_pseudosuccess=True,
        _historical_command_argv=historical_argv,
        _historical_predecessor_result_hashes=historical_results,
    )
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or marker.get("disposition") != "superseded"
    ):
        raise QueueError("catalog-drift successor predecessor is not a superseded terminal Queue")
    # The predecessor's successful receipts are already hash-bound by its
    # terminal marker.  The narrow settled-mutation gate applies to the active
    # nonterminal successor only; it must not reinterpret an older terminal
    # transaction under the successor's newer receipt policy.
    # The marker is the only historical catalog/engine authority in this
    # branch. Its source prefixes and authorization hash remain fully bound.
    validate_termination_marker(
        queue, None, None, queue_path,
        allow_marker_bound_historical=True,
        historical_command_argv=historical_argv,
        historical_predecessor_result_hashes=historical_results,
    )


def historical_predecessor_profile_matches(queue: dict[str, Any]) -> bool:
    profile = HISTORICAL_PREDECESSOR_PROFILE
    return (
        queue.get("queue_id") == profile["queue_id"]
        and queue.get("revision") == profile["revision"]
        and queue.get("catalog_sha256") == profile["catalog_sha256"]
    )
