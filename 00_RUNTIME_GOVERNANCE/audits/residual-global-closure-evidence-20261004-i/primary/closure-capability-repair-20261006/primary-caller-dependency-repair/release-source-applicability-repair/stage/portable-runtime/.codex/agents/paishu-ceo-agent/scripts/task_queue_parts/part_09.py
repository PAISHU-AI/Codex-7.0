

def load_queue(path: Path) -> dict[str, Any]:
    value = read_json(path)
    approval_engine = stored_remediation_approval_engine_sha256(value)
    scope_old_engine = None
    transitions = value.get("engine_transitions", [])
    if transitions and transitions[0].get("schema_version") == "paishu/root-source-profile-engine-handover-v1":
        scope_old_engine = v8_scope_marker_old_engine(value, path, transitions[0])
    validate_queue_data(
        value,
        path=path,
        _successor_engine_sha256=scope_old_engine,
        _approval_engine_sha256=(
            approval_engine
            if approval_engine in COMPATIBLE_ENGINE_PREDECESSORS
            else None
        ),
    )
    return value


def record_stage_progression(
    queue: dict[str, Any], previous_stage: str, stamp: str,
) -> int:
    """Append every accounting stage crossed by one validated mutation.

    Failure propagation can terminalize all remaining tasks at once.  In a
    REMEDIATE queue that may move the derived stage from REMEDIATE directly to
    CLOSEOUT; the immutable history must still account for VERIFY instead of
    publishing a path with a skipped stage.  Each appended stage consumes one
    revision so history revisions remain strictly ordered.
    """
    if queue["current_stage"] == previous_stage:
        return 0
    link = queue.get("predecessor")
    partial_successor = (
        isinstance(link, dict)
        and link.get("schema_version")
        == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
    )
    if partial_successor:
        if (
            queue.get("target_mode") != "REMEDIATE"
            or queue.get("continuation") is not None
            or link.get("predecessor_queue_id") != queue.get("queue_id")
            or link.get("predecessor_run_id") == queue.get("run_id")
            or link.get("predecessor_state") != "PARTIAL"
            or link.get("predecessor_current_stage") != "CLOSEOUT"
            or queue.get("audit_lineage", {}).get("artifact_set_sha256")
            != link.get("predecessor_audit_artifact_set_sha256")
            or queue.get("finding_snapshot_sha256")
            != link.get("predecessor_finding_snapshot_sha256")
            or not queue.get("stage_history")
            or queue["stage_history"][0].get("stage") != "REMEDIATE"
            or queue["stage_history"][0].get("revision") != 0
        ):
            raise QueueError(
                "partial-closeout successor stage progression lineage drifted"
            )
        path = ("REMEDIATE", "VERIFY", "CLOSEOUT")
        if queue.get("current_stage") in {"VERIFY", "CLOSEOUT"} and any(
            record.get("definition", {}).get("stage") == "REMEDIATE"
            and record.get("status") not in TERMINAL
            for record in queue.get("tasks", {}).values()
        ):
            raise QueueError(
                "partial-closeout successor cannot leave incomplete REMEDIATE work"
            )
    else:
        path = (
            PROMOTED_STAGE_PATH
            if queue.get("continuation") is not None
            else DIRECT_STAGE_PATHS[queue["target_mode"]]
        )
    names = [entry["stage"] for entry in queue["stage_history"]]
    if names != list(path[:len(names)]) or not names or names[-1] != previous_stage:
        raise QueueError("queue stage history cannot advance from its current prefix")
    stop = next(
        (
            index
            for index in range(len(names), len(path))
            if path[index] == queue["current_stage"]
        ),
        None,
    )
    if stop is None:
        previous_index = len(names) - 1
        rewind_index = next(
            (
                index
                for index in range(previous_index - 1, -1, -1)
                if path[index] == queue["current_stage"]
            ),
            None,
        )
        if rewind_index is not None:
            del queue["stage_history"][rewind_index + 1:]
            return 0
        raise QueueError("queue stage transition is not on its target path")
    crossed = list(path[len(names):stop + 1])
    for offset, stage in enumerate(crossed, 1):
        queue["stage_history"].append({
            "stage": stage,
            "entered_at": stamp,
            "revision": queue["revision"] + offset,
        })
    return len(crossed)


