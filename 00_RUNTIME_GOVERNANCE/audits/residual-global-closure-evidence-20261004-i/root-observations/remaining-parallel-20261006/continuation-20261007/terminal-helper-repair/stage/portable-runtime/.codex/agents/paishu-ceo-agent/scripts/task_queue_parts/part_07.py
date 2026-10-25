

def validate_continuation_marker(
    queue: dict[str, Any], catalog: dict[str, Any], summary: dict[str, Any],
    path: Path | None = None, expected_engine_sha256: str | None = None,
) -> None:
    marker = queue.get("continuation")
    if not isinstance(marker, dict) or set(marker) != CONTINUATION_MARKER_FIELDS:
        raise QueueError("continued queue requires an exact continuation marker")
    if marker.get("schema_version") != CONTINUATION_MARKER_SCHEMA:
        raise QueueError("continuation marker schema mismatch")
    if (
        marker.get("operation") != CONTINUATION_OPERATION
        or marker.get("source_target_mode") != "AUDIT"
        or marker.get("target_mode") != "REMEDIATE"
        or queue.get("target_mode") != "REMEDIATE"
    ):
        raise QueueError("continuation marker mode transition is invalid")
    if marker.get("remediation_authority") is not False:
        raise QueueError("continuation marker cannot grant remediation authority")
    if marker.get("queue_id") != queue.get("queue_id") or marker.get("run_id") != queue.get("run_id"):
        raise QueueError("continuation Queue/Run identity binding is invalid")
    queue_path = Path(_string(
        marker.get("queue_path"), "continuation.queue_path", limit=4096,
    ))
    if (
        not queue_path.is_absolute()
        or os.path.realpath(queue_path) != str(queue_path)
        or (path is not None and queue_path != path)
    ):
        raise QueueError("continuation Queue path binding is invalid")
    source_revision = _int(
        marker.get("source_revision"), "continuation.source_revision", 0, 2**63 - 2,
    )
    continuation_revision = _int(
        marker.get("continuation_revision"),
        "continuation.continuation_revision",
        1,
        2**63 - 1,
    )
    if continuation_revision != source_revision + 1 or queue["revision"] < continuation_revision:
        raise QueueError("continuation revision lineage is invalid")
    source_task_count = _int(
        marker.get("source_task_count"), "continuation.source_task_count", 1, 100000,
    )
    source_event_count = _int(
        marker.get("source_event_count"), "continuation.source_event_count", 1, 1000000,
    )
    source_stage_count = _int(
        marker.get("source_stage_count"), "continuation.source_stage_count", 1, 100,
    )
    parse_time(marker.get("source_updated_at"), "continuation.source_updated_at")
    parse_time(marker.get("continued_at"), "continuation.continued_at")
    for field in (
        "queue_prefix_sha256", "task_prefix_sha256", "event_prefix_sha256",
        "stage_prefix_sha256", "catalog_sha256",
        "capability_registry_sha256", "audit_artifact_set_sha256",
        "finding_snapshot_sha256", "engine_sha256", "authorization_sha256",
        "idempotency_key",
    ):
        if not isinstance(marker.get(field), str) or not SHA256.fullmatch(marker[field]):
            raise QueueError(f"continuation marker hash is invalid: {field}")
    _string(marker.get("audit_id"), "continuation.audit_id", pattern=SLUG)
    source_counts = marker.get("source_counts")
    if not isinstance(source_counts, dict) or set(source_counts) != TASK_STATES:
        raise QueueError("continuation source_counts must cover every task state")
    for state, count in source_counts.items():
        _int(count, f"continuation.source_counts.{state}", 0, 1000000)

    audit_ids = catalog_task_ids(catalog, "AUDIT")
    remediate_ids = catalog_task_ids(catalog, "REMEDIATE")
    expected_fixed = set(audit_ids) | set(remediate_ids)
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if not record["definition"].get("dynamic")
    }
    if fixed_ids != expected_fixed:
        raise QueueError("continued queue fixed task set does not match AUDIT/REMEDIATE union")
    if source_task_count != len(audit_ids):
        raise QueueError("continuation source task count mismatch")
    source_tasks = {task_id: queue["tasks"][task_id] for task_id in audit_ids}
    if sha256_bytes(canonical_json(source_tasks)) != marker["task_prefix_sha256"]:
        raise QueueError("continued queue source task prefix drifted")
    computed_source_counts = {state: 0 for state in sorted(TASK_STATES)}
    for record in source_tasks.values():
        computed_source_counts[record["status"]] += 1
    if computed_source_counts != source_counts:
        raise QueueError("continued queue source task counts drifted")

    events = queue["events"]
    if len(events) <= source_event_count:
        raise QueueError("continued queue is missing its continuation event")
    event_prefix = events[:source_event_count]
    if sha256_bytes(canonical_json(event_prefix)) != marker["event_prefix_sha256"]:
        raise QueueError("continued queue event prefix drifted")
    continuation_events = [event for event in events if event["event"] == CONTINUATION_EVENT]
    if len(continuation_events) != 1 or continuation_events[0] is not events[source_event_count]:
        raise QueueError("continued queue must contain exactly one event at the bound prefix")
    expected_added = len(set(remediate_ids) - set(audit_ids))
    continuation_event = events[source_event_count]
    if (
        continuation_event["seq"] != source_event_count + 1
        or continuation_event["task_id"] is not None
        or continuation_event["timestamp"] != marker["continued_at"]
        or continuation_event["detail"] != continuation_event_detail(marker, expected_added)
    ):
        raise QueueError("continuation event binding is invalid")

    stages = queue["stage_history"]
    if len(stages) <= source_stage_count:
        raise QueueError("continued queue is missing its REMEDIATE stage entry")
    stage_prefix = stages[:source_stage_count]
    if sha256_bytes(canonical_json(stage_prefix)) != marker["stage_prefix_sha256"]:
        raise QueueError("continued queue stage prefix drifted")
    if [entry["stage"] for entry in stage_prefix] != ["STATUS", "AUDIT", "CLOSEOUT"]:
        raise QueueError("continuation source stage path is not a completed AUDIT")
    promoted_names = [entry["stage"] for entry in stages]
    if (
        promoted_names != list(PROMOTED_STAGE_PATH[:len(promoted_names)])
        or promoted_names[-1] != queue["current_stage"]
        or stages[source_stage_count]["stage"] != "REMEDIATE"
        or stages[source_stage_count]["revision"] != continuation_revision
        or stages[source_stage_count]["entered_at"] != marker["continued_at"]
    ):
        raise QueueError("continued queue stage history is invalid")

    if marker["catalog_sha256"] != queue["catalog_sha256"]:
        raise QueueError("continuation catalog binding drifted")
    if marker["capability_registry_sha256"] != capability_registry_sha256(catalog):
        raise QueueError("continuation capability registry binding drifted")
    expected_engine = expected_engine_sha256 or bound_catalog_engine_sha256(
        queue.get("catalog_sha256", "")
    )
    if marker["engine_sha256"] != expected_engine:
        raise QueueError("continuation engine identity drifted")
    lineage = queue.get("audit_lineage") or {}
    if (
        marker["audit_id"] != lineage.get("audit_id")
        or marker["audit_artifact_set_sha256"] != lineage.get("artifact_set_sha256")
        or marker["finding_snapshot_sha256"] != queue.get("finding_snapshot_sha256")
    ):
        raise QueueError("continuation audit lineage binding drifted")
    post_audit = marker.get("post_audit_directory")
    if (
        not isinstance(post_audit, str)
        or not Path(post_audit).is_absolute()
        or os.path.realpath(post_audit) != post_audit
        or not AUDIT_DIR.fullmatch(Path(post_audit).name)
        or queue.get("post_audit_directory") != post_audit
        or post_audit == queue.get("audit_directory")
    ):
        raise QueueError("continuation post-audit binding is invalid")

    source = json.loads(json.dumps(queue))
    source.pop("continuation", None)
    # Pre-binding scope is created only after the AUDIT source has continued
    # into REMEDIATE. It must not be replayed into the immutable AUDIT prefix.
    source.pop("prebinding_finding_scope", None)
    # ``failure_summary`` is derived from post-continuation REMEDIATE state.
    # It never belonged to the completed AUDIT source ledger represented by
    # ``queue_prefix_sha256`` and must not be replayed into that source.
    source.pop("failure_summary", None)
    source["target_mode"] = "AUDIT"
    source["current_stage"] = "CLOSEOUT"
    audit_closeout_status = source_tasks.get("AUDIT-CLOSEOUT", {}).get("status")
    if audit_closeout_status not in {"SUCCEEDED", "MANUAL_CHECK"}:
        raise QueueError("continued AUDIT source closeout is not terminally validated")
    if audit_closeout_status == "MANUAL_CHECK" and any(
        source_counts[status] for status in ("FAILED", "BLOCKED", "CANCELLED")
    ):
        raise QueueError("partial AUDIT continuation cannot conceal failed tasks")
    if source_tasks.get("AUDIT-VALIDATE-ARTIFACTS", {}).get("status") != "SUCCEEDED":
        raise QueueError("continued AUDIT source lacks strict artifact validation")
    source["state"] = "COMPLETE" if audit_closeout_status == "SUCCEEDED" else "PARTIAL"
    source["revision"] = source_revision
    source["post_audit_directory"] = None
    source["post_audit_lineage"] = None
    source["plan_digest"] = None
    source["target_bindings_digest"] = None
    source["phase_slice_bindings"] = []
    source["phase_slice_bindings_digest"] = sha256_bytes(canonical_json([]))
    source["phase_slices_digest"] = None
    source["cancel_requested"] = False
    source["updated_at"] = marker["source_updated_at"]
    source["tasks"] = source_tasks
    source["events"] = event_prefix
    source["stage_history"] = stage_prefix
    source["counts"] = source_counts
    if sha256_bytes(canonical_json(source)) != marker["queue_prefix_sha256"]:
        raise QueueError("continued queue source ledger prefix drifted")


