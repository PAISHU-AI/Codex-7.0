

def historical_predecessor_command_argv(
    queue: dict[str, Any], queue_path: Path,
) -> tuple[str, dict[str, list[str]]]:
    """Rebuild old command argv from exact predecessor-bound immutable bytes."""
    profile = HISTORICAL_PREDECESSOR_PROFILE
    terminal = profile["terminal_predecessor"]
    if historical_predecessor_profile_matches(queue):
        binding = profile
    elif (
        queue.get("queue_id") == profile["queue_id"]
        and queue.get("revision") == terminal["revision"]
        and queue.get("catalog_sha256") == profile["catalog_sha256"]
    ):
        binding = terminal
    else:
        raise QueueError("unsupported historical predecessor profile")
    project = Path(queue.get("project_root", ""))
    if (
        not project.is_absolute() or project.resolve() != project
        or project.is_symlink() or not project.is_dir()
        or queue_path != project / binding["queue_relative_path"]
        or sha256_file(queue_path) != binding["queue_sha256"]
    ):
        raise QueueError("historical predecessor Queue path or hash drift")

    def archive(relative: str, expected: str, label: str) -> Path:
        path = project / relative
        try:
            path.relative_to(project)
        except ValueError as exc:
            raise QueueError(f"historical {label} path escapes project") from exc
        if (
            path.is_symlink() or not path.is_file()
            or path.resolve() != path or sha256_file(path) != expected
        ):
            raise QueueError(f"historical {label} bytes or path drift")
        return path

    catalog_path = archive(
        profile["catalog_archive"], profile["catalog_sha256"], "catalog",
    )
    registry_path = archive(
        profile["registry_archive"], profile["registry_sha256"], "registry",
    )
    engine_path = archive(
        profile["engine_archive"], profile["engine_sha256"], "engine",
    )
    catalog = read_json(catalog_path)
    summary = validate_catalog_data(catalog)
    registry_binding = catalog.get("capability_registry")
    if (
        not isinstance(registry_binding, dict)
        or registry_binding.get("path") != "contracts/internal-capability-registry.json"
        or registry_binding.get("sha256") != "sha256:" + profile["registry_sha256"]
        or sha256_file(registry_path) != profile["registry_sha256"]
    ):
        raise QueueError("historical catalog/registry authority mismatch")
    spec = importlib.util.spec_from_file_location(
        "paishu_historical_predecessor_engine_22a44e0d", engine_path,
    )
    if spec is None or spec.loader is None:
        raise QueueError("historical engine cannot be loaded")
    old_engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = old_engine
    spec.loader.exec_module(old_engine)
    if old_engine.engine_sha256() != profile["engine_sha256"]:
        raise QueueError("historical engine identity drift")
    if (
        profile["engine_sha256"] == engine_sha256()
        or profile["catalog_sha256"] == sha256_file(Path(queue["catalog_path"]))
    ):
        raise QueueError("historical/current authority confusion")

    lineage = queue.get("audit_lineage") or {}
    if (
        lineage.get("audit_id") != binding["audit_id"]
        or lineage.get("artifact_set_sha256")
        != binding["audit_artifact_set_sha256"]
        or queue.get("finding_snapshot_sha256")
        != binding["finding_snapshot_sha256"]
        or lineage.get("artifact_hashes") != binding["artifact_hashes"]
    ):
        raise QueueError("historical Audit or Finding lineage drift")
    audit = Path(queue.get("audit_directory", ""))
    if (
        not audit.is_absolute() or audit.is_symlink() or not audit.is_dir()
        or audit.resolve() != audit
    ):
        raise QueueError("historical Audit path substitution")
    for name, expected in binding["artifact_hashes"].items():
        artifact = audit / name
        if artifact.is_symlink() or not artifact.is_file() or sha256_file(artifact) != expected:
            raise QueueError("historical Audit artifact drift")

    argv: dict[str, list[str]] = {}
    for task_id, record in queue["tasks"].items():
        definition = record.get("definition") or {}
        if not definition.get("dynamic"):
            historical = summary["tasks"].get(task_id)
            if historical is None:
                raise QueueError(f"historical catalog lacks fixed task: {task_id}")
            expected = old_engine.effective_task(
                historical, catalog["default_task_policy"],
            )
            if definition != expected:
                raise QueueError(f"historical fixed task definition drift: {task_id}")
        if definition.get("kind") == "command":
            handler = definition.get("handler")
            if handler not in old_engine.HANDLER_BUILDERS:
                raise QueueError(f"unsupported historical handler: {handler}")
            if record.get("status") in {"SUCCEEDED", "MANUAL_CHECK"}:
                argv[task_id] = old_engine.handler_argv(queue, task_id)
    return profile["engine_sha256"], argv