def mutate(
    path: Path, expected_revision: int, operation: Callable[[dict[str, Any]], Any],
    *, expected_queue_sha256: str | None = None,
    allow_frozen_manual_check_approval_engine: bool = False,
) -> tuple[dict[str, Any], Any]:
    if expected_queue_sha256 is not None:
        _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        validation_kwargs: dict[str, Any] = {}
        if expected_queue_sha256 is None:
            queue = load_queue(path)
            approval_engine = stored_remediation_approval_engine_sha256(queue)
            if approval_engine in COMPATIBLE_ENGINE_PREDECESSORS:
                validation_kwargs = {"_approval_engine_sha256": approval_engine}
        else:
            queue, current_sha = read_private_json_with_sha(path)
            if current_sha != expected_queue_sha256:
                raise QueueError("Queue pre-hash drifted")
            if allow_frozen_manual_check_approval_engine:
                # This is not a general old-engine escape hatch.  The sole
                # caller is the receipt-only terminal MANUAL_CHECK path below;
                # it cannot claim, retry, or revive any A3/A4 task.
                validate_manual_check_source(queue)
                validation_kwargs = {
                    "_approval_engine_sha256": (
                        stored_remediation_approval_engine_sha256(queue)
                        or engine_sha256()
                    ),
                    "_allow_historical_approval_targets": True,
                }
            validate_queue_data(queue, path=path, **validation_kwargs)
        if queue["revision"] != expected_revision:
            raise QueueError(f"stale revision: expected {expected_revision}, current {queue['revision']}")
        previous_stage = queue["current_stage"]
        result = operation(queue)
        refresh(queue)
        stamp = now()
        stage_revisions = record_stage_progression(queue, previous_stage, stamp)
        queue["revision"] += max(1, stage_revisions)
        queue["updated_at"] = stamp
        validate_queue_data(queue, path=path, **validation_kwargs)
        atomic_write(path, queue)
        return queue, result


def mutate_owned_lease(path: Path, task_id: str, token: str, operation: Callable[[dict[str, Any]], Any]) -> tuple[dict[str, Any], Any]:
    """Merge an execute completion after unrelated revisions, bound to its lease."""
    with locked(path):
        queue = load_queue(path)
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "RUNNING" or (record.get("lease") or {}).get("token") != token:
            raise QueueError("command task lease changed during execution")
        previous_stage = queue["current_stage"]
        result = operation(queue)
        refresh(queue)
        stamp = now()
        stage_revisions = record_stage_progression(queue, previous_stage, stamp)
        queue["revision"] += max(1, stage_revisions)
        queue["updated_at"] = stamp
        approval_engine = stored_remediation_approval_engine_sha256(queue)
        validate_queue_data(
            queue,
            path=path,
            _approval_engine_sha256=(
                approval_engine
                if approval_engine in COMPATIBLE_ENGINE_PREDECESSORS
                else None
            ),
        )
        atomic_write(path, queue)
        return queue, result


def init_queue(catalog_path: Path, project_root: Path, output: Path, run_id: str, target: str, audit_directory: Path | None, post_audit_directory: Path | None = None, *, queue_id: str | None = None, predecessor: dict[str, Any] | None = None, predecessor_event: str | None = None) -> dict[str, Any]:
    catalog_path = catalog_path.resolve()
    project_root = project_root.resolve()
    if not project_root.is_dir() or not output.is_absolute() or output.exists() or output.is_symlink():
        raise QueueError("project root must exist and output must be a new absolute path")
    _string(run_id, "run_id", pattern=SLUG)
    if queue_id is not None:
        _string(queue_id, "queue_id", pattern=SLUG)
    if target not in TARGETS:
        raise QueueError("target_mode is invalid")
    if target in {"AUDIT", "REMEDIATE"}:
        if audit_directory is None or not audit_directory.is_absolute() or not AUDIT_DIR.fullmatch(audit_directory.name):
            raise QueueError("AUDIT/REMEDIATE require a new absolute canonical audit directory")
        if audit_directory.exists():
            raise QueueError("audit directory must be new at queue initialization")
    elif audit_directory is not None:
        raise QueueError("STATUS target cannot bind an audit directory")
    if target == "REMEDIATE":
        if post_audit_directory is None or not post_audit_directory.is_absolute() or not AUDIT_DIR.fullmatch(post_audit_directory.name) or post_audit_directory == audit_directory:
            raise QueueError("REMEDIATE requires a distinct new absolute canonical post-audit directory")
        if post_audit_directory.exists():
            raise QueueError("post-audit directory must be new at queue initialization")
    elif post_audit_directory is not None:
        raise QueueError("post-audit directory is REMEDIATE-only")
    catalog, digest, summary = load_catalog(catalog_path)
    tasks: dict[str, Any] = {}
    for raw in catalog["tasks"]:
        if target in raw["applies_to"]:
            definition = effective_task(raw, catalog["default_task_policy"])
            tasks[definition["id"]] = task_record(definition, "SUCCEEDED" if definition["id"] == "QUEUE-INIT" else "PENDING")
    stamp = now()
    queue = {
        "schema_version": QUEUE_SCHEMA,
        "queue_id": queue_id or f"queue-{secrets.token_hex(12)}",
        "run_id": run_id,
        "target_mode": target,
        "approval_contract_version": APPROVAL_CONTRACT_CURRENT,
        "current_stage": "STATUS",
        "state": "RUNNING",
        "revision": 0,
        "catalog_path": str(catalog_path),
        "catalog_sha256": digest,
        "project_root": str(project_root),
        "audit_directory": str(audit_directory) if audit_directory else None,
        "post_audit_directory": str(post_audit_directory) if post_audit_directory else None,
        "audit_lineage": None,
        "post_audit_lineage": None,
        "finding_snapshot_sha256": None,
        "plan_digest": None,
        "target_bindings_digest": None,
        "phase_slice_bindings": [],
        "phase_slice_bindings_digest": sha256_bytes(canonical_json([])),
        "phase_slices_digest": None,
        "cancel_requested": False,
        "created_at": stamp,
        "updated_at": stamp,
        "tasks": tasks,
        "events": [],
        "stage_history": [{"stage": "STATUS", "entered_at": stamp, "revision": 0}],
        "counts": {},
    }
    if predecessor is None:
        append_event(queue, "QUEUE_CREATED", "QUEUE-INIT", f"target={target}; catalog_tasks={summary['task_count']}")
    else:
        event = predecessor_event or SUCCESSOR_EVENT
        if event == SUCCESSOR_EVENT:
            detail = successor_link_detail(predecessor)
        elif event == COMPLETE_AUDIT_SUCCESSOR_EVENT:
            detail = complete_audit_successor_link_detail(predecessor)
        else:
            raise QueueError("successor event type is invalid")
        queue["predecessor"] = predecessor
        append_event(queue, event, "QUEUE-INIT", detail)
    refresh(queue)
    validate_queue_data(queue)
    atomic_write(output, queue, create=True)
    return queue