def _reconstruct_legacy_authorized_source(
    queue: dict[str, Any], catalog: dict[str, Any], *,
    authorized_revision: int, authorized_queue_sha256: str,
    legacy_engine_sha256: str, expected_state: str | None = None,
    expected_event_count: int | None = None,
) -> dict[str, Any]:
    """Deterministically recover the exact source before the legacy cancel.

    The former global-cancel implementation changed every non-terminal task to
    ``CANCELLED``, appended one canonical event, refreshed the derived queue
    fields, and appended one accounting ``CLOSEOUT`` stage.  Recovery is
    accepted only when undoing exactly those operations reproduces the
    authorization-bound canonical Queue hash.
    """
    if queue.get("continuation") is not None or queue.get("termination") is not None:
        raise QueueError("legacy cancel recovery source must be a direct unmarked queue")
    _int(authorized_revision, "legacy authorized source revision", 0, 2**63 - 2)
    if _sha_or_none(
        authorized_queue_sha256, "legacy authorized source Queue SHA-256",
    ) is None:
        raise QueueError("legacy authorized source Queue SHA-256 is required")
    if _sha_or_none(legacy_engine_sha256, "legacy engine SHA-256") is None:
        raise QueueError("legacy engine SHA-256 is required")
    if queue.get("revision") != authorized_revision + 1:
        raise QueueError("legacy cancel authorized revision lineage mismatch")
    if expected_state is not None and expected_state not in QUEUE_STATES:
        raise QueueError("legacy authorized source state is invalid")
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if not record["definition"].get("dynamic")
    }
    if fixed_ids != set(catalog_task_ids(catalog, queue["target_mode"])):
        raise QueueError("legacy cancel fixed task set drifted")
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or any(
            record.get("status") not in TERMINAL or record.get("lease") is not None
            for record in queue["tasks"].values()
        )
    ):
        raise QueueError("legacy cancel source is not terminal and lease-free")

    events = queue.get("events") or []
    authorized_event_count = (
        len(events) - 1 if expected_event_count is None else expected_event_count
    )
    _int(authorized_event_count, "legacy authorized event count", 1, 1000000)
    if (
        len(events) != authorized_event_count + 1
        or events[-1].get("seq") != authorized_event_count + 1
        or events[-1].get("event") != "QUEUE_CANCELLED"
        or events[-1].get("task_id") is not None
        or events[-1].get("detail") != "explicit cancellation"
    ):
        raise QueueError("legacy cancel event signature mismatch")

    names = [entry["stage"] for entry in queue["stage_history"]]
    if len(names) < 2 or names[-1] != "CLOSEOUT":
        raise QueueError("legacy cancel stage signature is invalid")
    source_prefix = names[:-1]
    direct = DIRECT_STAGE_PATHS[queue["target_mode"]]
    final_stage = queue["stage_history"][-1]
    if (
        source_prefix != list(direct[:len(source_prefix)])
        or final_stage.get("revision") != queue["revision"]
        or final_stage.get("entered_at") != events[-1].get("timestamp")
        or queue.get("updated_at") != events[-1].get("timestamp")
    ):
        raise QueueError("legacy cancel source stage prefix is invalid")

    source = json.loads(json.dumps(queue))
    source["events"].pop()
    source["stage_history"].pop()
    if not source["events"] or not source["stage_history"]:
        raise QueueError("legacy cancel source prefix is empty")
    source["revision"] = authorized_revision
    source["updated_at"] = source["events"][-1]["timestamp"]
    source["cancel_requested"] = False
    restored = 0
    for record in source["tasks"].values():
        if record.get("lease") is not None:
            raise QueueError("legacy cancel source carries a lease")
        if record["status"] == "CANCELLED":
            record["status"] = "PENDING"
            restored += 1
    if restored == 0:
        raise QueueError("legacy cancel did not change any task status")
    refresh(source)
    if expected_state is not None and source.get("state") != expected_state:
        raise QueueError("legacy authorized source state drifted")
    if sha256_bytes(canonical_json(source)) != authorized_queue_sha256:
        raise QueueError("legacy authorized source Queue pre-hash drifted")
    validate_queue_data(
        source,
        verify_catalog=True,
        _approval_engine_sha256=legacy_engine_sha256,
        _allow_legacy_catalog=(
            source.get("catalog_sha256") in LEGACY_COMPLETE_CATALOGS
        ),
    )
    return source


