

def snapshot_fresh_memory_roots(portable_root: Path, live_root: Path) -> dict[str, Any]:
    portable_entries = memory_inventory(portable_root, "portable")
    live_entries = memory_inventory(live_root, "live")
    evidence = {
        "schema_version": FRESH_MEMORY_INVENTORY_SCHEMA,
        "source": "direct-root-inventory",
        "portable_entries": portable_entries,
        "live_entries": live_entries,
    }
    return {
        "portable_digest": "sha256:" + sha256_bytes(canonical_json(portable_entries)),
        "live_digest": "sha256:" + sha256_bytes(canonical_json(live_entries)),
        "difference_count": inventory_difference_count(portable_entries, live_entries),
        "inventory_evidence": evidence,
    }


def current_fresh_memory_snapshot(queue: dict[str, Any]) -> dict[str, Any]:
    project = Path(queue["project_root"])
    portable = (project / "portable-runtime/.codex/memories").resolve(strict=True)
    codex_home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    live = (codex_home / "memories").resolve(strict=True)
    first = snapshot_fresh_memory_roots(portable, live)
    second = snapshot_fresh_memory_roots(portable, live)
    if first != second:
        raise QueueError("durable-memory inventory changed during settlement scan")
    return first


def validate_current_settlement_snapshot(
    queue: dict[str, Any], settlement: dict[str, Any], outcome: str,
) -> None:
    if settlement.get("schema_version") in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}:
        validate_current_profile_live_binding(queue, settlement)
        return
    try:
        current = current_fresh_memory_snapshot(queue)
    except (QueueError, OSError):
        if (
            settlement.get("settlement_status") == "evidence_incomplete"
            and outcome in {"FAILED", "MANUAL_CHECK"}
        ):
            return
        raise
    if settlement.get("after") != current:
        raise QueueError("fresh memory settlement does not match current direct inventory")