def successor_from_terminated(
    predecessor_path: Path,
    catalog_path: Path,
    project_root: Path,
    output: Path,
    run_id: str,
    audit_directory: Path,
) -> dict[str, Any]:
    """Atomically create a fresh STATUS -> AUDIT ledger from a superseded terminal Queue."""
    from current_profile_v8 import ProfileError
    if (
        not predecessor_path.is_absolute()
        or not predecessor_path.is_file()
        or predecessor_path.is_symlink()
        or predecessor_path.resolve() != predecessor_path
    ):
        raise QueueError("successor requires an absolute existing canonical predecessor Queue")
    if output == predecessor_path:
        raise QueueError("successor output must differ from the predecessor Queue")
    with locked(predecessor_path):
        try:
            predecessor = read_private_json_with_sha(predecessor_path)[0]
            if (predecessor.get("state") == "CANCELLED"
                and _terminal_v8_argv_replay_context(predecessor, predecessor_path) is not None):
                validate_queue_termination_source(predecessor, predecessor_path)
            else:
                predecessor = load_queue(predecessor_path)
        except (QueueError, ProfileError) as exc:
            if isinstance(exc, ProfileError) and str(exc) != "v8 Host memory drift":
                raise
            predecessor = read_private_json_with_sha(predecessor_path)[0]
            try:
                # A regular load intentionally uses the current engine.  This
                # branch only recovers a terminal predecessor through the
                # bounded historical validator, never an active Queue.
                validate_queue_termination_source(predecessor, predecessor_path)
            except QueueError:
                if isinstance(exc, ProfileError):
                    raise
                marker = predecessor.get("termination") if isinstance(predecessor, dict) else None
                if (
                    not isinstance(marker, dict)
                    or marker.get("reason_code") != CATALOG_DRIFT_SUCCESSOR_TERMINATION_REASON
                    or marker.get("disposition") != "superseded"
                    or predecessor.get("state") != "CANCELLED"
                    or predecessor.get("cancel_requested") is not True
                    or any(
                        not isinstance(record, dict)
                        or record.get("status") not in TERMINAL
                        or record.get("lease") is not None
                        for record in predecessor.get("tasks", {}).values()
                    )
                ):
                    raise QueueError("successor requires a strictly validated superseded terminal Queue")
        marker = predecessor.get("termination")
        if (
            predecessor.get("state") != "CANCELLED"
            or predecessor.get("cancel_requested") is not True
            or not isinstance(marker, dict)
            or marker.get("disposition") != "superseded"
            or marker.get("successor_required") is not True
        ):
            raise QueueError("successor requires a strictly validated superseded terminal Queue")
        if run_id == predecessor["run_id"]:
            raise QueueError("successor Queue requires a new run ID")
        predecessor_sha256 = sha256_file(predecessor_path)
        link = {
            "schema_version": SUCCESSOR_LINK_SCHEMA,
            "predecessor_queue_path": str(predecessor_path),
            "predecessor_queue_sha256": predecessor_sha256,
            "predecessor_revision": predecessor["revision"],
            "termination_marker": json.loads(json.dumps(marker)),
        }
        return init_queue(
            catalog_path, project_root, output, run_id, "AUDIT", audit_directory,
            queue_id=predecessor["queue_id"], predecessor=link,
        )


