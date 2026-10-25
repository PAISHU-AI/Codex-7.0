

def apply_target_bindings(queue: dict[str, Any], value: Any) -> None:
    """Freeze exact mutation targets after planning, never during audit intake."""
    if not isinstance(value, list):
        raise QueueError("finding_bindings must be an array")
    actionable = selected_actionable_finding_records(queue)
    rows: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(value):
        if not isinstance(row, dict):
            raise QueueError(f"finding_bindings[{index}] must be an object")
        finding_id = _string(row.get("finding_id"), f"finding_bindings[{index}].finding_id", pattern=FINDING_ID)
        action = actionable.get(finding_id, (None, {}))[1].get("finding_action")
        fields = {"finding_id", "target_realpaths", "current_pre_hashes", "compensation_scope"}
        if "resource_bindings" in row:
            fields.add("resource_bindings")
        if (
            action == "approval_required"
            and queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
            == APPROVAL_CONTRACT_LEGACY
        ):
            fields.add("phase_slices")
        if set(row) != fields:
            raise QueueError(f"finding_bindings[{index}] fields mismatch")
        if finding_id in rows:
            raise QueueError(f"duplicate target binding: {finding_id}")
        targets = _str_list(row.get("target_realpaths"), f"finding_bindings[{index}].target_realpaths", nonempty=True)
        validate_bound_targets(targets, row.get("current_pre_hashes"), label=f"target binding {finding_id}")
        resources = validate_resource_bindings(
            row.get("resource_bindings", []), sample_current=True,
        )
        if not targets and not resources:
            raise QueueError(f"target binding {finding_id} has no filesystem or typed resource targets")
        _string(row.get("compensation_scope"), f"finding_bindings[{index}].compensation_scope")
        rows[finding_id] = row
    if set(rows) != set(actionable):
        raise QueueError("target bindings must cover every actionable Finding exactly")
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) == APPROVAL_CONTRACT_CURRENT:
        link = queue.get("predecessor")
        partial_successor = (
            isinstance(link, dict)
            and link.get("schema_version")
            == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
        )
        if partial_successor and queue.get("phase_slice_bindings"):
            target_record = queue["tasks"].get("REMEDIATE-TARGET-BINDINGS") or {}
            plan_record = queue["tasks"].get("REMEDIATE-PLAN") or {}
            source_slices = [
                (task_id, record)
                for task_id, record in queue["tasks"].items()
                if (record.get("definition", {}).get("phase_slice_binding") or {}).get(
                    "parent_finding_id"
                ) == PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID
            ]
            if (
                target_record.get("status") != "RUNNING"
                or plan_record.get("status") != "SUCCEEDED"
                or len(source_slices) != 1
                or queue.get("phase_slice_bindings_digest")
                != link.get("predecessor_phase_slice_bindings_digest")
                or queue.get("phase_slices_digest")
                != link.get("predecessor_phase_slice_bindings_digest")
            ):
                raise QueueError(
                    "partial-closeout successor inherited phase ledger cannot be replaced"
                )
            slice_task_id, _ = source_slices[0]
            del queue["tasks"][slice_task_id]
            parent_task_id = (
                f"REMEDIATE-FINDING-{PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID}"
            )
            parent_record = queue["tasks"][parent_task_id]
            parent_record["status"] = "PENDING"
            parent_record["approval"] = None
            parent_record["lease"] = None
            parent_record["result"] = None
            parent_record.pop("successor_phase_sliced_receipt", None)
            barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"][
                "dynamic_depends_on"
            ]
            if barrier != [slice_task_id]:
                raise QueueError(
                    "partial-closeout successor inherited apply barrier drifted"
                )
            barrier[:] = [parent_task_id]
            queue["phase_slice_bindings"] = []
            queue["phase_slice_bindings_digest"] = sha256_bytes(
                canonical_json([])
            )
            queue["phase_slices_digest"] = None
            append_event(
                queue,
                "SUCCESSOR_INHERITED_PHASE_RELEASED",
                parent_task_id,
                "fresh target binding requires a new phase-slice receipt",
            )
        if queue.get("phase_slice_bindings"):
            raise QueueError("target bindings cannot overwrite an append-only phase-slice ledger")
        for finding_id, (_, binding) in actionable.items():
            row = rows[finding_id]
            resources = validate_resource_bindings(
                row.get("resource_bindings", []), sample_current=False,
            )
            binding["target_realpaths"] = row["target_realpaths"]
            binding["current_pre_hashes"] = row["current_pre_hashes"]
            binding["compensation_scope"] = row["compensation_scope"]
            if resources:
                binding["resource_bindings"] = resources
            binding["targets_bound"] = True
            binding["finding_plan_digest"] = sha256_bytes(canonical_json(finding_plan_payload(binding)))
            binding["prehash_digest"] = sha256_bytes(canonical_json(binding_prehash_payload(binding)))
            validate_current_prehashes(binding)
        queue["target_bindings_digest"] = sha256_bytes(canonical_json(value))
        queue["phase_slice_bindings"] = []
        queue["phase_slice_bindings_digest"] = sha256_bytes(canonical_json([]))
        queue["phase_slices_digest"] = None
        return
    barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
    for finding_id, (parent_task_id, binding) in actionable.items():
        row = rows[finding_id]
        binding["target_realpaths"] = row["target_realpaths"]
        binding["current_pre_hashes"] = row["current_pre_hashes"]
        binding["compensation_scope"] = row["compensation_scope"]
        binding["targets_bound"] = True
        binding["finding_plan_digest"] = sha256_bytes(canonical_json({
            "recommended_fix": binding["recommended_fix"], "verification": binding["verification"],
            "target_realpaths": binding["target_realpaths"], "compensation_scope": binding["compensation_scope"],
        }))
        binding["prehash_digest"] = sha256_bytes(canonical_json(binding["current_pre_hashes"]))
        validate_current_prehashes(binding)
        if binding["finding_action"] != "approval_required":
            continue

        raw_slices = row["phase_slices"]
        if not isinstance(raw_slices, list) or not raw_slices:
            raise QueueError(f"approval-required Finding needs non-empty phase_slices: {finding_id}")
        phase_slices: list[dict[str, Any]] = []
        seen_slice_ids: set[str] = set()
        seen_targets: set[str] = set()
        parent_targets = set(binding["target_realpaths"])
        for index, raw_slice in enumerate(raw_slices):
            if not isinstance(raw_slice, dict) or set(raw_slice) != {
                "slice_id", "phase", "target_realpaths", "current_pre_hashes", "compensation_scope",
            }:
                raise QueueError(f"phase_slices[{finding_id}][{index}] fields mismatch")
            slice_id = _string(raw_slice.get("slice_id"), f"phase_slices[{finding_id}][{index}].slice_id", pattern=SLUG)
            phase = raw_slice.get("phase")
            if slice_id in seen_slice_ids or phase not in PHASE_SLICE_ACTIONS:
                raise QueueError(f"phase_slices[{finding_id}][{index}] identity is invalid")
            seen_slice_ids.add(slice_id)
            targets = _str_list(raw_slice.get("target_realpaths"), f"phase_slices[{finding_id}][{index}].target_realpaths", nonempty=True)
            hashes = validate_bound_targets(targets, raw_slice.get("current_pre_hashes"), label=f"phase slice {finding_id}/{slice_id}")
            if not set(targets).issubset(parent_targets) or seen_targets.intersection(targets):
                raise QueueError(f"phase slice targets are not a disjoint subset: {finding_id}/{slice_id}")
            seen_targets.update(targets)
            if any(hashes[target] != binding["current_pre_hashes"][target] for target in targets):
                raise QueueError(f"phase slice pre-hash differs from parent binding: {finding_id}/{slice_id}")
            compensation_scope = _string(raw_slice.get("compensation_scope"), f"phase_slices[{finding_id}][{index}].compensation_scope")
            if phase == "A3":
                for target in targets:
                    validate_a3_project_target(Path(queue["project_root"]), target)
            child = {
                "audit_id": binding["audit_id"], "artifact_set_sha256": binding["artifact_set_sha256"],
                "finding_snapshot_sha256": binding["finding_snapshot_sha256"],
                "finding_id": finding_id, "parent_finding_id": finding_id,
                "slice_id": slice_id, "phase": phase, "domain": binding["domain"],
                "severity": binding["severity"], "owner": binding["owner"],
                "root_cause": binding["root_cause"], "recommended_fix": binding["recommended_fix"],
                "finding_action": binding["finding_action"], "verification": binding["verification"],
                "target_realpaths": targets, "current_pre_hashes": hashes,
                "compensation_scope": compensation_scope, "targets_bound": True,
                "parent_finding_plan_digest": binding["finding_plan_digest"],
            }
            child["finding_plan_digest"] = sha256_bytes(canonical_json({
                "parent_finding_id": finding_id, "slice_id": slice_id, "phase": phase,
                "parent_finding_plan_digest": child["parent_finding_plan_digest"],
                "recommended_fix": child["recommended_fix"], "verification": child["verification"],
                "target_realpaths": child["target_realpaths"],
                "compensation_scope": child["compensation_scope"],
            }))
            child["prehash_digest"] = sha256_bytes(canonical_json(hashes))
            child["idempotency_key"] = sha256_bytes(canonical_json([
                queue["queue_id"], finding_id, slice_id, phase, queue["catalog_sha256"],
                child["finding_snapshot_sha256"], child["finding_plan_digest"], child["prehash_digest"],
            ]))
            phase_slices.append(child)
        if seen_targets != parent_targets:
            raise QueueError(f"phase slices must partition every target exactly: {finding_id}")

        binding["phase_sliced"] = True
        binding["phase_slices"] = sorted(phase_slices, key=lambda item: item["slice_id"])
        parent = queue["tasks"][parent_task_id]
        parent["definition"]["required"] = False
        parent["status"] = "SKIPPED"
        parent["lease"] = None
        parent["approval"] = None
        parent["result"] = {
            "schema_version": RESULT_SCHEMA, "task_id": parent_task_id, "outcome": "SKIPPED",
            "redacted_summary": "Superseded by immutable A3/A4 phase-slice tasks.",
            "evidence_refs": [f"phase-slices:{finding_id}"],
            "sensitive_data_included": False, "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        if parent_task_id in barrier:
            barrier.remove(parent_task_id)
        for child in binding["phase_slices"]:
            task_id = phase_slice_task_id(finding_id, child["slice_id"])
            if task_id in queue["tasks"]:
                raise QueueError(f"phase slice task collision: {task_id}")
            definition = {
                "id": task_id, "title": f"Remediate {finding_id} phase {child['slice_id']}",
                "stage": "REMEDIATE", "applies_to": ["REMEDIATE"],
                "kind": "finding-remediation", "owner": binding["owner"],
                "action_class": child["phase"], "depends_on": ["REMEDIATE-PREHASH-CHECK"],
                "domains": [binding["domain"]], "handler": None, "required": True,
                "timeout_seconds": 180, "max_attempts": 2,
                "failure_policy": "block_dependents", "output_contract": "redacted-evidence-v1",
                "dynamic": True, "phase_slice_binding": child,
            }
            queue["tasks"][task_id] = task_record(definition)
            barrier.append(task_id)
            append_event(queue, "PHASE_SLICE_BOUND", task_id, f"parent={finding_id}; phase={child['phase']}")
    queue["target_bindings_digest"] = sha256_bytes(canonical_json(value))
    queue["phase_slices_digest"] = phase_slice_digest(queue)


def bind_phase_slices(
    path: Path, request_path: Path, revision: int,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Append exact A3/A4 children from a frozen parent, never from free paths."""
    request = read_private_json(request_path)

    def operation(queue: dict[str, Any]) -> list[dict[str, Any]]:
        if (
            queue.get("target_mode") != "REMEDIATE"
            or queue.get("approval_contract_version") != APPROVAL_CONTRACT_CURRENT
        ):
            raise QueueError("phase-slice-binding-v1 requires a current REMEDIATE queue")
        gate = queue["tasks"].get("REMEDIATE-APPROVAL-GATE")
        prehash = queue["tasks"].get("REMEDIATE-PREHASH-CHECK")
        if (
            not isinstance(gate, dict)
            or gate.get("status") != "WAITING_APPROVAL"
            or gate.get("approval") is not None
            or not isinstance(prehash, dict)
            or prehash.get("status") != "PENDING"
        ):
            raise QueueError("phase slices must bind before the remediation gate is approved")
        if any(
            record["definition"].get("stage") == "REMEDIATE"
            and record.get("status") == "RUNNING"
            for record in queue["tasks"].values()
        ):
            raise QueueError("phase slices cannot bind while REMEDIATE work is running")
        if not isinstance(request, dict) or set(request) != PHASE_SLICE_REQUEST_FIELDS:
            raise QueueError("phase-slice request fields mismatch")
        if request.get("schema_version") != PHASE_SLICE_REQUEST_SCHEMA:
            raise QueueError("phase-slice request schema mismatch")
        if (
            request.get("queue_id") != queue["queue_id"]
            or request.get("plan_digest") != queue.get("plan_digest")
            or request.get("target_bindings_digest") != queue.get("target_bindings_digest")
            or request.get("binding_revision") != queue["revision"]
            or request.get("engine_sha256") != engine_sha256()
        ):
            raise QueueError("phase-slice request authority binding mismatch")
        _string(request.get("creator"), "phase-slice creator", pattern=SLUG)
        _string(request.get("rationale"), "phase-slice rationale")
        parse_time(request.get("issued_at"), "phase-slice issued_at")
        if (
            request.get("remediation_authority") is not False
            or request.get("sensitive_data_included") is not False
            or request.get("raw_session_content_included") is not False
        ):
            raise QueueError("phase-slice request cannot grant remediation or include governed content")
        finding_id = _string(
            request.get("parent_finding_id"), "phase-slice parent_finding_id", pattern=FINDING_ID,
        )
        if finding_id not in selected_actionable_finding_records(queue):
            raise QueueError("phase-slice parent is outside the selected prebinding scope")
        parent_task_id = f"REMEDIATE-FINDING-{finding_id}"
        parent_record = queue["tasks"].get(parent_task_id)
        if not isinstance(parent_record, dict):
            raise QueueError("phase-slice parent Finding task is unavailable")
        parent = parent_record["definition"].get("finding_binding")
        if (
            not isinstance(parent, dict)
            or parent.get("finding_action") != "approval_required"
            or parent.get("targets_bound") is not True
            or parent_record.get("status") not in {"PENDING", "WAITING_APPROVAL"}
            or parent_record.get("approval") is not None
        ):
            raise QueueError("phase-slice parent must be a frozen unapproved approval-required Finding")
        if any(
            binding.get("parent_finding_id") == finding_id
            for binding in queue["phase_slice_bindings"]
        ):
            raise QueueError("phase-slice parent already has an append-only binding")
        validate_current_lineage(queue)
        validate_current_prehashes(parent)
        parent_digest = parent_finding_binding_digest(parent)
        if request.get("parent_binding_digest") != parent_digest:
            raise QueueError("phase-slice request parent binding drifted")
        raw_slices = request.get("slices")
        if not isinstance(raw_slices, list) or not raw_slices:
            raise QueueError("phase-slice request requires non-empty slices")
        parent_targets = _str_list(
            parent.get("target_realpaths"), "phase-slice parent targets", nonempty=True,
        )
        parent_resources = validate_resource_bindings(
            parent.get("resource_bindings", []), sample_current=True,
        )
        parent_resources_by_id = {row["resource_id"]: row for row in parent_resources}
        parent_hashes = parent.get("current_pre_hashes")
        if not isinstance(parent_hashes, dict):
            raise QueueError("phase-slice parent pre-hashes are unavailable")
        covered: set[str] = set()
        covered_resources: set[str] = set()
        children: list[dict[str, Any]] = []
        stamp = now()
        for index, raw_slice in enumerate(raw_slices):
            phase, user_action_class = normalize_phase_slice_request_action(
                raw_slice, label=f"phase-slice request slice[{index}]",
            )
            targets = _str_list(
                raw_slice.get("target_realpaths"),
                f"phase-slice request slice[{index}].target_realpaths", nonempty=True,
            )
            for target in targets:
                if not Path(target).is_absolute() or os.path.realpath(target) != target:
                    raise QueueError(f"phase-slice request uses non-canonical target: {target}")
            target_set = set(targets)
            if not target_set.issubset(set(parent_targets)):
                raise QueueError("phase-slice request contains a superset or disjoint target")
            if targets != [target for target in parent_targets if target in target_set]:
                raise QueueError("phase-slice request target order differs from the parent")
            if covered.intersection(target_set):
                raise QueueError("phase-slice request contains duplicate or overlapping targets")
            covered.update(target_set)
            resource_ids = _str_list(
                raw_slice.get("resource_ids", []),
                f"phase-slice request slice[{index}].resource_ids",
            )
            if (
                not set(resource_ids).issubset(parent_resources_by_id)
                or covered_resources.intersection(resource_ids)
            ):
                raise QueueError("phase-slice request typed resources overlap or escape parent")
            covered_resources.update(resource_ids)
            resource_bindings = [parent_resources_by_id[item] for item in resource_ids]
            if phase == "A3":
                for target in targets:
                    validate_a3_project_target(Path(queue["project_root"]), target)
            child = {
                "schema_version": PHASE_SLICE_SCHEMA,
                "queue_id": queue["queue_id"],
                "catalog_sha256": queue["catalog_sha256"],
                "parent_finding_id": finding_id,
                "parent_task_id": parent_task_id,
                "slice_id": stable_phase_slice_id(
                    finding_id, parent_digest, phase, targets,
                    resource_ids if parent_resources else None,
                ),
                "phase": phase,
                "user_action_class": user_action_class,
                "target_realpaths": targets,
                "current_pre_hashes": {target: parent_hashes[target] for target in targets},
                "compensation_scope": parent["compensation_scope"],
                "parent_binding_digest": parent_digest,
                "slice_plan_digest": "",
                "slice_prehash_digest": "",
                "idempotency_key": "",
                "audit_id": parent["audit_id"],
                "artifact_set_sha256": parent["artifact_set_sha256"],
                "finding_snapshot_sha256": parent["finding_snapshot_sha256"],
                "created_at": stamp,
            }
            if parent_resources:
                child["resource_bindings"] = resource_bindings
            child["slice_plan_digest"] = phase_slice_plan_digest(child)
            child["slice_prehash_digest"] = sha256_bytes(canonical_json(
                {"filesystem": child["current_pre_hashes"], "resources": binding_resource_hashes(child)}
                if parent_resources else child["current_pre_hashes"]
            ))
            child["idempotency_key"] = phase_slice_idempotency_key(child)
            children.append(child)
        if covered != set(parent_targets):
            raise QueueError("phase-slice request must partition every frozen parent target")
        if covered_resources != set(parent_resources_by_id):
            raise QueueError("phase-slice request must partition every frozen typed resource")
        if len({child["slice_id"] for child in children}) != len(children):
            raise QueueError("phase-slice request generated duplicate stable slice IDs")
        children.sort(key=lambda item: item["slice_id"])
        queue["phase_slice_bindings"].extend(children)
        queue["phase_slice_bindings_digest"] = sha256_bytes(
            canonical_json(queue["phase_slice_bindings"])
        )
        queue["phase_slices_digest"] = queue["phase_slice_bindings_digest"]
        parent_record["status"] = "SKIPPED"
        parent_record["approval"] = None
        parent_record["lease"] = None
        parent_record["result"] = None
        barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
        if parent_task_id not in barrier:
            raise QueueError("phase-slice parent is absent from the apply barrier")
        barrier.remove(parent_task_id)
        for child in children:
            task_id = phase_slice_task_id(finding_id, child["slice_id"])
            if task_id in queue["tasks"] or task_id in barrier:
                raise QueueError("phase-slice task collision")
            definition = {
                "id": task_id,
                "title": f"Remediate {finding_id} phase {child['slice_id']}",
                "stage": "REMEDIATE", "applies_to": ["REMEDIATE"],
                "kind": "finding-remediation-slice", "owner": parent["owner"],
                "action_class": child["phase"], "depends_on": ["REMEDIATE-PREHASH-CHECK"],
                "domains": [parent["domain"]], "handler": None, "required": True,
                "timeout_seconds": 180, "max_attempts": 2,
                "failure_policy": "block_dependents", "output_contract": "redacted-evidence-v1",
                "dynamic": True, "phase_slice_binding": child,
            }
            queue["tasks"][task_id] = task_record(definition)
            barrier.append(task_id)
            append_event(
                queue, "PHASE_SLICE_BOUND", task_id,
                f"parent={finding_id}; phase={child['phase']}; targets={len(child['target_realpaths'])}",
            )
        return children

    return mutate(path, revision, operation)


def adopt_external_receipt(
    path: Path, packet_path: Path, revision: int,
) -> dict[str, Any]:
    """Adopt one exact already-applied A4 receipt without touching its targets."""
    fields = {
        "schema_version", "operation", "decision", "queue_id", "queue_path",
        "binding_revision", "queue_sha256", "catalog_sha256", "engine_sha256",
        "audit_id", "artifact_set_sha256", "finding_snapshot_sha256",
        "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest",
        "task_id", "slice_id", "slice_plan_digest", "slice_prehash_digest",
        "original_pre_hashes", "current_posts", "portable_sources",
        "approval_sha256", "external_executor_sha256", "authorization_path",
        "authorization_sha256", "receipt_path", "receipt_sha256", "receipt_schema",
        "platform_permission_evidence_sha256", "one_time", "replay_key",
        "approval_authority", "mutation_authority", "sensitive_data_included",
        "raw_session_content_included",
    }
    with locked(path):
        queue, queue_sha = read_private_json_with_sha(path)
        validate_queue_data(queue, path=path)
        packet, packet_sha = read_private_json_with_sha(packet_path)
        if not isinstance(packet, dict) or set(packet) != fields:
            raise QueueError("external receipt adoption packet fields mismatch")
        if (
            packet.get("schema_version") != EXTERNAL_RECEIPT_ADOPTION_SCHEMA
            or packet.get("operation") != EXTERNAL_RECEIPT_ADOPTION_OPERATION
            or packet.get("decision") != "evidence_adopted"
            or packet.get("one_time") is not True
            or packet.get("approval_authority") is not False
            or packet.get("mutation_authority") is not False
            or packet.get("sensitive_data_included") is not False
            or packet.get("raw_session_content_included") is not False
        ):
            raise QueueError("external receipt adoption cannot grant authority")
        if (
            packet.get("queue_id") != queue["queue_id"]
            or packet.get("queue_path") != str(path)
            or packet.get("binding_revision") != revision
            or queue.get("revision") != revision
            or packet.get("queue_sha256") != queue_sha
            or packet.get("catalog_sha256") != queue["catalog_sha256"]
            or packet.get("engine_sha256") != engine_sha256()
            or packet.get("audit_id") != queue["audit_lineage"]["audit_id"]
            or packet.get("artifact_set_sha256") != queue["audit_lineage"]["artifact_set_sha256"]
            or packet.get("finding_snapshot_sha256") != queue["finding_snapshot_sha256"]
            or packet.get("plan_digest") != queue.get("plan_digest")
            or packet.get("target_bindings_digest") != queue.get("target_bindings_digest")
            or packet.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest")
        ):
            raise QueueError("external receipt adoption Queue or lineage drift")
        task_id = _string(packet.get("task_id"), "adoption task_id", pattern=SLUG)
        record = queue["tasks"].get(task_id)
        binding = record.get("definition", {}).get("phase_slice_binding") if isinstance(record, dict) else None
        if (
            not isinstance(binding, dict)
            or record.get("status") != "READY"
            or record.get("lease") is not None
            or record.get("result") is not None
            or (record.get("approval") or {}).get("decision") != "approved"
            or binding.get("phase") != "A4"
            or binding.get("slice_id") != packet.get("slice_id")
            or binding.get("slice_plan_digest") != packet.get("slice_plan_digest")
            or binding.get("slice_prehash_digest") != packet.get("slice_prehash_digest")
            or binding.get("current_pre_hashes") != packet.get("original_pre_hashes")
        ):
            raise QueueError("external receipt adoption requires one approved READY A4 slice")
        scope = validate_prebinding_finding_scope(queue)
        if scope is None or binding.get("parent_finding_id") not in scope["selected_finding_ids"]:
            raise QueueError("external receipt adoption task is outside selected scope")
        if packet.get("approval_sha256") != sha256_bytes(canonical_json(record["approval"])):
            raise QueueError("external receipt adoption approval drift")
        auth_path = Path(packet.get("authorization_path", ""))
        receipt_path = Path(packet.get("receipt_path", ""))
        authorization, auth_sha = read_private_json_with_sha(auth_path)
        receipt, receipt_sha = read_private_json_with_sha(receipt_path)
        if (
            auth_sha != packet.get("authorization_sha256")
            or receipt_sha != packet.get("receipt_sha256")
            or receipt.get("schema_version") != packet.get("receipt_schema")
            or packet.get("receipt_schema") != EXTERNAL_RECEIPT_SCHEMA
            or receipt.get("authorization_sha256") != auth_sha
            or receipt.get("queue_id") != queue["queue_id"]
            or receipt.get("target_bindings_digest") != queue["target_bindings_digest"]
            or receipt.get("live_mutated") is not True
            or any(receipt.get(field) is not False for field in (
                "global_agents_mutated", "other_agent_files_mutated", "skills_mutated",
                "memory_mutated", "current_mutated", "cleanup_mutated",
            ))
        ):
            raise QueueError("external receipt adoption evidence drift")
        _sha_or_none(packet.get("external_executor_sha256"), "external executor sha256")
        _sha_or_none(packet.get("platform_permission_evidence_sha256"), "platform permission evidence sha256")
        expected_replay = sha256_bytes(canonical_json({
            "queue_id": queue["queue_id"], "revision": revision, "task_id": task_id,
            "receipt_sha256": receipt_sha, "authorization_sha256": auth_sha,
        }))
        if packet.get("replay_key") != expected_replay:
            raise QueueError("external receipt adoption replay key drift")
        posts = packet.get("current_posts")
        sources = packet.get("portable_sources")
        targets = binding["target_realpaths"]
        if not isinstance(posts, list) or not isinstance(sources, list) or len(posts) != len(targets) or len(sources) != len(targets):
            raise QueueError("external receipt adoption target evidence is incomplete")
        receipt_posts = {row.get("target_realpath"): row for row in receipt.get("targets", []) if isinstance(row, dict)}
        for target, post, source in zip(targets, posts, sources):
            if post.get("target_realpath") != target or source.get("target_realpath") != target:
                raise QueueError("external receipt adoption target order drift")
            target_path = Path(target)
            source_path = Path(source.get("source_realpath", ""))
            if target_path.is_symlink() or source_path.is_symlink() or not target_path.is_file() or not source_path.is_file():
                raise QueueError("external receipt adoption requires regular files")
            target_info = target_path.stat(follow_symlinks=False); source_info = source_path.stat(follow_symlinks=False)
            current_hash = sha256_file(target_path); source_hash = sha256_file(source_path)
            if (
                current_hash != post.get("post_sha256")
                or stat.S_IMODE(target_info.st_mode) != post.get("post_mode")
                or target_info.st_size != post.get("post_size")
                or source_hash != source.get("source_sha256")
                or stat.S_IMODE(source_info.st_mode) != source.get("source_mode")
                or source_info.st_size != source.get("source_size")
                or current_hash != source_hash
                or receipt_posts.get(target, {}).get("post_sha256") != current_hash
                or receipt_posts.get(target, {}).get("post_mode") != post.get("post_mode")
                or receipt_posts.get(target, {}).get("post_size") != post.get("post_size")
                or current_hash == binding["current_pre_hashes"][target]
            ):
                raise QueueError("external receipt adoption post-state drift")
        record["status"] = "SUCCEEDED"
        record["result"] = {
            "schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": "SUCCEEDED",
            "redacted_summary": "Adopted one exact platform-applied receipt; no target was written by Queue adoption.",
            "evidence_refs": [f"external-receipt-sha256:{receipt_sha}", f"adoption-packet-sha256:{packet_sha}"],
            "sensitive_data_included": False, "raw_session_content_included": False,
            "runtime_mutation": True,
            "verification_evidence": ["exact-post-state", "portable-live-byte-parity", "excluded-boundaries-false"],
        }
        record["lease"] = None
        append_event(queue, "EXTERNAL_RECEIPT_ADOPTED", task_id, f"receipt_sha256={receipt_sha}; target_writes=0")
        refresh(queue)
        queue["revision"] += 1; queue["updated_at"] = now()
        validate_queue_data(queue, path=path)
        atomic_write(path, queue)
        return queue


def enqueue_findings(path: Path, findings_path: Path, revision: int) -> dict[str, Any]:
    findings_path = findings_path.resolve()
    def operation(queue: dict[str, Any]) -> None:
        if queue["target_mode"] != "REMEDIATE" or queue["tasks"]["AUDIT-VALIDATE-ARTIFACTS"]["status"] != "SUCCEEDED":
            raise QueueError("findings require a REMEDIATE queue and successful canonical audit validation")
        audit = Path(queue["audit_directory"]).resolve()
        if findings_path != audit / "FINDINGS.jsonl" or findings_path.is_symlink():
            raise QueueError("findings must be canonical FINDINGS.jsonl in the bound audit directory")
        lineage = _audit_lineage(audit)
        rows = _read_findings(findings_path)
        snapshot = sha256_file(findings_path)
        prior = queue.get("finding_snapshot_sha256")
        if prior is not None and prior != snapshot:
            raise QueueError("finding snapshot drift after first ingestion")
        active = [row for row in rows if row["status"] != "fixed"]
        created: list[str] = []
        for row in active:
            task_id = f"REMEDIATE-FINDING-{row['id']}"
            if task_id in queue["tasks"]:
                continue
            action = row["action_class"]
            action_class = "A2" if action in {"auto_fix_safe", "manual_only"} else "A3"
            binding = {
                "audit_id": lineage["audit_id"], "artifact_set_sha256": lineage["artifact_set_sha256"],
                "finding_snapshot_sha256": snapshot, "finding_id": row["id"], "domain": row["domain"],
                "severity": row["severity"], "owner": row["owner"], "root_cause": row["root_cause"],
                "recommended_fix": row["recommended_fix"],
                "finding_action": action, "verification": row["verification"],
                "target_realpaths": [], "current_pre_hashes": {},
                "compensation_scope": row["scope"], "targets_bound": False,
            }
            binding["finding_plan_digest"] = sha256_bytes(canonical_json({
                "recommended_fix": row["recommended_fix"], "verification": row["verification"],
                "target_realpaths": binding["target_realpaths"], "compensation_scope": binding["compensation_scope"],
            }))
            binding["prehash_digest"] = sha256_bytes(canonical_json(binding["current_pre_hashes"]))
            binding["idempotency_key"] = sha256_bytes(canonical_json([queue["queue_id"], row["id"], queue["catalog_sha256"], snapshot]))
            definition = {
                "id": task_id, "title": f"Remediate {row['id']}", "stage": "REMEDIATE", "applies_to": ["REMEDIATE"],
                "kind": "finding-remediation", "owner": row["owner"], "action_class": action_class,
                "depends_on": ["REMEDIATE-PREHASH-CHECK"], "domains": [row["domain"]], "handler": None,
                "required": True, "timeout_seconds": 180, "max_attempts": 2,
                "failure_policy": "block_dependents", "output_contract": "redacted-evidence-v1",
                "dynamic": True, "finding_binding": binding,
            }
            status = "MANUAL_CHECK" if action == "manual_only" else "PENDING"
            queue["tasks"][task_id] = task_record(definition, status)
            created.append(task_id)
        barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
        for task_id in created:
            if task_id not in barrier:
                barrier.append(task_id)
        queue["audit_lineage"] = lineage
        queue["finding_snapshot_sha256"] = snapshot
        ingest = queue["tasks"]["REMEDIATE-INGEST-FINDINGS"]
        ingest["status"] = "SUCCEEDED"
        ingest["result"] = {"schema_version": RESULT_SCHEMA, "task_id": "REMEDIATE-INGEST-FINDINGS", "outcome": "SUCCEEDED", "redacted_summary": f"Ingested {len(active)} active findings.", "evidence_refs": [f"audit:{lineage['audit_id']}", f"findings-sha256:{snapshot}"], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": False}
        # Backward-compatible fail-closed bridge for catalogs predating the
        # explicit target-binding task.  New catalogs always bind from the
        # REMEDIATE-TARGET-BINDINGS result, not from audit-schema requirements.
        if "REMEDIATE-TARGET-BINDINGS" not in queue["tasks"]:
            legacy_bindings = [
                {"finding_id": row["id"], "target_realpaths": row.get("target_realpaths"), "current_pre_hashes": row.get("current_pre_hashes"), "compensation_scope": row.get("compensation_scope")}
                for row in active if row["action_class"] in {"auto_fix_safe", "approval_required"}
            ]
            if legacy_bindings and all(item["target_realpaths"] is not None and item["current_pre_hashes"] is not None and item["compensation_scope"] is not None for item in legacy_bindings):
                apply_target_bindings(queue, legacy_bindings)
        if not active:
            for task_id in (
                "REMEDIATE-PLAN", "REMEDIATE-TARGET-BINDINGS", "REMEDIATE-APPROVAL-GATE",
                "REMEDIATE-PREHASH-CHECK", "REMEDIATE-APPLY-BARRIER", "REMEDIATE-PROJECT-RECORD",
                "REMEDIATE-RUNTIME-MEMORY-SYNC", "REMEDIATE-REFRESH-MANIFESTS",
                "REMEDIATE-SYNC-LIVE", "REMEDIATE-SAFE-CLEANUP",
            ):
                if task_id in queue["tasks"]:
                    queue["tasks"][task_id]["status"] = "SKIPPED"
        append_event(queue, "FINDINGS_ENQUEUED", "REMEDIATE-INGEST-FINDINGS", f"active={len(active)}; created={len(created)}; audit_id={lineage['audit_id']}")
    return mutate(path, revision, operation)[0]


def output(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2))


def add_output_options(parser: argparse.ArgumentParser) -> None:
    formats = parser.add_mutually_exclusive_group()
    formats.add_argument("--full", action="store_true", help="Emit the full validated Queue ledger.")
    formats.add_argument("--summary", action="store_true", help="Emit only the compact Queue summary.")
    parser.add_argument("--task", help="Include one compact task view in the receipt.")
    parser.add_argument("--event", action="append", help="Filter the bounded event window by event name; repeatable.")
    parser.add_argument("--event-limit", type=int, default=5, help="Bound the receipt event window to 0-20 entries.")


def validate_output_options(
    args: argparse.Namespace, queue: dict[str, Any] | None = None,
) -> None:
    """Validate receipt controls before any Queue mutation is attempted."""
    if not hasattr(args, "event_limit"):
        return
    if args.event_limit < 0 or args.event_limit > 20:
        raise QueueError(
            "event limit is outside the supported range",
            error_class="input",
            error_code="EVENT_LIMIT_INVALID",
        )
    if args.full and (args.summary or args.task or args.event or args.event_limit != 5):
        raise QueueError(
            "full output cannot be combined with receipt filters",
            error_class="input",
            error_code="OUTPUT_FILTER_CONFLICT",
        )
    if args.task and queue is not None and args.task not in queue.get("tasks", {}):
        raise QueueError(
            "selected task is unknown",
            error_class="input",
            error_code="TASK_NOT_FOUND",
        )


def prevalidate_cli_output(args: argparse.Namespace) -> None:
    """Resolve task filters read-only before init or any existing-Queue write."""
    validate_output_options(args)
    if not getattr(args, "task", None):
        return
    if args.command in {
        "init", "successor-from-terminated", "successor-from-complete-audit",
    }:
        catalog, _, _ = load_catalog(args.catalog)
        allowed = {
            item["id"] for item in catalog["tasks"]
            if (args.target_mode if args.command == "init" else "AUDIT") in item["applies_to"]
        }
        if args.task not in allowed:
            raise QueueError(
                "selected task is unknown for target mode",
                error_class="input",
                error_code="TASK_NOT_FOUND",
            )
        return
    queue_path = getattr(args, "queue", None)
    if queue_path is not None:
        validate_output_options(args, load_queue(queue_path))


def queue_receipt(
    queue: dict[str, Any], queue_path: Path, operation: str, args: argparse.Namespace,
    *, extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    validate_output_options(args, queue)
    if args.full:
        # bind-phase-slices historically returned a wrapper containing both
        # the full Queue and the generated binding set.  Preserve that exact
        # opt-in surface while compact mode uses one receipt.
        return {"queue": queue, **extra} if extra else queue
    failure = queue.get("failure_summary") or {}
    events = queue.get("events", [])
    if args.event:
        accepted = set(args.event)
        events = [event for event in events if event.get("event") in accepted]
    event_window = [] if args.summary else [
        {
            "seq": event["seq"],
            "timestamp": event["timestamp"],
            "event": event["event"],
            "task_id": event["task_id"],
        }
        for event in events[-args.event_limit:]
    ] if args.event_limit else []
    receipt: dict[str, Any] = {
        "schema_version": RECEIPT_SCHEMA,
        "ok": True,
        "operation": operation,
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path.resolve()),
        "queue_sha256": f"sha256:{sha256_file(queue_path.resolve())}",
        "run_id": queue["run_id"],
        "revision": queue["revision"],
        "target_mode": queue["target_mode"],
        "state": queue["state"],
        "current_stage": queue["current_stage"],
        "counts": queue["counts"],
        "next_tasks": [
            {
                "task_id": item["task_id"],
                "status": item["status"],
                "action_class": queue["tasks"][item["task_id"]]["definition"]["action_class"],
                "platform_permission_required": (
                    queue["tasks"][item["task_id"]]["definition"]["action_class"]
                    in {"A3", "A4"}
                ),
            }
            for item in next_tasks(queue)
        ],
        "error_class": failure.get("error_class"),
        "error_code": failure.get("error_code"),
        "last_failed_task": failure.get("last_failed_task"),
        "event_window": event_window,
    }
    if args.task and not args.summary:
        record = queue["tasks"].get(args.task)
        if record is None:  # defensive; prevalidation and the call above reject this
            raise QueueError("selected task is unknown", error_class="input", error_code="TASK_NOT_FOUND")
        evidence = record.get("command_evidence") or {}
        receipt["selected_task"] = {
            "task_id": args.task,
            "status": record["status"],
            "attempts": record["attempts"],
            "stage": record["definition"]["stage"],
            "owner": record["definition"]["owner"],
            "action_class": record["definition"]["action_class"],
            "platform_permission_required": (
                record["definition"]["action_class"] in {"A3", "A4"}
            ),
            "error_class": evidence.get("error_class"),
            "error_code": evidence.get("error_code"),
        }
    if extra:
        if operation == "bind-phase-slices" and "phase_slice_bindings" in extra:
            bindings = extra["phase_slice_bindings"]
            receipt["phase_slice_binding_count"] = len(bindings)
            receipt["phase_slice_bindings_digest"] = queue.get(
                "phase_slice_bindings_digest",
            )
        else:
            receipt.update(extra)
    return receipt


def emit_queue(
    queue: dict[str, Any], queue_path: Path, operation: str, args: argparse.Namespace,
    *, extra: dict[str, Any] | None = None,
) -> None:
    output(queue_receipt(queue, queue_path, operation, args, extra=extra))


def compatible_resume_engine(
    path: Path, authorization_path: Path, revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Record one plan-bound engine handover without replacing Queue lineage."""
    authorization_path = authorization_path.resolve()
    authorization = read_private_json(authorization_path)
    authorization_sha256 = sha256_file(authorization_path)

    def operation(queue: dict[str, Any]) -> None:
        if not isinstance(authorization, dict) or set(authorization) != ENGINE_RESUME_FIELDS - {"authorization_sha256"}:
            raise QueueError("engine resume authorization fields mismatch")
        new_engine = engine_sha256()
        if (
            authorization.get("schema_version") != ENGINE_RESUME_SCHEMA
            or authorization.get("operation") != "compatible-resume"
            or authorization.get("decision") != "approved"
            or authorization.get("queue_id") != queue["queue_id"]
            or authorization.get("queue_path") != str(path.resolve())
            or authorization.get("queue_revision") != queue["revision"]
            or authorization.get("queue_pre_sha256") != expected_queue_sha256
            or authorization.get("catalog_sha256") != queue["catalog_sha256"]
            or authorization.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
            or authorization.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
            or authorization.get("plan_digest") != queue.get("plan_digest")
            or authorization.get("old_engine_sha256") not in COMPATIBLE_ENGINE_PREDECESSORS
            or authorization.get("new_engine_sha256") != new_engine
            or authorization.get("excluded_actions") != ENGINE_RESUME_EXCLUSIONS
            or authorization.get("expires_on_drift") is not True
            or authorization.get("sensitive_data_included") is not False
            or authorization.get("raw_session_content_included") is not False
        ):
            raise QueueError("engine resume authorization does not match exact Queue lineage")
        _string(authorization.get("approver"), "engine resume approver", pattern=SLUG)
        _string(authorization.get("rationale"), "engine resume rationale")
        _sha_or_none(authorization.get("approval_evidence_sha256"), "engine resume approval evidence")
        parse_time(authorization.get("issued_at"), "engine resume issued_at")
        if sha256_file(path.resolve()) != expected_queue_sha256:
            raise QueueError("Queue changed before compatible engine resume")
        if queue.get("target_mode") != "REMEDIATE" or queue.get("current_stage") != "REMEDIATE":
            raise QueueError("compatible engine resume requires active REMEDIATE Queue")
        if queue["tasks"]["REMEDIATE-TARGET-BINDINGS"].get("status") != "READY":
            raise QueueError("compatible engine resume must precede target binding")
        if any(record.get("lease") is not None or record.get("approval") is not None for record in queue["tasks"].values()):
            raise QueueError("compatible engine resume cannot cross a lease or approval")
        if queue.get("engine_transitions"):
            raise QueueError("compatible engine resume is single-use")
        marker = dict(authorization)
        marker["authorization_sha256"] = authorization_sha256
        queue["engine_transitions"] = [marker]
        append_event(
            queue, ENGINE_RESUME_EVENT, "REMEDIATE-TARGET-BINDINGS",
            f"old_engine={marker['old_engine_sha256'][:16]}; new_engine={new_engine[:16]}; plan_unchanged=true",
        )

    return mutate(
        path, revision, operation, expected_queue_sha256=expected_queue_sha256,
    )[0]
