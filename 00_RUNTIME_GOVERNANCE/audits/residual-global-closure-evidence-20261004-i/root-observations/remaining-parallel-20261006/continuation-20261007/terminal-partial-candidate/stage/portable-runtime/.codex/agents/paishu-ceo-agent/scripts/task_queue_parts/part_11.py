

def validate_manual_check_union_first_plan(
    path: Path, queue_path: Path, queue: dict[str, Any], source_queue_sha256: str,
    memory_settlement: dict[str, Any],
) -> str:
    project = Path(queue["project_root"]).resolve()
    try:
        relative = path.relative_to(project)
    except ValueError as exc:
        raise QueueError("manual-check union-first plan is outside the bound project") from exc
    if (
        len(relative.parts) != 4
        or relative.parts[:2] != ("00_RUNTIME_GOVERNANCE", "remediation")
        or path.name != f"A1-REGISTRY-MEMORY-SUCCESSOR-PLAN-REV{queue['revision']}.json"
    ):
        raise QueueError("manual-check union-first plan path is not canonical")
    plan, plan_sha = _read_bound_json_with_sha(path, "manual-check union-first plan")
    if plan_sha != memory_settlement["union_first_plan_sha256"]:
        raise QueueError("manual-check union-first plan hash drifted")
    if not isinstance(plan, dict) or plan.get("schema_version") != (
        "paishu-ceo-agent/a1-registry-memory-successor-plan-v1"
    ):
        raise QueueError("manual-check union-first plan schema is invalid")
    if (
        plan.get("route_contract") != "CEO_SCOPE_V1"
        or plan.get("mode") != "REMEDIATE"
        or plan.get("scope") != "GLOBAL_CONTROL_PLANE"
    ):
        raise QueueError("manual-check union-first plan route is invalid")
    for field in (
        "mutation_authority", "direct_queue_mutation", "runtime_memory_mutation",
        "sensitive_data_included", "raw_session_content_included",
    ):
        if plan.get(field) is not False:
            raise QueueError(f"manual-check union-first plan cannot enable {field}")
    binding = plan.get("queue_binding")
    lineage = queue.get("audit_lineage") or {}
    post_lineage = queue.get("post_audit_lineage") or {}
    expected_binding = {
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_revision": queue["revision"],
        "queue_pre_sha256": source_queue_sha256,
        "queue_state": queue["state"],
        "catalog_sha256": queue["catalog_sha256"],
        "audit_id": lineage.get("audit_id"),
        "audit_artifact_set_sha256": lineage.get("artifact_set_sha256"),
        "post_audit_id": post_lineage.get("audit_id"),
        "post_audit_artifact_set_sha256": post_lineage.get("artifact_set_sha256"),
        "plan_digest": queue.get("plan_digest"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slices_digest": queue.get("phase_slices_digest"),
    }
    if not isinstance(binding, dict):
        raise QueueError("manual-check union-first plan Queue binding is invalid")
    for field, expected in expected_binding.items():
        if binding.get(field) != expected:
            raise QueueError(f"manual-check union-first plan Queue binding drifted: {field}")
    task_contract = plan.get("task_contract")
    if not isinstance(task_contract, dict):
        raise QueueError("manual-check union-first plan task contract is invalid")
    registry_contract = task_contract.get(MANUAL_CHECK_REGISTRY_TASK)
    settlement_contract = task_contract.get(MANUAL_CHECK_SETTLEMENT_TASK)
    if (
        not isinstance(registry_contract, dict)
        or not isinstance(settlement_contract, dict)
        or registry_contract.get("before_status") != "MANUAL_CHECK"
        or registry_contract.get("desired_evidence_outcome") != "SUCCEEDED"
        or settlement_contract.get("before_status") != "MANUAL_CHECK"
        or settlement_contract.get("desired_evidence_outcome") != "MANUAL_CHECK"
        or task_contract.get("contract_blocker") is None
    ):
        raise QueueError("manual-check union-first plan task contract drifted")
    snapshot = plan.get("memory_snapshot")
    if not isinstance(snapshot, dict) or any(
        snapshot.get(field) != memory_settlement[field]
        for field in ("portable_root", "live_root", "portable_digest", "live_digest", "difference_count")
    ) or snapshot.get("decision_policy") != "union_first_no_byte_mutation":
        raise QueueError("manual-check union-first plan memory snapshot drifted")
    if (
        not isinstance(plan.get("memory_differences"), list)
        or len(plan["memory_differences"]) != 6
        or plan.get("changed_task_ids") != []
        or not isinstance(plan.get("forbidden_actions_preserved"), list)
        or not plan["forbidden_actions_preserved"]
        or not isinstance(plan.get("next_action"), str)
    ):
        raise QueueError("manual-check union-first plan scope is invalid")
    return plan_sha


def manual_check_registry_result(receipt: dict[str, Any]) -> dict[str, Any]:
    registry = receipt["registry_discovery"]
    return {
        "schema_version": RESULT_SCHEMA,
        "task_id": MANUAL_CHECK_REGISTRY_TASK,
        "outcome": "SUCCEEDED",
        "redacted_summary": (
            "fresh-session FDE registry discovery was recorded through a "
            "hash-bound manual-check supplement"
        ),
        "evidence_refs": [
            f"manual-check-supplement:{receipt['receipt_id']}",
            "fresh-session-evidence-sha256:"
            f"{registry['fresh_session_evidence_sha256']}",
            "portable-live-fde-toml-sha256:"
            f"{registry['portable_toml_sha256']}",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }


def manual_check_supplement_event_detail(receipt: dict[str, Any]) -> str:
    return (
        f"receipt_id={receipt['receipt_id']}; registry=SUCCEEDED; "
        "settlement=MANUAL_CHECK; runtime_memory_mutation=false"
    )


def validate_manual_check_supplements(
    queue: dict[str, Any], queue_path: Path | None,
) -> None:
    supplements = queue.get("manual_check_supplements", [])
    if not isinstance(supplements, list):
        raise QueueError("manual-check supplements must be an append-only array")
    if not supplements:
        registry = queue.get("tasks", {}).get(MANUAL_CHECK_REGISTRY_TASK, {})
        result = registry.get("result") if isinstance(registry, dict) else None
        refs = result.get("evidence_refs", []) if isinstance(result, dict) else []
        if (
            registry.get("status") == "SUCCEEDED"
            and isinstance(refs, list)
            and any(
                isinstance(ref, str) and ref.startswith("manual-check-supplement:")
                for ref in refs
            )
        ):
            raise QueueError("manual-check registry receipt reference has no receipt")
        return
    if len(supplements) != 1:
        raise QueueError("manual-check supplement permits exactly one receipt")
    receipt = supplements[0]
    if not isinstance(receipt, dict) or set(receipt) != MANUAL_CHECK_RECEIPT_FIELDS:
        raise QueueError("manual-check supplement receipt fields mismatch")
    if receipt.get("schema_version") != MANUAL_CHECK_SUPPLEMENT_SCHEMA:
        raise QueueError("manual-check supplement receipt schema mismatch")
    source_input_sha = _sha_or_none(
        receipt.get("supplement_input_sha256"), "manual-check supplement input SHA-256",
    )
    if source_input_sha is None or receipt.get("receipt_id") != (
        f"manual-check-supplement-{source_input_sha[:16]}"
    ):
        raise QueueError("manual-check supplement receipt identity drifted")
    parse_time(receipt.get("recorded_at"), "manual-check supplement recorded_at")
    _int(receipt.get("source_queue_revision"), "manual-check source revision", 0, queue["revision"])
    for field in (
        "source_queue_pre_sha256", "catalog_sha256", "lineage_sha256",
        "union_first_plan_sha256", "previous_registry_result_sha256",
        "settlement_result_sha256",
    ):
        _sha_or_none(receipt.get(field), f"manual-check receipt {field}")
    if (
        receipt.get("queue_id") != queue.get("queue_id")
        or receipt.get("run_id") != queue.get("run_id")
        or receipt.get("catalog_sha256") != queue.get("catalog_sha256")
        or receipt.get("lineage_sha256") != manual_check_lineage_sha256(queue)
    ):
        raise QueueError("manual-check supplement Queue lineage drifted")
    receipt_queue_path = Path(_string(
        receipt.get("queue_path"), "manual-check receipt Queue path", limit=4096,
    ))
    if not receipt_queue_path.is_absolute() or (
        queue_path is not None and receipt_queue_path != queue_path
    ):
        raise QueueError("manual-check supplement Queue path drifted")
    registry, settlement = validate_manual_check_source_after_supplement(queue)
    validate_manual_check_registry_discovery(receipt.get("registry_discovery"), queue)
    validate_manual_check_authority_boundary(receipt.get("authority_boundary"))
    memory = receipt.get("memory_settlement")
    if not isinstance(memory, dict) or set(memory) != MANUAL_CHECK_MEMORY_FIELDS:
        raise QueueError("manual-check receipt memory settlement fields mismatch")
    for field in ("portable_digest", "live_digest"):
        digest = memory.get(field)
        if not isinstance(digest, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None:
            raise QueueError(f"manual-check receipt {field} is invalid")
    if _int(memory.get("difference_count"), "manual-check receipt difference_count", 0, 100000000) != 6:
        raise QueueError("manual-check receipt difference count drifted")
    classifications = memory.get("classifications")
    if not isinstance(classifications, list) or len(classifications) != 6:
        raise QueueError("manual-check receipt classifications drifted")
    seen: set[str] = set()
    for index, row in enumerate(classifications):
        if not isinstance(row, dict) or set(row) != MANUAL_CHECK_CLASSIFICATION_FIELDS:
            raise QueueError(f"manual-check receipt classification fields mismatch: {index}")
        fingerprint = row.get("relative_path_sha256")
        if (
            not isinstance(fingerprint, str)
            or re.fullmatch(r"sha256:[0-9a-f]{64}", fingerprint) is None
            or fingerprint in seen
        ):
            raise QueueError("manual-check receipt classification fingerprint drifted")
        seen.add(fingerprint)
        for side in ("portable", "live"):
            _manual_check_hash_or_missing(
                row.get(f"{side}_pre_sha256"),
                f"manual-check receipt classification {index} {side} pre-hash",
            )
            _manual_check_optional_int(
                row.get(f"{side}_mode"),
                f"manual-check receipt classification {index} {side} mode",
            )
            _manual_check_optional_int(
                row.get(f"{side}_size"),
                f"manual-check receipt classification {index} {side} size",
            )
        if row.get("classification") not in MANUAL_CHECK_CLASSIFICATIONS:
            raise QueueError("manual-check receipt classification decision drifted")
    if memory.get("union_first_plan_sha256") != receipt.get("union_first_plan_sha256"):
        raise QueueError("manual-check receipt union-first plan binding drifted")
    previous = receipt.get("previous_registry_result")
    if not isinstance(previous, dict) or sha256_bytes(canonical_json(previous)) != receipt.get(
        "previous_registry_result_sha256"
    ):
        raise QueueError("manual-check receipt previous registry result hash drifted")
    previous_record = dict(registry)
    previous_record["status"] = "MANUAL_CHECK"
    validate_result(previous, MANUAL_CHECK_REGISTRY_TASK, previous_record)
    if previous.get("outcome") != "MANUAL_CHECK":
        raise QueueError("manual-check receipt previous registry result must be manual")
    if sha256_bytes(canonical_json(settlement["result"])) != receipt.get("settlement_result_sha256"):
        raise QueueError("manual-check settlement result was changed")
    if registry.get("result") != manual_check_registry_result(receipt):
        raise QueueError("manual-check registry result is not receipt-derived")
    events = [entry for entry in queue["events"] if entry["event"] == MANUAL_CHECK_SUPPLEMENT_EVENT]
    if (
        len(events) != 1
        or events[0].get("task_id") != MANUAL_CHECK_REGISTRY_TASK
        or events[0].get("detail") != manual_check_supplement_event_detail(receipt)
    ):
        raise QueueError("manual-check supplement event binding drifted")


def validate_manual_check_source_after_supplement(
    queue: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate the post-receipt state without treating it as a generic retry."""
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("state") != "PARTIAL"
        or queue.get("current_stage") != "CLOSEOUT"
        or any(record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise QueueError("manual-check supplement post-state is out of scope")
    registry = queue["tasks"].get(MANUAL_CHECK_REGISTRY_TASK)
    settlement = queue["tasks"].get(MANUAL_CHECK_SETTLEMENT_TASK)
    if not isinstance(registry, dict) or not isinstance(settlement, dict):
        raise QueueError("manual-check supplement task pair is missing")
    if (
        registry["definition"].get("kind") != "agent-inspection"
        or registry["definition"].get("action_class") != "A1"
        or registry.get("status") != "SUCCEEDED"
        or registry.get("attempts") != registry["definition"].get("max_attempts")
        or registry.get("attempts") != 1
        or registry.get("lease") is not None
        or not isinstance(registry.get("result"), dict)
    ):
        raise QueueError("manual-check registry post-state is invalid")
    if (
        settlement["definition"].get("action_class") != "A1"
        or settlement.get("status") != "MANUAL_CHECK"
        or settlement.get("attempts") != settlement["definition"].get("max_attempts")
        or settlement.get("attempts") != 1
        or settlement.get("lease") is not None
        or not isinstance(settlement.get("result"), dict)
    ):
        raise QueueError("manual-check settlement post-state is invalid")
    validate_result(registry["result"], MANUAL_CHECK_REGISTRY_TASK, registry)
    validate_result(settlement["result"], MANUAL_CHECK_SETTLEMENT_TASK, settlement)
    if settlement["result"].get("outcome") != "MANUAL_CHECK":
        raise QueueError("manual-check settlement post-state must remain manual")
    return registry, settlement


def record_manual_check_supplement(
    path: Path, supplement_path: Path, union_first_plan: Path,
    revision: int, expected_queue_sha256: str,
) -> dict[str, Any]:
    """Record one hash-bound A1 receipt without mutating memory, Live, or Current."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    supplement, supplement_sha = read_private_json_with_sha(supplement_path)
    if (
        not isinstance(supplement, dict)
        or set(supplement) != MANUAL_CHECK_SUPPLEMENT_INPUT_FIELDS
        or supplement.get("schema_version") != MANUAL_CHECK_SUPPLEMENT_INPUT_SCHEMA
    ):
        raise QueueError("manual-check supplement input fields or schema mismatch")
    if not union_first_plan.is_absolute():
        raise QueueError("manual-check union-first plan path must be absolute")
    try:
        if union_first_plan.resolve(strict=True) != union_first_plan:
            raise QueueError("manual-check union-first plan path must be canonical")
    except (FileNotFoundError, OSError) as exc:
        raise QueueError("manual-check union-first plan is unavailable") from exc

    def operation(queue: dict[str, Any]) -> None:
        registry, settlement = validate_manual_check_source(queue)
        if queue.get("manual_check_supplements") not in (None, []):
            raise QueueError("manual-check supplement is already recorded")
        binding = supplement.get("queue_binding")
        if not isinstance(binding, dict) or set(binding) != MANUAL_CHECK_QUEUE_BINDING_FIELDS:
            raise QueueError("manual-check supplement Queue binding fields mismatch")
        expected_binding = {
            "queue_id": queue["queue_id"],
            "run_id": queue["run_id"],
            "queue_path": str(path),
            "queue_revision": queue["revision"],
            "queue_pre_sha256": expected_queue_sha256,
            "catalog_sha256": queue["catalog_sha256"],
            "plan_digest": queue.get("plan_digest"),
            "lineage_sha256": manual_check_lineage_sha256(queue),
        }
        if binding != expected_binding:
            raise QueueError("manual-check supplement Queue binding drifted")
        registry_evidence = validate_manual_check_registry_discovery(
            supplement.get("registry_discovery"), queue,
        )
        authority_boundary = validate_manual_check_authority_boundary(
            supplement.get("authority_boundary"),
        )
        memory_settlement = validate_manual_check_memory_settlement(
            supplement.get("memory_settlement"), queue,
        )
        validate_manual_check_union_first_plan(
            union_first_plan, path, queue, expected_queue_sha256, memory_settlement,
        )
        before_statuses = {
            task_id: record["status"] for task_id, record in queue["tasks"].items()
        }
        receipt = {
            "schema_version": MANUAL_CHECK_SUPPLEMENT_SCHEMA,
            "receipt_id": f"manual-check-supplement-{supplement_sha[:16]}",
            "recorded_at": now(),
            "source_queue_revision": queue["revision"],
            "source_queue_pre_sha256": expected_queue_sha256,
            "queue_path": str(path),
            "queue_id": queue["queue_id"],
            "run_id": queue["run_id"],
            "catalog_sha256": queue["catalog_sha256"],
            "lineage_sha256": manual_check_lineage_sha256(queue),
            "plan_digest": queue.get("plan_digest"),
            "supplement_input_sha256": supplement_sha,
            "union_first_plan_sha256": memory_settlement["union_first_plan_sha256"],
            "registry_discovery": registry_evidence,
            "memory_settlement": memory_settlement,
            "authority_boundary": authority_boundary,
            "previous_registry_result": registry["result"],
            "previous_registry_result_sha256": sha256_bytes(canonical_json(registry["result"])),
            "settlement_result_sha256": sha256_bytes(canonical_json(settlement["result"])),
        }
        registry["status"] = "SUCCEEDED"
        registry["result"] = manual_check_registry_result(receipt)
        queue["manual_check_supplements"] = [receipt]
        simulated = json.loads(json.dumps(queue))
        refresh(simulated)
        changed = {
            task_id for task_id, record in simulated["tasks"].items()
            if record["status"] != before_statuses[task_id]
        }
        if changed != {MANUAL_CHECK_REGISTRY_TASK}:
            raise QueueError("manual-check supplement would change an out-of-scope task")
        append_event(
            queue, MANUAL_CHECK_SUPPLEMENT_EVENT, MANUAL_CHECK_REGISTRY_TASK,
            manual_check_supplement_event_detail(receipt),
        )

    return mutate(
        path,
        revision,
        operation,
        expected_queue_sha256=expected_queue_sha256,
        allow_frozen_manual_check_approval_engine=True,
    )[0]


def complete_task(path: Path, task_id: str, result_path: Path, revision: int) -> dict[str, Any]:
    result = read_json(result_path.resolve())
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "RUNNING":
            raise QueueError(f"task is not RUNNING: {task_id}")
        if record["definition"]["kind"] == "command":
            raise QueueError("command tasks can be completed only by execute")
        if task_id == "REMEDIATE-INGEST-FINDINGS":
            raise QueueError("finding ingestion can be completed only by enqueue-findings")
        validated = validate_result(result, task_id, record, queue)
        if validated["outcome"] == "SUCCEEDED":
            if "legacy_a3_no_overwrite_reclaim" in validated:
                raise QueueError("legacy A3 no-overwrite reclaim record is engine-generated only")
            reclaim = legacy_a3_no_overwrite_reclaim_record(
                queue, task_id, record, path,
            )
            if reclaim is not None:
                if "a3_no_overwrite_post_hash_receipt" in validated:
                    raise QueueError("legacy A3 no-overwrite reclaim cannot mix receipt paths")
                validated["legacy_a3_no_overwrite_reclaim"] = reclaim
                validate_legacy_a3_no_overwrite_reclaim(
                    queue, task_id, record, validated, path,
                    require_active_lease=True,
                )
            else:
                validate_a3_no_overwrite_post_hash_receipt(
                    queue, task_id, record, validated, path,
                    require_active_lease=True,
                )
        if task_id == "VERIFY-POST-FRESH-MEMORY-SETTLEMENT":
            if (
                validated["memory_settlement"].get("schema_version")
                not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V2, FRESH_MEMORY_SETTLEMENT_SCHEMA_V3, FRESH_MEMORY_SETTLEMENT_SCHEMA_V4, FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}
            ):
                raise QueueError(
                    "new fresh memory settlement completion requires schema v2 or explicit v3"
                )
            validate_current_settlement_snapshot(
                queue, validated["memory_settlement"], validated["outcome"],
            )
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE" and validated["outcome"] == "SUCCEEDED":
            settlement = (queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"].get("result") or {}).get("memory_settlement")
            if isinstance(settlement, dict) and settlement.get("schema_version") in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}:
                validate_current_profile_zip(queue, settlement)
        if task_id == "REMEDIATE-TARGET-BINDINGS" and validated["outcome"] == "SUCCEEDED":
            apply_target_bindings(queue, validated.get("finding_bindings"))
        record["status"] = validated["outcome"]
        record["result"] = validated
        record["lease"] = None
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE" and validated["outcome"] == "SUCCEEDED":
            settle_delegated_current_build_prerequisites(queue)
        if task_id == "REMEDIATE-PLAN" and validated["outcome"] == "SUCCEEDED":
            queue["plan_digest"] = sha256_bytes(canonical_json(validated))
        append_event(queue, "TASK_COMPLETED", task_id, f"outcome={validated['outcome']}")
    return mutate(path, revision, operation)[0]


def validate_approval(
    value: Any, queue: dict[str, Any], task_id: str, *, queue_path: Path | None = None,
) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("schema_version") != APPROVAL_SCHEMA or value.get("task_id") != task_id:
        raise QueueError("approval schema or task_id mismatch")
    base_fields = {"schema_version", "task_id", "decision", "approver", "rationale", "queue_id", "catalog_sha256", "target_mode", "binding_revision", "plan_digest", "target_bindings_digest", "issued_at", "sensitive_data_included", "raw_session_content_included"}
    finding_fields = {"audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "finding_plan_digest", "prehash_digest"}
    build_fields = {"target_realpaths", "current_pre_hashes"}
    record = queue["tasks"][task_id]
    definition = record["definition"]
    binding = remediation_binding(definition)
    phase_binding = definition.get("phase_slice_binding")
    phase_fields = {
        "parent_finding_id", "slice_id", "phase", "parent_binding_digest",
        "slice_plan_digest", "slice_prehash_digest", "target_realpaths",
        "current_pre_hashes",
    }
    current_contract = (
        queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
        == APPROVAL_CONTRACT_CURRENT
    )
    remediation_engine_fields = {
        "engine_sha256", "phase_slice_bindings_digest",
    } if current_contract and queue.get("target_mode") == "REMEDIATE" else set()
    bundle_fields = {
        "plan_authorization_bundle_path", "plan_authorization_bundle_sha256",
    } if approval_requires_persisted_plan_bundle(queue, definition) else set()
    binding_fields = (
        {"audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key"}
        if isinstance(phase_binding, dict)
        else finding_fields if isinstance(binding, dict) else set()
    )
    expected_fields = (
        base_fields
        | binding_fields
        | (build_fields if task_id == "VERIFY-BUILD-CURRENT-PACKAGE" else set())
        | (phase_fields if isinstance(phase_binding, dict) else set())
        | remediation_engine_fields
        | bundle_fields
        | ({"phase_slices_digest"} if not current_contract and task_id == "REMEDIATE-APPROVAL-GATE" and queue.get("phase_slices_digest") is not None else set())
    )
    allowed_field_sets = {frozenset(expected_fields)}
    if current_contract and task_id == "REMEDIATE-APPROVAL-GATE":
        allowed_field_sets.add(
            frozenset(expected_fields | {"partial_remediation_scope"})
        )
    if isinstance(phase_binding, dict) and "user_action_class" in phase_binding:
        # New bindings expose the label, but historical approval packets bind
        # only the legacy A3/A4 phase.  Both retain the same exact authority.
        allowed_field_sets.add(frozenset(expected_fields | {"user_action_class"}))
    if frozenset(value) not in allowed_field_sets:
        raise QueueError(f"approval fields mismatch: expected {sorted(expected_fields)}")
    if value.get("decision") not in {"approved", "accepted_risk", "not_applicable"}:
        raise QueueError("approval decision is invalid")
    _string(value.get("approver"), "approver", pattern=SLUG)
    _string(value.get("rationale"), "rationale")
    if value.get("queue_id") != queue["queue_id"] or value.get("catalog_sha256") != queue["catalog_sha256"] or value.get("target_mode") != queue["target_mode"]:
        raise QueueError("approval authority binding mismatch")
    if value.get("target_bindings_digest") != queue.get("target_bindings_digest"):
        raise QueueError("approval target binding digest mismatch")
    if value.get("binding_revision") != queue["revision"]:
        raise QueueError("approval revision binding mismatch")
    if remediation_engine_fields:
        validate_remediation_approval_engine_binding(value, queue)
    if bundle_fields:
        bundle_path = value.get("plan_authorization_bundle_path")
        if not isinstance(bundle_path, str) or queue_path is None:
            raise QueueError("approval bundle path requires the bound Queue path")
        validate_persisted_plan_bundle(
            Path(bundle_path), value.get("plan_authorization_bundle_sha256"),
            queue, queue_path,
        )
    parse_time(value.get("issued_at"), "approval.issued_at")
    if value.get("sensitive_data_included") is not False or value.get("raw_session_content_included") is not False:
        raise QueueError("approval must exclude sensitive and raw session data")
    if task_id == "REMEDIATE-APPROVAL-GATE":
        validate_current_lineage(queue)
        actionable = [
            binding
            for _, binding in selected_actionable_finding_records(queue).values()
        ]
        if any(item.get("targets_bound") is not True for item in actionable):
            raise QueueError("remediation plan cannot be approved before all actionable targets are frozen")
        if current_contract:
            partial_scope = value.get("partial_remediation_scope")
            phase_sliced_parent_ids = {
                binding.get("parent_finding_id")
                for binding in queue.get("phase_slice_bindings", [])
                if isinstance(binding, dict)
            }
            if partial_scope is not None:
                validate_partial_remediation_scope(partial_scope, queue)
            else:
                if any(
                    item.get("finding_action") == "approval_required"
                    and item.get("finding_id") not in phase_sliced_parent_ids
                    for item in actionable
                ):
                    raise QueueError("approval-required Finding must have immutable A3/A4 phase-slice-binding-v1 children")
            validate_phase_slice_state(queue)
        elif queue.get("phase_slices_digest") is not None:
            if value.get("phase_slices_digest") != queue.get("phase_slices_digest"):
                raise QueueError("approval phase slice digest mismatch")
            if phase_slice_digest(queue) != queue.get("phase_slices_digest"):
                raise QueueError("phase slice digest drift before approval")
    if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
        expected_targets = [str((Path(queue["project_root"]) / relative).resolve()) for relative in CURRENT_PACKAGE_TARGETS]
        if value.get("target_realpaths") != expected_targets:
            raise QueueError("Current build approval must bind exactly the six Current delivery targets")
        prehashes = value.get("current_pre_hashes")
        if not isinstance(prehashes, dict) or set(prehashes) != set(expected_targets):
            raise QueueError("Current build approval pre-hashes must cover all exact targets")
        for target in expected_targets:
            if prehashes[target] != sha256_path(Path(target)):
                raise QueueError(f"Current build approval pre-hash drift: {target}")
    if isinstance(binding, dict) and not isinstance(phase_binding, dict):
        validate_current_lineage(queue)
        validate_current_prehashes(binding)
        for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "finding_plan_digest", "prehash_digest"):
            if value.get(field) != binding.get(field):
                raise QueueError(f"approval finding binding mismatch: {field}")
        if value.get("plan_digest") != queue.get("plan_digest"):
            raise QueueError("Finding approval plan_digest mismatch")
    if isinstance(phase_binding, dict):
        validate_current_lineage(queue)
        validate_current_prehashes(phase_binding)
        for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key"):
            if value.get(field) != phase_binding.get(field):
                raise QueueError(f"approval phase slice lineage mismatch: {field}")
        if value.get("plan_digest") != queue.get("plan_digest"):
            raise QueueError("phase-slice approval plan_digest mismatch")
        for field in (
            "parent_finding_id", "slice_id", "phase", "parent_binding_digest",
            "slice_plan_digest", "slice_prehash_digest",
        ):
            if value.get(field) != phase_binding.get(field):
                raise QueueError(f"approval phase slice binding mismatch: {field}")
        if (
            value.get("target_realpaths") != phase_binding.get("target_realpaths")
            or value.get("current_pre_hashes") != phase_binding.get("current_pre_hashes")
            or value.get("phase_slice_bindings_digest")
            != queue.get("phase_slice_bindings_digest")
        ):
            raise QueueError("approval phase slice target or digest mismatch")
        if value.get("phase") != definition.get("action_class"):
            raise QueueError("approval phase slice action class mismatch")
        translated_user_action = user_facing_action_for_legacy_phase(
            value.get("phase"), value.get("user_action_class"),
            label="approval phase slice",
        )
        if (
            "user_action_class" in phase_binding
            and translated_user_action != phase_binding.get("user_action_class")
        ):
            raise QueueError("approval user-facing action class mismatch")
    if task_id == "REMEDIATE-APPROVAL-GATE" and value.get("plan_digest") != queue.get("plan_digest"):
        raise QueueError("approval plan_digest mismatch")
    return value


def approve_task(path: Path, task_id: str, approval_path: Path, revision: int) -> dict[str, Any]:
    approval = read_json(approval_path.resolve())
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "WAITING_APPROVAL" or record["definition"]["action_class"] not in {"A3", "A4"}:
            raise QueueError(f"task is not waiting for approval: {task_id}")
        parent_binding = record["definition"].get("finding_binding")
        if (
            queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
            == APPROVAL_CONTRACT_CURRENT
            and isinstance(parent_binding, dict)
            and parent_binding.get("finding_action") == "approval_required"
        ):
            raise QueueError("approval-required parent Finding must be approved only through phase-slice children")
        validated = validate_approval(approval, queue, task_id, queue_path=path)
        record["approval"] = validated
        if validated["decision"] == "not_applicable":
            if record["definition"].get("required") is not False:
                raise QueueError("required A3/A4 task cannot be approved as not_applicable")
            record["status"] = "SKIPPED"
        elif (remediation_binding(record["definition"]) or {}).get("finding_action") == "accepted_risk":
            if validated["decision"] != "accepted_risk":
                raise QueueError("accepted-risk finding requires accepted_risk decision")
            record["status"] = "SKIPPED"
        elif record["definition"]["kind"] == "approval-gate":
            record["status"] = "SUCCEEDED"
            record["result"] = {"schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": "SUCCEEDED", "redacted_summary": "Bound remediation plan approved.", "evidence_refs": [], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": False}
        else:
            record["status"] = "READY"
        append_event(queue, "TASK_APPROVED", task_id, f"decision={validated['decision']}")
    return mutate(path, revision, operation)[0]


TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT = None


def _terminal_v8_frozen_projection(queue, profile, settlement):
    """Use separately authenticated Root historical control evidence, never today's Source."""
    context = TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT
    if (not isinstance(context, dict)
        or set(context) != {"receipt_path", "receipt_sha256"}
        or not isinstance(context.get("receipt_sha256"), str)
        or not SHA256.fullmatch(context["receipt_sha256"])):
        raise QueueError("terminal V8 historical Root control context missing")
    path = Path(context["receipt_path"])
    if (not path.is_absolute() or path.resolve() != path or path.is_symlink()
        or not path.is_relative_to(profile.project / "00_RUNTIME_GOVERNANCE/audits")):
        raise QueueError("terminal V8 historical Root receipt path invalid")
    proof, digest = read_private_json_with_sha(path)
    if digest != context["receipt_sha256"]:
        raise QueueError("terminal V8 historical Root receipt bytes drifted")
    fields = {"schema_version", "project_root", "queue_id", "run_id", "source_revision",
              "source_queue_sha256", "source_control", "settlement_sha256", "profile_binding", "source_selection",
              "independent_acceptance_path", "independent_acceptance_sha256", "mutation_authority"}
    if (not isinstance(proof, dict) or set(proof) != fields
        or proof.get("schema_version") != "paishu/terminal-v8-historical-control-v1"
        or proof.get("project_root") != str(profile.project)
        or proof.get("queue_id") != queue.get("queue_id")
        or proof.get("run_id") != queue.get("run_id")
        or proof.get("mutation_authority") is not False):
        raise QueueError("terminal V8 historical Root receipt identity invalid")
    marker = queue.get("termination")
    control = proof["source_control"]
    if not isinstance(control, dict) or set(control) != {"state", "current_stage", "updated_at", "counts", "cancel_requested", "event_count", "event_prefix_sha256", "stage_count", "stage_prefix_sha256", "task_records_sha256", "termination_key_present"}:
        raise QueueError("terminal V8 historical source control shape drifted")
    source_queue = json.loads(json.dumps(queue))
    if isinstance(marker, dict):
        marker_controls = {"source_state":"state", "source_current_stage":"current_stage",
                           "source_updated_at":"updated_at", "source_counts":"counts",
                           "source_cancel_requested":"cancel_requested", "source_event_count":"event_count",
                           "source_event_prefix_sha256":"event_prefix_sha256", "source_stage_count":"stage_count",
                           "source_stage_prefix_sha256":"stage_prefix_sha256"}
        if any(marker.get(k) != control[v] for k, v in marker_controls.items()):
            raise QueueError("terminal V8 historical marker control drifted")
        if type(control["termination_key_present"]) is not bool:
            raise QueueError("terminal V8 original termination field shape invalid")
        if control["termination_key_present"]:
            source_queue["termination"] = None
        else:
            source_queue.pop("termination", None)
        source_queue["revision"] = proof["source_revision"]
        for key in ("updated_at", "state", "current_stage", "counts", "cancel_requested"):
            source_queue[key] = control[key]
        source_queue["events"] = source_queue["events"][:control["event_count"]]
        source_queue["stage_history"] = source_queue["stage_history"][:control["stage_count"]]
    if (sha256_bytes(canonical_json(source_queue["events"])) != control["event_prefix_sha256"]
        or sha256_bytes(canonical_json(source_queue["stage_history"])) != control["stage_prefix_sha256"]
        or sha256_bytes(canonical_json(source_queue["tasks"])) != control["task_records_sha256"]):
        raise QueueError("terminal V8 historical full record control drifted")
    if sha256_bytes(canonical_json(source_queue)) != proof["source_queue_sha256"]:
        raise QueueError("terminal V8 historical Root source queue bytes drifted")
    revision = marker.get("source_revision") if isinstance(marker, dict) else queue.get("revision")
    source_sha = marker.get("source_queue_pre_sha256") if isinstance(marker, dict) else None
    if proof["source_revision"] != revision or (source_sha is not None and proof["source_queue_sha256"] != source_sha):
        raise QueueError("terminal V8 historical Root source lineage drifted")
    accepted_path = Path(proof["independent_acceptance_path"])
    if (not accepted_path.is_absolute() or accepted_path.resolve() != accepted_path
        or accepted_path.is_symlink() or not accepted_path.is_relative_to(profile.project / "00_RUNTIME_GOVERNANCE/audits")):
        raise QueueError("terminal V8 independent acceptance path invalid")
    accepted, digest = read_private_json_with_sha(accepted_path)
    if (digest != proof["independent_acceptance_sha256"]
        or accepted.get("actual_native_queue_sha256") != proof["source_queue_sha256"]
        or accepted.get("queue_revision") != proof["source_revision"]
        or accepted.get("state") != "PARTIAL" or accepted.get("stage") != "CLOSEOUT"):
        raise QueueError("terminal V8 independent acceptance binding drifted")
    if (proof["settlement_sha256"] != sha256_bytes(canonical_json(settlement))
        or proof["profile_binding"] != settlement["profile_binding"]
        or proof["source_selection"] != settlement["source_selection"]):
        raise QueueError("terminal V8 historical Root settlement drifted")
    return proof["profile_binding"]


def _validate_terminal_v8_historical_control(queue, context):
    if context is None:
        return False
    if (not isinstance(context, tuple) or len(context) != 7
        or context != _terminal_v8_argv_replay_context(queue, Path(context[1]))):
        raise QueueError("historical terminal result context drifted")
    settlement = queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]["memory_settlement"]
    profile = _v8_profile(queue)
    profile.validate_settlement(settlement, "SUCCEEDED")
    _terminal_v8_frozen_projection(queue, profile, settlement)
    return True


def handler_argv(
    queue: dict[str, Any], task_id: str, queue_path: Path | None = None,
    *, _terminal_v8_argv_context: tuple | None = None,
) -> list[str]:
    record = queue["tasks"].get(task_id)
    if not record or record["definition"].get("kind") != "command":
        raise QueueError(f"task is not an allowlisted command: {task_id}")
    handler = record["definition"].get("handler")
    builder = HANDLER_BUILDERS.get(handler)
    if builder is None:
        raise QueueError(f"unknown handler: {handler}")
    argv = builder(Path(queue["project_root"]), queue)
    settlement = (queue.get("tasks", {}).get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT", {}).get("result") or {}).get("memory_settlement")
    if _terminal_v8_argv_context is not None and (
        task_id != "VERIFY-PACKAGE-FRESHNESS"
        or not isinstance(settlement, dict)
        or settlement.get("schema_version") != FRESH_MEMORY_SETTLEMENT_SCHEMA_V8
    ):
        raise QueueError("terminal V8 argv context is restricted to package freshness")
    if task_id == "VERIFY-RUNTIME-PARITY" and isinstance(settlement, dict) and settlement.get("schema_version") in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}:
        if queue_path is None:
            raise QueueError("v3 runtime parity requires its exact Queue path")
        argv.extend(["--current-memory-profile-queue", str(queue_path.absolute())])
    if task_id == "VERIFY-PACKAGE-FRESHNESS" and isinstance(settlement, dict) and settlement.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V8:
        if _terminal_v8_argv_context is None:
            validate_v8_profile_live_binding(queue, settlement)
        else:
            expected_context = _terminal_v8_argv_replay_context(queue, queue_path)
            if expected_context is None or _terminal_v8_argv_context != expected_context:
                raise QueueError("terminal V8 argv context drifted")
            # Full trusted Root/settlement validation stays in force. Only the
            # active Host epoch comparison is omitted for this historical argv.
            profile = _v8_profile(queue)
            profile.validate_settlement(settlement, "SUCCEEDED")
            if queue.get("project_root") != str(profile.project):
                raise QueueError("terminal V8 project drifted")
            if set(settlement["current_pre_hashes"]) != set(_current_exact_six(queue)):
                raise QueueError("terminal V8 exact-six targets drifted")
            projected = _terminal_v8_frozen_projection(queue, profile, settlement)
            if settlement["profile_binding"] != projected:
                raise QueueError("terminal V8 projection drifted")
        source = settlement["source_selection"]
        argv.extend(["--internal-current-selection", source["path"], "--internal-current-selection-sha256", source["sha256"]])
    if task_id == "VERIFY-PACKAGE-FRESHNESS" and isinstance(settlement, dict) and settlement.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V7:
        validate_v7_profile_live_binding(queue, settlement)
        source = settlement["source_selection"]
        argv.extend(["--internal-current-selection", source["path"],
                     "--internal-current-selection-sha256", source["sha256"]])
    if not argv or any(not isinstance(item, str) or not item for item in argv):
        raise QueueError("handler produced invalid argv")
    return argv


def has_execute_receipt(
    queue: dict[str, Any], task_id: str, outcome: str,
) -> bool:
    """Confirm that execute persisted its terminal, redacted receipt."""
    record = queue.get("tasks", {}).get(task_id)
    if not isinstance(record, dict):
        return False
    result = record.get("result")
    evidence = record.get("command_evidence")
    return (
        record.get("status") == outcome
        and record.get("lease") is None
        and isinstance(result, dict)
        and result.get("schema_version") == RESULT_SCHEMA
        and result.get("task_id") == task_id
        and result.get("outcome") == outcome
        and isinstance(evidence, dict)
        and isinstance(evidence.get("error_class"), str) == (outcome == "FAILED")
        and isinstance(evidence.get("error_code"), str) == (outcome == "FAILED")
    )


def _exact14_finalization_target_identity(path, project):
    """Confine each regular target before any target byte read."""
    if (not path.is_absolute() or project not in path.parents
        or any(parent.is_symlink() for parent in [path, *path.parents])
        or not path.is_file() or path.resolve(strict=True) != path):
        raise QueueError("exact14 finalization target identity drifted")


def validate_exact14_manifest_receipt(
    queue: dict[str, Any], stdout: bytes,
) -> dict[str, Any]:
    try:
        receipt = strict_json_text(stdout.decode("utf-8"), "exact14 manifest receipt")
    except QueueError as exc:
        raise QueueError("exact14 receipt parse failed", error_class="validation", error_code="MANIFEST14_RECEIPT_PARSE") from exc
    required = {
        "schema_version", "status", "plan_id", "plan_digest",
        "authorization_sha256", "queue_binding", "target_count", "targets",
        "rollback_used", "legacy_deleted", "extra_outputs",
    }
    if (
        not isinstance(receipt, dict) or set(receipt) != required
        or receipt.get("schema_version") != "paishu-ceo-agent/exact14-manifest-receipt-v1"
        or receipt.get("status") != "applied" or receipt.get("target_count") != 14
        or receipt.get("rollback_used") is not False
        or receipt.get("legacy_deleted") is not False
        or receipt.get("extra_outputs") != 0
    ):
        raise QueueError("exact14 receipt invalid", error_class="validation", error_code="MANIFEST14_RECEIPT_INVALID")
    binding = receipt.get("queue_binding") or {}
    if (
        binding.get("queue_id") != queue["queue_id"]
        or binding.get("catalog_sha256") != queue["catalog_sha256"]
        or binding.get("audit_id") != queue["audit_lineage"]["audit_id"]
        or binding.get("artifact_set_sha256") != queue["audit_lineage"]["artifact_set_sha256"]
        or binding.get("task_id") != "REMEDIATE-REFRESH-MANIFESTS"
    ):
        raise QueueError("exact14 receipt Queue binding drift", error_class="validation", error_code="MANIFEST14_RECEIPT_QUEUE_DRIFT")
    rows = receipt.get("targets")
    expected = {str(Path(queue["project_root"]) / item) for item in MANIFEST_EXACT14_RELATIVE_TARGETS}
    if not isinstance(rows, list) or {row.get("path") for row in rows if isinstance(row, dict)} != expected:
        raise QueueError("exact14 receipt target set drift", error_class="validation", error_code="MANIFEST14_RECEIPT_TARGET_DRIFT")
    for row in rows:
        path = Path(row["path"])
        if (
            set(row) != {"path", "pre_sha256", "post_sha256", "mode"}
            or not path.is_absolute() or any(parent.is_symlink() for parent in [path, *path.parents])
            or not path.is_file() or path.resolve(strict=True) != path
            or sha256_file(path) != row["post_sha256"]
            or stat.S_IMODE(path.stat().st_mode) != row["mode"]
        ):
            raise QueueError("exact14 receipt post-state drift", error_class="validation", error_code="MANIFEST14_RECEIPT_POSTSTATE_DRIFT")
    if (Path(queue["project_root"]) / "00_RUNTIME_GOVERNANCE/skills/installed-by-route").exists():
        raise QueueError("exact14 legacy path appeared", error_class="validation", error_code="MANIFEST14_LEGACY_PATH_APPEARED")
    return receipt


def _recover_post_exact14_finalization_locked(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Atomically settle an already-applied exact14 transaction without rerun."""
    path = path.resolve()
    authorization_path = authorization_path.resolve()
    queue, queue_sha = read_private_json_with_sha(path)
    authorization, _ = read_private_json_with_sha(authorization_path)
    if not isinstance(authorization, dict) or set(authorization) != POST_EXACT14_RECOVERY_FIELDS:
        raise QueueError("post-exact14 recovery authorization fields mismatch")
    if (
        authorization.get("schema_version") != POST_EXACT14_RECOVERY_SCHEMA
        or authorization.get("operation") != POST_EXACT14_RECOVERY_OPERATION
        or authorization.get("decision") != "approved"
        or authorization.get("no_generator_rerun") is not True
        or authorization.get("mutation_authority") is not False
        or authorization.get("target_mutation_authority") is not False
        or authorization.get("sensitive_data_included") is not False
        or authorization.get("raw_session_content_included") is not False
    ):
        raise QueueError("post-exact14 recovery authorization boundary mismatch")
    if (
        queue_sha != expected_queue_sha256
        or queue.get("revision") != expected_revision
        or authorization.get("queue_sha256") != queue_sha
        or authorization.get("queue_revision") != expected_revision
        or authorization.get("queue_id") != queue.get("queue_id")
        or authorization.get("run_id") != queue.get("run_id")
        or authorization.get("queue_path") != str(path)
        or authorization.get("task_id") != DELEGATED_EXACT14_TASK_ID
        or authorization.get("engine_sha256") != engine_sha256()
        or authorization.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
        or authorization.get("artifact_set_sha256") != (queue.get("audit_lineage") or {}).get("artifact_set_sha256")
        or authorization.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
        or authorization.get("plan_digest") != queue.get("plan_digest")
        or authorization.get("target_bindings_digest") != queue.get("target_bindings_digest")
        or authorization.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest")
    ):
        raise QueueError("post-exact14 recovery Queue lineage drift")
    record = queue.get("tasks", {}).get(DELEGATED_EXACT14_TASK_ID)
    lease = record.get("lease") if isinstance(record, dict) else None
    if (
        not isinstance(record, dict)
        or record.get("status") != "RUNNING"
        or record.get("attempts") != 1
        or record.get("result") is not None
        or record.get("command_evidence") is not None
        or not isinstance(lease, dict)
        or sha256_bytes(lease.get("token", "").encode("utf-8"))
        != authorization.get("lease_token_sha256")
        or lease.get("expires_at") != authorization.get("lease_expires_at")
        or parse_time(lease.get("expires_at"), "post-exact14 lease expiry")
        >= dt.datetime.now(dt.timezone.utc)
    ):
        raise QueueError("post-exact14 recovery requires the exact expired RUNNING lease")
    plan_path = Path(_string(authorization.get("exact14_plan_path"), "exact14 plan path", limit=4096))
    exact_authorization_path = Path(_string(authorization.get("exact14_authorization_path"), "exact14 authorization path", limit=4096))
    plan, plan_sha = read_private_json_with_sha(plan_path.resolve())
    exact_authorization, exact_authorization_sha = read_private_json_with_sha(
        exact_authorization_path.resolve()
    )
    if (
        plan_sha != authorization.get("exact14_plan_sha256")
        or exact_authorization_sha != authorization.get("exact14_authorization_sha256")
        or (plan.get("queue_binding") or {}).get("target_set_digest")
        != authorization.get("target_set_digest")
        or exact_authorization.get("plan_sha256") != plan_sha
        or exact_authorization.get("queue_binding") != plan.get("queue_binding")
    ):
        raise QueueError("post-exact14 recovery plan or authorization drift")
    poststates = authorization.get("poststates")
    if not isinstance(poststates, list) or len(poststates) != 14:
        raise QueueError("post-exact14 recovery requires fourteen poststates")
    expected_rows = []
    for target in plan.get("targets", []):
        if plan.get("project_root") != queue["project_root"] or target.get("relative_path") not in MANIFEST_EXACT14_RELATIVE_TARGETS:
            raise QueueError("post-exact14 recovery target scope drift")
        target_path = Path(plan["project_root"]) / target["relative_path"]
        _exact14_finalization_target_identity(target_path, Path(queue["project_root"]))
        expected_rows.append({
            "path": str(target_path), "pre_sha256": target["pre_sha256"],
            "post_sha256": sha256_file(target_path), "mode": target["pre_mode"],
        })
    if poststates != expected_rows:
        raise QueueError("post-exact14 recovery poststate drift")
    receipt = {
        "schema_version": "paishu-ceo-agent/exact14-manifest-receipt-v1",
        "status": "applied", "plan_id": plan["plan_id"],
        "plan_digest": plan["plan_digest"],
        "authorization_sha256": exact_authorization_sha,
        "queue_binding": plan["queue_binding"], "target_count": 14,
        "targets": expected_rows, "rollback_used": False,
        "legacy_deleted": False, "extra_outputs": 0,
    }
    stdout = (json.dumps(receipt, sort_keys=True) + "\n").encode("utf-8")
    if sha256_bytes(stdout) != authorization.get("stdout_sha256"):
        raise QueueError("post-exact14 recovery stdout hash drift")
    validate_exact14_finalization_proof(queue, path, stdout, plan_path, plan_sha, exact_authorization_path, exact_authorization_sha)
    candidate = json.loads(json.dumps(queue))
    recovered = candidate["tasks"][DELEGATED_EXACT14_TASK_ID]
    recovered["status"] = "SUCCEEDED"
    recovered["lease"] = None
    recovered["command_evidence"] = {
        "handler": DELEGATED_EXACT14_HANDLER, "exit_code": 0,
        "stdout_bytes": len(stdout), "stderr_bytes": 0,
        "stdout_sha256": authorization["stdout_sha256"],
        "stderr_sha256": sha256_bytes(b""),
        "argv": handler_argv(queue, DELEGATED_EXACT14_TASK_ID),
        "finding_signal": False,
    }
    recovered["result"] = {
        "schema_version": RESULT_SCHEMA, "task_id": DELEGATED_EXACT14_TASK_ID,
        "outcome": "SUCCEEDED", "redacted_summary": "Recovered the already-applied exact14 receipt without rerunning the generator.",
        "evidence_refs": [f"exact14-plan:{plan_sha}", f"exact14-authorization:{exact_authorization_sha}"],
        "sensitive_data_included": False, "raw_session_content_included": False,
        "runtime_mutation": True,
    }
    settle_delegated_fixed_task_prerequisites(candidate, receipt)
    append_event(
        candidate, "POST_EXACT14_FINALIZATION_RECOVERED",
        DELEGATED_EXACT14_TASK_ID,
        f"plan={plan['plan_id']}; targets=14; generator_rerun=false",
    )
    refresh(candidate)
    candidate["revision"] += 1
    candidate["updated_at"] = now()
    validate_queue_data(candidate, path=path)
    atomic_write(path, candidate)
    return candidate


def validate_exact14_finalization_proof(queue, path, stdout, plan_path, plan_sha, authorization_path, authorization_sha, ready=None):
    """Validate an approved prestate transaction against its exact applied poststate."""
    plan, observed_plan_sha = read_private_json_with_sha(plan_path)
    authorization, observed_auth_sha = read_private_json_with_sha(authorization_path)
    if observed_plan_sha != plan_sha or observed_auth_sha != authorization_sha:
        raise QueueError("exact14 finalization authority bytes drifted")
    fields = {"schema_version", "project_root", "generator_path", "generator_sha256", "targets", "legacy_path", "legacy_precondition", "queue_binding", "mutation_authority", "plan_id", "plan_digest"}
    if not isinstance(plan, dict) or set(plan) != fields or plan["schema_version"] != "paishu-ceo-agent/exact14-manifest-plan-v1":
        raise QueueError("exact14 finalization plan structure drifted")
    # The transaction uses compact JSON with ensure_ascii=False and no newline.
    def packed(value):
        return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    core = {k: v for k, v in plan.items() if k not in {"plan_id", "plan_digest"}}
    if (plan["plan_id"] != "manifest14-" + sha256_bytes(packed(core))[:16]
        or plan["plan_digest"] != sha256_bytes(packed({**core, "plan_id": plan["plan_id"]}))
        or plan["project_root"] != queue["project_root"] or plan["mutation_authority"] is not False
        or plan["legacy_precondition"] != "absent"
        or plan["legacy_path"] != str(Path(queue["project_root"]) / "00_RUNTIME_GOVERNANCE/skills/installed-by-route")):
        raise QueueError("exact14 finalization plan digest or scope drifted")
    generator = Path(plan["generator_path"])
    project = Path(queue["project_root"])
    if (not generator.is_absolute() or generator.is_symlink() or not generator.is_file()
        or generator.resolve(strict=True) != generator or project not in generator.parents
        or sha256_file(generator) != plan["generator_sha256"]):
        raise QueueError("exact14 finalization generator identity drifted")
    targets = plan["targets"]
    if (not isinstance(targets, list) or len(targets) != 14
        or any(not isinstance(row, dict) or set(row) != {"relative_path", "pre_sha256", "pre_mode"} for row in targets)
        or {row["relative_path"] for row in targets} != set(MANIFEST_EXACT14_RELATIVE_TARGETS)):
        raise QueueError("exact14 finalization approved target set drifted")
    expected_authorization = {"schema_version": "paishu-ceo-agent/exact14-manifest-authorization-v1", "approved": True,
        "plan_id": plan["plan_id"], "plan_sha256": plan_sha, "queue_binding": plan["queue_binding"],
        "target_realpaths": [str(project / row["relative_path"]) for row in targets]}
    if authorization != expected_authorization:
        raise QueueError("exact14 finalization exact authorization drifted")
    binding = plan["queue_binding"]
    expected_fields = {"queue_id", "queue_path", "binding_revision", "queue_sha256", "catalog_sha256", "engine_sha256", "audit_id", "artifact_set_sha256", "task_id", "target_set_digest"}
    if not isinstance(binding, dict) or set(binding) != expected_fields:
        raise QueueError("exact14 finalization full Queue binding fields drifted")
    expected = {"queue_id": queue["queue_id"], "queue_path": str(path), "catalog_sha256": queue["catalog_sha256"],
        "engine_sha256": engine_sha256(), "audit_id": queue["audit_lineage"]["audit_id"],
        "artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"], "task_id": DELEGATED_EXACT14_TASK_ID,
        "target_set_digest": sha256_bytes(canonical_json(targets))}
    if any(binding[k] != v for k, v in expected.items()):
        raise QueueError("exact14 finalization approved Queue binding drifted")
    if ready is not None:
        if (binding["binding_revision"] != ready["revision"] or binding["queue_sha256"] != sha256_bytes(canonical_json(ready))
            or queue["revision"] != ready["revision"] + 1):
            raise QueueError("exact14 finalization preclaim proof drifted")
    elif (binding["binding_revision"] != queue["revision"] - 1 or not SHA256.fullmatch(str(binding["queue_sha256"]))):
        raise QueueError("exact14 recovery approved claim revision drifted")
    for target in targets:
        _exact14_finalization_target_identity(project / target["relative_path"], project)
    receipt = validate_exact14_manifest_receipt(queue, stdout)
    if (receipt["plan_id"] != plan["plan_id"] or receipt["plan_digest"] != plan["plan_digest"]
        or receipt["authorization_sha256"] != authorization_sha or receipt["queue_binding"] != binding
        or len(receipt["targets"]) != 14):
        raise QueueError("exact14 finalization receipt authority drifted")
    approved = {str(project / row["relative_path"]): row for row in targets}
    if len({row["path"] for row in receipt["targets"]}) != 14:
        raise QueueError("exact14 finalization duplicate receipt target")
    for row in receipt["targets"]:
        target = Path(row["path"])
        if (any(parent.is_symlink() for parent in [target, *target.parents])
            or target.resolve(strict=True) != target or project not in target.parents
            or not SHA256.fullmatch(str(approved[row["path"]]["pre_sha256"]))
            or row["pre_sha256"] != approved[row["path"]]["pre_sha256"]
            or row["mode"] != approved[row["path"]]["pre_mode"]):
            raise QueueError("exact14 finalization target identity or approved prestate drifted")
    return receipt


def recover_post_exact14_finalization(path, authorization_path, expected_revision, expected_queue_sha256):
    """Serialize proof-bound recovery; the existing expired-lease contract remains."""
    if not path.is_absolute() or path.is_symlink() or path.resolve(strict=True) != path:
        raise QueueError("post-exact14 recovery Queue path must be canonical before locking")
    with locked(path):
        return _recover_post_exact14_finalization_locked(path, authorization_path, expected_revision, expected_queue_sha256)