def validate_catalog_drift_successor_source(queue: dict[str, Any], queue_path: Path) -> None:
    """Validate a nonterminal successor without rehabilitating catalog drift."""
    if (
        not queue_path.is_absolute() or queue_path.resolve() != queue_path
        or queue_path.is_symlink() or not queue_path.is_file()
        or stat.S_IMODE(queue_path.stat().st_mode) != 0o600
    ):
        raise QueueError("catalog-drift successor Queue must be canonical mode-0600")
    if historical_predecessor_profile_matches(queue):
        historical_engine, historical_argv = historical_predecessor_command_argv(
            queue, queue_path,
        )
        validate_queue_data(
            queue, path=queue_path, verify_catalog=False,
            _approval_engine_sha256=historical_engine,
            _allow_historical_approval_targets=True,
            _catalog_drift_engine_sha256=historical_engine,
            _historical_command_argv=historical_argv,
        )
    else:
        try:
            validate_queue_data(queue, path=queue_path, verify_catalog=False)
        except QueueError as exc:
            if str(exc) != "REMEDIATE approval engine identity drifted":
                raise
            historical_engine = settled_catalog_drift_historical_engine_sha256(queue)
            validate_queue_data(
                queue, path=queue_path, verify_catalog=False,
                _approval_engine_sha256=historical_engine,
                _allow_historical_approval_targets=True,
                _catalog_drift_engine_sha256=historical_engine,
            )
    if queue.get("predecessor") is None:
        raise QueueError("catalog-drift termination rejects ordinary Queue")
    if queue.get("termination") is not None or queue.get("state") in {"COMPLETE", "CANCELLED"}:
        raise QueueError("catalog-drift successor must be nonterminal and unmarked")
    validate_successor_link(queue)
    link = queue["predecessor"]
    predecessor_path = Path(link["predecessor_queue_path"])
    if (
        not predecessor_path.is_file() or predecessor_path.is_symlink()
        or predecessor_path.resolve() != predecessor_path
    ):
        raise QueueError("catalog-drift successor predecessor Queue is unavailable")
    try:
        predecessor = load_queue(predecessor_path)
    except QueueError:
        raw_predecessor, _ = read_private_json_with_sha(predecessor_path)
        predecessor_catalog_path = Path(
            raw_predecessor.get("catalog_path", "")
        ) if isinstance(raw_predecessor, dict) else Path("")
        historical_catalog_drift = (
            isinstance(raw_predecessor, dict)
            and predecessor_catalog_path.is_file()
            and not predecessor_catalog_path.is_symlink()
            and sha256_file(predecessor_catalog_path)
            != raw_predecessor.get("catalog_sha256")
        )
        if not historical_catalog_drift:
            raise
        # The Queue is allowed to retain the marker-bound historical digest,
        # but the current catalog must still be a valid canonical catalog.
        load_catalog(predecessor_catalog_path)
        validate_marker_bound_historical_terminal_predecessor(
            raw_predecessor, predecessor_path,
        )
        predecessor = raw_predecessor
    if (
        sha256_file(predecessor_path) != link["predecessor_queue_sha256"]
        or predecessor["revision"] != link["predecessor_revision"]
        or canonical_json(predecessor.get("termination"))
        != canonical_json(link["termination_marker"])
    ):
        raise QueueError("catalog-drift successor predecessor linkage drifted")
    if any(record.get("lease") is not None for record in queue["tasks"].values()):
        raise QueueError("catalog-drift successor termination requires a lease-free Queue")
    catalog_drift_receipt_hashes(queue)