def _validate_legacy_cancel_stage_shape(
    queue: dict[str, Any], catalog: dict[str, Any], marker: dict[str, Any],
) -> None:
    if (
        marker.get("legacy_cancel_recovery") is not True
        or marker.get("source_revision") != queue.get("revision")
    ):
        raise QueueError("legacy cancel source signature mismatch")
    cancel_event_seq = _int(
        marker.get("cancel_event_seq"), "legacy cancel event sequence", 2, 1000000,
    )
    _reconstruct_legacy_authorized_source(
        queue,
        catalog,
        authorized_revision=_int(
            marker.get("legacy_authorized_source_revision"),
            "legacy authorized source revision",
            0,
            2**63 - 2,
        ),
        authorized_queue_sha256=_sha_or_none(
            marker.get("legacy_authorized_source_queue_sha256"),
            "legacy authorized source Queue SHA-256",
        ) or "",
        legacy_engine_sha256=_sha_or_none(
            marker.get("legacy_engine_sha256"), "legacy engine SHA-256",
        ) or "",
        expected_state=marker.get("legacy_authorized_source_state"),
        expected_event_count=marker.get(
            "legacy_authorized_event_count", cancel_event_seq - 1,
        ),
    )


def _validate_double_expired_hash_map(value: Any, label: str) -> dict[str, str]:
    if not isinstance(value, dict) or not value:
        raise QueueError(f"{label} must be a non-empty target hash map")
    result: dict[str, str] = {}
    for target, digest in value.items():
        target_path = Path(_string(target, f"{label} target", limit=4096))
        if (
            not target_path.is_absolute()
            or os.path.realpath(target_path) != str(target_path)
            or target in result
            or (digest != "missing" and not (isinstance(digest, str) and SHA256.fullmatch(digest)))
        ):
            raise QueueError(f"{label} contains an invalid target binding")
        result[target] = digest
    return result


