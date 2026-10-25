

def terminate_double_expired_a3_terminal_supersede_v1(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Terminally supersede the exact two-lease interrupted A3 source."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if queue.get("revision") != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("double-expired terminal revision or Queue pre-hash drifted")
        authorization, authorization_sha = read_private_json_with_sha(
            authorization_path,
        )
        authorization = validate_double_expired_a3_terminal_supersede_authorization(
            authorization, queue, path,
        )
        source = json.loads(json.dumps(queue))
        evidence = {
            field: json.loads(json.dumps(authorization[field]))
            for field in DOUBLE_EXPIRED_A3_TERMINATION_EVIDENCE_FIELDS
        }
        preserved = successful_result_hashes(queue)
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code=DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_REASON,
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=preserved,
            double_expired_a3_terminal_evidence=evidence,
        )
        # Re-sample the immutable source bindings and filesystem post-state
        # immediately before publication.  Any change leaves the source bytes
        # untouched because atomic_write has not yet been reached.
        resampled = double_expired_a3_terminal_supersede_contract(source, path)
        for field in DOUBLE_EXPIRED_A3_TERMINATION_EVIDENCE_FIELDS:
            if resampled.get(field) != evidence.get(field):
                raise QueueError(
                    f"double-expired terminal post-state drifted: {field}"
                )
        return _write_double_expired_a3_terminal_queue(path, queue)