def validate_catalog_drift_successor_termination_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_FIELDS:
        raise QueueError("catalog-drift successor termination authorization fields mismatch")
    if (
        value.get("schema_version") != CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_SCHEMA
        or value.get("operation") != CATALOG_DRIFT_SUCCESSOR_TERMINATION_OPERATION
        or value.get("decision") != "approved"
    ):
        raise QueueError("catalog-drift successor termination authorization decision is invalid")
    _string(value.get("approver"), "catalog-drift successor termination approver", pattern=SLUG)
    _string(value.get("rationale"), "catalog-drift successor termination rationale")
    summary = _string(value.get("approval_evidence_summary"), "catalog-drift approval evidence summary")
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("catalog-drift successor termination approval evidence hash mismatch")
    parse_time(value.get("issued_at"), "catalog-drift successor termination issued_at")
    if value.get("expires_on_drift") is not True:
        raise QueueError("catalog-drift successor termination authorization must expire on drift")
    for field in ("external_side_effect", "data_leaves_device", "sensitive_data_included", "raw_session_content_included"):
        if value.get(field) is not False:
            raise QueueError(f"catalog-drift successor termination forbids {field}")
    expected = catalog_drift_successor_termination_bindings(queue, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"catalog-drift successor termination binding mismatch: {field}")
    return value


def invalid_lease_supersede_authorization_bindings(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Freeze the only invalid-ledger contract eligible for termination."""
    if (
        not queue_path.is_absolute()
        or queue_path.resolve() != queue_path
        or queue_path.is_symlink()
        or not queue_path.is_file()
        or stat.S_IMODE(queue_path.stat().st_mode) != 0o600
    ):
        raise QueueError("invalid-lease supersede Queue path must be canonical mode-0600")
    invalid = invalid_lease_termination_contract(queue, queue_path)
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "binding_revision": queue["revision"],
        "queue_pre_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"],
        **invalid,
    }


def invalid_lease_termination_contract(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Validate a single expired RUNNING A3 lease without rehabilitating it."""
    if queue.get("termination") is not None or queue.get("state") in {"COMPLETE", "CANCELLED"}:
        raise QueueError("invalid-lease supersede requires a nonterminal unmarked Queue")
    _string(queue.get("queue_id"), "queue_id", pattern=SLUG)
    _string(queue.get("run_id"), "run_id", pattern=SLUG)
    _int(queue.get("revision"), "revision", 0, 2**63 - 2)
    if not isinstance(queue.get("tasks"), dict) or not queue["tasks"]:
        raise QueueError("invalid-lease supersede requires Queue task evidence")
    candidates = []
    for task_id, record in queue["tasks"].items():
        definition = record.get("definition") if isinstance(record, dict) else None
        lease = record.get("lease") if isinstance(record, dict) else None
        if record.get("status") == "RUNNING":
            if not isinstance(definition, dict) or definition.get("action_class") != "A3":
                raise QueueError("invalid-lease supersede permits only one RUNNING A3 task")
            if not isinstance(lease, dict) or set(lease) - {
                "worker", "token", "claimed_at", "expires_at", "a3_no_overwrite_claim",
            }:
                raise QueueError("invalid-lease supersede A3 lease is malformed")
            if not isinstance(lease.get("token"), str) or not lease["token"]:
                raise QueueError("invalid-lease supersede A3 lease token is invalid")
            parse_time(lease.get("claimed_at"), "invalid-lease claimed_at")
            expiry = parse_time(lease.get("expires_at"), "invalid-lease expires_at")
            if expiry >= dt.datetime.now(dt.timezone.utc):
                raise QueueError("invalid-lease supersede requires an expired lease")
            candidates.append((task_id, lease))
        elif lease is not None:
            raise QueueError("invalid-lease supersede permits no additional leases")
    if len(candidates) != 1:
        raise QueueError("invalid-lease supersede requires exactly one RUNNING A3 lease")
    try:
        validate_queue_data(queue, path=queue_path)
    except QueueError as exc:
        error_code = classify_queue_validation_error(exc)[1]
    else:
        raise QueueError("invalid-lease supersede rejects a normally valid Queue")
    task_id, lease = candidates[0]
    return {
        "invalid_contract": INVALID_LEASE_SUPERSEDE_CONTRACT,
        "invalid_task_id": task_id,
        "invalid_lease_expires_at": lease["expires_at"],
        "invalid_lease_token_sha256": sha256_bytes(lease["token"].encode("utf-8")),
        "source_validation_error_code": error_code,
    }


def validate_invalid_lease_supersede_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != INVALID_LEASE_SUPERSEDE_AUTH_FIELDS:
        raise QueueError("invalid-lease supersede authorization fields mismatch")
    if (
        value.get("schema_version") != INVALID_LEASE_SUPERSEDE_AUTH_SCHEMA
        or value.get("operation") != INVALID_LEASE_SUPERSEDE_OPERATION
        or value.get("decision") != "approved"
    ):
        raise QueueError("invalid-lease supersede authorization decision is invalid")
    _string(value.get("approver"), "invalid-lease supersede approver", pattern=SLUG)
    _string(value.get("rationale"), "invalid-lease supersede rationale")
    summary = _string(value.get("approval_evidence_summary"), "invalid-lease approval evidence summary")
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("invalid-lease supersede approval evidence hash mismatch")
    parse_time(value.get("issued_at"), "invalid-lease supersede issued_at")
    if value.get("expires_on_drift") is not True:
        raise QueueError("invalid-lease supersede authorization must expire on drift")
    for field in (
        "external_side_effect", "data_leaves_device", "sensitive_data_included",
        "raw_session_content_included",
    ):
        if value.get(field) is not False:
            raise QueueError(f"invalid-lease supersede forbids {field}")
    expected = invalid_lease_supersede_authorization_bindings(queue, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"invalid-lease supersede authorization binding mismatch: {field}")
    return value


def _double_expired_target_states(targets: list[str]) -> dict[str, str]:
    states: dict[str, str] = {}
    for target in targets:
        target_path = Path(_string(target, "double-expired target", limit=4096))
        if (
            not target_path.is_absolute()
            or os.path.realpath(target_path) != str(target_path)
            or str(target_path) in states
        ):
            raise QueueError("double-expired target path is invalid")
        states[str(target_path)] = sha256_path(target_path)
    return states


def _double_expired_phase_binding(
    record: dict[str, Any], task_id: str, phase: str,
) -> dict[str, Any]:
    definition = record.get("definition") if isinstance(record, dict) else None
    binding = definition.get("phase_slice_binding") if isinstance(definition, dict) else None
    expected_user_action = LEGACY_PHASE_TO_USER_FACING[phase]
    if (
        not isinstance(binding, dict)
        or definition.get("kind") != "finding-remediation-slice"
        or definition.get("stage") != "REMEDIATE"
        or definition.get("action_class") != phase
        or binding.get("phase") != phase
        or binding.get("user_action_class") != expected_user_action
        or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]
        or binding.get("parent_task_id")
        != f"REMEDIATE-FINDING-{binding.get('parent_finding_id')}"
    ):
        raise QueueError(f"double-expired phase-slice binding is invalid: {task_id}")
    _string(binding.get("slice_id"), "double-expired slice_id", pattern=SLUG)
    targets = binding.get("target_realpaths")
    prehashes = binding.get("current_pre_hashes")
    if (
        not isinstance(targets, list)
        or not targets
        or not isinstance(prehashes, dict)
        or set(targets) != set(prehashes)
        or len(targets) != len(set(targets))
    ):
        raise QueueError(f"double-expired target binding is invalid: {task_id}")
    return binding