def successor_from_complete_audit(
    predecessor_path: Path,
    catalog_path: Path,
    project_root: Path,
    output: Path,
    run_id: str,
    audit_directory: Path,
) -> dict[str, Any]:
    """Create a new AUDIT lineage without changing a completed audit source.

    This is deliberately separate from ``supersede`` and from terminated-queue
    recovery.  It is valid only for a fully validated AUDIT closeout and retains
    the predecessor file byte-for-byte while binding its current Queue, catalog,
    registry, engine, and complete audit-lineage hashes into the new ledger.
    """
    if (
        not predecessor_path.is_absolute()
        or not predecessor_path.is_file()
        or predecessor_path.is_symlink()
        or predecessor_path.resolve() != predecessor_path
    ):
        raise QueueError("complete-audit successor requires an absolute existing canonical predecessor Queue")
    if output == predecessor_path:
        raise QueueError("complete-audit successor output must differ from the predecessor Queue")
    if (
        not output.is_absolute()
        or output.exists()
        or output.is_symlink()
        or output.parent.is_symlink()
        or not output.parent.is_dir()
        or output.parent.resolve() != output.parent
    ):
        raise QueueError("complete-audit successor output must be an absent canonical path")
    if (
        not audit_directory.is_absolute()
        or audit_directory.exists()
        or audit_directory.is_symlink()
        or audit_directory.parent.is_symlink()
        or not audit_directory.parent.is_dir()
        or audit_directory.parent.resolve() != audit_directory.parent
        or not AUDIT_DIR.fullmatch(audit_directory.name)
    ):
        raise QueueError("complete-audit successor audit directory must be an absent canonical path")
    with locked(predecessor_path):
        predecessor = load_queue(predecessor_path)
        lineage = validate_complete_audit_successor_source(predecessor, predecessor_path)
        if run_id == predecessor["run_id"]:
            raise QueueError("complete-audit successor requires a new run ID")
        catalog, digest, _ = load_catalog(catalog_path.resolve())
        if digest != predecessor["catalog_sha256"]:
            raise QueueError("complete-audit successor catalog hash drift")
        source_sha256 = sha256_file(predecessor_path)
        link = {
            "schema_version": COMPLETE_AUDIT_SUCCESSOR_LINK_SCHEMA,
            "predecessor_queue_path": str(predecessor_path),
            "predecessor_queue_sha256": source_sha256,
            "predecessor_revision": predecessor["revision"],
            "predecessor_queue_id": predecessor["queue_id"],
            "predecessor_run_id": predecessor["run_id"],
            "predecessor_catalog_sha256": digest,
            "predecessor_capability_registry_sha256": capability_registry_sha256(catalog),
            "successor_engine_sha256": engine_sha256(),
            "predecessor_audit_lineage": json.loads(json.dumps(lineage)),
            "predecessor_audit_lineage_sha256": sha256_bytes(canonical_json(lineage)),
            "predecessor_finding_snapshot_sha256": predecessor["finding_snapshot_sha256"],
            "predecessor_state": predecessor["state"],
            "predecessor_current_stage": predecessor["current_stage"],
        }
        return init_queue(
            catalog_path, project_root, output, run_id, "AUDIT", audit_directory,
            queue_id=predecessor["queue_id"], predecessor=link,
            predecessor_event=COMPLETE_AUDIT_SUCCESSOR_EVENT,
        )