def validate_double_expired_a3_terminal_evidence(
    evidence: Any, queue: dict[str, Any], marker: dict[str, Any],
    cancelled: dict[str, str],
) -> None:
    if (
        not isinstance(evidence, dict)
        or set(evidence) != DOUBLE_EXPIRED_A3_TERMINATION_EVIDENCE_FIELDS
        or evidence.get("invalid_contract")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
    ):
        raise QueueError("double-expired terminal evidence fields mismatch")
    _string(
        evidence.get("source_validation_error_code"),
        "double-expired source validation error", pattern=ERROR_CODE,
    )
    source_engine = _sha_or_none(
        evidence.get("source_approval_engine_sha256"),
        "double-expired source approval engine",
    )
    recovery_engine = _sha_or_none(
        evidence.get("recovery_engine_sha256"),
        "double-expired recovery engine",
    )
    if (
        source_engine != stored_remediation_approval_engine_sha256(queue)
        or recovery_engine != marker.get("engine_sha256")
    ):
        raise QueueError("double-expired terminal engine lineage drifted")

    claims = evidence.get("expired_a3_claims")
    groups = evidence.get("current_post_state_groups")
    if not isinstance(claims, list) or len(claims) != 2:
        raise QueueError("double-expired terminal requires two claim rows")
    if not isinstance(groups, list) or len(groups) != 2:
        raise QueueError("double-expired terminal requires two post-state groups")
    claim_ids: list[str] = []
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict) or set(claim) != DOUBLE_EXPIRED_A3_CLAIM_FIELDS:
            raise QueueError(f"double-expired claim row {index} is invalid")
        task_id = _string(claim.get("task_id"), "double-expired claim task", pattern=SLUG)
        _string(claim.get("slice_id"), "double-expired claim slice", pattern=SLUG)
        _int(
            claim.get("approval_binding_revision"),
            "double-expired claim approval revision", 0, 2**63 - 2,
        )
        for field in (
            "approval_bundle_sha256", "lease_token_sha256", "lease_claim_sha256",
        ):
            _sha_or_none(claim.get(field), f"double-expired claim {field}")
        parse_time(claim.get("lease_claimed_at"), "double-expired claim start")
        expiry = parse_time(claim.get("lease_expires_at"), "double-expired claim expiry")
        if expiry >= dt.datetime.now(dt.timezone.utc):
            raise QueueError("double-expired terminal claim is not expired")
        _int(
            claim.get("changed_target_count"),
            "double-expired changed target count", 1, 100000,
        )
        record = queue.get("tasks", {}).get(task_id)
        binding = (record or {}).get("definition", {}).get("phase_slice_binding") or {}
        if (
            task_id in claim_ids
            or cancelled.get(task_id) != "RUNNING"
            or not isinstance(record, dict)
            or record.get("status") != "CANCELLED"
            or record.get("lease") is not None
            or record.get("definition", {}).get("action_class") != "A3"
            or binding.get("slice_id") != claim.get("slice_id")
        ):
            raise QueueError("double-expired terminal claim task drifted")
        claim_ids.append(task_id)
    if claim_ids != sorted(claim_ids):
        raise QueueError("double-expired terminal claims are not canonical")

    group_ids: list[str] = []
    for index, group in enumerate(groups):
        if (
            not isinstance(group, dict)
            or set(group) != DOUBLE_EXPIRED_A3_POST_STATE_GROUP_FIELDS
        ):
            raise QueueError(f"double-expired post-state group {index} is invalid")
        task_id = _string(group.get("task_id"), "double-expired post-state task", pattern=SLUG)
        before = _validate_double_expired_hash_map(
            group.get("changed_target_prehashes"),
            "double-expired changed prehashes",
        )
        after = _validate_double_expired_hash_map(
            group.get("current_post_hashes"),
            "double-expired current post-hashes",
        )
        payload = {
            "changed_target_prehashes": before,
            "current_post_hashes": after,
        }
        if (
            task_id in group_ids
            or set(before) != set(after)
            or all(before[target] == after[target] for target in before)
            or group.get("post_state_digest")
            != sha256_bytes(canonical_json(payload))
        ):
            raise QueueError("double-expired post-state group drifted")
        expected_count = next(
            item["changed_target_count"] for item in claims
            if item["task_id"] == task_id
        ) if task_id in claim_ids else None
        if expected_count != len(before):
            raise QueueError("double-expired post-state count drifted")
        group_ids.append(task_id)
    if group_ids != claim_ids:
        raise QueueError("double-expired claim/post-state task set drifted")

    stale = evidence.get("ready_a3_stale_parent")
    if not isinstance(stale, dict) or set(stale) != DOUBLE_EXPIRED_A3_STALE_PARENT_FIELDS:
        raise QueueError("double-expired READY stale-parent evidence is invalid")
    ready_task_id = _string(
        stale.get("task_id"), "double-expired READY task", pattern=SLUG,
    )
    ready_record = queue.get("tasks", {}).get(ready_task_id)
    ready_binding = (ready_record or {}).get("definition", {}).get("phase_slice_binding") or {}
    ready_before = _validate_double_expired_hash_map(
        stale.get("current_pre_hashes"), "double-expired READY prehashes",
    )
    ready_current = _validate_double_expired_hash_map(
        stale.get("current_state_hashes"), "double-expired READY current state",
    )
    target_parent = Path(_string(
        stale.get("target_parent_directory"),
        "double-expired READY target parent", limit=4096,
    ))
    if (
        cancelled.get(ready_task_id) != "READY"
        or not isinstance(ready_record, dict)
        or ready_record.get("status") != "CANCELLED"
        or ready_record.get("lease") is not None
        or ready_record.get("definition", {}).get("action_class") != "A3"
        or ready_binding.get("slice_id") != stale.get("slice_id")
        or ready_before != ready_current
        or set(ready_current.values()) != {"missing"}
        or stale.get("parent_task_id") != "REMEDIATE-PREHASH-CHECK"
        or stale.get("parent_status") != "SUCCEEDED"
        or stale.get("parent_global_prehash_stale") is not True
        or stale.get("post_state_groups_digest")
        != sha256_bytes(canonical_json(groups))
        or stale.get("target_parent_mode") != "0755"
        or not target_parent.is_absolute()
        or os.path.realpath(target_parent) != str(target_parent)
    ):
        raise QueueError("double-expired READY stale-parent binding drifted")
    for field in (
        "approval_bundle_sha256", "approval_queue_sha256",
        "parent_result_sha256", "target_parent_tree_sha256",
    ):
        _sha_or_none(stale.get(field), f"double-expired READY {field}")
    approval_revision = _int(
        stale.get("approval_binding_revision"),
        "double-expired READY approval revision", 0, 2**63 - 2,
    )
    bundle_revision = _int(
        stale.get("approval_queue_revision"),
        "double-expired READY bundle revision", 0, 2**63 - 2,
    )
    ready_approval = ready_record.get("approval")
    parent_record = queue.get("tasks", {}).get("REMEDIATE-PREHASH-CHECK")
    if (
        approval_revision != bundle_revision
        or bundle_revision >= marker.get("source_revision", 0)
        or not isinstance(ready_approval, dict)
        or ready_approval.get("binding_revision") != approval_revision
        or ready_approval.get("plan_authorization_bundle_sha256")
        != stale.get("approval_bundle_sha256")
        or not isinstance(parent_record, dict)
        or parent_record.get("status") != "SUCCEEDED"
        or not isinstance(parent_record.get("result"), dict)
        or stale.get("parent_result_sha256")
        != sha256_bytes(canonical_json(parent_record["result"]))
    ):
        raise QueueError("double-expired READY approval/parent lineage drifted")

    waiting = evidence.get("waiting_a4_boundary")
    if not isinstance(waiting, dict) or set(waiting) != DOUBLE_EXPIRED_A4_BOUNDARY_FIELDS:
        raise QueueError("double-expired A4 boundary evidence is invalid")
    waiting_task_id = _string(
        waiting.get("task_id"), "double-expired A4 task", pattern=SLUG,
    )
    waiting_record = queue.get("tasks", {}).get(waiting_task_id)
    waiting_binding = (waiting_record or {}).get("definition", {}).get("phase_slice_binding") or {}
    waiting_before = _validate_double_expired_hash_map(
        waiting.get("current_pre_hashes"), "double-expired A4 prehashes",
    )
    waiting_current = _validate_double_expired_hash_map(
        waiting.get("current_state_hashes"), "double-expired A4 current state",
    )
    if (
        waiting.get("status") != "WAITING_APPROVAL"
        or cancelled.get(waiting_task_id) != "WAITING_APPROVAL"
        or not isinstance(waiting_record, dict)
        or waiting_record.get("status") != "CANCELLED"
        or waiting_record.get("lease") is not None
        or waiting_record.get("approval") is not None
        or waiting_record.get("definition", {}).get("action_class") != "A4"
        or waiting_binding.get("slice_id") != waiting.get("slice_id")
        or waiting_before != waiting_current
    ):
        raise QueueError("double-expired A4 boundary drifted")

    result_count = _int(
        evidence.get("successful_result_count"),
        "double-expired successful result count", 1, 100000,
    )
    result_digest = _sha_or_none(
        evidence.get("successful_result_set_digest"),
        "double-expired successful result set digest",
    )
    preserved = marker.get("preserved_successful_result_hashes")
    if (
        not isinstance(preserved, list)
        or result_count != len(preserved)
        or result_digest != sha256_bytes(canonical_json(preserved))
        or marker.get("source_counts", {}).get("RUNNING") != 2
        or marker.get("source_counts", {}).get("READY") != 1
        or marker.get("source_counts", {}).get("WAITING_APPROVAL") != 1
    ):
        raise QueueError("double-expired successful-result or source-count binding drifted")