def double_expired_a3_terminal_supersede_contract(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Freeze the one terminal-only shape with two interrupted A3 slices."""
    if (
        queue.get("schema_version") != QUEUE_SCHEMA
        or queue.get("target_mode") != "REMEDIATE"
        or queue.get("state") != "RUNNING"
        or queue.get("current_stage") != "REMEDIATE"
        or queue.get("termination") is not None
        or queue.get("cancel_requested") is not False
    ):
        raise QueueError("double-expired recovery requires an active REMEDIATE source")
    _string(queue.get("queue_id"), "double-expired queue_id", pattern=SLUG)
    _string(queue.get("run_id"), "double-expired run_id", pattern=SLUG)
    _int(queue.get("revision"), "double-expired revision", 0, 2**63 - 2)
    tasks = queue.get("tasks")
    if not isinstance(tasks, dict) or not tasks:
        raise QueueError("double-expired recovery requires Queue task evidence")
    for field in (
        "catalog_sha256", "plan_digest", "target_bindings_digest",
        "phase_slice_bindings_digest", "phase_slices_digest",
        "finding_snapshot_sha256",
    ):
        _sha_or_none(queue.get(field), f"double-expired {field}")
    bindings = queue.get("phase_slice_bindings")
    if (
        not isinstance(bindings, list)
        or queue.get("phase_slice_bindings_digest")
        != sha256_bytes(canonical_json(bindings))
        or queue.get("phase_slices_digest")
        != queue.get("phase_slice_bindings_digest")
    ):
        raise QueueError("double-expired phase-slice digest drifted")
    catalog, catalog_sha256, _ = load_catalog(Path(queue["catalog_path"]))
    if catalog_sha256 != queue.get("catalog_sha256"):
        raise QueueError("double-expired catalog drifted")
    source_engine = stored_remediation_approval_engine_sha256(queue)
    if source_engine is None:
        raise QueueError("double-expired source approval engine is missing")

    leased = [
        (task_id, record)
        for task_id, record in tasks.items()
        if isinstance(record, dict) and record.get("lease") is not None
    ]
    running = [
        (task_id, record)
        for task_id, record in tasks.items()
        if isinstance(record, dict) and record.get("status") == "RUNNING"
    ]
    if len(leased) != 2 or len(running) != 2 or {row[0] for row in leased} != {row[0] for row in running}:
        raise QueueError("double-expired recovery requires exactly two RUNNING leases")

    expired_claims: list[dict[str, Any]] = []
    post_state_groups: list[dict[str, Any]] = []
    for task_id, record in sorted(running):
        binding = _double_expired_phase_binding(record, task_id, "A3")
        lease = record.get("lease")
        if not isinstance(lease, dict) or set(lease) != {
            "worker", "token", "claimed_at", "expires_at",
            "a3_no_overwrite_claim",
        }:
            raise QueueError("double-expired A3 lease shape is invalid")
        _string(lease.get("worker"), "double-expired lease worker", pattern=SLUG)
        token = _string(lease.get("token"), "double-expired lease token")
        parse_time(lease.get("claimed_at"), "double-expired lease claimed_at")
        expiry = parse_time(lease.get("expires_at"), "double-expired lease expires_at")
        if expiry >= dt.datetime.now(dt.timezone.utc):
            raise QueueError("double-expired recovery requires expired A3 leases")
        claim = validate_a3_no_overwrite_active_lease(
            queue, task_id, record, queue_path,
        )
        if claim is None:
            raise QueueError("double-expired A3 lease lacks a no-overwrite claim")
        bundle_sha256, changed_prehashes = a3_changed_bound_targets(
            queue, task_id, record, queue_path,
        )
        if not changed_prehashes:
            raise QueueError("double-expired A3 group has no observed post-state")
        current_post_hashes = {
            target: sha256_path(Path(target))
            for target in sorted(changed_prehashes)
        }
        post_payload = {
            "changed_target_prehashes": changed_prehashes,
            "current_post_hashes": current_post_hashes,
        }
        approval = record.get("approval")
        if not isinstance(approval, dict):
            raise QueueError("double-expired A3 task lacks its approval")
        expired_claims.append({
            "task_id": task_id,
            "slice_id": binding["slice_id"],
            "approval_binding_revision": approval.get("binding_revision"),
            "approval_bundle_sha256": bundle_sha256,
            "lease_claimed_at": lease["claimed_at"],
            "lease_expires_at": lease["expires_at"],
            "lease_token_sha256": sha256_bytes(token.encode("utf-8")),
            "lease_claim_sha256": sha256_bytes(canonical_json(claim)),
            "changed_target_count": len(changed_prehashes),
        })
        post_state_groups.append({
            "task_id": task_id,
            **post_payload,
            "post_state_digest": sha256_bytes(canonical_json(post_payload)),
        })

    ready_a3 = [
        (task_id, record)
        for task_id, record in tasks.items()
        if isinstance(record, dict)
        and record.get("status") == "READY"
        and (record.get("definition") or {}).get("action_class") == "A3"
    ]
    all_ready = [
        task_id for task_id, record in tasks.items()
        if isinstance(record, dict) and record.get("status") == "READY"
    ]
    if len(ready_a3) != 1 or len(all_ready) != 1:
        raise QueueError("double-expired recovery requires one READY A3 task")
    ready_task_id, ready_record = ready_a3[0]
    ready_binding = _double_expired_phase_binding(ready_record, ready_task_id, "A3")
    if ready_record.get("lease") is not None:
        raise QueueError("double-expired READY A3 task must be lease-free")
    ready_approval = ready_record.get("approval")
    if not isinstance(ready_approval, dict):
        raise QueueError("double-expired READY A3 task lacks approval evidence")
    ready_bundle_sha256, ready_prehashes = a3_bound_target_prehashes(
        queue, ready_task_id, ready_record, queue_path,
        require_current_target_state=True,
        allow_claimed_a3_target_parent_directory=True,
    )
    if len(ready_prehashes) != 1 or set(ready_prehashes.values()) != {"missing"}:
        raise QueueError("double-expired READY A3 target is not the frozen missing target")
    ready_current = _double_expired_target_states(sorted(ready_prehashes))
    if ready_current != ready_prehashes:
        raise QueueError("double-expired READY A3 target state drifted")
    bundle_path = Path(_string(
        ready_approval.get("plan_authorization_bundle_path"),
        "double-expired READY approval bundle", limit=4096,
    ))
    bundle_value = read_private_json(bundle_path)
    try:
        queue_binding = bundle_value["plan"]["queue_binding"]
        bundle_targets = bundle_value["plan"]["targets"]
    except (KeyError, TypeError):
        raise QueueError("double-expired READY approval bundle shape drifted") from None
    if not isinstance(bundle_targets, list) or len(bundle_targets) != 1:
        raise QueueError("double-expired READY approval bundle target set drifted")
    target_parent = Path(_string(
        bundle_targets[0].get("target_parent_directory"),
        "double-expired READY target parent", limit=4096,
    ))
    if (
        not target_parent.is_absolute()
        or os.path.realpath(target_parent) != str(target_parent)
        or target_parent.is_symlink()
        or not target_parent.is_dir()
        or stat.S_IMODE(target_parent.stat().st_mode) != 0o755
    ):
        raise QueueError("double-expired READY stale parent is invalid")
    approval_revision = _int(
        ready_approval.get("binding_revision"),
        "double-expired READY approval revision", 0, 2**63 - 2,
    )
    bundle_revision = _int(
        queue_binding.get("queue_revision"),
        "double-expired READY bundle revision", 0, 2**63 - 2,
    )
    bundle_queue_sha256 = _sha_or_none(
        queue_binding.get("queue_sha256"),
        "double-expired READY bundle Queue SHA-256",
    )
    if (
        approval_revision != bundle_revision
        or bundle_revision >= queue["revision"]
        or bundle_queue_sha256 == sha256_file(queue_path)
    ):
        raise QueueError("double-expired READY parent evidence is not stale")
    parent_task_id = "REMEDIATE-PREHASH-CHECK"
    parent = tasks.get(parent_task_id)
    if (
        not isinstance(parent, dict)
        or parent.get("status") != "SUCCEEDED"
        or not isinstance(parent.get("result"), dict)
    ):
        raise QueueError("double-expired READY parent result is invalid")
    post_state_groups_digest = sha256_bytes(canonical_json(post_state_groups))
    ready_stale_parent = {
        "task_id": ready_task_id,
        "slice_id": ready_binding["slice_id"],
        "approval_binding_revision": approval_revision,
        "approval_bundle_sha256": ready_bundle_sha256,
        "approval_queue_revision": bundle_revision,
        "approval_queue_sha256": bundle_queue_sha256,
        "parent_task_id": parent_task_id,
        "parent_status": parent["status"],
        "parent_result_sha256": sha256_bytes(canonical_json(parent["result"])),
        "current_pre_hashes": ready_prehashes,
        "current_state_hashes": ready_current,
        "target_parent_directory": str(target_parent),
        "target_parent_mode": "0755",
        "target_parent_tree_sha256": sha256_path(target_parent),
        "parent_global_prehash_stale": True,
        "post_state_groups_digest": post_state_groups_digest,
    }

    waiting = [
        (task_id, record)
        for task_id, record in tasks.items()
        if isinstance(record, dict) and record.get("status") == "WAITING_APPROVAL"
    ]
    if len(waiting) != 1:
        raise QueueError("double-expired recovery requires one WAITING_APPROVAL task")
    waiting_task_id, waiting_record = waiting[0]
    waiting_binding = _double_expired_phase_binding(
        waiting_record, waiting_task_id, "A4",
    )
    if waiting_record.get("lease") is not None or waiting_record.get("approval") is not None:
        raise QueueError("double-expired A4 boundary carries authority")
    waiting_prehashes = waiting_binding["current_pre_hashes"]
    waiting_current = _double_expired_target_states(
        sorted(waiting_binding["target_realpaths"]),
    )
    if waiting_current != waiting_prehashes:
        raise QueueError("double-expired A4 boundary target drifted")
    waiting_a4_boundary = {
        "task_id": waiting_task_id,
        "slice_id": waiting_binding["slice_id"],
        "status": waiting_record["status"],
        "current_pre_hashes": waiting_prehashes,
        "current_state_hashes": waiting_current,
    }

    result_rows = successful_result_hashes(queue)
    result_digest = sha256_bytes(canonical_json(result_rows))
    counts = {
        state: sum(
            1 for record in tasks.values()
            if isinstance(record, dict) and record.get("status") == state
        )
        for state in TASK_STATES
    }
    if queue.get("counts") != counts or counts["RUNNING"] != 2 or counts["READY"] != 1 or counts["WAITING_APPROVAL"] != 1:
        raise QueueError("double-expired Queue counts drifted")
    try:
        validate_queue_data(
            queue, path=queue_path,
            _approval_engine_sha256=source_engine,
            _allow_historical_approval_targets=True,
        )
    except QueueError as exc:
        source_validation_error_code = classify_queue_validation_error(exc)[1]
    else:
        raise QueueError("double-expired recovery rejects a normally valid Queue")

    return {
        "invalid_contract": DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT,
        "source_validation_error_code": source_validation_error_code,
        "source_approval_engine_sha256": source_engine,
        "recovery_engine_sha256": engine_sha256(),
        "expired_a3_claims": expired_claims,
        "current_post_state_groups": post_state_groups,
        "ready_a3_stale_parent": ready_stale_parent,
        "waiting_a4_boundary": waiting_a4_boundary,
        "successful_result_count": len(result_rows),
        "successful_result_set_digest": result_digest,
    }


def double_expired_a3_terminal_supersede_authorization_bindings(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Bind the exact invalid source and all observed terminal-only evidence."""
    if (
        not queue_path.is_absolute()
        or queue_path.resolve() != queue_path
        or queue_path.is_symlink()
        or not queue_path.is_file()
        or stat.S_IMODE(queue_path.stat().st_mode) != 0o600
    ):
        raise QueueError("double-expired Queue path must be canonical mode-0600")
    catalog, catalog_sha256, _ = load_catalog(Path(queue["catalog_path"]))
    evidence = double_expired_a3_terminal_supersede_contract(queue, queue_path)
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "binding_revision": queue["revision"],
        "queue_pre_sha256": sha256_file(queue_path),
        "catalog_sha256": catalog_sha256,
        "capability_registry_sha256": capability_registry_sha256(catalog),
        **_queue_audit_bindings(queue),
        "phase_slices_digest": queue.get("phase_slices_digest"),
        **evidence,
    }