def create_remediation_successor_from_partial_closeout(
    predecessor_path: Path,
    catalog_path: Path,
    project_root: Path,
    output: Path,
    run_id: str,
    post_audit_directory: Path,
) -> dict[str, Any]:
    """Create a fresh rev0 G15-only remediation successor without source mutation."""
    predecessor_path = predecessor_path.resolve()
    catalog_path = catalog_path.resolve()
    project_root = project_root.resolve()
    if (
        not predecessor_path.is_file()
        or predecessor_path.is_symlink()
        or not output.is_absolute()
        or output.exists()
        or output.is_symlink()
        or output.parent.is_symlink()
        or not output.parent.is_dir()
        or output.parent.resolve() != output.parent
        or output == predecessor_path
    ):
        raise QueueError("partial-closeout successor output must be an absent canonical path")
    if (
        not project_root.is_dir()
        or project_root.is_symlink()
        or not post_audit_directory.is_absolute()
        or post_audit_directory.exists()
        or post_audit_directory.is_symlink()
        or post_audit_directory.parent.is_symlink()
        or not post_audit_directory.parent.is_dir()
        or post_audit_directory.parent.resolve() != post_audit_directory.parent
        or not AUDIT_DIR.fullmatch(post_audit_directory.name)
    ):
        raise QueueError("partial-closeout successor requires a new canonical post-audit path")
    _string(run_id, "run_id", pattern=SLUG)
    with locked(predecessor_path):
        source, source_sha256 = read_private_json_with_sha(predecessor_path)
        g08_definition, g15_definition, slice_definition = (
            validate_partial_closeout_successor_source(source, predecessor_path)
        )
        if run_id == source["run_id"]:
            raise QueueError("partial-closeout successor requires a unique new run ID")
        catalog, digest, summary = load_catalog(catalog_path)
        if (
            digest != source["catalog_sha256"]
            or capability_registry_sha256(catalog)
            != capability_registry_sha256(load_catalog(Path(source["catalog_path"]))[0])
        ):
            raise QueueError("partial-closeout successor Catalog or Registry drifted")
        active = partial_closeout_active_fixed_task_ids(summary)
        tasks: dict[str, Any] = {}
        for raw in catalog["tasks"]:
            definition = effective_task(raw, catalog["default_task_policy"])
            record = task_record(definition)
            if definition["id"] not in active:
                record["status"] = "SKIPPED"
                record["not_applicable_receipt"] = (
                    required_task_not_applicable_receipt(definition["id"])
                )
            tasks[definition["id"]] = record

        g08_task_id = g08_definition["id"]
        g08_record = task_record(json.loads(json.dumps(g08_definition)), "SKIPPED")
        g08_record["result"] = {
            "schema_version": RESULT_SCHEMA,
            "task_id": g08_task_id,
            "outcome": "SKIPPED",
            "redacted_summary": (
                "Fresh successor retains G08 as report_only_unbound; no target or authority is inherited."
            ),
            "evidence_refs": ["report_only_unbound"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        g08_record["successor_report_only_receipt"] = {
            "schema_version": SUCCESSOR_REPORT_ONLY_SCHEMA,
            "finding_id": PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
            "scope_disposition": "report_only_unbound",
            "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
            "runtime_mutation": False,
        }
        tasks[g08_task_id] = g08_record

        g15_task_id = g15_definition["id"]
        slice_task_id = slice_definition["id"]
        g15_record = task_record(json.loads(json.dumps(g15_definition)), "SKIPPED")
        g15_record["successor_phase_sliced_receipt"] = {
            "schema_version": SUCCESSOR_PHASE_SLICED_SCHEMA,
            "finding_id": PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
            "slice_task_id": slice_task_id,
            "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
            "runtime_mutation": False,
        }
        tasks[g15_task_id] = g15_record
        tasks[slice_task_id] = task_record(
            json.loads(json.dumps(slice_definition)), "PENDING",
        )
        tasks["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"] = [slice_task_id]

        stamp = now()
        link = {
            "schema_version": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
            "predecessor_queue_path": str(predecessor_path),
            "predecessor_queue_sha256": source_sha256,
            "predecessor_revision": source["revision"],
            "predecessor_queue_id": source["queue_id"],
            "predecessor_run_id": source["run_id"],
            "predecessor_catalog_sha256": source["catalog_sha256"],
            "predecessor_capability_registry_sha256": capability_registry_sha256(catalog),
            "successor_engine_sha256": engine_sha256(),
            "predecessor_audit_artifact_set_sha256": source["audit_lineage"]["artifact_set_sha256"],
            "predecessor_finding_snapshot_sha256": source["finding_snapshot_sha256"],
            "predecessor_plan_digest": source["plan_digest"],
            "predecessor_target_bindings_digest": source["target_bindings_digest"],
            "predecessor_phase_slice_bindings_digest": source["phase_slice_bindings_digest"],
            "predecessor_state": source["state"],
            "predecessor_current_stage": source["current_stage"],
            "active_finding_ids": [PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID],
            "report_only_finding_ids": [PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID],
            "scope_algorithm": "catalog-descendants-from-REMEDIATE-PLAN-v1",
        }
        queue = {
            "schema_version": QUEUE_SCHEMA,
            "queue_id": source["queue_id"],
            "run_id": run_id,
            "target_mode": "REMEDIATE",
            "approval_contract_version": APPROVAL_CONTRACT_CURRENT,
            "current_stage": "REMEDIATE",
            "state": "RUNNING",
            "revision": 0,
            "catalog_path": str(catalog_path),
            "catalog_sha256": digest,
            "project_root": str(project_root),
            "audit_directory": source["audit_directory"],
            "post_audit_directory": str(post_audit_directory),
            "audit_lineage": json.loads(json.dumps(source["audit_lineage"])),
            "post_audit_lineage": None,
            "finding_snapshot_sha256": source["finding_snapshot_sha256"],
            "plan_digest": source["plan_digest"],
            "target_bindings_digest": source["target_bindings_digest"],
            "phase_slice_bindings": json.loads(json.dumps(source["phase_slice_bindings"])),
            "phase_slice_bindings_digest": source["phase_slice_bindings_digest"],
            "phase_slices_digest": source["phase_slice_bindings_digest"],
            "predecessor": link,
            "cancel_requested": False,
            "created_at": stamp,
            "updated_at": stamp,
            "tasks": tasks,
            "events": [],
            "stage_history": [{"stage": "REMEDIATE", "entered_at": stamp, "revision": 0}],
            "counts": {},
        }
        queue["prebinding_finding_scope"] = {
            "schema_version": PREBINDING_SCOPE_SCHEMA,
            "operation": PREBINDING_SCOPE_OPERATION,
            "decision": "scope_selected",
            "owner_role": "rule-governor",
            "selected_finding_ids": [PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID],
            "omitted_finding_ids": [PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID],
            "scope_digest": prebinding_scope_digest(
                queue,
                [PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID],
                [PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID],
            ),
            "packet_sha256": sha256_bytes(canonical_json([
                PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
                source_sha256,
                run_id,
                PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
                PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
            ])),
            "bound_at": stamp,
            "approval_authority": False,
            "mutation_authority": False,
        }
        append_event(
            queue,
            PARTIAL_CLOSEOUT_SUCCESSOR_EVENT,
            None,
            partial_closeout_successor_link_detail(link),
        )
        refresh(queue)
        validate_queue_data(queue)
        atomic_write(output, queue, create=True)
        return queue


def continue_to_remediate(
    path: Path,
    post_audit_directory: Path,
    authorization_path: Path,
    expected_revision: int,
) -> dict[str, Any]:
    """Continue a terminal, validated AUDIT ledger without remediation authority."""
    if (
        not path.is_absolute()
        or not path.is_file()
        or path.is_symlink()
        or path.resolve() != path
    ):
        raise QueueError("continuation requires an absolute existing canonical Queue path")
    with locked(path):
        queue = load_queue(path)
        if queue["revision"] != expected_revision:
            raise QueueError(
                f"stale revision: expected {expected_revision}, current {queue['revision']}"
            )
        audit_closeout_status = queue["tasks"].get("AUDIT-CLOSEOUT", {}).get("status")
        if (
            queue["target_mode"] != "AUDIT"
            or queue["state"] not in {"COMPLETE", "PARTIAL"}
            or queue["current_stage"] != "CLOSEOUT"
            or queue.get("cancel_requested") is not False
            or audit_closeout_status not in {"SUCCEEDED", "MANUAL_CHECK"}
            or (queue["state"] == "COMPLETE") != (audit_closeout_status == "SUCCEEDED")
            or (
                queue["state"] == "PARTIAL"
                and any(queue["counts"][status] for status in ("FAILED", "BLOCKED", "CANCELLED"))
            )
        ):
            raise QueueError("only a validated terminal AUDIT/CLOSEOUT queue may continue")
        post_audit = validate_new_post_audit_directory(
            post_audit_directory,
            queue_path=path,
            audit_directory=Path(queue["audit_directory"]),
        )
        if queue.get("continuation") is not None:
            raise QueueError("queue was already continued")
        if queue.get("post_audit_directory") is not None or queue.get("post_audit_lineage") is not None:
            raise QueueError("AUDIT source already carries a post-audit binding")
        if (
            queue.get("plan_digest") is not None
            or queue.get("target_bindings_digest") is not None
            or queue.get("phase_slices_digest") is not None
        ):
            raise QueueError("AUDIT source cannot carry a remediation plan or target bindings")
        if any(record.get("approval") is not None for record in queue["tasks"].values()):
            raise QueueError("AUDIT source cannot carry an old task approval")
        if (
            queue["tasks"].get("AUDIT-VALIDATE-ARTIFACTS", {}).get("status") != "SUCCEEDED"
            or audit_closeout_status not in {"SUCCEEDED", "MANUAL_CHECK"}
        ):
            raise QueueError("continuation requires successful audit validation and closeout")
        if any(record["status"] not in TERMINAL for record in queue["tasks"].values()):
            raise QueueError("continuation source contains a nonterminal task")
        if any(record.get("lease") is not None for record in queue["tasks"].values()):
            raise QueueError("continuation source contains an active lease")
        if any(record["definition"].get("dynamic") for record in queue["tasks"].values()):
            raise QueueError("continuation source cannot contain dynamic tasks")
        validate_current_lineage(queue)

        catalog, digest, summary = load_catalog(Path(queue["catalog_path"]))
        if digest != queue["catalog_sha256"]:
            raise QueueError("catalog hash drift")
        source_ids = catalog_task_ids(catalog, "AUDIT")
        target_ids = catalog_task_ids(catalog, "REMEDIATE")
        if set(queue["tasks"]) != set(source_ids):
            raise QueueError("AUDIT source task set drifted")
        for task_id in source_ids:
            expected = effective_task(summary["tasks"][task_id], catalog["default_task_policy"])
            if queue["tasks"][task_id]["definition"] != expected:
                raise QueueError(f"AUDIT source task definition drifted: {task_id}")

        authorization = read_private_json(authorization_path)
        validated_authorization = validate_continuation_authorization(
            authorization, queue, post_audit, path,
        )
        authorization_sha256 = sha256_bytes(canonical_json(validated_authorization))
        source_prefixes = queue_prefix_hashes(queue)
        source_revision = queue["revision"]
        source_task_count = len(queue["tasks"])
        source_event_count = len(queue["events"])
        source_stage_count = len(queue["stage_history"])
        source_updated_at = queue["updated_at"]
        source_counts = json.loads(json.dumps(queue["counts"]))

        missing: list[str] = []
        for raw in catalog["tasks"]:
            if "REMEDIATE" not in raw["applies_to"] or raw["id"] in queue["tasks"]:
                continue
            definition = effective_task(raw, catalog["default_task_policy"])
            if definition["id"] in queue["tasks"]:
                raise QueueError(f"continuation task collision: {definition['id']}")
            queue["tasks"][definition["id"]] = task_record(definition)
            missing.append(definition["id"])
        expected_missing = [task_id for task_id in target_ids if task_id not in source_ids]
        if missing != expected_missing or not missing:
            raise QueueError("continuation missing-task derivation is not exact")

        stamp = now()
        marker = {
            "schema_version": CONTINUATION_MARKER_SCHEMA,
            "operation": CONTINUATION_OPERATION,
            "source_target_mode": "AUDIT",
            "target_mode": "REMEDIATE",
            "queue_id": queue["queue_id"],
            "run_id": queue["run_id"],
            "queue_path": str(path),
            "source_revision": source_revision,
            "continuation_revision": source_revision + 1,
            "source_task_count": source_task_count,
            "source_event_count": source_event_count,
            "source_stage_count": source_stage_count,
            "source_updated_at": source_updated_at,
            "source_counts": source_counts,
            **source_prefixes,
            "catalog_sha256": queue["catalog_sha256"],
            "capability_registry_sha256": capability_registry_sha256(catalog),
            "audit_id": queue["audit_lineage"]["audit_id"],
            "audit_artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
            "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
            "post_audit_directory": str(post_audit),
            "engine_sha256": engine_sha256(),
            "authorization_sha256": authorization_sha256,
            "idempotency_key": validated_authorization["idempotency_key"],
            "remediation_authority": False,
            "continued_at": stamp,
        }
        queue["continuation"] = marker
        queue["target_mode"] = "REMEDIATE"
        queue["post_audit_directory"] = str(post_audit)
        queue["post_audit_lineage"] = None
        queue["plan_digest"] = None
        queue["target_bindings_digest"] = None
        queue["phase_slices_digest"] = None
        queue["events"].append({
            "seq": source_event_count + 1,
            "timestamp": stamp,
            "event": CONTINUATION_EVENT,
            "task_id": None,
            "detail": continuation_event_detail(marker, len(missing)),
        })
        refresh(queue)
        if (
            queue["state"] != "RUNNING"
            or queue["current_stage"] != "REMEDIATE"
            or [item["task_id"] for item in next_tasks(queue)]
            != ["REMEDIATE-INGEST-FINDINGS"]
        ):
            raise QueueError("continued queue did not produce the exact remediation intake boundary")
        if any(queue["tasks"][task_id].get("approval") is not None for task_id in missing):
            raise QueueError("continued queue cannot carry task approvals")
        queue["stage_history"].append({
            "stage": "REMEDIATE",
            "entered_at": stamp,
            "revision": source_revision + 1,
        })
        queue["revision"] = source_revision + 1
        queue["updated_at"] = stamp
        validate_queue_data(queue)
        validate_new_post_audit_directory(
            post_audit,
            queue_path=path,
            audit_directory=Path(queue["audit_directory"]),
        )
        atomic_write(path, queue)
        return queue


def next_tasks(queue: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for task_id, record in queue["tasks"].items():
        if record["status"] in {"READY", "WAITING_APPROVAL"}:
            result.append({"task_id": task_id, "stage": record["definition"]["stage"], "status": record["status"], "action_class": record["definition"]["action_class"]})
    return result


def claim_task(path: Path, task_id: str, worker: str, lease_seconds: int, revision: int) -> dict[str, Any]:
    _string(worker, "worker", pattern=SLUG)
    _int(lease_seconds, "lease_seconds", 1, 3600)
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "READY":
            raise QueueError(f"task is not READY: {task_id}")
        if record["attempts"] >= record["definition"]["max_attempts"]:
            raise QueueError(f"task retry budget exhausted: {task_id}")
        if (
            queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
            == APPROVAL_CONTRACT_CURRENT
            and queue.get("target_mode") == "REMEDIATE"
            and record["definition"].get("action_class") in {"A3", "A4"}
        ):
            approval = record.get("approval")
            if not isinstance(approval, dict):
                raise QueueError("REMEDIATE task lacks a current approval")
            validate_remediation_approval_engine_binding(approval, queue)
        if task_id == "REMEDIATE-PREHASH-CHECK":
            gate_approval = queue["tasks"]["REMEDIATE-APPROVAL-GATE"].get("approval")
            if not isinstance(gate_approval, dict):
                raise QueueError("REMEDIATE prehash check lacks an approved gate")
            validate_remediation_approval_engine_binding(gate_approval, queue)
        binding = remediation_binding(record["definition"])
        if isinstance(binding, dict):
            validate_current_lineage(queue)
            validate_current_prehashes(binding)
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
            settlement_record = queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
            settlement_result = settlement_record.get("result")
            settlement = (
                settlement_result.get("memory_settlement")
                if isinstance(settlement_result, dict)
                else None
            )
            if (
                settlement_record.get("status") != "SUCCEEDED"
                or not isinstance(settlement_result, dict)
                or settlement_result.get("outcome") != "SUCCEEDED"
                or not isinstance(settlement, dict)
                or settlement.get("schema_version")
                not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V2, FRESH_MEMORY_SETTLEMENT_SCHEMA_V3, FRESH_MEMORY_SETTLEMENT_SCHEMA_V4, FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}
            ):
                raise QueueError("Current build requires the latest successful settlement v2 or explicit v3")
            validate_fresh_memory_settlement(settlement, "SUCCEEDED")
            if settlement.get("schema_version") in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}:
                validate_current_profile_live_binding(queue, settlement)
                current = settlement["after"]
            else:
                current = current_fresh_memory_snapshot(queue)
            if settlement.get("after") != current:
                raise QueueError(
                    "current durable-memory inventory drifted after fresh settlement"
                )
            approval = record.get("approval") or {}
            for target, expected in (approval.get("current_pre_hashes") or {}).items():
                if sha256_path(Path(target)) != expected:
                    raise QueueError(f"Current build target drift after approval: {target}")
        record["status"] = "RUNNING"
        record["attempts"] += 1
        token = secrets.token_hex(16)
        lease = {
            "worker": worker,
            "token": token,
            "claimed_at": now(),
            "expires_at": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=lease_seconds)).isoformat(timespec="seconds"),
        }
        claim = a3_no_overwrite_lease_claim(
            queue, task_id, record, path, token,
            require_current_target_state=True,
        )
        if claim is not None:
            lease["a3_no_overwrite_claim"] = claim
        record["lease"] = lease
        append_event(queue, "TASK_CLAIMED", task_id, f"worker={worker}; attempt={record['attempts']}")
    return mutate(path, revision, operation)[0]