def recover_superseded_cancel(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Recover only the exact invalid ledger emitted by the legacy global cancel."""
    _sha_or_none(expected_queue_sha256, "expected legacy Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if queue.get("revision") != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("legacy recovery revision or Queue pre-hash drifted")
        authorization, authorization_sha = read_private_json_with_sha(authorization_path)
        preserved = _validate_legacy_supersede_authorization(
            authorization, queue, path,
        )
        legacy_context = {
            "legacy_cancel_recovery": True,
            "source_revision": queue["revision"],
            "cancel_event_seq": len(queue["events"]),
            "legacy_authorized_source_revision": authorization["expected_revision"],
            "legacy_authorized_source_queue_sha256": authorization["old_queue_pre_sha256"],
            "legacy_authorized_source_state": authorization["expected_state"],
            "legacy_authorized_event_count": authorization["event_count"],
            "legacy_engine_sha256": authorization["engine_sha256"],
        }
        validate_queue_data(
            queue, path=path, _legacy_cancel_marker=legacy_context,
        )
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code="legacy-cancel-recovery",
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=preserved,
            legacy_cancel_recovery=True,
            legacy_authorized_source_revision=authorization["expected_revision"],
            legacy_authorized_source_queue_sha256=authorization["old_queue_pre_sha256"],
            legacy_engine_sha256=authorization["engine_sha256"],
        )
        return _write_terminated_queue(path, queue)


def cancel(path: Path, revision: int, task_id: str | None = None) -> dict[str, Any]:
    if task_id is None:
        with locked(path):
            queue, source_sha = read_private_json_with_sha(path)
            validate_queue_data(queue, path=path)
            if queue["revision"] != revision:
                raise QueueError(f"stale revision: expected {revision}, current {queue['revision']}")
            envelope = {
                "operation": "cancel",
                "queue_id": queue["queue_id"],
                "run_id": queue["run_id"],
                "queue_path": str(path),
                "binding_revision": revision,
                "queue_pre_sha256": source_sha,
            }
            authority = sha256_bytes(canonical_json(envelope))
            _termination_marker(
                queue, path, source_sha,
                disposition="cancelled",
                reason_code="explicit-cancellation",
                authorization_sha256=authority,
                approval_evidence_sha256=sha256_bytes(b"cli-expected-revision-cancel"),
                preserved_successful_result_hashes=successful_result_hashes(queue),
            )
            return _write_terminated_queue(path, queue)

    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] in TERMINAL:
            raise QueueError("task is missing or already terminal")
        record["status"] = "CANCELLED"
        record["lease"] = None
        append_event(queue, "TASK_CANCELLED", task_id, "explicit cancellation")
    return mutate(path, revision, operation)[0]


def reconcile(path: Path, revision: int, at: dt.datetime | None = None) -> dict[str, Any]:
    at = at or dt.datetime.now(dt.timezone.utc)
    def operation(queue: dict[str, Any]) -> None:
        changed = 0
        for task_id, record in queue["tasks"].items():
            if record["status"] != "RUNNING":
                continue
            lease = record.get("lease") or {}
            if parse_time(lease.get("expires_at"), f"{task_id}.lease.expires_at") > at:
                continue
            if record["attempts"] >= record["definition"]["max_attempts"]:
                record["status"] = "BLOCKED"
            elif record["definition"]["action_class"] in {"A3", "A4"}:
                record["status"] = "WAITING_APPROVAL"
                record["approval"] = None
            else:
                record["status"] = "PENDING"
            record["lease"] = None
            changed += 1
            append_event(queue, "LEASE_EXPIRED", task_id, f"new_status={record['status']}")
        append_event(queue, "QUEUE_RECONCILED", None, f"expired_leases={changed}")
    return mutate(path, revision, operation)[0]


def _audit_lineage(audit: Path) -> dict[str, Any]:
    hashes: dict[str, str] = {}
    for name in EXPECTED_AUDIT_FILES:
        path = audit / name
        if path.is_symlink() or not path.is_file():
            raise QueueError(f"canonical audit artifact missing: {name}")
        hashes[name] = sha256_file(path)
    status = read_json(audit / "G01-G15-STATUS.json")
    audit_id = _string(status.get("audit_id"), "audit_id", pattern=SLUG)
    return {"audit_id": audit_id, "artifact_hashes": hashes, "artifact_set_sha256": sha256_bytes(canonical_json(hashes))}


def _read_findings(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = strict_json_text(line, f"{path}:{number}")
        if not isinstance(row, dict):
            raise QueueError(f"finding row {number} must be an object")
        finding_id = _string(row.get("id"), f"finding[{number}].id", pattern=FINDING_ID)
        domain = row.get("domain")
        if domain not in DOMAINS or not finding_id.startswith(domain + "-"):
            raise QueueError(f"finding[{number}] domain mismatch")
        if row.get("severity") not in SEVERITIES or row.get("status") not in FINDING_STATUSES or row.get("action_class") not in FINDING_ACTIONS:
            raise QueueError(f"finding[{number}] lifecycle fields are invalid")
        for field in ("root_cause", "owner", "recommended_fix", "verification", "scope"):
            _string(row.get(field), f"finding[{number}].{field}")
        rows.append(row)
    if len({row["id"] for row in rows}) != len(rows):
        raise QueueError("duplicate Finding ID")
    return rows


def validate_current_lineage(queue: dict[str, Any]) -> None:
    expected = queue.get("audit_lineage")
    if not expected:
        raise QueueError("remediation has no bound audit lineage")
    current = _audit_lineage(Path(queue["audit_directory"]).resolve())
    if current != expected or sha256_file(Path(queue["audit_directory"]) / "FINDINGS.jsonl") != queue.get("finding_snapshot_sha256"):
        raise QueueError("bound audit artifacts or finding snapshot drifted")


def _fresh_audit_supplement_module() -> Any:
    path = Path(__file__).resolve().with_name("generate_fresh_audit_supplement.py")
    spec = importlib.util.spec_from_file_location("fresh_audit_supplement", path)
    if spec is None or spec.loader is None:
        raise QueueError("fresh audit supplement validator is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _supplement_roots(queue: dict[str, Any]) -> tuple[Path, Path]:
    portable = Path(queue["project_root"]).resolve() / "portable-runtime/.codex/agents"
    live = Path.home() / ".codex/agents"
    return portable, live


def validate_audit_supplements(queue: dict[str, Any]) -> None:
    """Require each append-only supplement to remain current and immutable."""
    supplements = queue.get("audit_supplements", [])
    if not isinstance(supplements, list):
        raise QueueError("audit supplements must be an append-only array")
    seen: set[str] = set()
    portable, live = _supplement_roots(queue)
    module = _fresh_audit_supplement_module() if supplements else None
    for index, row in enumerate(supplements):
        if not isinstance(row, dict) or set(row) != {
            "schema_version", "audit_id", "directory", "artifact_hashes",
            "finding_ids", "target_bindings_digest",
        }:
            raise QueueError(f"audit supplement fields are invalid: {index}")
        if row.get("schema_version") != FRESH_AUDIT_SUPPLEMENT_SCHEMA:
            raise QueueError("audit supplement schema is invalid")
        audit_id = _string(row.get("audit_id"), "audit supplement audit_id", pattern=SLUG)
        if audit_id in seen:
            raise QueueError("duplicate audit supplement id")
        seen.add(audit_id)
        directory = Path(_string(row.get("directory"), "audit supplement directory", limit=4096))
        if not directory.is_absolute() or directory.is_symlink() or not directory.is_dir():
            raise QueueError("audit supplement directory is invalid")
        if audit_id in {(queue.get("audit_lineage") or {}).get("audit_id"), (queue.get("post_audit_lineage") or {}).get("audit_id")}:
            raise QueueError("audit supplement cannot amend a bound lineage")
        try:
            current = module.validate_supplement(queue, directory, portable, live)
        except Exception as exc:
            raise QueueError("audit supplement evidence or lineage drifted") from exc
        if (
            row.get("artifact_hashes") != current["artifact_hashes"]
            or row.get("finding_ids") != current["finding_ids"]
            or row.get("target_bindings_digest") != current["target_bindings_digest"]
        ):
            raise QueueError("audit supplement immutable bindings drifted")


def record_audit_supplement(path: Path, directory: Path, revision: int) -> dict[str, Any]:
    """Append one validated evidence-only supplement to the existing Queue."""
    directory = directory.resolve()
    def operation(queue: dict[str, Any]) -> None:
        if queue["target_mode"] != "REMEDIATE":
            raise QueueError("audit supplement requires a REMEDIATE queue")
        portable, live = _supplement_roots(queue)
        module = _fresh_audit_supplement_module()
        try:
            current = module.validate_supplement(queue, directory, portable, live)
        except Exception as exc:
            raise QueueError("audit supplement rejected before Queue write") from exc
        entry = {
            "schema_version": FRESH_AUDIT_SUPPLEMENT_SCHEMA,
            "audit_id": current["audit_id"],
            "directory": str(directory),
            "artifact_hashes": current["artifact_hashes"],
            "finding_ids": current["finding_ids"],
            "target_bindings_digest": current["target_bindings_digest"],
        }
        supplements = queue.setdefault("audit_supplements", [])
        if any(item.get("audit_id") == entry["audit_id"] for item in supplements if isinstance(item, dict)):
            raise QueueError("audit supplement already recorded")
        supplements.append(entry)
        append_event(queue, "AUDIT_SUPPLEMENT_RECORDED", None, f"audit_id={entry['audit_id']}; findings={len(entry['finding_ids'])}")
    return mutate(path, revision, operation)[0]


def validate_current_prehashes(binding: dict[str, Any]) -> None:
    if binding.get("finding_action") in {"auto_fix_safe", "approval_required"} and binding.get("targets_bound") is not True:
        raise QueueError(f"Finding targets were not frozen by REMEDIATE-TARGET-BINDINGS: {binding.get('finding_id')}")
    for target, expected in binding.get("current_pre_hashes", {}).items():
        path = Path(target)
        actual = sha256_path(path)
        if actual != expected:
            raise QueueError(f"current target pre-hash drift: {target}")
    # This function is used only before claim/action. Completion validates a
    # separate postcondition receipt, because a migration and service restart
    # intentionally change PostgreSQL state and launchd PID.
    validate_resource_bindings(binding.get("resource_bindings", []), sample_current=True)


def validate_legacy_phase_slice_state(queue: dict[str, Any]) -> set[str]:
    """Validate immutable A3/A4 child bindings derived from one parent Finding."""
    parents: dict[str, tuple[str, dict[str, Any]]] = {}
    children: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for task_id, record in queue["tasks"].items():
        definition = record["definition"]
        parent = definition.get("finding_binding")
        child = definition.get("phase_slice_binding")
        if child is not None and parent is not None:
            raise QueueError(f"phase slice cannot carry two bindings: {task_id}")
        if isinstance(parent, dict) and parent.get("phase_sliced") is True:
            finding_id = _string(parent.get("finding_id"), f"{task_id}.finding_id", pattern=FINDING_ID)
            if finding_id in parents or definition.get("required") is not False:
                raise QueueError(f"invalid phase-sliced parent Finding: {task_id}")
            if record["status"] != "SKIPPED" or record.get("approval") is not None or record.get("lease") is not None:
                raise QueueError(f"phase-sliced parent must be terminal without approval: {task_id}")
            slices = parent.get("phase_slices")
            if not isinstance(slices, list) or not slices:
                raise QueueError(f"phase-sliced parent has no child bindings: {task_id}")
            parents[finding_id] = (task_id, parent)
        if child is not None:
            if not isinstance(child, dict):
                raise QueueError(f"invalid phase slice binding: {task_id}")
            finding_id = _string(child.get("parent_finding_id"), f"{task_id}.parent_finding_id", pattern=FINDING_ID)
            slice_id = _string(child.get("slice_id"), f"{task_id}.slice_id", pattern=SLUG)
            phase = child.get("phase")
            if (
                task_id != phase_slice_task_id(finding_id, slice_id)
                or phase not in PHASE_SLICE_ACTIONS
                or definition.get("action_class") != phase
                or definition.get("required") is not True
                or child.get("finding_id") != finding_id
                or child.get("finding_action") != "approval_required"
                or child.get("targets_bound") is not True
            ):
                raise QueueError(f"invalid phase slice lifecycle: {task_id}")
            targets = _str_list(child.get("target_realpaths"), f"{task_id}.target_realpaths", nonempty=True)
            hashes = validate_bound_targets(targets, child.get("current_pre_hashes"), label=f"{task_id} phase slice")
            expected_plan = sha256_bytes(canonical_json({
                "parent_finding_id": finding_id,
                "slice_id": slice_id,
                "phase": phase,
                "parent_finding_plan_digest": child.get("parent_finding_plan_digest"),
                "recommended_fix": child.get("recommended_fix"),
                "verification": child.get("verification"),
                "target_realpaths": targets,
                "compensation_scope": child.get("compensation_scope"),
            }))
            expected_prehash = sha256_bytes(canonical_json(hashes))
            expected_key = sha256_bytes(canonical_json([
                queue["queue_id"], finding_id, slice_id, phase,
                queue["catalog_sha256"], child.get("finding_snapshot_sha256"),
                expected_plan, expected_prehash,
            ]))
            if (
                child.get("finding_plan_digest") != expected_plan
                or child.get("prehash_digest") != expected_prehash
                or child.get("idempotency_key") != expected_key
            ):
                raise QueueError(f"phase slice lineage mismatch: {task_id}")
            children.setdefault(finding_id, []).append((task_id, child))

    for finding_id, (parent_task_id, parent) in parents.items():
        members = children.get(finding_id, [])
        if not members:
            raise QueueError(f"phase-sliced parent has no executable children: {parent_task_id}")
        expected_parent_fields = (
            "audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "finding_id",
            "domain", "severity", "owner", "root_cause", "recommended_fix",
            "finding_action", "verification",
        )
        parent_targets = set(parent.get("target_realpaths", []))
        seen_targets: set[str] = set()
        seen_slices: set[str] = set()
        stored_slices = sorted(parent.get("phase_slices", []), key=lambda item: item.get("slice_id", ""))
        actual_slices = sorted((item for _, item in members), key=lambda item: item.get("slice_id", ""))
        if canonical_json(stored_slices) != canonical_json(actual_slices):
            raise QueueError(f"phase-sliced parent/child binding mismatch: {parent_task_id}")
        for _, child in members:
            if child.get("slice_id") in seen_slices:
                raise QueueError(f"duplicate phase slice ID for Finding: {finding_id}")
            seen_slices.add(child["slice_id"])
            if child.get("parent_finding_plan_digest") != parent.get("finding_plan_digest"):
                raise QueueError(f"phase slice parent plan mismatch: {finding_id}")
            if any(child.get(field) != parent.get(field) for field in expected_parent_fields):
                raise QueueError(f"phase slice parent lineage mismatch: {finding_id}")
            child_targets = set(child["target_realpaths"])
            if not child_targets.issubset(parent_targets) or seen_targets.intersection(child_targets):
                raise QueueError(f"phase slice target partition is invalid: {finding_id}")
            seen_targets.update(child_targets)
            for target in child_targets:
                if child["current_pre_hashes"].get(target) != parent.get("current_pre_hashes", {}).get(target):
                    raise QueueError(f"phase slice pre-hash mismatch: {target}")
                if child.get("phase") == "A3":
                    validate_a3_project_target(Path(queue["project_root"]), target)
        if seen_targets != parent_targets:
            raise QueueError(f"phase slice target partition is incomplete: {finding_id}")

    if set(children) != set(parents):
        raise QueueError("phase slice child references an unknown parent Finding")
    expected_digest = phase_slice_digest(queue)
    stored_digest = queue.get("phase_slices_digest")
    if expected_digest != stored_digest:
        raise QueueError("phase slice digest drift")
    return {task_id for task_id, _ in parents.values()}


def validate_phase_slice_binding_v1(
    queue: dict[str, Any], parent_task_id: str, parent: dict[str, Any],
    binding: dict[str, Any],
) -> None:
    """Validate one child strictly as a projection of an immutable parent."""
    if frozenset(binding) not in {
        frozenset(PHASE_SLICE_BINDING_LEGACY_FIELDS),
        frozenset(PHASE_SLICE_BINDING_FIELDS),
        frozenset(PHASE_SLICE_BINDING_TYPED_FIELDS),
    }:
        raise QueueError("phase-slice-binding-v1 fields mismatch")
    if binding.get("schema_version") != PHASE_SLICE_SCHEMA:
        raise QueueError("phase-slice-binding-v1 schema mismatch")
    finding_id = _string(
        binding.get("parent_finding_id"), "phase slice parent_finding_id", pattern=FINDING_ID,
    )
    slice_id = _string(binding.get("slice_id"), "phase slice slice_id", pattern=SLUG)
    phase = binding.get("phase")
    if (
        binding.get("queue_id") != queue["queue_id"]
        or binding.get("catalog_sha256") != queue["catalog_sha256"]
        or binding.get("parent_task_id") != parent_task_id
        or finding_id != parent.get("finding_id")
        or phase not in PHASE_SLICE_ACTIONS
    ):
        raise QueueError("phase-slice-binding-v1 authority mismatch")
    user_facing_action_for_legacy_phase(
        phase, binding.get("user_action_class"), label="phase-slice-binding-v1",
    )
    parent_digest = parent_finding_binding_digest(parent)
    if binding.get("parent_binding_digest") != parent_digest:
        raise QueueError("phase-slice-binding-v1 parent binding drifted")
    targets = _str_list(
        binding.get("target_realpaths"), "phase slice target_realpaths", nonempty=True,
    )
    hashes = validate_bound_targets(
        targets, binding.get("current_pre_hashes"), label="phase-slice-binding-v1",
    )
    resources = validate_resource_bindings(
        binding.get("resource_bindings", []), sample_current=False,
    )
    parent_targets = _str_list(
        parent.get("target_realpaths"), "parent target_realpaths", nonempty=True,
    )
    requested = set(targets)
    if not requested.issubset(set(parent_targets)):
        raise QueueError("phase slice targets are not derived from the parent binding")
    if targets != [target for target in parent_targets if target in requested]:
        raise QueueError("phase slice target order is not the immutable parent order")
    if hashes != {target: parent["current_pre_hashes"][target] for target in targets}:
        raise QueueError("phase slice pre-hashes differ from the immutable parent")
    if binding.get("compensation_scope") != parent.get("compensation_scope"):
        raise QueueError("phase slice compensation scope differs from the parent")
    for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256"):
        if binding.get(field) != parent.get(field):
            raise QueueError(f"phase slice parent lineage mismatch: {field}")
    expected_slice_id = stable_phase_slice_id(
        finding_id, parent_digest, phase, targets,
        [row["resource_id"] for row in resources] if "resource_bindings" in binding else None,
    )
    if slice_id != expected_slice_id:
        raise QueueError("phase slice ID is not the stable parent-derived ID")
    if binding.get("slice_plan_digest") != phase_slice_plan_digest(binding):
        raise QueueError("phase slice plan digest drifted")
    expected_slice_prehash = sha256_bytes(canonical_json(
        {"filesystem": hashes, "resources": binding_resource_hashes(binding)}
        if "resource_bindings" in binding else hashes
    ))
    if binding.get("slice_prehash_digest") != expected_slice_prehash:
        raise QueueError("phase slice pre-hash digest drifted")
    if binding.get("idempotency_key") != phase_slice_idempotency_key(binding):
        raise QueueError("phase slice idempotency binding drifted")
    parse_time(binding.get("created_at"), "phase slice created_at")
    if phase == "A3":
        for target in targets:
            validate_a3_project_target(Path(queue["project_root"]), target)


def validate_phase_slice_bindings_v1(queue: dict[str, Any]) -> set[str]:
    """Validate the append-only v1 ledger and its generated child tasks."""
    bindings = queue.get("phase_slice_bindings")
    if not isinstance(bindings, list):
        raise QueueError("phase_slice_bindings must be an array")
    digest = sha256_bytes(canonical_json(bindings))
    if queue.get("phase_slice_bindings_digest") != digest:
        raise QueueError("phase_slice_bindings_digest drifted")
    expected_compat_digest = digest if bindings else None
    if queue.get("phase_slices_digest") != expected_compat_digest:
        raise QueueError("phase_slices_digest must mirror the v1 append-only ledger")

    parents: dict[str, tuple[str, dict[str, Any], dict[str, Any]]] = {}
    children: dict[str, list[dict[str, Any]]] = {}
    child_records: dict[str, tuple[str, dict[str, Any]]] = {}
    for task_id, record in queue["tasks"].items():
        definition = record["definition"]
        parent = definition.get("finding_binding")
        child = definition.get("phase_slice_binding")
        if isinstance(parent, dict):
            finding_id = parent.get("finding_id")
            if finding_id in parents:
                raise QueueError(f"duplicate parent Finding binding: {finding_id}")
            parents[finding_id] = (task_id, record, parent)
        if child is not None:
            if not isinstance(child, dict):
                raise QueueError(f"invalid phase slice binding: {task_id}")
            child_records[task_id] = (task_id, record)

    seen_ids: set[str] = set()
    parents_with_slices: set[str] = set()
    for binding in bindings:
        finding_id = binding.get("parent_finding_id")
        parent_tuple = parents.get(finding_id)
        if parent_tuple is None:
            raise QueueError("phase slice references an unknown parent Finding")
        parent_task_id, parent_record, parent = parent_tuple
        if parent.get("finding_action") != "approval_required" or parent.get("targets_bound") is not True:
            raise QueueError("phase slices require a frozen approval-required parent Finding")
        validate_phase_slice_binding_v1(queue, parent_task_id, parent, binding)
        slice_id = binding["slice_id"]
        if slice_id in seen_ids:
            raise QueueError("duplicate phase slice ID")
        seen_ids.add(slice_id)
        child_task_id = phase_slice_task_id(finding_id, slice_id)
        child_tuple = child_records.get(child_task_id)
        if child_tuple is None:
            raise QueueError("phase slice is missing its executable child task")
        _, child_record = child_tuple
        definition = child_record["definition"]
        if (
            definition.get("kind") != "finding-remediation-slice"
            or definition.get("action_class") != binding["phase"]
            or definition.get("required") is not True
            or definition.get("handler") is not None
            or definition.get("stage") != "REMEDIATE"
            or definition.get("applies_to") != ["REMEDIATE"]
            or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]
            or canonical_json(definition.get("phase_slice_binding")) != canonical_json(binding)
        ):
            raise QueueError(f"unsafe v1 phase slice task: {child_task_id}")
        children.setdefault(finding_id, []).append(binding)
        parents_with_slices.add(parent_task_id)

    if set(child_records) != {
        phase_slice_task_id(binding["parent_finding_id"], binding["slice_id"])
        for binding in bindings
    }:
        raise QueueError("phase slice child task set does not match append-only ledger")
    for finding_id, members in children.items():
        parent_task_id, parent_record, parent = parents[finding_id]
        parent_targets = set(parent["target_realpaths"])
        parent_resources = {
            row["resource_id"] for row in validate_resource_bindings(
                parent.get("resource_bindings", []), sample_current=False,
            )
        }
        covered: set[str] = set()
        covered_resources: set[str] = set()
        for binding in members:
            targets = set(binding["target_realpaths"])
            if covered.intersection(targets):
                raise QueueError(f"phase slice target partition overlaps: {finding_id}")
            covered.update(targets)
            resources = {
                row["resource_id"] for row in validate_resource_bindings(
                    binding.get("resource_bindings", []), sample_current=False,
                )
            }
            if covered_resources.intersection(resources):
                raise QueueError(f"phase slice typed resource partition overlaps: {finding_id}")
            covered_resources.update(resources)
        if covered != parent_targets:
            raise QueueError(f"phase slice target partition is incomplete: {finding_id}")
        if covered_resources != parent_resources:
            raise QueueError(f"phase slice typed resource partition is incomplete: {finding_id}")
        if (
            parent_record["status"] != "SKIPPED"
            or parent_record.get("approval") is not None
            or parent_record.get("lease") is not None
            or parent_record["definition"].get("required") is not True
        ):
            raise QueueError(f"v1 phase-sliced parent is not safely superseded: {parent_task_id}")
    return parents_with_slices


def actionable_finding_records(queue: dict[str, Any]) -> dict[str, tuple[str, dict[str, Any]]]:
    result: dict[str, tuple[str, dict[str, Any]]] = {}
    for task_id, record in queue.get("tasks", {}).items():
        binding = record.get("definition", {}).get("finding_binding")
        if isinstance(binding, dict) and binding.get("finding_action") in {"auto_fix_safe", "approval_required"}:
            result[binding["finding_id"]] = (task_id, binding)
    return result


def selected_actionable_finding_records(
    queue: dict[str, Any],
) -> dict[str, tuple[str, dict[str, Any]]]:
    """Return this plan's actionable Findings after validating any prebinding scope."""
    actionable = actionable_finding_records(queue)
    scope = validate_prebinding_finding_scope(queue)
    if scope is None:
        return actionable
    return {
        finding_id: actionable[finding_id]
        for finding_id in scope["selected_finding_ids"]
    }


def prebinding_scope_digest(
    queue: dict[str, Any], selected: list[str], omitted: list[str],
    *, engine_digest: str | None = None,
) -> str:
    return sha256_bytes(canonical_json({
        "queue_id": queue["queue_id"], "run_id": queue["run_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "engine_sha256": engine_digest or engine_sha256(),
        "audit_id": (queue.get("audit_lineage") or {}).get("audit_id"),
        "artifact_set_sha256": (queue.get("audit_lineage") or {}).get("artifact_set_sha256"),
        "finding_snapshot_sha256": queue.get("finding_snapshot_sha256"),
        "selected_finding_ids": selected, "omitted_finding_ids": omitted,
    }))


def validate_empty_healthy_current_scope(
    actionable: dict[str, tuple[str, dict[str, Any]]],
    selected: list[str], omitted: list[str],
) -> None:
    """Admit a no-mutation plan only when G15 is absent and all residuals are report-only."""
    if selected:
        return
    allowed = {
        "G01-LIVE-RUNTIME-PARITY-DRIFT",
        "G08-DURABLE-MEMORY-PARITY",
    }
    if (
        not actionable
        or set(actionable) != set(omitted)
        or not set(actionable).issubset(allowed)
        or "G15-CURRENT-PACKAGE-FRESHNESS" in actionable
    ):
        raise QueueError("empty prebinding scope is limited to healthy Current report-only residuals")


def validate_prebinding_finding_scope(
    queue: dict[str, Any], *, engine_digest: str | None = None,
) -> dict[str, Any] | None:
    scope = queue.get("prebinding_finding_scope")
    if scope is None:
        return None
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("approval_contract_version") != APPROVAL_CONTRACT_CURRENT
        or not isinstance(scope, dict)
        or set(scope) != PREBINDING_SCOPE_LEDGER_FIELDS
        or scope.get("schema_version") != PREBINDING_SCOPE_SCHEMA
        or scope.get("operation") != PREBINDING_SCOPE_OPERATION
        or scope.get("decision") != "scope_selected"
        or scope.get("owner_role") not in {"rule-governor", "host"}
        or scope.get("approval_authority") is not False
        or scope.get("mutation_authority") is not False
    ):
        raise QueueError("prebinding scope requires a current REMEDIATE queue")
    selected = _str_list(scope.get("selected_finding_ids"), "selected_finding_ids")
    omitted = _str_list(scope.get("omitted_finding_ids"), "omitted_finding_ids")
    if selected != sorted(selected) or omitted != sorted(omitted):
        raise QueueError("prebinding scope Finding IDs must use canonical order")
    if len(selected) != len(set(selected)) or len(omitted) != len(set(omitted)):
        raise QueueError("duplicate Finding in prebinding scope")
    if set(selected).intersection(omitted):
        raise QueueError("prebinding scope selected and omitted Findings overlap")
    actionable = actionable_finding_records(queue)
    validate_empty_healthy_current_scope(actionable, selected, omitted)
    if set(selected).union(omitted) != set(actionable):
        raise QueueError("unknown Finding or incomplete prebinding scope")
    expected_digest = prebinding_scope_digest(
        queue, selected, omitted, engine_digest=engine_digest,
    )
    if scope.get("scope_digest") != expected_digest:
        link = queue.get("predecessor")
        historical_engine = (
            link.get("successor_engine_sha256")
            if isinstance(link, dict)
            and link.get("schema_version")
            == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
            else None
        )
        historical_digest = (
            prebinding_scope_digest(
                queue, selected, omitted, engine_digest=historical_engine,
            )
            if historical_engine is not None else None
        )
        if scope.get("scope_digest") != historical_digest:
            raise QueueError("prebinding scope_digest drifted")
    _sha_or_none(scope.get("packet_sha256"), "prebinding packet_sha256")
    parse_time(scope.get("bound_at"), "prebinding bound_at")
    for finding_id in omitted:
        task_id, binding = actionable[finding_id]
        record = queue["tasks"][task_id]
        result = record.get("result") or {}
        if (
            binding.get("targets_bound") is not False
            or binding.get("target_realpaths") != []
            or binding.get("current_pre_hashes") != {}
            or record.get("status") != "SKIPPED"
            or record.get("approval") is not None
            or record.get("lease") is not None
            or result.get("outcome") != "SKIPPED"
            or "report_only_unbound" not in result.get("evidence_refs", [])
        ):
            raise QueueError("omitted Finding cannot be approved or claimed")
    return scope


def bind_prebinding_scope(path: Path, packet_path: Path, revision: int) -> dict[str, Any]:
    """Bind one immutable selected-Finding set before any target binding."""
    with locked(path):
        queue, queue_sha = read_private_json_with_sha(path)
        validate_queue_data(queue, path=path)
        if queue.get("revision") != revision:
            raise QueueError(f"stale revision: expected {revision}, current {queue.get('revision')}")
        packet, packet_sha = read_private_json_with_sha(packet_path)
        if not isinstance(packet, dict) or set(packet) != PREBINDING_SCOPE_PACKET_FIELDS:
            raise QueueError("prebinding scope packet fields mismatch")
        if (
            packet.get("schema_version") != PREBINDING_SCOPE_SCHEMA
            or packet.get("operation") != PREBINDING_SCOPE_OPERATION
            or packet.get("decision") != "scope_selected"
            or queue.get("target_mode") != "REMEDIATE"
            or queue.get("approval_contract_version") != APPROVAL_CONTRACT_CURRENT
            or queue.get("current_stage") != "REMEDIATE"
            or queue.get("prebinding_finding_scope") is not None
            or queue.get("plan_digest") is not None
            or queue.get("target_bindings_digest") is not None
            or queue["tasks"]["REMEDIATE-INGEST-FINDINGS"].get("status") != "SUCCEEDED"
            or queue["tasks"]["REMEDIATE-PLAN"].get("status") != "READY"
        ):
            raise QueueError("scope already bound or Queue is outside the pre-binding window")
        if (
            packet.get("queue_id") != queue["queue_id"]
            or packet.get("run_id") != queue["run_id"]
            or packet.get("queue_path") != str(path)
            or packet.get("binding_revision") != revision
            or packet.get("queue_sha256") != queue_sha
            or packet.get("catalog_sha256") != queue["catalog_sha256"]
            or packet.get("engine_sha256") != engine_sha256()
            or packet.get("audit_id") != queue["audit_lineage"]["audit_id"]
            or packet.get("artifact_set_sha256") != queue["audit_lineage"]["artifact_set_sha256"]
            or packet.get("finding_snapshot_sha256") != queue["finding_snapshot_sha256"]
        ):
            raise QueueError("prebinding scope Queue catalog engine or audit snapshot drift")
        if packet.get("owner_role") not in {"rule-governor", "host"}:
            raise QueueError("prebinding scope owner role is invalid")
        _string(packet.get("rationale"), "prebinding rationale")
        parse_time(packet.get("issued_at"), "prebinding issued_at")
        if (
            packet.get("expires_on_drift") is not True
            or packet.get("mutation_authority") is not False
            or packet.get("approval_authority") is not False
            or packet.get("sensitive_data_included") is not False
            or packet.get("raw_session_content_included") is not False
        ):
            raise QueueError("prebinding scope packet grants forbidden authority")
        selected = _str_list(packet.get("selected_finding_ids"), "selected_finding_ids")
        omitted = _str_list(packet.get("omitted_finding_ids"), "omitted_finding_ids")
        if selected != sorted(selected) or omitted != sorted(omitted):
            raise QueueError("prebinding scope Finding IDs must use canonical order")
        if len(selected) != len(set(selected)) or len(omitted) != len(set(omitted)):
            raise QueueError("duplicate Finding in prebinding scope")
        actionable = actionable_finding_records(queue)
        validate_empty_healthy_current_scope(actionable, selected, omitted)
        if set(selected).intersection(omitted) or set(selected).union(omitted) != set(actionable):
            raise QueueError("unknown Finding or incomplete prebinding scope")
        barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
        for finding_id in omitted:
            task_id, binding = actionable[finding_id]
            record = queue["tasks"][task_id]
            binding["scope_disposition"] = "report_only_unbound"
            record["definition"]["required"] = False
            record["status"] = "SKIPPED"
            record["lease"] = None
            record["approval"] = None
            record["result"] = {
                "schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": "SKIPPED",
                "redacted_summary": "Finding remains visible but was omitted from this exact pre-binding scope.",
                "evidence_refs": ["report_only_unbound"], "sensitive_data_included": False,
                "raw_session_content_included": False, "runtime_mutation": False,
            }
            if task_id in barrier:
                barrier.remove(task_id)
        queue["prebinding_finding_scope"] = {
            "schema_version": PREBINDING_SCOPE_SCHEMA,
            "operation": PREBINDING_SCOPE_OPERATION,
            "decision": "scope_selected",
            "owner_role": packet["owner_role"],
            "selected_finding_ids": selected,
            "omitted_finding_ids": omitted,
            "scope_digest": prebinding_scope_digest(queue, selected, omitted),
            "packet_sha256": packet_sha,
            "bound_at": now(),
            "approval_authority": False,
            "mutation_authority": False,
        }
        append_event(queue, "PREBINDING_FINDING_SCOPE_BOUND", None, f"selected={len(selected)}; omitted={len(omitted)}")
        previous_stage = queue["current_stage"]
        refresh(queue)
        stage_revisions = record_stage_progression(queue, previous_stage, queue["prebinding_finding_scope"]["bound_at"])
        queue["revision"] += max(1, stage_revisions)
        queue["updated_at"] = queue["prebinding_finding_scope"]["bound_at"]
        validate_queue_data(queue, path=path)
        atomic_write(path, queue)
        return queue


def validate_phase_slice_state(queue: dict[str, Any]) -> set[str]:
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) == APPROVAL_CONTRACT_CURRENT:
        return validate_phase_slice_bindings_v1(queue)
    return validate_legacy_phase_slice_state(queue)