def validate_double_expired_a3_terminal_supersede_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    if (
        not isinstance(value, dict)
        or set(value) != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_AUTH_FIELDS
    ):
        raise QueueError("double-expired terminal authorization fields mismatch")
    if (
        value.get("schema_version")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_SCHEMA
        or value.get("operation")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_OPERATION
        or value.get("decision") != "approved"
    ):
        raise QueueError("double-expired terminal authorization decision is invalid")
    _string(value.get("approver"), "double-expired approver", pattern=SLUG)
    _string(value.get("rationale"), "double-expired rationale")
    summary = _string(
        value.get("approval_evidence_summary"),
        "double-expired approval evidence summary",
    )
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("double-expired approval evidence hash mismatch")
    parse_time(value.get("issued_at"), "double-expired issued_at")
    if (
        value.get("expires_on_drift") is not True
        or value.get("terminal_queue_supersede_authority") is not True
        or value.get("successor_required") is not True
        or value.get("excluded_actions") != DOUBLE_EXPIRED_A3_TERMINAL_EXCLUSIONS
    ):
        raise QueueError("double-expired terminal authority boundary is invalid")
    for field in (
        "external_side_effect", "data_leaves_device", "sensitive_data_included",
        "raw_session_content_included",
    ):
        if value.get(field) is not False:
            raise QueueError(f"double-expired terminal authorization forbids {field}")
    expected = double_expired_a3_terminal_supersede_authorization_bindings(
        queue, queue_path,
    )
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(
                f"double-expired terminal authorization binding mismatch: {field}"
            )
    return value