def memory_inventory(root: Path, label: str) -> list[dict[str, Any]]:
    if not root.is_absolute():
        raise QueueError(f"{label} memory root must be absolute")
    try:
        if root.resolve(strict=True) != root or root.is_symlink() or not root.is_dir():
            raise QueueError(f"{label} memory root must be canonical and non-symlink")
    except OSError as exc:
        raise QueueError(f"{label} memory root is unavailable") from exc
    rows: list[dict[str, Any]] = []

    def walk(directory: Path, relative: Path) -> None:
        try:
            entries = sorted(os.scandir(directory), key=lambda item: item.name)
        except OSError as exc:
            raise QueueError(f"{label} memory inventory is unavailable") from exc
        for entry in entries:
            path = Path(entry.path)
            child = relative / entry.name
            if ".git" in child.parts:
                continue
            if entry.is_symlink():
                raise QueueError(f"{label} memory inventory contains a symlink")
            if entry.is_dir(follow_symlinks=False):
                walk(path, child)
                continue
            if not entry.is_file(follow_symlinks=False):
                raise QueueError(f"{label} memory inventory contains a non-regular entry")
            info = entry.stat(follow_symlinks=False)
            rows.append({
                "path_sha256": "sha256:" + sha256_bytes(child.as_posix().encode("utf-8")),
                "content_sha256": "sha256:" + sha256_file(path),
                "mode": stat.S_IMODE(info.st_mode),
                "size": info.st_size,
            })

    walk(root, Path())
    rows.sort(key=lambda item: item["path_sha256"])
    return rows