def validate_termination_marker(
    queue: dict[str, Any], catalog: dict[str, Any] | None,
    summary: dict[str, Any] | None, path: Path | None = None,
    *, allow_marker_bound_historical: bool = False,
    allow_historical_engine_identity: bool = False,
    historical_command_argv: dict[str, list[str]] | None = None,
    historical_predecessor_result_hashes: dict[str, str] | None = None,
) -> None:
    marker = queue.get("termination")
    if not has_exact_termination_marker_fields(marker):
        raise QueueError("terminated queue requires an exact queue-termination-v1 marker")
    if marker.get("schema_version") != TERMINATION_SCHEMA or marker.get("operation") != "terminate-queue":
        raise QueueError("termination marker schema or operation mismatch")
    if marker.get("disposition") not in {"cancelled", "superseded"}:
        raise QueueError("termination disposition is invalid")
    _string(marker.get("reason_code"), "termination reason_code", pattern=SLUG)
    if marker.get("queue_id") != queue.get("queue_id") or marker.get("run_id") != queue.get("run_id"):
        raise QueueError("termination Queue/Run binding mismatch")
    queue_path = Path(_string(marker.get("queue_path"), "termination.queue_path", limit=4096))
    if (
        not queue_path.is_absolute()
        or os.path.realpath(queue_path) != str(queue_path)
        or (path is not None and queue_path != path)
    ):
        raise QueueError("termination Queue path binding mismatch")
    source_revision = _int(marker.get("source_revision"), "termination.source_revision", 0, 2**63 - 2)
    termination_revision = _int(marker.get("termination_revision"), "termination.termination_revision", 1, 2**63 - 1)
    if termination_revision != source_revision + 1 or queue.get("revision") != termination_revision:
        raise QueueError("termination revision lineage mismatch")
    parse_time(marker.get("source_updated_at"), "termination.source_updated_at")
    parse_time(marker.get("created_at"), "termination.created_at")
    if marker.get("source_state") not in QUEUE_STATES or marker.get("source_current_stage") not in STAGES:
        raise QueueError("termination source state or stage is invalid")
    _bool(marker.get("source_cancel_requested"), "termination.source_cancel_requested")
    source_task_count = _int(marker.get("source_task_count"), "termination.source_task_count", 1, 100000)
    source_event_count = _int(marker.get("source_event_count"), "termination.source_event_count", 1, 1000000)
    source_stage_count = _int(marker.get("source_stage_count"), "termination.source_stage_count", 1, 100)
    if source_task_count != len(queue["tasks"]):
        raise QueueError("termination source task count mismatch")
    for field in (
        "source_queue_pre_sha256", "source_event_prefix_sha256",
        "source_stage_prefix_sha256", "catalog_sha256",
        "capability_registry_sha256", "engine_sha256", "authorization_sha256",
        "approval_evidence_sha256",
    ):
        _sha_or_none(marker.get(field), f"termination.{field}")
    for field in (
        "audit_artifact_set_sha256", "finding_snapshot_sha256", "plan_digest",
        "target_bindings_digest", "phase_slice_bindings_digest",
        "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
    ):
        _sha_or_none(marker.get(field), f"termination.{field}")
    if marker.get("audit_id") is not None:
        _string(marker.get("audit_id"), "termination.audit_id", pattern=SLUG)
    if marker.get("catalog_sha256") != queue.get("catalog_sha256"):
        raise QueueError("termination catalog binding drifted")
    if allow_marker_bound_historical:
        if catalog is not None or summary is not None:
            raise QueueError("historical termination validation must not use a live catalog")
    else:
        if catalog is None or summary is None:
            raise QueueError("termination validation requires a catalog")
        if marker.get("capability_registry_sha256") != capability_registry_sha256(catalog):
            raise QueueError("termination registry binding drifted")
        expected_engine = bound_catalog_engine_sha256(queue.get("catalog_sha256", ""))
        double_evidence = marker.get("double_expired_a3_terminal_evidence")
        double_engine_bound = (
            marker.get("invalid_termination_contract")
            == DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
            and isinstance(double_evidence, dict)
            and double_evidence.get("source_approval_engine_sha256")
            == expected_engine
            and double_evidence.get("recovery_engine_sha256")
            == marker.get("engine_sha256")
        )
        if (
            marker.get("engine_sha256") != expected_engine
            and not has_verified_legacy_invalid_a3_termination(queue)
            and not double_engine_bound
            and not allow_historical_engine_identity
        ):
            raise QueueError("termination engine identity drifted")
    for field, binding in _queue_audit_bindings(queue).items():
        if marker.get(field) != binding:
            raise QueueError(f"termination audit/plan binding drifted: {field}")
    if (
        marker.get("verification_completed") is not False
        or marker.get("closeout_completed") is not False
        or marker.get("successor_required") is not True
    ):
        raise QueueError("termination cannot claim VERIFY/CLOSEOUT success")
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or any(record.get("status") not in TERMINAL or record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise QueueError("terminated queue is not terminal and lease-free")

    source_counts = marker.get("source_counts")
    if not isinstance(source_counts, dict) or set(source_counts) != TASK_STATES:
        raise QueueError("termination source_counts must cover every task state")
    for state, count in source_counts.items():
        _int(count, f"termination.source_counts.{state}", 0, 1000000)
    cancelled = marker.get("cancelled_task_statuses")
    if not isinstance(cancelled, dict):
        raise QueueError("termination cancelled_task_statuses must be an object")
    for task_id, old_status in cancelled.items():
        if task_id not in queue["tasks"] or old_status not in (TASK_STATES - TERMINAL):
            raise QueueError("termination cancelled task binding is invalid")
        if queue["tasks"][task_id]["status"] != "CANCELLED":
            raise QueueError("termination cancelled task no longer has CANCELLED status")

    events = queue["events"]
    if len(events) != source_event_count + 1:
        raise QueueError("terminated queue must append exactly one event")
    event_prefix = events[:source_event_count]
    if sha256_bytes(canonical_json(event_prefix)) != marker["source_event_prefix_sha256"]:
        raise QueueError("termination event prefix drifted")
    event = events[source_event_count]
    expected_event = "QUEUE_CANCELLED" if marker["disposition"] == "cancelled" else SUPERSEDE_EVENT
    if (
        event.get("seq") != source_event_count + 1
        or event.get("event") != expected_event
        or event.get("task_id") is not None
        or event.get("timestamp") != marker["created_at"]
        or event.get("detail") != termination_event_detail(marker)
    ):
        raise QueueError("termination event binding is invalid")
    if sum(item.get("event") == SUPERSEDE_EVENT for item in events) > 1:
        raise QueueError("supersede event replay is forbidden")

    stages = queue["stage_history"]
    if len(stages) < source_stage_count:
        raise QueueError("termination stage prefix is truncated")
    stage_prefix = stages[:source_stage_count]
    if sha256_bytes(canonical_json(stage_prefix)) != marker["source_stage_prefix_sha256"]:
        raise QueueError("termination stage prefix drifted")
    if marker["source_current_stage"] == "CLOSEOUT":
        if len(stages) != source_stage_count:
            raise QueueError("termination appended a duplicate CLOSEOUT stage")
    else:
        if (
            len(stages) != source_stage_count + 1
            or stages[-1] != {
                "stage": "CLOSEOUT",
                "entered_at": marker["created_at"],
                "revision": termination_revision,
            }
        ):
            raise QueueError("termination CLOSEOUT accounting stage is invalid")

    invalid_contract = marker.get("invalid_termination_contract")
    invalid_fields = (
        "invalid_termination_task_id", "invalid_termination_lease_expires_at",
        "invalid_termination_lease_token_sha256",
        "invalid_termination_validation_error_code",
    )
    if invalid_contract is None:
        if (
            any(marker.get(field) is not None for field in invalid_fields)
            or marker.get("double_expired_a3_terminal_evidence") is not None
        ):
            raise QueueError("standard termination carries invalid-ledger evidence")
    elif invalid_contract == INVALID_LEASE_SUPERSEDE_CONTRACT:
        if (
            marker.get("disposition") != "superseded"
            or marker.get("reason_code") != INVALID_LEASE_SUPERSEDE_REASON
            or marker.get("invalid_termination_task_id") not in cancelled
            or cancelled[marker["invalid_termination_task_id"]] != "RUNNING"
            or marker.get("double_expired_a3_terminal_evidence") is not None
        ):
            raise QueueError("invalid-ledger termination contract is invalid")
        parse_time(marker.get("invalid_termination_lease_expires_at"), "invalid termination lease expiry")
        if parse_time(marker["invalid_termination_lease_expires_at"], "invalid termination lease expiry") >= dt.datetime.now(dt.timezone.utc):
            raise QueueError("invalid-ledger termination lease is not expired")
        _sha_or_none(marker.get("invalid_termination_lease_token_sha256"), "invalid termination lease token hash")
        _string(marker.get("invalid_termination_validation_error_code"), "invalid termination validation error", pattern=ERROR_CODE)
    elif invalid_contract == DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT:
        if (
            marker.get("disposition") != "superseded"
            or marker.get("reason_code")
            != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_REASON
            or any(marker.get(field) is not None for field in invalid_fields)
            or marker.get("legacy_cancel_recovery") is not False
            or any(marker.get(field) is not None for field in (
                "cancel_revision", "cancel_event_seq",
                "legacy_authorized_source_revision",
                "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
            ))
        ):
            raise QueueError("double-expired terminal marker boundary is invalid")
        validate_double_expired_a3_terminal_evidence(
            marker.get("double_expired_a3_terminal_evidence"),
            queue, marker, cancelled,
        )
    else:
        raise QueueError("invalid-ledger termination contract is unknown")

    source = json.loads(json.dumps(queue))
    source.pop("termination", None)
    source["revision"] = source_revision
    source["updated_at"] = marker["source_updated_at"]
    source["state"] = marker["source_state"]
    source["current_stage"] = marker["source_current_stage"]
    source["counts"] = source_counts
    source["cancel_requested"] = marker["source_cancel_requested"]
    source["events"] = event_prefix
    source["stage_history"] = stage_prefix
    for task_id, old_status in cancelled.items():
        source["tasks"][task_id]["status"] = old_status
    if invalid_contract is None and sha256_bytes(canonical_json(source)) != marker["source_queue_pre_sha256"]:
        raise QueueError("termination source Queue pre-hash drifted")

    legacy = marker.get("legacy_cancel_recovery") is True
    preserved = _validate_successful_result_hashes(
        marker.get("preserved_successful_result_hashes"), source, legacy=legacy,
    )
    if legacy:
        if allow_marker_bound_historical:
            raise QueueError("historical legacy termination requires its bound catalog")
        cancel_revision = _int(marker.get("cancel_revision"), "termination.cancel_revision", 1, 2**63 - 1)
        cancel_event_seq = _int(marker.get("cancel_event_seq"), "termination.cancel_event_seq", 1, 1000000)
        authorized_revision = _int(
            marker.get("legacy_authorized_source_revision"),
            "termination.legacy_authorized_source_revision", 0, 2**63 - 2,
        )
        if (
            marker["disposition"] != "superseded"
            or cancel_revision != source_revision
            or authorized_revision + 1 != cancel_revision
            or cancel_event_seq != source_event_count
            or marker.get("source_cancel_requested") is not True
            or marker.get("legacy_authorized_source_queue_sha256") is None
            or marker.get("legacy_engine_sha256") is None
        ):
            raise QueueError("legacy cancel recovery lineage is invalid")
        validate_queue_data(
            source,
            verify_catalog=True,
            path=queue_path,
            _legacy_cancel_marker=marker,
            # The recovered source was authorized by the retired engine, while
            # the outer termination marker is emitted by this candidate.  Keep
            # those two engine identities distinct during source replay.
            _approval_engine_sha256=marker.get("legacy_engine_sha256"),
        )
    elif invalid_contract is None:
        if any(marker.get(field) is not None for field in (
            "cancel_revision", "cancel_event_seq", "legacy_authorized_source_revision",
            "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
        )):
            raise QueueError("non-legacy termination carries legacy recovery fields")
        if allow_marker_bound_historical:
            historical_engine = marker.get("engine_sha256")
            validate_queue_data(
                source, path=queue_path, verify_catalog=False,
                _approval_engine_sha256=historical_engine,
                _allow_historical_approval_targets=True,
                _catalog_drift_engine_sha256=historical_engine,
                _allow_historical_command_pseudosuccess=True,
                _historical_command_argv=historical_command_argv,
                _historical_predecessor_result_hashes=(
                    historical_predecessor_result_hashes
                ),
            )
        else:
            validate_queue_termination_source(source, queue_path, verify_catalog=True)
        if preserved != successful_result_hashes(source):
            raise QueueError("termination successful-result preservation drifted")