def termination_event_detail(marker: dict[str, Any]) -> str:
    return (
        f"disposition={marker['disposition']}; reason_code={marker['reason_code']}; "
        f"authorization_sha256={marker['authorization_sha256']}; "
        "verification_completed=false; closeout_completed=false"
    )


def task_record(definition: dict[str, Any], status: str = "PENDING") -> dict[str, Any]:
    return {
        "definition": definition, "status": status, "attempts": 0, "lease": None,
        "approval": None, "result": None, "command_evidence": None,
        "dynamic_depends_on": [],
    }


def diagnostic_event_window(queue: dict[str, Any], limit: int = 5) -> list[dict[str, Any]]:
    """Return a bounded event view without free-form detail text."""
    return [
        {
            "seq": event["seq"],
            "timestamp": event["timestamp"],
            "event": event["event"],
            "task_id": event["task_id"],
        }
        for event in queue.get("events", [])[-limit:]
    ]


def refresh_failure_summary(queue: dict[str, Any]) -> None:
    """Persist only stable redacted failure metadata and a five-event window."""
    failed_task: str | None = None
    for event in reversed(queue.get("events", [])):
        task_id = event.get("task_id")
        record = queue.get("tasks", {}).get(task_id) if task_id else None
        if record and record.get("status") in {"FAILED", "BLOCKED"}:
            failed_task = task_id
            break
    if failed_task is None:
        for task_id, record in reversed(list(queue.get("tasks", {}).items())):
            if record.get("status") in {"FAILED", "BLOCKED"}:
                failed_task = task_id
                break
    if failed_task is None:
        queue.pop("failure_summary", None)
        return
    evidence = queue["tasks"][failed_task].get("command_evidence") or {}
    queue["failure_summary"] = {
        "error_class": evidence.get("error_class", "state"),
        "error_code": evidence.get("error_code", "TASK_FAILED"),
        "last_failed_task": failed_task,
        "event_window": diagnostic_event_window(queue),
    }


