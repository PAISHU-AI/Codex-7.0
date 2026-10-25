

def execute_task(path: Path, task_id: str, revision: int) -> dict[str, Any]:
    queue = load_queue(path)
    if queue["revision"] != revision:
        raise QueueError(f"stale revision: expected {revision}, current {queue['revision']}")
    record = queue["tasks"].get(task_id)
    if not record or record["status"] != "READY" or record["definition"]["action_class"] in {"A3", "A4"}:
        raise QueueError("execute requires a READY A1/A2 allowlisted command")
    if record["definition"].get("kind") == "agent-inspection":
        return execute_capability_matrix_inspection(path, task_id, revision)
    argv = handler_argv(queue, task_id, path)
    preflight_handler_argv(queue, task_id, argv, path)
    ready_proof = copy.deepcopy(queue)
    exact14_authority = None
    if record["definition"].get("handler") == DELEGATED_EXACT14_HANDLER:
        plan_path, authorization_path = _exact14_manifest_paths(Path(queue["project_root"]), queue)
        exact14_authority = (plan_path, sha256_file(plan_path), authorization_path, sha256_file(authorization_path))
    claimed = claim_task(path, task_id, "queue-engine", record["definition"]["timeout_seconds"], revision)
    claimed_proof = copy.deepcopy(claimed)
    claimed_sha = sha256_bytes(canonical_json(claimed_proof))
    timeout = claimed["tasks"][task_id]["definition"]["timeout_seconds"]
    failure_override: tuple[str, str] | None = None
    pending_interrupt: BaseException | None = None
    exact14_receipt: dict[str, Any] | None = None
    try:
        completed = subprocess.run(argv, cwd=claimed["project_root"], shell=False, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, check=False)
        raw_return_code = completed.returncode
        stdout, stderr = completed.stdout, completed.stderr
        if (
            raw_return_code == 0
            and claimed["tasks"][task_id]["definition"].get("handler")
            == "generate-runtime-governance-manifests"
        ):
            try:
                exact14_receipt = validate_exact14_manifest_receipt(claimed, stdout)
            except QueueError as exc:
                raw_return_code = 1
                stderr = (stderr or b"") + str(exc).encode("utf-8")
                failure_override = (exc.error_class, exc.error_code)
        if raw_return_code < 0:
            signal_number = abs(raw_return_code)
            return_code = min(255, 128 + signal_number)
            outcome = "FAILED"
            failure_override = ("signal", f"COMMAND_SIGNAL_{signal_number}")
        else:
            return_code = min(255, raw_return_code)
            definition = claimed["tasks"][task_id]["definition"]
            accepted_codes = definition.get("accepted_exit_codes", [0])
            if raw_return_code == 0:
                outcome = "SUCCEEDED"
            elif (
                definition.get("command_semantics") == "collector"
                and raw_return_code in accepted_codes
            ):
                outcome = "MANUAL_CHECK"
            else:
                outcome = "FAILED"
            if raw_return_code > 255:
                failure_override = ("execution", "COMMAND_EXIT_OUT_OF_RANGE")
    except BaseException as exc:
        return_code, error_class, error_code = classify_launch_exception(exc)
        stdout = _exception_stream(getattr(exc, "stdout", None))
        stderr = _exception_stream(getattr(exc, "stderr", None))
        outcome = "FAILED"
        failure_override = (error_class, error_code)
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            pending_interrupt = exc
    lease_token = claimed["tasks"][task_id]["lease"]["token"]
    def finish(current: dict[str, Any]) -> None:
        rec = current["tasks"][task_id]
        rec["status"] = outcome
        rec["lease"] = None
        handler = rec["definition"]["handler"]
        evidence = {
            "handler": handler, "exit_code": return_code,
            "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
            "stdout_sha256": sha256_bytes(stdout), "stderr_sha256": sha256_bytes(stderr),
        }
        if outcome in {"SUCCEEDED", "MANUAL_CHECK"}:
            evidence["argv"] = argv
            evidence["finding_signal"] = (
                rec["definition"].get("command_semantics") == "collector"
                and return_code != 0
            )
        else:
            error_class, error_code = failure_override or classify_command_failure(
                handler, return_code,
            )
            evidence["error_class"] = error_class
            evidence["error_code"] = error_code
        rec["command_evidence"] = evidence
        rec["result"] = {"schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": outcome, "redacted_summary": f"Allowlisted handler exited with code {return_code}.", "evidence_refs": [], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": task_id == "REMEDIATE-REFRESH-MANIFESTS" and outcome == "SUCCEEDED"}
        if outcome == "SUCCEEDED" and task_id == DELEGATED_EXACT14_TASK_ID:
            if exact14_receipt is None:
                raise QueueError("exact14 success lacks the strict parsed receipt")
            if any(
                isinstance((record.get("result") or {}).get("delegated_fixed_task_prerequisite"), dict)
                for record in current.get("tasks", {}).values()
            ):
                settle_delegated_fixed_task_prerequisites(current, exact14_receipt)
        if outcome == "SUCCEEDED" and task_id == "AUDIT-VALIDATE-ARTIFACTS":
            lineage = _audit_lineage(Path(current["audit_directory"]).resolve())
            current["audit_lineage"] = lineage
            current["finding_snapshot_sha256"] = lineage["artifact_hashes"]["FINDINGS.jsonl"]
        if outcome == "SUCCEEDED" and rec["definition"].get("handler") == "validate-post-audit-artifacts":
            current["post_audit_lineage"] = _audit_lineage(Path(current["post_audit_directory"]).resolve())
        append_event(current, "COMMAND_COMPLETED", task_id, f"handler={rec['definition']['handler']}; exit_code={return_code}; outcome={outcome}")
    try:
        if outcome == "SUCCEEDED" and task_id == DELEGATED_EXACT14_TASK_ID:
            if exact14_receipt is None or exact14_authority is None:
                raise QueueError("exact14 success lacks approved finalization proof")
            finished_state = finalize_exact14_owned_lease(path, ready_proof, claimed_proof, claimed_sha, stdout, *exact14_authority, finish)[0]
        else:
            finished_state = mutate_owned_lease(path, task_id, lease_token, finish)[0]
        if not has_execute_receipt(finished_state, task_id, outcome):
            raise QueueError("command finalization did not persist a terminal receipt")
    except BaseException as exc:
        # A post-claim validator, lineage, or filesystem failure must not leave
        # a durable RUNNING lease behind.  This fallback writes only stable
        # classifications and hashes; exception text is deliberately omitted.
        final_code, final_class, final_error = classify_launch_exception(exc)

        def fail_closed(current: dict[str, Any]) -> None:
            rec = current["tasks"][task_id]
            rec["status"] = "FAILED"
            rec["lease"] = None
            handler = rec["definition"]["handler"]
            rec["command_evidence"] = {
                "handler": handler,
                "exit_code": final_code,
                "stdout_bytes": len(stdout),
                "stderr_bytes": len(stderr),
                "stdout_sha256": sha256_bytes(stdout),
                "stderr_sha256": sha256_bytes(stderr),
                "error_class": final_class,
                "error_code": final_error,
            }
            rec["result"] = {
                "schema_version": RESULT_SCHEMA,
                "task_id": task_id,
                "outcome": "FAILED",
                "redacted_summary": "Allowlisted command finalization failed.",
                "evidence_refs": [],
                "sensitive_data_included": False,
                "raw_session_content_included": False,
                "runtime_mutation": False,
            }
            append_event(
                current, "COMMAND_FINALIZATION_FAILED", task_id,
                f"handler={handler}; error_class={final_class}; error_code={final_error}",
            )

        failed_state = mutate_owned_lease(path, task_id, lease_token, fail_closed)[0]
        if not has_execute_receipt(failed_state, task_id, "FAILED"):
            raise QueueError("command failure finalization did not persist a terminal receipt")
        if pending_interrupt is not None:
            raise pending_interrupt
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise exc
        return failed_state
    if pending_interrupt is not None:
        raise pending_interrupt
    return finished_state


def execute_capability_matrix_inspection(
    path: Path, task_id: str, revision: int,
) -> dict[str, Any]:
    """Execute the fixed capability validator and persist one terminal receipt."""
    queue = load_queue(path)
    if queue["revision"] != revision:
        raise QueueError(f"stale revision: expected {revision}, current {queue['revision']}")
    record = queue["tasks"].get(task_id)
    if (
        not record
        or record["status"] != "READY"
        or record["definition"].get("action_class") not in {"A1", "A2"}
    ):
        raise QueueError("capability inspection requires a READY A1/A2 task")
    argv = capability_matrix_argv(queue, task_id)
    preflight_capability_matrix_argv(queue, task_id, argv)
    claimed = claim_task(
        path, task_id, "queue-engine",
        record["definition"]["timeout_seconds"], revision,
    )
    timeout = claimed["tasks"][task_id]["definition"]["timeout_seconds"]
    stdout = b""
    stderr = b""
    return_code = 125
    failure_override: tuple[str, str] | None = None
    pending_interrupt: BaseException | None = None
    try:
        completed = run_capability_matrix_process(
            argv, cwd=claimed["project_root"], timeout=timeout,
        )
        raw_return_code = completed.returncode
        stdout, stderr = completed.stdout, completed.stderr
        if raw_return_code < 0:
            signal_number = abs(raw_return_code)
            return_code = min(255, 128 + signal_number)
            outcome = "FAILED"
            failure_override = ("signal", f"COMMAND_SIGNAL_{signal_number}")
        else:
            receipt, failure_override, return_code = validate_capability_matrix_output(
                raw_return_code, stdout,
            )
            outcome = "SUCCEEDED" if receipt is not None and failure_override is None else "FAILED"
    except BaseException as exc:
        return_code, error_class, error_code = classify_launch_exception(exc)
        stdout = _exception_stream(getattr(exc, "stdout", None))
        stderr = _exception_stream(getattr(exc, "stderr", None))
        outcome = "FAILED"
        failure_override = (error_class, error_code)
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            pending_interrupt = exc
    lease_token = claimed["tasks"][task_id]["lease"]["token"]

    def finish(current: dict[str, Any]) -> None:
        rec = current["tasks"][task_id]
        rec["status"] = outcome
        rec["lease"] = None
        evidence = {
            "handler": "capability-matrix-inspection",
            "exit_code": return_code,
            "stdout_bytes": len(stdout),
            "stderr_bytes": len(stderr),
            "stdout_sha256": sha256_bytes(stdout),
            "stderr_sha256": sha256_bytes(stderr),
        }
        if outcome == "FAILED":
            error_class, error_code = failure_override or (
                "validator", "CAPABILITY_MATRIX_EXECUTION_FAILED",
            )
            evidence["error_class"] = error_class
            evidence["error_code"] = error_code
        rec["command_evidence"] = evidence
        rec["result"] = {
            "schema_version": RESULT_SCHEMA,
            "task_id": task_id,
            "outcome": outcome,
            "redacted_summary": f"Capability inspection exited with code {return_code}.",
            "evidence_refs": ["CAPABILITY_MATRIX_PROCESS_RECEIPT"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        append_event(current, "CAPABILITY_INSPECTION_COMPLETED", task_id, f"exit_code={return_code}")

    try:
        finished_state = mutate_owned_lease(path, task_id, lease_token, finish)[0]
        if not has_execute_receipt(finished_state, task_id, outcome):
            raise QueueError("capability inspection did not persist a terminal receipt")
    except BaseException as exc:
        final_code, final_class, final_error = classify_launch_exception(exc)

        def fail_closed(current: dict[str, Any]) -> None:
            rec = current["tasks"][task_id]
            rec["status"] = "FAILED"
            rec["lease"] = None
            rec["command_evidence"] = {
                "handler": "capability-matrix-inspection",
                "exit_code": final_code,
                "stdout_bytes": len(stdout),
                "stderr_bytes": len(stderr),
                "stdout_sha256": sha256_bytes(stdout),
                "stderr_sha256": sha256_bytes(stderr),
                "error_class": final_class,
                "error_code": final_error,
            }
            rec["result"] = {
                "schema_version": RESULT_SCHEMA,
                "task_id": task_id,
                "outcome": "FAILED",
                "redacted_summary": "Capability inspection finalization failed.",
                "evidence_refs": ["CAPABILITY_MATRIX_PROCESS_RECEIPT"],
                "sensitive_data_included": False,
                "raw_session_content_included": False,
                "runtime_mutation": False,
            }
            append_event(
                current, "CAPABILITY_INSPECTION_FINALIZATION_FAILED", task_id,
                f"error_class={final_class}; error_code={final_error}",
            )

        failed_state = mutate_owned_lease(path, task_id, lease_token, fail_closed)[0]
        if not has_execute_receipt(failed_state, task_id, "FAILED"):
            raise QueueError("capability inspection failure did not persist a terminal receipt")
        if pending_interrupt is not None:
            raise pending_interrupt
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise exc
        return failed_state
    if pending_interrupt is not None:
        raise pending_interrupt
    return finished_state


def restore_retry_runtime_hashes(queue: dict[str, Any]) -> dict[str, str]:
    """Hash every source/target surface the restore dry-run is allowed to inspect."""
    project = Path(queue["project_root"]).resolve()
    home = Path.home().resolve()
    targets = {
        "portable_skills": project / "portable-runtime/.codex/skills",
        "portable_memories": project / "portable-runtime/.codex/memories",
        "portable_agents": project / "portable-runtime/.codex/agents",
        "portable_agent_skills": project / "portable-runtime/.agents/skills",
        "runtime_version": project / "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
        "restore_script": project / "scripts/restore_on_new_mac.sh",
        "live_skills": home / ".codex/skills",
        "live_memories": home / ".codex/memories",
        "live_agents": home / ".codex/agents",
        "live_agent_skills": home / ".agents/skills",
        "live_runtime_prompt": home / ".codex/AGENTS.md",
    }
    return {label: sha256_path(path) for label, path in targets.items()}


def validate_restore_retry_candidate(queue: dict[str, Any], revision: int) -> dict[str, Any]:
    if queue.get("revision") != revision:
        raise QueueError(
            f"stale revision: expected {revision}, current {queue.get('revision')}",
            error_class="state",
            error_code="RESTORE_RETRY_STALE_REVISION",
        )
    record = queue.get("tasks", {}).get("VERIFY-RESTORE")
    if (
        not isinstance(record, dict)
        or record.get("status") not in {"FAILED", "BLOCKED"}
        or record.get("lease") is not None
        or record.get("definition", {}).get("kind") != "command"
        or record.get("definition", {}).get("handler") != "verify-restored-runtime"
    ):
        raise QueueError(
            "restore retry requires one failed or blocked unleased VERIFY-RESTORE task",
            error_class="state",
            error_code="RESTORE_RETRY_STATE_INVALID",
        )
    if record["attempts"] >= record["definition"]["max_attempts"]:
        raise QueueError(
            "restore retry budget exhausted",
            error_class="state",
            error_code="RESTORE_RETRY_BUDGET_EXHAUSTED",
        )
    return record


def _retry_task_after_preflight(
    path: Path,
    task_id: str,
    revision: int,
    *,
    restore_runtime_snapshot: dict[str, str] | None = None,
) -> dict[str, Any]:
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] not in {"FAILED", "BLOCKED"}:
            raise QueueError("only FAILED/BLOCKED tasks may be retried")
        if record["attempts"] >= record["definition"]["max_attempts"]:
            raise QueueError("task retry budget exhausted")
        if task_id == "VERIFY-RESTORE":
            if restore_runtime_snapshot is None:
                raise QueueError(
                    "VERIFY-RESTORE retry requires the dedicated zero-write preflight",
                    error_class="restore",
                    error_code="RESTORE_RETRY_PREFLIGHT_REQUIRED",
                )
            if restore_retry_runtime_hashes(queue) != restore_runtime_snapshot:
                raise QueueError(
                    "restore retry preflight became stale before Queue mutation",
                    error_class="restore",
                    error_code="RESTORE_RETRY_PREFLIGHT_STALE",
                )
        record["result"] = None
        record["command_evidence"] = None
        record["lease"] = None
        if record["definition"]["action_class"] in {"A3", "A4"}:
            record["approval"] = None
            record["status"] = "WAITING_APPROVAL"
        else:
            record["status"] = "PENDING"
        unblocked = 0
        changed = True
        while changed:
            changed = False
            for candidate in queue["tasks"].values():
                if candidate["status"] != "BLOCKED":
                    continue
                dependencies = candidate["definition"]["depends_on"] + candidate.get(
                    "dynamic_depends_on", []
                )
                dependency_states = [
                    queue["tasks"][dependency]["status"] for dependency in dependencies
                ]
                if any(state in DEPENDENCY_FAILURE for state in dependency_states):
                    continue
                candidate["status"] = "PENDING"
                candidate["result"] = None
                candidate["lease"] = None
                unblocked += 1
                changed = True
        append_event(
            queue,
            "TASK_RETRY_REQUESTED",
            task_id,
            f"explicit retry; unblocked_descendants={unblocked}",
        )
    return mutate(path, revision, operation)[0]


def retry_task(path: Path, task_id: str, revision: int) -> dict[str, Any]:
    if task_id == "VERIFY-RESTORE":
        raise QueueError(
            "VERIFY-RESTORE uses retry-restore and its zero-write union preflight",
            error_class="restore",
            error_code="RESTORE_RETRY_PREFLIGHT_REQUIRED",
        )
    return _retry_task_after_preflight(path, task_id, revision)


def retry_restore_task(path: Path, revision: int) -> dict[str, Any]:
    """Retry VERIFY-RESTORE only after a current, zero-Runtime-write dry-run."""
    queue = load_queue(path)
    record = validate_restore_retry_candidate(queue, revision)
    project = Path(queue["project_root"]).resolve()
    argv = ["bash", str(project / "scripts/restore_on_new_mac.sh"), "--dry-run"]
    preflight_handler_argv(queue, "VERIFY-RESTORE", argv)
    before = restore_retry_runtime_hashes(queue)
    try:
        completed = subprocess.run(
            argv,
            cwd=project,
            shell=False,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=record["definition"]["timeout_seconds"],
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise QueueError(
            "restore retry preflight timed out without changing the Queue",
            error_class="timeout",
            error_code="RESTORE_RETRY_PREFLIGHT_TIMEOUT",
        ) from exc
    except OSError as exc:
        raise QueueError(
            "restore retry preflight could not launch without changing the Queue",
            error_class="restore",
            error_code="RESTORE_RETRY_PREFLIGHT_LAUNCH_FAILED",
        ) from exc
    after = restore_retry_runtime_hashes(queue)
    if after != before:
        raise QueueError(
            "restore retry dry-run changed a governed Runtime surface",
            error_class="restore",
            error_code="RESTORE_RETRY_PREFLIGHT_MUTATED_STATE",
        )
    ready = (
        completed.returncode == 0
        and b"restore_dry_run_ready=1" in completed.stdout
        and b"restore_dry_run_ready=0" not in completed.stdout
    )
    if not ready:
        raise QueueError(
            "restore union preflight is not ready; retry was not consumed",
            error_class="restore",
            error_code="RESTORE_RETRY_PREFLIGHT_NOT_READY",
        )
    return _retry_task_after_preflight(
        path,
        "VERIFY-RESTORE",
        revision,
        restore_runtime_snapshot=after,
    )


def _termination_marker(
    queue: dict[str, Any], queue_path: Path, source_sha256: str, *,
    disposition: str, reason_code: str, authorization_sha256: str,
    approval_evidence_sha256: str,
    preserved_successful_result_hashes: list[dict[str, str]],
    legacy_cancel_recovery: bool = False,
    legacy_authorized_source_revision: int | None = None,
    legacy_authorized_source_queue_sha256: str | None = None,
    legacy_engine_sha256: str | None = None,
    invalid_termination: dict[str, str] | None = None,
    double_expired_a3_terminal_evidence: dict[str, Any] | None = None,
    current_catalog: dict[str, Any] | None = None,
    current_catalog_sha256: str | None = None,
) -> tuple[dict[str, Any], dict[str, str]]:
    if queue.get("termination") is not None:
        raise QueueError("queue already has a termination marker")
    if (
        invalid_termination is None
        and double_expired_a3_terminal_evidence is None
        and any(record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise QueueError("queue termination requires every lease to be absent")
    if invalid_termination is not None and double_expired_a3_terminal_evidence is not None:
        raise QueueError("queue termination cannot combine invalid-ledger contracts")
    if not legacy_cancel_recovery and queue.get("state") in {"COMPLETE", "CANCELLED"}:
        raise QueueError("completed or cancelled queue cannot be terminated again")
    _string(reason_code, "termination reason_code", pattern=SLUG)
    _sha_or_none(source_sha256, "termination source Queue pre-hash")
    _sha_or_none(authorization_sha256, "termination authorization hash")
    _sha_or_none(approval_evidence_sha256, "termination approval evidence hash")

    source_revision = queue["revision"]
    source_state = queue["state"]
    source_stage = queue["current_stage"]
    source_counts = json.loads(json.dumps(queue["counts"]))
    source_cancel_requested = queue.get("cancel_requested") is True
    source_event_count = len(queue["events"])
    source_stage_count = len(queue["stage_history"])
    created_at = now()
    cancelled_statuses: dict[str, str] = {}
    for task_id, record in queue["tasks"].items():
        if record["status"] in TERMINAL:
            continue
        cancelled_statuses[task_id] = record["status"]
        record["status"] = "CANCELLED"
        record["lease"] = None
    queue["cancel_requested"] = True
    refresh(queue)
    if queue["current_stage"] != source_stage:
        queue["stage_history"].append({
            "stage": queue["current_stage"],
            "entered_at": created_at,
            "revision": source_revision + 1,
        })
    catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
    if current_catalog is not None or current_catalog_sha256 is not None:
        if current_catalog_sha256 != digest:
            raise QueueError("catalog-drift termination current catalog binding drifted")
    elif digest != queue["catalog_sha256"]:
        raise QueueError("termination catalog drift")
    marker = {
        "schema_version": TERMINATION_SCHEMA,
        "operation": "terminate-queue",
        "disposition": disposition,
        "reason_code": reason_code,
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "source_revision": source_revision,
        "termination_revision": source_revision + 1,
        "source_queue_pre_sha256": source_sha256,
        "source_updated_at": queue["updated_at"],
        "source_state": source_state,
        "source_current_stage": source_stage,
        "source_counts": source_counts,
        "source_cancel_requested": source_cancel_requested,
        "source_task_count": len(queue["tasks"]),
        "source_event_count": source_event_count,
        "source_event_prefix_sha256": sha256_bytes(canonical_json(queue["events"])),
        "source_stage_count": source_stage_count,
        "source_stage_prefix_sha256": sha256_bytes(
            canonical_json(queue["stage_history"][:source_stage_count])
        ),
        "cancelled_task_statuses": cancelled_statuses,
        "catalog_sha256": queue["catalog_sha256"],
        "capability_registry_sha256": capability_registry_sha256(catalog),
        "engine_sha256": engine_sha256(),
        "authorization_sha256": authorization_sha256,
        "approval_evidence_sha256": approval_evidence_sha256,
        **_queue_audit_bindings(queue),
        "preserved_successful_result_hashes": preserved_successful_result_hashes,
        "cancel_revision": source_revision if legacy_cancel_recovery else None,
        "cancel_event_seq": source_event_count if legacy_cancel_recovery else None,
        "legacy_authorized_source_revision": legacy_authorized_source_revision,
        "legacy_authorized_source_queue_sha256": legacy_authorized_source_queue_sha256,
        "legacy_engine_sha256": legacy_engine_sha256,
        "invalid_termination_contract": (
            invalid_termination["invalid_contract"]
            if invalid_termination
            else (
                double_expired_a3_terminal_evidence["invalid_contract"]
                if double_expired_a3_terminal_evidence
                else None
            )
        ),
        "invalid_termination_task_id": (
            invalid_termination["invalid_task_id"] if invalid_termination else None
        ),
        "invalid_termination_lease_expires_at": (
            invalid_termination["invalid_lease_expires_at"] if invalid_termination else None
        ),
        "invalid_termination_lease_token_sha256": (
            invalid_termination["invalid_lease_token_sha256"] if invalid_termination else None
        ),
        "invalid_termination_validation_error_code": (
            invalid_termination["source_validation_error_code"] if invalid_termination else None
        ),
        "double_expired_a3_terminal_evidence": (
            json.loads(json.dumps(double_expired_a3_terminal_evidence))
            if double_expired_a3_terminal_evidence is not None
            else None
        ),
        "verification_completed": False,
        "closeout_completed": False,
        "successor_required": True,
        "legacy_cancel_recovery": legacy_cancel_recovery,
        "created_at": created_at,
    }
    # Capture exact pre-termination source state, not an inference after refresh.
    source = strict_json_text(canonical_json(queue).decode("utf-8"), "termination source clone")
    for task_id, old_status in cancelled_statuses.items():
        source["tasks"][task_id]["status"] = old_status
    source["cancel_requested"] = source_cancel_requested
    source["counts"] = source_counts
    source["current_stage"] = source_stage
    source["state"] = marker["source_state"]
    source["stage_history"] = source["stage_history"][:source_stage_count]
    if (
        invalid_termination is None
        and double_expired_a3_terminal_evidence is None
        and sha256_bytes(canonical_json(source)) != source_sha256
    ):
        raise QueueError("termination source reconstruction failed before write")
    queue["termination"] = marker
    queue["events"].append({
        "seq": source_event_count + 1,
        "timestamp": created_at,
        "event": "QUEUE_CANCELLED" if disposition == "cancelled" else SUPERSEDE_EVENT,
        "task_id": None,
        "detail": termination_event_detail(marker),
    })
    queue["revision"] = source_revision + 1
    queue["updated_at"] = created_at
    return marker, cancelled_statuses


def _validate_legacy_supersede_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> list[dict[str, str]]:
    if not isinstance(value, dict) or set(value) != LEGACY_SUPERSEDE_AUTH_FIELDS:
        raise QueueError("legacy supersede authorization fields mismatch")
    if (
        value.get("schema_version") != LEGACY_SUPERSEDE_AUTH_SCHEMA
        or value.get("operation") != LEGACY_SUPERSEDE_OPERATION
    ):
        raise QueueError("legacy supersede authorization schema or operation mismatch")
    if value.get("old_queue_path") != str(queue_path):
        raise QueueError("legacy supersede Queue path binding mismatch")
    if value.get("old_queue_id") != queue.get("queue_id") or value.get("old_run_id") != queue.get("run_id"):
        raise QueueError("legacy supersede Queue/Run binding mismatch")
    authorized_revision = _int(
        value.get("expected_revision"), "legacy expected_revision", 0, 2**63 - 2,
    )
    if queue.get("revision") != authorized_revision + 1:
        raise QueueError("legacy supersede revision lineage mismatch")
    if value.get("expected_state") not in QUEUE_STATES:
        raise QueueError("legacy supersede expected_state is invalid")
    for field in ("old_queue_pre_sha256", "catalog_sha256", "engine_sha256", "approval_evidence_sha256"):
        _sha_or_none(value.get(field), f"legacy supersede {field}")
    for field in (
        "audit_artifact_set_sha256", "plan_digest", "target_bindings_digest",
        "phase_slice_bindings_digest",
    ):
        _sha_or_none(value.get(field), f"legacy supersede {field}")
    if value.get("audit_id") is not None:
        _string(value.get("audit_id"), "legacy supersede audit_id", pattern=SLUG)
    parse_time(value.get("issued_at"), "legacy supersede issued_at")
    summary = _string(value.get("approval_evidence_summary"), "legacy approval evidence summary")
    _string(value.get("supersede_reason"), "legacy supersede reason")
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("legacy approval evidence hash mismatch")
    if (
        value.get("queue_cancel_authority") is not True
        or value.get("fresh_queue_init_authority") is not True
        or value.get("runtime_mutation_authority") is not False
        or value.get("sensitive_data_included") is not False
        or value.get("raw_session_content_included") is not False
    ):
        raise QueueError("legacy supersede authorization authority boundary is invalid")
    event_count = _int(value.get("event_count"), "legacy event_count", 1, 1000000)
    catalog, catalog_digest, _ = load_catalog(Path(queue["catalog_path"]))
    if catalog_digest != queue.get("catalog_sha256"):
        raise QueueError("legacy supersede catalog drift")
    authorized_source = _reconstruct_legacy_authorized_source(
        queue,
        catalog,
        authorized_revision=authorized_revision,
        authorized_queue_sha256=value.get("old_queue_pre_sha256"),
        legacy_engine_sha256=value.get("engine_sha256"),
        expected_state=value.get("expected_state"),
        expected_event_count=event_count,
    )
    expected_bindings = {
        "catalog_sha256": authorized_source.get("catalog_sha256"),
        "audit_id": (authorized_source.get("audit_lineage") or {}).get("audit_id"),
        "audit_artifact_set_sha256": (authorized_source.get("audit_lineage") or {}).get("artifact_set_sha256"),
        "plan_digest": authorized_source.get("plan_digest"),
        "target_bindings_digest": authorized_source.get("target_bindings_digest"),
        "phase_slice_bindings_digest": authorized_source.get("phase_slice_bindings_digest"),
    }
    for field, binding in expected_bindings.items():
        if value.get(field) != binding:
            raise QueueError(f"legacy supersede binding mismatch: {field}")
    if (
        len(queue.get("events", [])) != event_count + 1
        or queue["events"][-1].get("seq") != event_count + 1
        or queue["events"][-1].get("event") != "QUEUE_CANCELLED"
        or queue["events"][-1].get("task_id") is not None
        or queue["events"][-1].get("detail") != "explicit cancellation"
    ):
        raise QueueError("legacy canonical cancel event signature mismatch")
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or queue.get("termination") is not None
        or any(record.get("status") not in TERMINAL or record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise QueueError("legacy cancelled Queue is not exact and terminal")
    evidence = value.get("completed_slice_evidence")
    if not isinstance(evidence, list):
        raise QueueError("legacy completed_slice_evidence must be a list")
    preserved: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, item in enumerate(evidence):
        if not isinstance(item, dict) or set(item) != {"task_id", "finding_id", "result_sha256"}:
            raise QueueError(f"legacy completed slice evidence row {index} is invalid")
        task_id = _string(item.get("task_id"), f"legacy slice task {index}", pattern=SLUG)
        finding_id = _string(item.get("finding_id"), f"legacy slice finding {index}", pattern=FINDING_ID)
        digest = _sha_or_none(item.get("result_sha256"), f"legacy slice result {index}")
        record = queue["tasks"].get(task_id)
        binding = (record or {}).get("definition", {}).get("phase_slice_binding") or {}
        if (
            task_id in seen
            or digest is None
            or not record
            or record.get("status") != "SUCCEEDED"
            or record.get("result") is None
            or binding.get("parent_finding_id") != finding_id
        ):
            raise QueueError(f"legacy completed slice evidence drifted: {task_id}")
        seen.add(task_id)
        preserved.append({"task_id": task_id, "result_sha256": digest})
    return _validate_successful_result_hashes(preserved, queue, legacy=True)


def _write_terminated_queue(path: Path, queue: dict[str, Any]) -> dict[str, Any]:
    # Terminal publication is historical validation, not an active queue
    # operation.  In particular, a complete-audit successor may retain the
    # frozen engine identity that created its predecessor link after a later
    # reviewed Portable engine repair.  `validate_queue_termination_source`
    # is the only validation path permitted to supply that identity.
    validate_queue_termination_source(queue, path)
    atomic_write(path, queue)
    return queue


def _write_invalid_lease_terminated_queue(
    path: Path, queue: dict[str, Any],
) -> dict[str, Any]:
    """Publish only the terminal form authorized by the invalid-ledger entrypoint."""
    marker = queue.get("termination")
    if (
        not isinstance(marker, dict)
        or marker.get("invalid_termination_contract")
        != INVALID_LEASE_SUPERSEDE_CONTRACT
        or marker.get("disposition") != "superseded"
        or marker.get("reason_code") != INVALID_LEASE_SUPERSEDE_REASON
    ):
        raise QueueError("invalid-lease terminal publication is not authorized")
    atomic_write(path, queue)
    return queue


def _write_double_expired_a3_terminal_queue(
    path: Path, queue: dict[str, Any],
) -> dict[str, Any]:
    marker = queue.get("termination")
    if (
        not isinstance(marker, dict)
        or marker.get("invalid_termination_contract")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
        or marker.get("disposition") != "superseded"
        or marker.get("reason_code")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_REASON
    ):
        raise QueueError("double-expired terminal publication is not authorized")
    validate_queue_data(queue, path=path)
    atomic_write(path, queue)
    return queue


def supersede(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Apply one exact hash-bound supersede to a currently valid Queue."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        validate_queue_termination_source(queue, path)
        if queue["revision"] != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("supersede revision or Queue pre-hash drifted")
        authorization, authorization_sha = read_private_json_with_sha(authorization_path)
        authorization = validate_supersede_authorization(authorization, queue, path)
        if any(record.get("lease") is not None for record in queue["tasks"].values()):
            raise QueueError("supersede requires a lease-free Queue")
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code="approved-supersede",
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=authorization["preserved_successful_result_hashes"],
        )
        return _write_terminated_queue(path, queue)


def terminate_catalog_drift_successor(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Terminally supersede exactly one clean successor after catalog drift."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if queue.get("revision") != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("catalog-drift successor termination revision or Queue pre-hash drifted")
        validate_catalog_drift_successor_source(queue, path)
        current_catalog, current_digest, _ = load_catalog(Path(queue["catalog_path"]))
        if current_digest == queue["catalog_sha256"]:
            raise QueueError("catalog-drift successor termination requires current catalog hash mismatch")
        authorization, authorization_sha = read_private_json_with_sha(authorization_path)
        authorization = validate_catalog_drift_successor_termination_authorization(
            authorization, queue, path,
        )
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code=CATALOG_DRIFT_SUCCESSOR_TERMINATION_REASON,
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=successful_result_hashes(queue),
            current_catalog=current_catalog,
            current_catalog_sha256=current_digest,
        )
        # Ordinary validation intentionally rejects catalog drift. This is the
        # only already-authorized terminal publisher that may retain it.
        atomic_write(path, queue)
        return queue


def terminate_invalid_expired_a3_lease(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Terminate one hash-bound invalid ledger; this path never resumes work."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if queue.get("revision") != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("invalid-lease supersede revision or Queue pre-hash drifted")
        authorization, authorization_sha = read_private_json_with_sha(authorization_path)
        authorization = validate_invalid_lease_supersede_authorization(
            authorization, queue, path,
        )
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code=INVALID_LEASE_SUPERSEDE_REASON,
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=successful_result_hashes(queue),
            invalid_termination={
                key: authorization[key]
                for key in (
                    "invalid_contract", "invalid_task_id", "invalid_lease_expires_at",
                    "invalid_lease_token_sha256", "source_validation_error_code",
                )
            },
        )
        # The source ledger is deliberately invalid and has already passed the
        # dedicated authorization contract above.  Do not re-run the ordinary
        # completion validator, which requires evidence this path must not invent.
        return _write_invalid_lease_terminated_queue(path, queue)