def inventory_difference_count(
    portable_entries: list[dict[str, Any]], live_entries: list[dict[str, Any]],
) -> int:
    def indexed(entries: list[dict[str, Any]]) -> dict[str, tuple[Any, ...]]:
        return {
            row["path_sha256"]: (
                row["content_sha256"], row["mode"], row["size"],
            )
            for row in entries
        }

    portable = indexed(portable_entries)
    live = indexed(live_entries)
    return sum(
        portable.get(key) != live.get(key)
        for key in set(portable) | set(live)
    )


def finalize_exact14_owned_lease(path, ready, claimed, claimed_sha, stdout, plan_path, plan_sha, authorization_path, authorization_sha, operation):
    """Finish one unchanged validated claim after its approved fourteen writes."""
    with locked(path):
        current, current_sha = read_private_json_with_sha(path)
        if current_sha != claimed_sha or current != claimed:
            raise QueueError("exact14 claimed Queue bytes changed during execution")
        record = current["tasks"].get(DELEGATED_EXACT14_TASK_ID)
        lease = (record or {}).get("lease")
        if (not isinstance(record, dict) or record.get("status") != "RUNNING"
            or record.get("definition", {}).get("handler") != DELEGATED_EXACT14_HANDLER
            or record.get("result") is not None or record.get("command_evidence") is not None
            or not isinstance(lease, dict) or lease.get("worker") != "queue-engine"
            or record.get("attempts") != ready["tasks"][DELEGATED_EXACT14_TASK_ID].get("attempts", 0) + 1
            or lease != claimed["tasks"][DELEGATED_EXACT14_TASK_ID].get("lease")
            or parse_time(lease.get("expires_at"), "exact14 finalize lease expiry") <= dt.datetime.now(dt.timezone.utc)):
            raise QueueError("exact14 finalization requires the unchanged unexpired owned RUNNING lease")
        validate_exact14_finalization_proof(current, path, stdout, plan_path, plan_sha, authorization_path, authorization_sha, ready)
        candidate = copy.deepcopy(current)
        previous_stage = candidate["current_stage"]
        operation(candidate)
        refresh(candidate)
        stamp = now()
        stage_revisions = record_stage_progression(candidate, previous_stage, stamp)
        candidate["revision"] += max(1, stage_revisions)
        candidate["updated_at"] = stamp
        # The ordinary whole-Queue validator now checks the proof-bound settled
        # poststate. No global target-state or historical-approval override.
        validate_queue_data(candidate, path=path)
        atomic_write(path, candidate)
        return candidate, None