def validate_memory_inventory_entries(value: Any, label: str) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise QueueError(f"{label} must be an array")
    previous = ""
    for index, row in enumerate(value):
        if not isinstance(row, dict) or set(row) != FRESH_MEMORY_INVENTORY_ENTRY_FIELDS:
            raise QueueError(f"{label}[{index}] fields mismatch")
        for field in ("path_sha256", "content_sha256"):
            digest = row.get(field)
            if not isinstance(digest, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None:
                raise QueueError(f"{label}[{index}].{field} is invalid")
        if row["path_sha256"] <= previous:
            raise QueueError(f"{label} must have unique sorted path fingerprints")
        previous = row["path_sha256"]
        _int(row.get("mode"), f"{label}[{index}].mode", 0, 0o7777)
        _int(row.get("size"), f"{label}[{index}].size", 0, 2**63 - 1)
    return value


def validate_inventory_evidence(value: Any, label: str) -> dict[str, Any]:
    fields = {"schema_version", "source", "portable_entries", "live_entries"}
    if not isinstance(value, dict) or set(value) != fields:
        raise QueueError(f"{label}.inventory_evidence fields mismatch")
    if (
        value.get("schema_version") != FRESH_MEMORY_INVENTORY_SCHEMA
        or value.get("source") != "direct-root-inventory"
    ):
        raise QueueError(f"{label}.inventory_evidence authority mismatch")
    validate_memory_inventory_entries(value.get("portable_entries"), f"{label}.portable_entries")
    validate_memory_inventory_entries(value.get("live_entries"), f"{label}.live_entries")
    return value


def validate_fresh_memory_snapshot(
    value: Any, label: str, *, require_inventory_evidence: bool = False,
) -> dict[str, Any]:
    if not isinstance(value, dict) or not FRESH_MEMORY_SNAPSHOT_FIELDS.issubset(value):
        raise QueueError(f"{label} memory snapshot fields mismatch")
    allowed = FRESH_MEMORY_SNAPSHOT_FIELDS | {"inventory_evidence"}
    if not set(value).issubset(allowed):
        raise QueueError(f"{label} memory snapshot fields mismatch")
    digests = []
    for field in ("portable_digest", "live_digest"):
        digest = value.get(field)
        if digest != "unavailable" and (
            not isinstance(digest, str)
            or re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None
        ):
            raise QueueError(f"{label}.{field} is not a SHA-256 or unavailable")
        digests.append(digest)
    difference_count = value.get("difference_count")
    if "unavailable" in digests:
        if difference_count is not None:
            raise QueueError(f"{label}.difference_count must be null when a digest is unavailable")
        if value.get("inventory_evidence") is not None:
            raise QueueError(f"{label}.inventory_evidence must be absent when unavailable")
    else:
        _int(difference_count, f"{label}.difference_count", 0, 100000000)
        evidence = value.get("inventory_evidence")
        if require_inventory_evidence and evidence is None:
            raise QueueError(f"{label} requires direct current inventory evidence")
        if evidence is not None:
            validated = validate_inventory_evidence(evidence, label)
            portable_entries = validated["portable_entries"]
            live_entries = validated["live_entries"]
            expected_portable = "sha256:" + sha256_bytes(canonical_json(portable_entries))
            expected_live = "sha256:" + sha256_bytes(canonical_json(live_entries))
            expected_count = inventory_difference_count(portable_entries, live_entries)
            if (
                value["portable_digest"] != expected_portable
                or value["live_digest"] != expected_live
                or value["difference_count"] != expected_count
            ):
                raise QueueError(f"{label} does not match its direct current inventory evidence")
    return value


def validate_fresh_memory_settlement(value: Any, outcome: str) -> dict[str, Any]:
    if isinstance(value,dict) and value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V7:
        return validate_v7_profile_settlement(value,outcome)
    if isinstance(value,dict) and value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V6:
        return validate_v6_profile_settlement(value,outcome)
    if isinstance(value,dict) and value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V5:
        return validate_v5_profile_settlement(value,outcome)
    if isinstance(value,dict) and value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:
        return validate_selected_profile_settlement(value,outcome)
    if isinstance(value, dict) and value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V3:
        return validate_current_profile_settlement(value, outcome)
    if not isinstance(value, dict) or set(value) != FRESH_MEMORY_SETTLEMENT_FIELDS:
        raise QueueError("fresh memory settlement fields mismatch")
    schema_version = value.get("schema_version")
    if schema_version not in {
        FRESH_MEMORY_SETTLEMENT_SCHEMA, FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,
    }:
        raise QueueError("fresh memory settlement schema mismatch")
    _bool(value.get("agent_runtime_mutation"), "agent_runtime_mutation")
    _bool(value.get("host_side_effect_observed"), "host_side_effect_observed")
    _bool(value.get("successor_required"), "successor_required")
    _bool(
        value.get("durable_memory_union_authorized"),
        "durable_memory_union_authorized",
    )
    if value["agent_runtime_mutation"] is not False:
        raise QueueError("fresh memory settlement is A1 and cannot mutate Runtime memory")
    if value["durable_memory_union_authorized"] is not False:
        raise QueueError("fresh memory settlement cannot authorize durable-memory union")
    require_inventory = schema_version == FRESH_MEMORY_SETTLEMENT_SCHEMA_V2
    before = validate_fresh_memory_snapshot(
        value.get("before"), "before", require_inventory_evidence=require_inventory,
    )
    after = validate_fresh_memory_snapshot(
        value.get("after"), "after", require_inventory_evidence=require_inventory,
    )
    refs = _str_list(
        value.get("audit_evidence_refs"), "audit_evidence_refs", nonempty=True,
    )
    if len(refs) < 2:
        raise QueueError("fresh memory settlement needs independent before/after audit evidence")
    incomplete = any(
        snapshot[field] == "unavailable"
        for snapshot in (before, after)
        for field in ("portable_digest", "live_digest")
    )
    expected_host_side_effect = not incomplete and any(
        before[field] != after[field]
        for field in ("portable_digest", "live_digest", "difference_count")
    )
    if value["host_side_effect_observed"] is not expected_host_side_effect:
        raise QueueError(
            "host_side_effect_observed does not match the before/after memory evidence"
        )
    if (
        not incomplete
        and before["portable_digest"] == after["portable_digest"]
        and before["live_digest"] == after["live_digest"]
        and before["difference_count"] != after["difference_count"]
    ):
        raise QueueError("unchanged memory root digests cannot change difference_count")
    drift = (
        not incomplete
        and (
            after["portable_digest"] != after["live_digest"]
            or after["difference_count"] != 0
        )
    )
    expected_status = "evidence_incomplete" if incomplete else "drift" if drift else "parity"
    if value.get("settlement_status") != expected_status:
        raise QueueError("fresh memory settlement status does not match its bound evidence")
    if expected_status == "parity":
        if outcome != "SUCCEEDED" or value["successor_required"] is not False:
            raise QueueError("only proven post-discovery memory parity may succeed")
    elif outcome not in {"FAILED", "MANUAL_CHECK"} or value["successor_required"] is not True:
        raise QueueError("memory drift or incomplete evidence requires a fresh successor")
    return value


def exact14_absolute_targets(queue: dict[str, Any]) -> list[str]:
    project = Path(queue["project_root"])
    return sorted(str(project / relative) for relative in MANIFEST_EXACT14_RELATIVE_TARGETS)


def exact14_poststate_digest(queue: dict[str, Any]) -> str:
    rows = []
    for target in exact14_absolute_targets(queue):
        path = Path(target)
        if path.is_symlink() or not path.is_file():
            raise QueueError("delegated exact14 poststate target is unavailable")
        rows.append({
            "path": target,
            "sha256": sha256_file(path),
            "mode": stat.S_IMODE(path.stat().st_mode),
        })
    return sha256_bytes(canonical_json(rows))


def exact14_receipt_stdout_digest(receipt: dict[str, Any]) -> str:
    emitted = (json.dumps(receipt, sort_keys=True) + "\n").encode("utf-8")
    return sha256_bytes(emitted)


def validate_delegated_fixed_task_prerequisite(
    value: Any, queue: dict[str, Any], task_id: str, record: dict[str, Any],
    *, _terminal_v8_argv_context=None,
) -> dict[str, Any]:
    binding = record.get("definition", {}).get("phase_slice_binding")
    if not isinstance(binding, dict):
        raise QueueError("delegated prerequisite requires a phase-slice binding")
    if not isinstance(value, dict) or set(value) != DELEGATED_FIXED_TASK_PREREQUISITE_FIELDS:
        raise QueueError("delegated prerequisite fields mismatch")
    if (
        value.get("schema_version") != DELEGATED_FIXED_TASK_PREREQUISITE_SCHEMA
        or value.get("fixed_task_id") != DELEGATED_EXACT14_TASK_ID
        or value.get("fixed_handler") != DELEGATED_EXACT14_HANDLER
        or value.get("queue_id") != queue.get("queue_id")
        or value.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
        or value.get("artifact_set_sha256")
        != (queue.get("audit_lineage") or {}).get("artifact_set_sha256")
        or value.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
        or value.get("plan_digest") != queue.get("plan_digest")
        or value.get("target_bindings_digest") != queue.get("target_bindings_digest")
        or value.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest")
        or value.get("runtime_mutation") is not False
        or value.get("mutation_authority") is not False
    ):
        raise QueueError("delegated prerequisite authority binding drift")
    fixed = queue.get("tasks", {}).get(DELEGATED_EXACT14_TASK_ID)
    if (
        not isinstance(fixed, dict)
        or fixed.get("definition", {}).get("id") != DELEGATED_EXACT14_TASK_ID
        or fixed.get("definition", {}).get("kind") != "command"
        or fixed.get("definition", {}).get("handler") != DELEGATED_EXACT14_HANDLER
    ):
        raise QueueError("delegated prerequisite fixed task substitution")
    targets = binding.get("target_realpaths")
    if (
        not isinstance(targets, list)
        or sorted(targets) != exact14_absolute_targets(queue)
        or value.get("target_set_digest") != sha256_bytes(canonical_json(targets))
    ):
        raise QueueError("delegated prerequisite exact14 target set drift")
    _str_list(value.get("preflight_evidence"), "delegated preflight_evidence", nonempty=True)
    finding_closed = value.get("finding_closed")
    if finding_closed is False:
        if value.get("settlement_receipt_sha256") is not None or value.get("poststate_digest") is not None:
            raise QueueError("delegated prerequisite closes evidence before fixed task")
        if fixed.get("status") == "SUCCEEDED":
            raise QueueError("delegated prerequisite missed fixed task settlement")
    elif finding_closed is True:
        if (
            fixed.get("status") != "SUCCEEDED"
            or fixed.get("definition", {}).get("handler") != DELEGATED_EXACT14_HANDLER
            or not isinstance(value.get("settlement_receipt_sha256"), str)
            or not SHA256.fullmatch(value["settlement_receipt_sha256"])
            or (fixed.get("command_evidence") or {}).get("stdout_sha256")
            != value.get("settlement_receipt_sha256")
            or (not _validate_terminal_v8_historical_control(queue, _terminal_v8_argv_context)
                and value.get("poststate_digest") != exact14_poststate_digest(queue))
            or not isinstance(value.get("poststate_digest"), str)
            or not SHA256.fullmatch(value["poststate_digest"])
        ):
            raise QueueError("delegated prerequisite final settlement drift")
    else:
        raise QueueError("delegated prerequisite finding_closed must be boolean")
    return value


def settle_delegated_fixed_task_prerequisites(
    queue: dict[str, Any], receipt: dict[str, Any],
) -> None:
    receipt_sha256 = exact14_receipt_stdout_digest(receipt)
    poststate_digest = exact14_poststate_digest(queue)
    settled = 0
    for task_id, record in queue.get("tasks", {}).items():
        result = record.get("result")
        delegated = (
            result.get("delegated_fixed_task_prerequisite")
            if isinstance(result, dict) else None
        )
        if not isinstance(delegated, dict) or delegated.get("fixed_task_id") != DELEGATED_EXACT14_TASK_ID:
            continue
        if delegated.get("finding_closed") is not False:
            raise QueueError("delegated prerequisite duplicate settlement")
        delegated["finding_closed"] = True
        delegated["settlement_receipt_sha256"] = receipt_sha256
        delegated["poststate_digest"] = poststate_digest
        settled += 1
        append_event(queue, "DELEGATED_FIXED_TASK_SETTLED", task_id, f"fixed_task={DELEGATED_EXACT14_TASK_ID}")
    if settled != 1:
        raise QueueError("exact14 must settle exactly one delegated prerequisite")


def _current_exact_six(queue: dict[str, Any]) -> list[str]:
    return [
        str((Path(queue["project_root"]) / relative).resolve())
        for relative in CURRENT_PACKAGE_TARGETS
    ]


def _delegated_current_build_records(queue: dict[str, Any]) -> list[tuple[str, dict[str, Any], dict[str, Any]]]:
    rows = []
    for task_id, record in queue.get("tasks", {}).items():
        result = record.get("result")
        delegated = (
            result.get("delegated_current_build_prerequisite")
            if isinstance(result, dict) else None
        )
        if isinstance(delegated, dict):
            rows.append((task_id, record, delegated))
    return rows


def validate_current_build_settlement_receipt(
    value: Any, queue: dict[str, Any], record: dict[str, Any],
    *, _terminal_v8_argv_context=None,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != CURRENT_BUILD_SETTLEMENT_RECEIPT_FIELDS:
        raise QueueError("Current build settlement receipt fields mismatch")
    definition = record.get("definition") or {}
    approval = record.get("approval") or {}
    targets = _current_exact_six(queue)
    prehashes = value.get("current_pre_hashes")
    posthashes = value.get("current_post_hashes")
    if (
        value.get("schema_version") != CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA
        or value.get("task_id") != "VERIFY-BUILD-CURRENT-PACKAGE"
        or value.get("mutation_authority") is not False
        or definition.get("id") != "VERIFY-BUILD-CURRENT-PACKAGE"
        or definition.get("kind") != "queue-operation"
        or definition.get("action_class") != "A4"
        or definition.get("handler") is not None
        or definition.get("exact_project_targets") != CURRENT_PACKAGE_TARGETS
        or value.get("target_realpaths") != targets
        or approval.get("target_realpaths") != targets
        or not isinstance(prehashes, dict)
        or prehashes != approval.get("current_pre_hashes")
        or set(prehashes) != set(targets)
        or not isinstance(posthashes, dict)
        or set(posthashes) != set(targets)
    ):
        raise QueueError("Current build settlement receipt binding drift")
    for target in targets:
        pre = prehashes[target]
        post = posthashes[target]
        if (
            not isinstance(pre, str)
            or (pre != "missing" and not SHA256.fullmatch(pre))
            or not isinstance(post, str)
            or not SHA256.fullmatch(post)
            or (not _validate_terminal_v8_historical_control(queue, _terminal_v8_argv_context)
                and (not Path(target).is_file() or Path(target).is_symlink()
                     or sha256_file(Path(target)) != post))
        ):
            raise QueueError("Current build settlement posthash drift")
    if all(prehashes[target] == posthashes[target] for target in targets):
        raise QueueError("Current build settlement reports no replacement")
    return value


def validate_delegated_current_build_prerequisite(
    value: Any, queue: dict[str, Any], task_id: str, record: dict[str, Any],
    *, _terminal_v8_argv_context=None,
) -> dict[str, Any]:
    binding = record.get("definition", {}).get("phase_slice_binding")
    if not isinstance(binding, dict):
        raise QueueError("delegated Current build requires a phase-slice binding")
    if not isinstance(value, dict) or set(value) != DELEGATED_CURRENT_BUILD_PREREQUISITE_FIELDS:
        raise QueueError("delegated Current build fields mismatch")
    targets = _current_exact_six(queue)
    fixed = queue.get("tasks", {}).get("VERIFY-BUILD-CURRENT-PACKAGE")
    if (
        value.get("schema_version") != DELEGATED_CURRENT_BUILD_PREREQUISITE_SCHEMA
        or value.get("fixed_task_id") != "VERIFY-BUILD-CURRENT-PACKAGE"
        or value.get("queue_id") != queue.get("queue_id")
        or value.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
        or value.get("artifact_set_sha256") != (queue.get("audit_lineage") or {}).get("artifact_set_sha256")
        or value.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
        or value.get("plan_digest") != queue.get("plan_digest")
        or value.get("target_bindings_digest") != queue.get("target_bindings_digest")
        or value.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest")
        or value.get("runtime_mutation") is not False
        or value.get("mutation_authority") is not False
        or binding.get("parent_finding_id") != "G15-CURRENT-PACKAGE-FRESHNESS"
        or binding.get("phase") != "A4"
        or binding.get("user_action_class") != "A2"
        or binding.get("target_realpaths") != targets
        or set(binding.get("current_pre_hashes") or {}) != set(targets)
        or value.get("target_set_digest") != sha256_bytes(canonical_json(targets))
        or value.get("current_pre_hashes_digest") != sha256_bytes(canonical_json(binding["current_pre_hashes"]))
        or not isinstance(fixed, dict)
        or fixed.get("definition", {}).get("id") != "VERIFY-BUILD-CURRENT-PACKAGE"
        or fixed.get("definition", {}).get("depends_on") != ["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
    ):
        raise QueueError("delegated Current build authority binding drift")
    _str_list(value.get("preflight_evidence"), "delegated Current build preflight", nonempty=True)
    if value.get("finding_closed") is False:
        if (
            value.get("settlement_state") != "deferred"
            or value.get("settlement_receipt_sha256") is not None
            or value.get("poststate_digest") is not None
            or fixed.get("status") == "SUCCEEDED"
        ):
            raise QueueError("delegated Current build deferred state drift")
    elif value.get("finding_closed") is True:
        receipt = (fixed.get("result") or {}).get("current_build_settlement_receipt")
        if (
            value.get("settlement_state") != "settled"
            or fixed.get("status") != "SUCCEEDED"
            or (fixed.get("result") or {}).get("outcome") != "SUCCEEDED"
            or (fixed.get("result") or {}).get("runtime_mutation") is not True
            or not isinstance(value.get("settlement_receipt_sha256"), str)
            or value.get("settlement_receipt_sha256") != sha256_bytes(canonical_json(receipt))
            or value.get("poststate_digest") != sha256_bytes(canonical_json((receipt or {}).get("current_post_hashes")))
        ):
            raise QueueError("delegated Current build final settlement drift")
        validate_current_build_settlement_receipt(receipt, queue, fixed, _terminal_v8_argv_context=_terminal_v8_argv_context)
    else:
        raise QueueError("delegated Current build finding_closed must be boolean")
    return value


def settle_delegated_current_build_prerequisites(queue: dict[str, Any]) -> None:
    rows = _delegated_current_build_records(queue)
    if not rows:
        return
    if len(rows) != 1:
        raise QueueError("Current build must settle exactly one delegated G15 slice")
    task_id, record, delegated = rows[0]
    fixed = queue.get("tasks", {}).get("VERIFY-BUILD-CURRENT-PACKAGE") or {}
    receipt = (fixed.get("result") or {}).get("current_build_settlement_receipt")
    if (
        record.get("status") != "SUCCEEDED"
        or delegated.get("finding_closed") is not False
        or fixed.get("status") != "SUCCEEDED"
        or (fixed.get("result") or {}).get("outcome") != "SUCCEEDED"
        or (fixed.get("result") or {}).get("runtime_mutation") is not True
    ):
        raise QueueError("Current build cannot settle an incomplete delegated G15 slice")
    validate_current_build_settlement_receipt(receipt, queue, fixed)
    delegated["finding_closed"] = True
    delegated["settlement_state"] = "settled"
    delegated["settlement_receipt_sha256"] = sha256_bytes(canonical_json(receipt))
    delegated["poststate_digest"] = sha256_bytes(canonical_json(receipt["current_post_hashes"]))
    append_event(queue, "DELEGATED_CURRENT_BUILD_SETTLED", task_id, "fixed_task=VERIFY-BUILD-CURRENT-PACKAGE")


def validate_result(
    value: Any, task_id: str, record: dict[str, Any], queue: dict[str, Any] | None = None,
    *, _terminal_v8_argv_context=None,
) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("schema_version") != RESULT_SCHEMA or value.get("task_id") != task_id:
        raise QueueError("task result schema or task_id mismatch")
    required = {"schema_version", "task_id", "outcome", "redacted_summary", "evidence_refs", "sensitive_data_included", "raw_session_content_included", "runtime_mutation"}
    binding = remediation_binding(record["definition"])
    allowed = required | ({"verification_evidence", "delegated_fixed_task_prerequisite", "delegated_current_build_prerequisite"} if isinstance(binding, dict) else set())
    if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
        allowed.add("current_build_settlement_receipt")
        allowed.add("healthy_current_acceptance")
    if isinstance(binding, dict) and binding.get("resource_bindings"):
        allowed.add("resource_postconditions")
    if record["definition"].get("action_class") == "A3":
        allowed.add("a3_no_overwrite_post_hash_receipt")
        allowed.add("legacy_a3_no_overwrite_reclaim")
    if task_id == "REMEDIATE-TARGET-BINDINGS":
        allowed.add("finding_bindings")
    if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE"):
        allowed.add("iteration_route")
    if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF"):
        allowed.add("handoff_mode")
    if task_id == "VERIFY-POST-FRESH-MEMORY-SETTLEMENT":
        required.add("memory_settlement")
        allowed.add("memory_settlement")
    if not required.issubset(value) or not set(value).issubset(allowed):
        raise QueueError(f"task result fields mismatch: required {sorted(required)}; allowed {sorted(allowed)}")
    outcome = value.get("outcome")
    allowed_outcomes = {"SUCCEEDED", "FAILED", "MANUAL_CHECK"}
    if record["definition"].get("required") is False:
        allowed_outcomes.add("SKIPPED")
    if outcome not in allowed_outcomes:
        raise QueueError("task result outcome is invalid")
    _string(value.get("redacted_summary"), "redacted_summary")
    _str_list(value.get("evidence_refs"), "evidence_refs", nonempty=True)
    if value.get("sensitive_data_included") is not False or value.get("raw_session_content_included") is not False:
        raise QueueError("task result must exclude sensitive and raw session content")
    _bool(value.get("runtime_mutation"), "runtime_mutation")
    if value["runtime_mutation"] and record["definition"]["action_class"] == "A1":
        raise QueueError("A1 task cannot report a Runtime mutation")
    delegated = value.get("delegated_fixed_task_prerequisite")
    delegated_current = value.get("delegated_current_build_prerequisite")
    if delegated is not None and delegated_current is not None:
        raise QueueError("Finding slice cannot mix delegated prerequisite types")
    if delegated is not None:
        if queue is None:
            raise QueueError("delegated prerequisite requires the bound Queue")
        validate_delegated_fixed_task_prerequisite(delegated, queue, task_id, record, _terminal_v8_argv_context=_terminal_v8_argv_context)
        if outcome != "SUCCEEDED" or value.get("runtime_mutation") is not False:
            raise QueueError("delegated prerequisite cannot claim remediation mutation")
    elif delegated_current is not None:
        if queue is None:
            raise QueueError("delegated Current build requires the bound Queue")
        validate_delegated_current_build_prerequisite(
            delegated_current, queue, task_id, record,
            _terminal_v8_argv_context=_terminal_v8_argv_context,
        )
        if outcome != "SUCCEEDED" or value.get("runtime_mutation") is not False:
            raise QueueError("delegated Current build cannot claim early mutation")
    elif isinstance(binding, dict) and outcome == "SUCCEEDED":
        _str_list(value.get("verification_evidence"), "verification_evidence", nonempty=True)
        if value["runtime_mutation"] is not True:
            raise QueueError("successful Finding remediation must report the scoped Runtime mutation")
        if binding.get("resource_bindings"):
            validate_resource_postconditions(
                binding["resource_bindings"], value.get("resource_postconditions"),
            )
    if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE") and outcome == "SUCCEEDED":
        if value.get("iteration_route") not in {"extend-existing", "new-skill", "knowledge-only", "automation-only", "evolve-agent", "reject"}:
            raise QueueError("closeout iteration route is invalid")
    if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF") and outcome == "SUCCEEDED":
        if value.get("handoff_mode") not in {"SKILL_FACTORY", "EVOLVE_AGENT"}:
            raise QueueError("qualified candidate handoff must target an independent foreground mode")
    if task_id == "VERIFY-POST-FRESH-MEMORY-SETTLEMENT":
        if value["runtime_mutation"] is not False:
            raise QueueError("fresh memory settlement cannot report a Runtime mutation")
        validate_fresh_memory_settlement(value.get("memory_settlement"), outcome)
    if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
        receipt = value.get("current_build_settlement_receipt")
        acceptance = value.get("healthy_current_acceptance")
        has_delegated = bool(_delegated_current_build_records(queue or {}))
        if outcome == "SUCCEEDED" and has_delegated:
            if value.get("runtime_mutation") is not True or acceptance is not None:
                raise QueueError("successful Current build must report its exact-six mutation")
            validate_current_build_settlement_receipt(receipt, queue, record, _terminal_v8_argv_context=_terminal_v8_argv_context)
        elif outcome == "SUCCEEDED" and acceptance is not None:
            if value.get("runtime_mutation") is not False or receipt is not None:
                raise QueueError("healthy Current acceptance cannot report a build mutation")
            validate_healthy_current_acceptance_receipt(
                acceptance, queue or {}, record,
            )
        elif receipt is not None or acceptance is not None:
            raise QueueError("Current build receipt is allowed only for delegated successful build")
    return value


def manual_check_lineage_sha256(queue: dict[str, Any]) -> str:
    """Bind the narrow supplement to the current audit and remediation lineage."""
    return sha256_bytes(canonical_json({
        "audit_lineage": queue.get("audit_lineage"),
        "post_audit_lineage": queue.get("post_audit_lineage"),
        "finding_snapshot_sha256": queue.get("finding_snapshot_sha256"),
        "post_finding_snapshot_sha256": queue.get("post_finding_snapshot_sha256"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slices_digest": queue.get("phase_slices_digest"),
    }))


def manual_check_memory_roots(queue: dict[str, Any]) -> tuple[Path, Path]:
    project = Path(queue["project_root"]).resolve()
    portable = (project / "portable-runtime/.codex/memories").resolve()
    codex_home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    live = (codex_home / "memories").resolve()
    return portable, live


def _manual_check_hash_or_missing(value: Any, label: str) -> str:
    if value == "missing":
        return value
    return _sha_or_none(value, label) or ""


def _manual_check_optional_int(value: Any, label: str) -> int | None:
    if value is None:
        return None
    return _int(value, label, 0, 2**63 - 1)


def _read_bound_json_with_sha(path: Path, label: str) -> tuple[Any, str]:
    """Read one regular, canonical JSON evidence file without following links."""
    if not path.is_absolute():
        raise QueueError(f"{label} path must be absolute")
    try:
        if path.resolve(strict=True) != path:
            raise QueueError(f"{label} path must be canonical")
        before = os.lstat(path)
    except (FileNotFoundError, OSError) as exc:
        raise QueueError(f"{label} is unavailable") from exc
    if not stat.S_ISREG(before.st_mode):
        raise QueueError(f"{label} must be a regular non-symlink file")
    flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise QueueError(f"{label} cannot be opened safely") from exc
    try:
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode) or (opened.st_dev, opened.st_ino) != (
            before.st_dev, before.st_ino,
        ):
            raise QueueError(f"{label} identity changed before read")
        chunks: list[bytes] = []
        while True:
            block = os.read(descriptor, 1024 * 1024)
            if not block:
                break
            chunks.append(block)
        after = os.fstat(descriptor)
        current = os.lstat(path)
        stable = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        if (
            path.resolve(strict=True) != path
            or any(getattr(opened, field) != getattr(after, field) for field in stable)
            or any(getattr(after, field) != getattr(current, field) for field in stable)
            or not stat.S_ISREG(current.st_mode)
        ):
            raise QueueError(f"{label} changed while it was being read")
    except OSError as exc:
        raise QueueError(f"{label} changed or became unavailable") from exc
    finally:
        os.close(descriptor)
    payload = b"".join(chunks)
    try:
        value = strict_json_text(payload.decode("utf-8"), str(path))
    except UnicodeDecodeError as exc:
        raise QueueError(f"{label} is not valid UTF-8 JSON") from exc
    return value, sha256_bytes(payload)


def validate_manual_check_source(queue: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Allow only the known terminal pair to use this narrow A1 receipt path."""
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("state") != "PARTIAL"
        or queue.get("current_stage") != "CLOSEOUT"
    ):
        raise QueueError("manual-check supplement requires a terminal partial REMEDIATE Queue")
    if any(record.get("lease") is not None for record in queue["tasks"].values()):
        raise QueueError("manual-check supplement requires a lease-free Queue")
    if queue.get("manual_check_supplements") not in (None, []):
        raise QueueError("manual-check supplement source must not already carry a receipt")
    registry = queue["tasks"].get(MANUAL_CHECK_REGISTRY_TASK)
    settlement = queue["tasks"].get(MANUAL_CHECK_SETTLEMENT_TASK)
    if not isinstance(registry, dict) or not isinstance(settlement, dict):
        raise QueueError("manual-check supplement task pair is missing")
    if (
        registry["definition"].get("kind") != "agent-inspection"
        or registry["definition"].get("action_class") != "A1"
        or settlement["definition"].get("action_class") != "A1"
    ):
        raise QueueError("manual-check supplement task definitions are out of scope")
    for task_id, record in (
        (MANUAL_CHECK_REGISTRY_TASK, registry),
        (MANUAL_CHECK_SETTLEMENT_TASK, settlement),
    ):
        if (
            record.get("status") != "MANUAL_CHECK"
            or record.get("attempts") != record["definition"].get("max_attempts")
            or record.get("attempts") != 1
            or record.get("lease") is not None
            or not isinstance(record.get("result"), dict)
        ):
            raise QueueError(f"manual-check supplement source task is not terminal: {task_id}")
        validate_result(record["result"], task_id, record)
    settlement_result = settlement["result"]
    if (
        settlement_result.get("outcome") != "MANUAL_CHECK"
        or settlement_result.get("memory_settlement", {}).get("schema_version")
        != FRESH_MEMORY_SETTLEMENT_SCHEMA_V2
    ):
        raise QueueError("manual-check supplement requires a v2 memory-drift result")
    return registry, settlement


def manual_check_readonly_approval_engine_context(queue: dict[str, Any]) -> str:
    """Return the sole historical engine admitted for a read-only source check.

    This is deliberately narrower than ``load_queue``: it admits only the
    all-terminal pre-receipt MANUAL_CHECK shape and is not a claim, retry, or
    remediation mutation path.
    """
    validate_manual_check_source(queue)
    historical_engine = stored_remediation_approval_engine_sha256(queue)
    if historical_engine is None:
        raise QueueError("manual-check source has no frozen approval engine identity")
    return historical_engine


def validate_queue_for_readonly_cli(path: Path) -> dict[str, Any]:
    """Validate ordinary Queues strictly, with one terminal historical exception.

    A Queue whose approval engine predates this engine remains invalid for every
    mutable entrypoint.  The CLI validator may inspect the exact frozen
    MANUAL_CHECK source shape so an operator can establish whether the narrow
    receipt-only command is still eligible.
    """
    # CLI callers may supply a relative path.  Make it absolute without
    # resolving symlinks so read_json retains the canonical non-symlink guard.
    path = path.absolute()
    queue = read_json(path)
    try:
        return validate_queue_data(queue, path=path)
    except QueueError as exc:
        if "successful command has nonzero exit code" in str(exc):
            raise QueueError(
                "Queue contains a recorded nonzero pseudo-success",
                error_class="validation",
                error_code="QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS",
            ) from exc
        if str(exc) != "REMEDIATE approval engine identity drifted":
            raise
    historical_engine = manual_check_readonly_approval_engine_context(queue)
    return validate_queue_data(
        queue,
        path=path,
        _approval_engine_sha256=historical_engine,
        _allow_historical_approval_targets=True,
    )


def validate_manual_check_registry_discovery(value: Any, queue: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != MANUAL_CHECK_REGISTRY_FIELDS:
        raise QueueError("manual-check registry evidence fields mismatch")
    if (
        value.get("agent_name") != MANUAL_CHECK_FDE_AGENT
        or value.get("primary_owner") != MANUAL_CHECK_FDE_OWNER
        or value.get("explicit_only") is not True
        or value.get("callable_status") != MANUAL_CHECK_CALLABLE_STATUS
        or value.get("portable_live_toml_parity") is not True
        or value.get("root_host_registry_exposed") is not True
    ):
        raise QueueError("manual-check registry evidence authority mismatch")
    for field in (
        "portable_toml_sha256", "live_toml_sha256", "fresh_session_evidence_sha256",
    ):
        _sha_or_none(value.get(field), f"manual-check registry {field}")
    project = Path(queue["project_root"]).resolve()
    portable = project / "portable-runtime/.codex/agents/paishu-fde-agent.toml"
    codex_home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    live = codex_home / "agents/paishu-fde-agent.toml"
    for label, path, expected in (
        ("portable", portable, value["portable_toml_sha256"]),
        ("live", live, value["live_toml_sha256"]),
    ):
        if path.is_symlink() or not path.is_file() or sha256_file(path) != expected:
            raise QueueError(f"manual-check FDE {label} TOML hash drifted")
        try:
            definition = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            raise QueueError(f"manual-check FDE {label} TOML is invalid") from exc
        instructions = definition.get("developer_instructions")
        if (
            definition.get("name") != MANUAL_CHECK_FDE_AGENT
            or definition.get("sandbox_mode") != "read-only"
            or not isinstance(instructions, str)
            or "explicit-only" not in instructions
            or MANUAL_CHECK_FDE_OWNER not in instructions
        ):
            raise QueueError(f"manual-check FDE {label} TOML contract drifted")
    if value["portable_toml_sha256"] != value["live_toml_sha256"]:
        raise QueueError("manual-check FDE TOML parity hash drifted")
    return value


def validate_manual_check_authority_boundary(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != MANUAL_CHECK_AUTHORITY_BOUNDARY_FIELDS:
        raise QueueError("manual-check authority boundary fields mismatch")
    for field in sorted(MANUAL_CHECK_AUTHORITY_BOUNDARY_FIELDS):
        if _bool(value.get(field), f"manual-check authority boundary {field}") is not False:
            raise QueueError(f"manual-check supplement cannot authorize {field}")
    return value


def _manual_check_inventory_rows(snapshot: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]], set[str]]:
    evidence = snapshot.get("inventory_evidence")
    validate_inventory_evidence(evidence, "manual-check current snapshot")
    portable = {row["path_sha256"]: row for row in evidence["portable_entries"]}
    live = {row["path_sha256"]: row for row in evidence["live_entries"]}
    differences = {
        fingerprint for fingerprint in set(portable) | set(live)
        if portable.get(fingerprint) != live.get(fingerprint)
    }
    return portable, live, differences


def validate_manual_check_memory_settlement(value: Any, queue: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != MANUAL_CHECK_MEMORY_FIELDS:
        raise QueueError("manual-check memory settlement fields mismatch")
    portable_root, live_root = manual_check_memory_roots(queue)
    if value.get("portable_root") != str(portable_root) or value.get("live_root") != str(live_root):
        raise QueueError("manual-check memory roots drifted")
    for field in ("portable_digest", "live_digest"):
        digest = value.get(field)
        if not isinstance(digest, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None:
            raise QueueError(f"manual-check {field} is invalid")
    difference_count = _int(value.get("difference_count"), "manual-check difference_count", 0, 100000000)
    classifications = value.get("classifications")
    if not isinstance(classifications, list) or len(classifications) != 6 or difference_count != 6:
        raise QueueError("manual-check supplement is bound to exactly six classified differences")
    union_plan_sha = _sha_or_none(
        value.get("union_first_plan_sha256"), "manual-check union-first plan SHA-256",
    )
    if union_plan_sha is None:
        raise QueueError("manual-check union-first plan SHA-256 is required")
    current = current_fresh_memory_snapshot(queue)
    if any(current[field] != value[field] for field in (
        "portable_digest", "live_digest", "difference_count",
    )):
        raise QueueError("manual-check memory settlement drifted before Queue write")
    portable, live, differences = _manual_check_inventory_rows(current)
    if len(differences) != 6:
        raise QueueError("manual-check supplement current inventory is not the frozen six-difference set")
    seen: set[str] = set()
    for index, row in enumerate(classifications):
        if not isinstance(row, dict) or set(row) != MANUAL_CHECK_CLASSIFICATION_FIELDS:
            raise QueueError(f"manual-check classification fields mismatch: {index}")
        fingerprint = row.get("relative_path_sha256")
        if not isinstance(fingerprint, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", fingerprint) is None:
            raise QueueError(f"manual-check classification fingerprint is invalid: {index}")
        if fingerprint in seen or fingerprint not in differences:
            raise QueueError("manual-check classifications must cover each current difference once")
        seen.add(fingerprint)
        for side, inventory in (("portable", portable), ("live", live)):
            entry = inventory.get(fingerprint)
            expected_hash = "missing" if entry is None else entry["content_sha256"][7:]
            expected_mode = None if entry is None else entry["mode"]
            expected_size = None if entry is None else entry["size"]
            actual_hash = _manual_check_hash_or_missing(
                row.get(f"{side}_pre_sha256"),
                f"manual-check classification {index} {side} pre-hash",
            )
            actual_mode = _manual_check_optional_int(
                row.get(f"{side}_mode"),
                f"manual-check classification {index} {side} mode",
            )
            actual_size = _manual_check_optional_int(
                row.get(f"{side}_size"),
                f"manual-check classification {index} {side} size",
            )
            if (actual_hash, actual_mode, actual_size) != (
                expected_hash, expected_mode, expected_size,
            ):
                raise QueueError("manual-check classification pre-state drifted")
        if row.get("classification") not in MANUAL_CHECK_CLASSIFICATIONS:
            raise QueueError("manual-check classification decision is invalid")
    if seen != differences:
        raise QueueError("manual-check classifications do not exhaust the frozen differences")
    return value