def append_event(queue: dict[str, Any], event: str, task_id: str | None, detail: str) -> None:
    events = queue.setdefault("events", [])
    events.append({"seq": len(events) + 1, "timestamp": now(), "event": event, "task_id": task_id, "detail": detail[:500]})
    if "failure_summary" in queue or any(
        record.get("status") in {"FAILED", "BLOCKED"}
        for record in queue.get("tasks", {}).values()
    ):
        refresh_failure_summary(queue)


def _target_closeout(target: str) -> str:
    return {"STATUS": "STATUS-CLOSEOUT", "AUDIT": "AUDIT-CLOSEOUT", "REMEDIATE": "REMEDIATE-CLOSEOUT"}[target]


def refresh(queue: dict[str, Any]) -> None:
    tasks = queue["tasks"]
    changed = True
    while changed:
        changed = False
        for task_id, record in tasks.items():
            if record["status"] in TERMINAL | {"RUNNING", "WAITING_APPROVAL"}:
                continue
            dependencies = record["definition"]["depends_on"] + record.get("dynamic_depends_on", [])
            states = [tasks[item]["status"] for item in dependencies]
            target = "PENDING"
            if any(state in DEPENDENCY_FAILURE for state in states):
                target = "BLOCKED"
            elif any(
                (task_id, dependency) in STRICT_SUCCESS_DEPENDENCIES
                and state in TERMINAL
                and state != "SUCCEEDED"
                for dependency, state in zip(dependencies, states)
            ):
                target = "BLOCKED"
            elif all(
                state == "SUCCEEDED"
                if (task_id, dependency) in STRICT_SUCCESS_DEPENDENCIES
                else state in DEPENDENCY_SUCCESS
                for dependency, state in zip(dependencies, states)
            ):
                if record["definition"]["action_class"] in {"A3", "A4"} and record["approval"] is None:
                    target = "WAITING_APPROVAL"
                else:
                    target = "READY"
            if record["status"] != target:
                record["status"] = target
                changed = True
    nonterminal = [(task_id, rec) for task_id, rec in tasks.items() if rec["status"] not in TERMINAL]
    if queue.get("cancel_requested"):
        queue["state"] = "CANCELLED"
    elif not nonterminal:
        queue["state"] = "COMPLETE" if tasks[_target_closeout(queue["target_mode"])]["status"] == "SUCCEEDED" else "PARTIAL"
    elif any(rec["status"] == "READY" or rec["status"] == "RUNNING" for _, rec in nonterminal):
        queue["state"] = "RUNNING"
    elif any(rec["status"] == "WAITING_APPROVAL" for _, rec in nonterminal):
        queue["state"] = "WAITING_APPROVAL"
    elif any(rec["status"] == "BLOCKED" for _, rec in tasks.items()):
        queue["state"] = "BLOCKED"
    else:
        queue["state"] = "PARTIAL"
    active = [rec["definition"]["stage"] for _, rec in nonterminal]
    queue["current_stage"] = min(active, key=STAGES.index) if active else "CLOSEOUT"
    counts = {state: 0 for state in sorted(TASK_STATES)}
    for rec in tasks.values():
        counts[rec["status"]] += 1
    queue["counts"] = counts
