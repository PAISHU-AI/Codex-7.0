

def _pid_recovery_preserved_prefix(queue: dict[str, Any]) -> dict[str, Any]:
    """Freeze every lineage/success prefix that this one-purpose recovery cannot edit."""
    immutable_fields = (
        "schema_version", "queue_id", "run_id", "target_mode", "project_root",
        "catalog_path", "catalog_sha256", "audit_directory",
        "post_audit_directory", "audit_lineage", "finding_snapshot_sha256",
        "findings", "plan_digest", "finding_bindings", "target_bindings_digest",
        "phase_slices_digest", "phase_slice_bindings",
        "phase_slice_bindings_digest", "approval_contract_version",
    )
    stage_prefix = [
        entry for entry in queue["stage_history"]
        if STAGES.index(entry["stage"]) <= STAGES.index("REMEDIATE")
    ]
    successful = {
        task_id: record for task_id, record in queue["tasks"].items()
        if record.get("status") == "SUCCEEDED"
        and task_id != "REMEDIATE-APPROVAL-GATE"
    }
    terminal = {
        task_id: record for task_id, record in queue["tasks"].items()
        if record.get("status") in {
            "SUCCEEDED", "MANUAL_CHECK", "CANCELLED", "SKIPPED",
        }
        and task_id not in {
            "REMEDIATE-APPROVAL-GATE", "REMEDIATE-PREHASH-CHECK",
        }
    }
    return {
        "lineage": {field: queue.get(field) for field in immutable_fields},
        "task_definitions": {
            task_id: record.get("definition")
            for task_id, record in queue["tasks"].items()
        },
        "successful_tasks": successful,
        "terminal_tasks": terminal,
        "events": queue["events"],
        "stage_prefix": stage_prefix,
        "prior_transitions": queue.get("engine_transitions", []),
    }


def _pid_recovery_descendants(queue: dict[str, Any], root_task_id: str) -> set[str]:
    descendants: set[str] = set()
    changed = True
    while changed:
        changed = False
        for task_id, record in queue["tasks"].items():
            dependencies = (
                record["definition"].get("depends_on", [])
                + record.get("dynamic_depends_on", [])
            )
            if task_id not in descendants and any(
                dependency == root_task_id or dependency in descendants
                for dependency in dependencies
            ):
                descendants.add(task_id)
                changed = True
    return descendants


def _pid_recovery_resource_proof(
    queue: dict[str, Any], authorization: dict[str, Any],
) -> tuple[str, str, str]:
    target = queue["tasks"]["REMEDIATE-TARGET-BINDINGS"].get("result") or {}
    bindings = target.get("finding_bindings")
    if not isinstance(bindings, list) or len(bindings) != 1:
        raise QueueError("PID-prehash recovery requires one exact Finding binding")
    resources = validate_resource_bindings(
        bindings[0].get("resource_bindings", []), sample_current=False,
    )
    by_type = {item["resource_type"]: item for item in resources}
    if set(by_type) != {"launchd_service", "postgresql_schema"}:
        raise QueueError("PID-prehash recovery requires exact PostgreSQL and launchd bindings")
    launchd = by_type["launchd_service"]
    postgres = by_type["postgresql_schema"]
    launchd_receipt = _TYPED_RESOURCE_STATE.sample_binding(launchd)
    postgres_receipt = _TYPED_RESOURCE_STATE.sample_binding(postgres)
    if (
        launchd_receipt.get("sensitive_data_included") is not False
        or launchd_receipt.get("raw_output_included") is not False
        or postgres_receipt.get("sensitive_data_included") is not False
        or postgres_receipt.get("raw_output_included") is not False
    ):
        raise QueueError("PID-prehash recovery forbids sensitive or raw resource evidence")
    expected_launchd = launchd["current_state_hash"]
    current_launchd = launchd_receipt.get("state_hash")
    current_postgres = postgres_receipt.get("state_hash")
    if (
        current_launchd == expected_launchd
        or not _TYPED_RESOURCE_STATE._launchd_pid_only_prehash_match(
            launchd, launchd_receipt,
        )
        or current_postgres != postgres["current_state_hash"]
        or authorization.get("expected_launchd_state_sha256") != expected_launchd
        or authorization.get("current_launchd_state_sha256") != current_launchd
        or authorization.get("postgresql_state_sha256") != current_postgres
    ):
        raise QueueError("PID-prehash recovery resource proof drifted")
    return expected_launchd, current_launchd, current_postgres


def validate_pid_prehash_engine_recovery_source(
    queue: dict[str, Any], path: Path, authorization: Any,
    authorization_sha256: str, expected_queue_sha256: str,
) -> dict[str, Any]:
    """Validate the unique rev101 PID-only failure under its stored old engine."""
    if (
        not isinstance(authorization, dict)
        or set(authorization)
        != PID_PREHASH_ENGINE_RECOVERY_FIELDS - {"authorization_sha256"}
    ):
        raise QueueError("PID-prehash recovery authorization fields mismatch")
    old_engine = stored_remediation_approval_engine_sha256(queue)
    new_engine = engine_sha256()
    prior = queue.get("engine_transitions", [])
    preserved_prefix_sha256 = sha256_bytes(
        canonical_json(_pid_recovery_preserved_prefix(queue)),
    )
    expected = {
        "schema_version": PID_PREHASH_ENGINE_RECOVERY_SCHEMA,
        "operation": "recover-pid-prehash-engine",
        "decision": "approved",
        "queue_id": queue.get("queue_id"),
        "queue_path": str(path.resolve()),
        "queue_revision": queue.get("revision"),
        "queue_pre_sha256": expected_queue_sha256,
        "catalog_sha256": queue.get("catalog_sha256"),
        "audit_id": (queue.get("audit_lineage") or {}).get("audit_id"),
        "finding_snapshot_sha256": queue.get("finding_snapshot_sha256"),
        "plan_digest": queue.get("plan_digest"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slice_bindings_digest": queue.get("phase_slice_bindings_digest"),
        "old_engine_sha256": old_engine,
        "new_engine_sha256": new_engine,
        "prior_transition_sha256": (
            sha256_bytes(canonical_json(prior[0])) if len(prior) == 1 else None
        ),
        "preserved_prefix_sha256": preserved_prefix_sha256,
        "failed_task_id": "REMEDIATE-PREHASH-CHECK",
        "excluded_actions": ENGINE_RESUME_EXCLUSIONS,
        "expires_on_drift": True,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    for field, value in expected.items():
        if authorization.get(field) != value:
            raise QueueError(f"PID-prehash recovery authorization binding mismatch: {field}")
    _string(authorization.get("approver"), "PID-prehash recovery approver", pattern=SLUG)
    _string(authorization.get("rationale"), "PID-prehash recovery rationale")
    _sha_or_none(
        authorization.get("approval_evidence_sha256"),
        "PID-prehash recovery approval evidence",
    )
    parse_time(authorization.get("issued_at"), "PID-prehash recovery issued_at")
    _sha_or_none(
        authorization_sha256, "PID-prehash recovery authorization SHA-256",
    )
    if (
        queue.get("queue_id") != PID_PREHASH_ENGINE_RECOVERY_QUEUE_ID
        or queue.get("revision") != PID_PREHASH_ENGINE_RECOVERY_SOURCE_REVISION
        or old_engine != PID_PREHASH_ENGINE_RECOVERY_PREDECESSOR_SHA256
        or queue.get("state") != "PARTIAL"
        or queue.get("current_stage") != "CLOSEOUT"
        or len(prior) != 1
        or prior[0].get("schema_version") != ENGINE_RESUME_SCHEMA
        or prior[0].get("new_engine_sha256") != old_engine
    ):
        raise QueueError("PID-prehash recovery source Queue identity is invalid")
    if any(record.get("lease") is not None for record in queue["tasks"].values()):
        raise QueueError("PID-prehash recovery forbids active leases")
    failed = [
        task_id for task_id, record in queue["tasks"].items()
        if record.get("status") == "FAILED"
    ]
    if failed != ["REMEDIATE-PREHASH-CHECK"]:
        raise QueueError("PID-prehash recovery requires the unique failed task")
    prehash = queue["tasks"]["REMEDIATE-PREHASH-CHECK"]
    result = prehash.get("result")
    if (
        prehash.get("attempts") != 1
        or prehash.get("approval") is not None
        or not isinstance(result, dict)
        or result.get("outcome") != "FAILED"
        or result.get("runtime_mutation") is not False
        or result.get("sensitive_data_included") is not False
        or result.get("raw_session_content_included") is not False
    ):
        raise QueueError("PID-prehash recovery failure evidence is invalid")
    gate = queue["tasks"]["REMEDIATE-APPROVAL-GATE"]
    if (
        gate.get("status") != "SUCCEEDED"
        or gate.get("lease") is not None
        or not isinstance(gate.get("approval"), dict)
        or gate["approval"].get("engine_sha256") != old_engine
        or not isinstance(gate.get("result"), dict)
        or gate["result"].get("runtime_mutation") is not False
    ):
        raise QueueError("PID-prehash recovery requires the invalidated old-engine gate")
    expected_launchd, current_launchd, current_postgres = (
        _pid_recovery_resource_proof(queue, authorization)
    )
    expected_refs = [
        f"launchd-expected-state-sha256:{expected_launchd}",
        f"launchd-current-state-sha256:{current_launchd}",
        f"postgresql-current-state-sha256:{current_postgres}",
        "audit-evidence:EV-GLOBAL-KNOWLEDGE-OS-2-PREHASH",
    ]
    if result.get("evidence_refs") != expected_refs:
        raise QueueError("PID-prehash recovery failure evidence does not prove PID-only drift")
    return {
        "old_engine": old_engine,
        "new_engine": new_engine,
        "preserved_prefix_sha256": preserved_prefix_sha256,
    }


def recover_pid_prehash_engine(
    path: Path, authorization_path: Path, revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Perform one exact append-only recovery; this is not compatible-resume."""
    path = path.resolve()
    authorization_path = authorization_path.resolve()
    authorization, authorization_sha256 = read_private_json_with_sha(authorization_path)
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if current_sha != expected_queue_sha256 or queue.get("revision") != revision:
            raise QueueError("PID-prehash recovery Queue precondition drifted")
        old_engine = stored_remediation_approval_engine_sha256(queue)
        validate_queue_data(
            queue, path=path, _approval_engine_sha256=old_engine,
        )
        proof = validate_pid_prehash_engine_recovery_source(
            queue, path, authorization, authorization_sha256,
            expected_queue_sha256,
        )
        source = json.loads(json.dumps(queue))
        descendants = _pid_recovery_descendants(queue, "REMEDIATE-PREHASH-CHECK")
        blocked = {
            task_id for task_id, record in queue["tasks"].items()
            if record.get("status") == "BLOCKED"
        }
        if blocked - descendants:
            raise QueueError("PID-prehash recovery descendant state drifted")
        gate = queue["tasks"]["REMEDIATE-APPROVAL-GATE"]
        gate["status"] = "PENDING"
        gate["approval"] = None
        gate["result"] = None
        gate["command_evidence"] = None
        prehash = queue["tasks"]["REMEDIATE-PREHASH-CHECK"]
        prehash["status"] = "PENDING"
        prehash["result"] = None
        prehash["command_evidence"] = None
        for task_id in blocked:
            queue["tasks"][task_id]["status"] = "PENDING"
        queue["stage_history"] = [
            entry for entry in queue["stage_history"]
            if STAGES.index(entry["stage"]) <= STAGES.index("REMEDIATE")
        ]
        marker = dict(authorization)
        marker["authorization_sha256"] = authorization_sha256
        queue["engine_transitions"].append(marker)
        append_event(
            queue, PID_PREHASH_ENGINE_RECOVERY_EVENT,
            "REMEDIATE-PREHASH-CHECK",
            f"old_engine={proof['old_engine'][:16]}; new_engine={proof['new_engine'][:16]}; pid_only=true; reapproval_required=true",
        )
        refresh(queue)
        queue["revision"] += 1
        queue["updated_at"] = now()
        if (
            queue["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"]
            != "WAITING_APPROVAL"
            or queue["tasks"]["REMEDIATE-PREHASH-CHECK"]["status"] != "PENDING"
            or queue.get("current_stage") != "REMEDIATE"
            or queue.get("state") != "WAITING_APPROVAL"
        ):
            raise QueueError("PID-prehash recovery did not restore the approval boundary")
        after = _pid_recovery_preserved_prefix(queue)
        before = _pid_recovery_preserved_prefix(source)
        preserved_checks = {
            "lineage": after["lineage"] == before["lineage"],
            "definitions": after["task_definitions"] == before["task_definitions"],
            "success": after["successful_tasks"] == before["successful_tasks"],
            "terminal": after["terminal_tasks"] == before["terminal_tasks"],
            "events": after["events"][:-1] == before["events"],
            "stage": after["stage_prefix"] == before["stage_prefix"],
            "transition": after["prior_transitions"][:-1] == before["prior_transitions"],
            "prefix_hash": sha256_bytes(canonical_json(before))
            == proof["preserved_prefix_sha256"],
        }
        if not all(preserved_checks.values()):
            failed = ",".join(key for key, passed in preserved_checks.items() if not passed)
            raise QueueError(f"PID-prehash recovery changed preserved Queue lineage: {failed}")
        validate_queue_data(queue, path=path)
        atomic_write(path, queue)
        return queue


def error_receipt(args: argparse.Namespace, exc: BaseException) -> dict[str, Any]:
    error_class = getattr(exc, "error_class", None)
    error_code = getattr(exc, "error_code", None)
    if (
        getattr(args, "command", None) == "validate-queue"
        and isinstance(exc, QueueError)
        and error_code in {"QUEUE_INVALID", "QUEUE_LEDGER_INVALID"}
    ):
        error_class, error_code = classify_queue_validation_error(exc)
    if error_class is None or error_code is None:
        if isinstance(exc, PermissionError):
            error_class, error_code = "permission", "FILESYSTEM_PERMISSION_DENIED"
        elif isinstance(exc, FileNotFoundError):
            error_class, error_code = "dependency", "FILESYSTEM_INPUT_NOT_FOUND"
        elif isinstance(exc, subprocess.TimeoutExpired):
            error_class, error_code = "timeout", "COMMAND_TIMEOUT"
        elif isinstance(exc, OSError):
            error_class, error_code = "filesystem", "FILESYSTEM_OPERATION_FAILED"
        else:
            error_class, error_code = "internal", "UNCLASSIFIED_FAILURE"
    return {
        "schema_version": ERROR_RECEIPT_SCHEMA,
        "ok": False,
        "operation": getattr(args, "command", "unknown"),
        "error_class": error_class,
        "error_code": error_code,
        # Never echo an unvalidated CLI task/path token into an error receipt.
        "last_failed_task": None,
    }


def classify_queue_validation_error(exc: QueueError) -> tuple[str, str]:
    """Map validate-queue ledger failures to stable non-secret diagnostics."""
    message = str(exc)
    mappings = (
        ("catalog hash drift", "validation", "QUEUE_CATALOG_HASH_DRIFT"),
        ("queue schema_version mismatch", "validation", "QUEUE_SCHEMA_MISMATCH"),
        ("invalid JSON in", "input", "QUEUE_JSON_INVALID"),
        ("regular non-symlink file required", "input", "QUEUE_FILE_NOT_REGULAR"),
        ("queue target, stage, or state is invalid", "validation", "QUEUE_STATE_INVALID"),
        ("queue authority paths or catalog hash are invalid", "validation", "QUEUE_AUTHORITY_INVALID"),
        ("queue tasks must be a non-empty object", "validation", "QUEUE_TASKS_INVALID"),
        ("fixed task definition drift", "validation", "QUEUE_FIXED_TASK_DEFINITION_DRIFT"),
        ("successful command has nonzero exit code", "validation", "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS"),
        ("stage_history", "validation", "QUEUE_STAGE_HISTORY_INVALID"),
        ("bound post-remediation audit artifacts drifted", "validation", "QUEUE_POST_AUDIT_DRIFT"),
        ("failure summary", "validation", "QUEUE_FAILURE_SUMMARY_INVALID"),
    )
    for needle, error_class, error_code in mappings:
        if needle in message:
            return error_class, error_code
    return "validation", "QUEUE_LEDGER_INVALID"


class RedactedArgumentParser(argparse.ArgumentParser):
    """Convert argparse diagnostics into one stable JSON-safe error."""

    def error(self, message: str) -> None:
        raise QueueError(
            "command-line arguments are invalid",
            error_class="input",
            error_code="CLI_ARGUMENT_INVALID",
        )


def parser() -> argparse.ArgumentParser:
    root = RedactedArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)
    # Fixed internal child probe. It accepts only a typed identity JSON object
    # and is invoked through the allowlisted venv interpreter by this engine.
    one = sub.add_parser("_typed-postgres-probe"); one.add_argument("--identity-json", required=True)
    one = sub.add_parser("validate-catalog"); one.add_argument("--catalog", type=Path, required=True)
    one = sub.add_parser("init"); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--target-mode", choices=TARGETS, required=True); one.add_argument("--audit-directory", type=Path); one.add_argument("--post-audit-directory", type=Path)
    add_output_options(one)
    one = sub.add_parser("successor-from-terminated"); one.add_argument("--predecessor", type=Path, required=True); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--audit-directory", type=Path, required=True); add_output_options(one)
    one = sub.add_parser("successor-from-complete-audit"); one.add_argument("--predecessor", type=Path, required=True); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--audit-directory", type=Path, required=True); add_output_options(one)
    one = sub.add_parser("create-remediation-successor-from-partial-closeout"); one.add_argument("--predecessor", type=Path, required=True); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--post-audit-directory", type=Path, required=True); add_output_options(one)
    one = sub.add_parser("inspect"); one.add_argument("--queue", type=Path, required=True); add_output_options(one)
    for name in ("next", "validate-queue"):
        one = sub.add_parser(name); one.add_argument("--queue", type=Path, required=True)
    one = sub.add_parser(POST_EXACT14_RECOVERY_OPERATION); one.add_argument("--queue", type=Path, required=True); one.add_argument("--authorization", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("claim"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--worker", required=True); one.add_argument("--lease-seconds", type=int, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("complete"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--result", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("approve"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--approval", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("execute"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("retry"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("retry-restore"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("cancel"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id"); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    for name in (
        "supersede", "recover-superseded-cancel",
        "terminate-invalid-expired-a3-lease",
        DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_OPERATION,
        "terminate-catalog-drift-successor",
    ):
        one = sub.add_parser(name)
        one.add_argument("--queue", type=Path, required=True)
        one.add_argument("--authorization", type=Path, required=True)
        one.add_argument("--expected-revision", type=int, required=True)
        one.add_argument("--expected-queue-sha256", required=True)
        add_output_options(one)
    one = sub.add_parser("reconcile"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("enqueue-findings"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--findings", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("record-audit-supplement"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--directory", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("record-manual-check-supplement"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--supplement", type=Path, required=True); one.add_argument("--union-first-plan", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("bind-prebinding-scope"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--packet", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser(HEALTHY_CURRENT_ACCEPTANCE_OPERATION); one.add_argument("--queue", type=Path, required=True); one.add_argument("--packet", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("adopt-external-receipt"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--packet", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("bind-phase-slices"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--request", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("compatible-resume-engine"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--authorization", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("recover-pid-prehash-engine"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--authorization", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("continue-to-remediate"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--post-audit-directory", type=Path, required=True); one.add_argument("--authorization", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    return root


def main(argv: list[str] | None = None) -> int:
    args = argparse.Namespace(command="parse")
    try:
        args = parser().parse_args(argv)
        prevalidate_cli_output(args)
        if args.command == "_typed-postgres-probe":
            identity = json.loads(args.identity_json, object_pairs_hook=_typed_strict_object)
            if not isinstance(identity, dict):
                raise QueueError("typed PostgreSQL identity is invalid")
            print(json.dumps(_TYPED_RESOURCE_STATE.postgres_child(identity), sort_keys=True, separators=(",", ":")))
        elif args.command == "validate-catalog":
            catalog, digest, summary = load_catalog(args.catalog); output({"ok": True, "catalog_sha256": digest, "task_count": summary["task_count"], "domain_owner_count": summary["domain_owner_count"]})
        elif args.command == "init":
            emit_queue(init_queue(args.catalog, args.project_root, args.output, args.run_id, args.target_mode, args.audit_directory, args.post_audit_directory), args.output, args.command, args)
        elif args.command == "successor-from-terminated":
            emit_queue(successor_from_terminated(
                args.predecessor, args.catalog, args.project_root, args.output,
                args.run_id, args.audit_directory,
            ), args.output, args.command, args)
        elif args.command == "successor-from-complete-audit":
            emit_queue(successor_from_complete_audit(
                args.predecessor, args.catalog, args.project_root, args.output,
                args.run_id, args.audit_directory,
            ), args.output, args.command, args)
        elif args.command == "create-remediation-successor-from-partial-closeout":
            emit_queue(create_remediation_successor_from_partial_closeout(
                args.predecessor, args.catalog, args.project_root, args.output,
                args.run_id, args.post_audit_directory,
            ), args.output, args.command, args)
        elif args.command == "inspect":
            emit_queue(load_queue(args.queue), args.queue, args.command, args)
        elif args.command == "next":
            queue = load_queue(args.queue); output({"queue_id": queue["queue_id"], "revision": queue["revision"], "state": queue["state"], "tasks": next_tasks(queue)})
        elif args.command == "validate-queue":
            output(validate_queue_for_readonly_cli(args.queue))
        elif args.command == POST_EXACT14_RECOVERY_OPERATION:
            emit_queue(recover_post_exact14_finalization(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "claim":
            emit_queue(claim_task(args.queue, args.task_id, args.worker, args.lease_seconds, args.expected_revision), args.queue, args.command, args)
        elif args.command == "complete":
            emit_queue(complete_task(args.queue, args.task_id, args.result, args.expected_revision), args.queue, args.command, args)
        elif args.command == "approve":
            emit_queue(approve_task(args.queue, args.task_id, args.approval, args.expected_revision), args.queue, args.command, args)
        elif args.command == "execute":
            emit_queue(execute_task(args.queue, args.task_id, args.expected_revision), args.queue, args.command, args)
        elif args.command == "retry":
            emit_queue(retry_task(args.queue, args.task_id, args.expected_revision), args.queue, args.command, args)
        elif args.command == "retry-restore":
            emit_queue(retry_restore_task(args.queue, args.expected_revision), args.queue, args.command, args)
        elif args.command == "cancel":
            emit_queue(cancel(args.queue, args.expected_revision, args.task_id), args.queue, args.command, args)
        elif args.command == "supersede":
            emit_queue(supersede(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "terminate-invalid-expired-a3-lease":
            emit_queue(terminate_invalid_expired_a3_lease(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_OPERATION:
            emit_queue(terminate_double_expired_a3_terminal_supersede_v1(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "terminate-catalog-drift-successor":
            emit_queue(terminate_catalog_drift_successor(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "recover-superseded-cancel":
            emit_queue(recover_superseded_cancel(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "reconcile":
            emit_queue(reconcile(args.queue, args.expected_revision), args.queue, args.command, args)
        elif args.command == "enqueue-findings":
            emit_queue(enqueue_findings(args.queue, args.findings, args.expected_revision), args.queue, args.command, args)
        elif args.command == "record-audit-supplement":
            emit_queue(record_audit_supplement(args.queue, args.directory, args.expected_revision), args.queue, args.command, args)
        elif args.command == "record-manual-check-supplement":
            emit_queue(record_manual_check_supplement(
                args.queue, args.supplement, args.union_first_plan,
                args.expected_revision, args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "bind-prebinding-scope":
            emit_queue(bind_prebinding_scope(
                args.queue, args.packet, args.expected_revision,
            ), args.queue, args.command, args)
        elif args.command == HEALTHY_CURRENT_ACCEPTANCE_OPERATION:
            emit_queue(accept_healthy_current(
                args.queue, args.packet, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "adopt-external-receipt":
            emit_queue(adopt_external_receipt(
                args.queue, args.packet, args.expected_revision,
            ), args.queue, args.command, args)
        elif args.command == "bind-phase-slices":
            queue, bindings = bind_phase_slices(args.queue, args.request, args.expected_revision)
            emit_queue(queue, args.queue, args.command, args, extra={"phase_slice_bindings": bindings})
        elif args.command == "compatible-resume-engine":
            emit_queue(compatible_resume_engine(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "recover-pid-prehash-engine":
            emit_queue(recover_pid_prehash_engine(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "continue-to-remediate":
            emit_queue(continue_to_remediate(args.queue, args.post_audit_directory, args.authorization, args.expected_revision), args.queue, args.command, args)
        else:
            raise QueueError("unknown command")
    except (QueueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps(error_receipt(args, exc), sort_keys=True), file=sys.stderr)
        return 2
    return 0


FORWARD_BINDING_SCHEMA = "paishu-ceo-agent/queue-forward-binding-v1"

def queue_identity_payload_v1(queue: dict[str, Any]) -> dict[str, Any]:
    """Stable forward identity: intentionally excludes mutable Queue bytes."""
    required = ("queue_id", "run_id", "revision", "catalog_sha256")
    if any(not isinstance(queue.get(key), (str, int)) for key in required):
        raise QueueError("forward Queue identity is incomplete")
    return {key: queue[key] for key in required}

def queue_identity_digest_v1(queue: dict[str, Any]) -> str:
    return sha256_bytes(canonical_json(queue_identity_payload_v1(queue)))

def validate_queue_forward_binding_v1(
    queue: dict[str, Any], binding: dict[str, Any], *, enabled: bool = False,
) -> dict[str, Any]:
    """Validate explicit v2 forward binding without changing v1 Queue parsing."""
    if enabled is not True:
        raise QueueError("forward binding v2 is not explicitly enabled")
    expected = {
        "schema_version", "queue_identity_digest", "authority_digest",
        "plan_id", "plan_digest", "plan_file_sha256",
        "authorization_file_sha256", "direction", "mutation_authority",
    }
    if not isinstance(binding, dict) or set(binding) != expected:
        raise QueueError("forward binding field set is invalid")
    if binding["schema_version"] != FORWARD_BINDING_SCHEMA:
        raise QueueError("forward binding schema mismatch")
    if binding["queue_identity_digest"] != queue_identity_digest_v1(queue):
        raise QueueError("forward Queue identity drift")
    for key in ("authority_digest", "plan_digest", "plan_file_sha256", "authorization_file_sha256"):
        if not isinstance(binding.get(key), str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", binding[key]):
            raise QueueError(f"forward binding invalid digest: {key}")
    if (
        binding.get("direction") != "queue-identity-to-plan-to-auth-to-final-record"
        or binding.get("mutation_authority") is not False
        or "queue_sha256" in binding
    ):
        raise QueueError("forward binding direction or authority is invalid")
    return binding

# Explicit v3 Current scope. Existing v1/v2 raw-memory contracts stay unchanged.
FRESH_MEMORY_SETTLEMENT_SCHEMA_V3 = "paishu-ceo-agent/fresh-memory-settlement-v3"
CURRENT_PROFILE_CONTRACT_SHA256 = "d953333cc93a717f8d570231158d6bdff3dc0d319a187ed87d6a2f2d820368fa"
CURRENT_MEMORY_NOTE = "portable-runtime/.codex/memories/CURRENT_PACKAGE_RUNTIME.md"
V3_DIFF_EXCLUDES = (".git", ".system", ".DS_Store", "__pycache__", ".pytest_cache", "*.pyc", "*.pyo", "skill-inventory-snapshot.json")
V3_FIELDS = {"schema_version", "agent_runtime_mutation", "observed_changes", "actor_attribution", "before", "after", "settlement_status", "successor_required", "durable_memory_union_authorized", "audit_evidence_refs", "profile_binding"}


def protected_memory_path(relative: str) -> bool:
    parts = Path(relative).parts
    return relative in {"MEMORY.md", "memory_summary.md", "raw_memories.md"} or bool(parts and parts[0] in {"rollout_summaries", "skills"})


def named_memory_inventory(root: Path) -> list[dict[str, Any]]:
    if not root.is_absolute() or root.resolve() != root or root.is_symlink() or not root.is_dir():
        raise QueueError("v3 memory root is not canonical")
    rows = []
    def walk(directory: Path) -> None:
        for entry in sorted(os.scandir(directory), key=lambda item: item.name):
            path = Path(entry.path)
            if entry.is_symlink():
                raise QueueError("v3 memory symlink forbidden")
            rel = path.relative_to(root).as_posix()
            if entry.name == ".git":
                continue
            info = entry.stat(follow_symlinks=False)
            if entry.is_dir(follow_symlinks=False):
                rows.append({"path": rel, "kind": "directory", "sha256": None, "mode": stat.S_IMODE(info.st_mode), "size": 0})
                walk(path)
            elif entry.is_file(follow_symlinks=False):
                rows.append({"path": rel, "kind": "file", "sha256": sha256_file(path), "mode": stat.S_IMODE(info.st_mode), "size": info.st_size})
            else:
                raise QueueError("v3 memory special file forbidden")
    walk(root)
    return sorted(rows, key=lambda item: item["path"])


def snapshot_current_profile_memory(portable: Path, live: Path) -> dict[str, Any]:
    before = (named_memory_inventory(portable), named_memory_inventory(live))
    argv = ["diff", "-qr"]
    for pattern in V3_DIFF_EXCLUDES:
        argv.extend(["-x", pattern])
    completed = subprocess.run(argv + [str(live), str(portable)], capture_output=True, timeout=60, check=False)
    if completed.returncode not in {0, 1} or completed.stderr:
        raise QueueError("v3 raw memory diff unavailable")
    after = (named_memory_inventory(portable), named_memory_inventory(live))
    if before != after:
        raise QueueError("v3 memory changed during scan")
    raw = completed.stdout.decode("utf-8").replace(str(live), "$LIVE_MEMORY").replace(str(portable), "$PORTABLE_MEMORY").splitlines()
    return {"portable_entries": before[0], "live_entries": before[1], "raw_diff": raw,
            "raw_difference_count": len(raw), "raw_diff_sha256": sha256_bytes(canonical_json(raw)),
            "raw_memory_parity": before[0] == before[1] and not raw}


def current_profile_memory_snapshot(queue: dict[str, Any]) -> dict[str, Any]:
    project = Path(queue["project_root"])
    codex_home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    return snapshot_current_profile_memory(project / "portable-runtime/.codex/memories", codex_home / "memories")


def expected_raw_memory_diffs(portable_rows: list[dict[str, Any]], live_rows: list[dict[str, Any]]) -> list[str]:
    import fnmatch
    portable = {row["path"]: row for row in portable_rows}
    live = {row["path"]: row for row in live_rows}
    lines = []
    def walk(prefix: str) -> None:
        children = {key[len(prefix):].split("/")[0] for key in set(portable) | set(live) if key.startswith(prefix)}
        for name in sorted(children):
            if any(fnmatch.fnmatchcase(name, pattern) for pattern in V3_DIFF_EXCLUDES):
                continue
            key = prefix + name
            a, b = portable.get(key), live.get(key)
            suffix = "/" + prefix.rstrip("/") if prefix else ""
            if a is None or b is None:
                lines.append(f"Only in {'$LIVE_MEMORY' if a is None else '$PORTABLE_MEMORY'}{suffix}: {name}")
            elif a["kind"] != b["kind"]:
                raise QueueError("v3 memory entry type drift")
            elif a["kind"] == "directory":
                walk(key + "/")
            elif a["sha256"] != b["sha256"]:
                lines.append(f"Files $LIVE_MEMORY/{key} and $PORTABLE_MEMORY/{key} differ")
    walk("")
    return lines


def validate_profile_snapshot(snapshot: Any) -> dict[str, Any]:
    if not isinstance(snapshot, dict) or set(snapshot) != {"portable_entries", "live_entries", "raw_diff", "raw_difference_count", "raw_diff_sha256", "raw_memory_parity"}:
        raise QueueError("v3 snapshot fields mismatch")
    for field in ("portable_entries", "live_entries"):
        rows = snapshot[field]
        if not isinstance(rows, list):
            raise QueueError("v3 inventory must be a list")
        previous = ""
        for row in rows:
            if not isinstance(row, dict) or set(row) != {"path", "kind", "sha256", "mode", "size"}:
                raise QueueError("v3 inventory row shape")
            rel = row["path"]
            if not isinstance(rel, str) or not rel or Path(rel).is_absolute() or Path(rel).as_posix() != rel or ".." in Path(rel).parts or rel <= previous:
                raise QueueError("v3 inventory path invalid")
            previous = rel
            if row["kind"] not in {"file", "directory"}:
                raise QueueError("v3 inventory kind invalid")
            if row["kind"] == "file" and (not isinstance(row["sha256"], str) or not SHA256.fullmatch(row["sha256"])):
                raise QueueError("v3 inventory hash invalid")
            if row["kind"] == "directory" and (row["sha256"] is not None or row["size"] != 0):
                raise QueueError("v3 directory evidence invalid")
            _int(row["mode"], "v3 mode", 0, 0o7777)
            _int(row["size"], "v3 size", 0, 2**63 - 1)
    raw = snapshot["raw_diff"]
    if not isinstance(raw, list) or any(not isinstance(line, str) or not line for line in raw):
        raise QueueError("v3 raw diff invalid")
    if type(snapshot["raw_difference_count"]) is not int or snapshot["raw_difference_count"] != len(raw) or snapshot["raw_diff_sha256"] != sha256_bytes(canonical_json(raw)):
        raise QueueError("v3 raw diff count/hash mismatch")
    if sorted(raw) != sorted(expected_raw_memory_diffs(snapshot["portable_entries"], snapshot["live_entries"])):
        raise QueueError("v3 raw diff evidence omits or adds inventory differences")
    if snapshot["raw_memory_parity"] is not (snapshot["portable_entries"] == snapshot["live_entries"] and not raw):
        raise QueueError("v3 raw parity misreported")
    return snapshot


def governed_memory_entries(snapshot: dict[str, Any], side: str) -> list[dict[str, Any]]:
    return [row for row in snapshot[side] if not protected_memory_path(row["path"])]


def current_memory_profile_binding(project: Path) -> dict[str, Any]:
    contract = project / "scripts/current_package_contract.py"
    source_manifest = project / "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
    runtime_manifest = project / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
    for path in (contract, source_manifest, runtime_manifest):
        if path.resolve() != path or path.is_symlink() or not path.is_file():
            raise QueueError("v3 profile source not canonical")
    raw = contract.read_bytes()
    if sha256_bytes(raw) != CURRENT_PROFILE_CONTRACT_SHA256:
        raise QueueError("v3 Current profile code drift")
    namespace = {"__name__": "verified_current_profile", "__file__": str(contract)}
    exec(compile(raw, str(contract), "exec"), namespace)
    manifest = read_json(source_manifest)
    runtime = read_json(runtime_manifest)
    rendered = namespace["render_condensed_runtime_memory"](runtime).encode("utf-8")
    rows = manifest.get("rows")
    if manifest.get("schema_version") != "paishu/current-package-source-v1" or manifest.get("profile") != "current" or manifest.get("mutation_authority") is not False or not isinstance(rows, list) or len(rows) != 1:
        raise QueueError("v3 Current source profile invalid")
    row = rows[0]
    if namespace.get("CONDENSED_MEMORY_RELATIVE_PATH") != CURRENT_MEMORY_NOTE or row != {"path": "CURRENT_PACKAGE_RUNTIME.md", "type": "file", "mode": 420, "size": len(rendered), "sha256": sha256_bytes(rendered)}:
        raise QueueError("v3 Current memory member profile drift")
    return {"contract_sha256": sha256_bytes(raw), "source_manifest_sha256": sha256_file(source_manifest), "runtime_manifest_sha256": sha256_file(runtime_manifest), "note_sha256": sha256_bytes(rendered), "note_size": len(rendered)}


def validate_current_profile_settlement(value: Any, outcome: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != V3_FIELDS or value.get("schema_version") != FRESH_MEMORY_SETTLEMENT_SCHEMA_V3:
        raise QueueError("v3 settlement shape invalid")
    if outcome != "SUCCEEDED" or value.get("agent_runtime_mutation") is not False or value.get("durable_memory_union_authorized") is not False or value.get("successor_required") is not False or value.get("actor_attribution") != "unknown" or value.get("settlement_status") != "current_profile_ready":
        raise QueueError("v3 authority or outcome invalid")
    before = validate_profile_snapshot(value["before"])
    after = validate_profile_snapshot(value["after"])
    if value["observed_changes"] is not (before != after):
        raise QueueError("v3 observed changes mismatch; actor remains unknown")
    governed = [governed_memory_entries(snap, side) for snap in (before, after) for side in ("portable_entries", "live_entries")]
    if any(rows != governed[0] for rows in governed[1:]):
        raise QueueError("v3 non-protected memory differs or changed")
    if len(_str_list(value["audit_evidence_refs"], "v3 evidence refs", nonempty=True)) < 2:
        raise QueueError("v3 requires before and after evidence")
    binding = value["profile_binding"]
    if not isinstance(binding, dict) or set(binding) != {"contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256", "note_size"}:
        raise QueueError("v3 profile binding fields invalid")
    for field in ("contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256"):
        if not isinstance(binding[field], str) or not SHA256.fullmatch(binding[field]):
            raise QueueError("v3 profile binding hash invalid")
    return value


def validate_current_profile_live_binding(queue: dict[str, Any], value: dict[str, Any]) -> None:
    validate_current_profile_settlement(value, "SUCCEEDED")
    if value["after"] != current_profile_memory_snapshot(queue):
        raise QueueError("v3 current raw memory evidence drift or omission")
    if value["profile_binding"] != current_memory_profile_binding(Path(queue["project_root"])):
        raise QueueError("v3 Current input profile drift")


def validate_current_profile_zip(queue: dict[str, Any], value: dict[str, Any]) -> dict[str, Any]:
    import zipfile
    validate_current_profile_live_binding(queue, value)
    archive = Path(queue["project_root"]) / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
    if archive.resolve() != archive or archive.is_symlink() or not archive.is_file():
        raise QueueError("v3 rebuilt Current ZIP unavailable")
    forbidden_hashes = {row["sha256"] for side in ("portable_entries", "live_entries") for row in value["after"][side] if row["kind"] == "file" and protected_memory_path(row["path"])}
    expected = "PAISHU-Codex-Current/" + CURRENT_MEMORY_NOTE
    seen = set(); memory_members = []
    with zipfile.ZipFile(archive) as bundle:
        for item in bundle.infolist():
            name = item.filename
            parts = name.rstrip("/").split("/")
            if name in seen or "\\" in name or any(part in {"", ".", ".."} for part in parts) or parts[0] != "PAISHU-Codex-Current" or stat.S_ISLNK(item.external_attr >> 16):
                raise QueueError("v3 unsafe or duplicate package member")
            seen.add(name)
            if item.is_dir():
                continue
            payload = bundle.read(item)
            if parts[-1] in {"MEMORY.md", "memory_summary.md", "raw_memories.md"} or "rollout_summaries" in parts or sha256_bytes(payload) in forbidden_hashes:
                raise QueueError("v3 protected memory history in package, including relocated copies")
            for index in range(len(parts) - 1):
                if parts[index:index + 2] == [".codex", "memories"]:
                    memory_members.append(name)
            if name == expected and (sha256_bytes(payload) != value["profile_binding"]["note_sha256"] or len(payload) != value["profile_binding"]["note_size"]):
                raise QueueError("v3 Current note bytes drift")
    if memory_members != [expected]:
        raise QueueError("v3 package must carry exactly the one approved memory note")
    return {"zip_sha256": sha256_file(archive), "memory_members": memory_members, "all_members_checked": len(seen), "protected_history_absent": True}


def current_build_invocation(queue_path: Path, expected_prestate_file: Path) -> dict[str, Any]:
    """Read-only extraction for the external A4 owner; no claim, write or launch."""
    queue = load_queue(queue_path)
    task_id = "VERIFY-BUILD-CURRENT-PACKAGE"
    record = queue.get("tasks", {}).get(task_id, {})
    approval = record.get("approval")
    settlement = queue.get("tasks", {}).get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT", {})
    value = (settlement.get("result") or {}).get("memory_settlement")
    project = Path(queue["project_root"])
    if queue.get("current_stage") != "VERIFY" or record.get("status") != "RUNNING" or record.get("lease") is None or record.get("definition", {}).get("action_class") != "A4":
        raise QueueError("Current invocation requires an already RUNNING A4 build task")
    if not isinstance(approval, dict) or approval.get("decision") != "approved" or approval.get("task_id") != task_id:
        raise QueueError("Current invocation requires its existing approved build binding")
    for key in ("queue_id", "catalog_sha256", "target_mode", "plan_digest", "target_bindings_digest"):
        if approval.get(key) != queue.get(key):
            raise QueueError("Current invocation approval lineage drift")
    validate_remediation_approval_engine_binding(approval, queue)
    if settlement.get("status") != "SUCCEEDED" or not isinstance(value, dict) or value.get("schema_version") not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V2, FRESH_MEMORY_SETTLEMENT_SCHEMA_V3, FRESH_MEMORY_SETTLEMENT_SCHEMA_V4, FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}:
        raise QueueError("Current invocation requires existing successful v2/v3 settlement")
    targets = [str(project / relative) for relative in CURRENT_PACKAGE_TARGETS]
    prehashes = approval.get("current_pre_hashes")
    if approval.get("target_realpaths") != targets or not isinstance(prehashes, dict) or set(prehashes) != set(targets):
        raise QueueError("Current invocation requires the approved exact six prehashes")
    if any(not isinstance(value, str) or (value != "missing" and SHA256.fullmatch(value) is None) for value in prehashes.values()):
        raise QueueError("Current invocation approved prehash invalid")
    if value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V8:
        validate_v8_profile_live_binding(queue, value)
        validate_v8_current_prestate(queue, value, prehashes)
    if value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V7:
        validate_v7_profile_live_binding(queue, value)
        validate_v7_current_prestate(queue, value, prehashes)
    if value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V6:
        validate_v6_profile_live_binding(queue, value)
        validate_v6_current_prestate(queue, value, prehashes)
    if not expected_prestate_file.is_absolute() or expected_prestate_file.resolve() != expected_prestate_file or expected_prestate_file.exists() or not expected_prestate_file.parent.is_dir() or project in expected_prestate_file.parents:
        raise QueueError("Current invocation requires an absent external temporary map path")
    return {"schema_version": "paishu-ceo-agent/current-build-invocation-v1", "queue_id": queue["queue_id"],
            "queue_revision": queue["revision"], "expected_prestate": dict(prehashes),
            "argv": [sys.executable, "-B", str(project / "scripts/build_current_package.py"), "--expected-prestate", str(expected_prestate_file)] + selected_build_arguments(value),
            "mutation_authority": False, "execute_performed": False,
            "next_owner_action": "Write exactly expected_prestate to the external temporary map and invoke argv only under existing platform permission; never recapture target hashes as authorization."}


def current_profile_exit_gate(queue_path: Path, project: Path) -> dict[str, Any]:
    queue = load_queue(queue_path)
    record = queue.get("tasks", {}).get("VERIFY-RUNTIME-PARITY", {})
    settlement = queue.get("tasks", {}).get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT", {})
    value = (settlement.get("result") or {}).get("memory_settlement")
    build = queue.get("tasks", {}).get("VERIFY-BUILD-CURRENT-PACKAGE", {})
    if queue.get("project_root") != str(project) or queue.get("current_stage") != "VERIFY" or record.get("status") != "RUNNING" or record.get("lease") is None or settlement.get("status") != "SUCCEEDED" or build.get("status") != "SUCCEEDED" or not isinstance(value, dict) or value.get("schema_version") not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4,FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,FRESH_MEMORY_SETTLEMENT_SCHEMA_V6,FRESH_MEMORY_SETTLEMENT_SCHEMA_V7,FRESH_MEMORY_SETTLEMENT_SCHEMA_V8}:
        raise QueueError("explicit Current profile requires the active post-build VERIFY task")
    package = validate_current_profile_zip(queue, value)
    profile_scope = {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3: "current-profile-v3", FRESH_MEMORY_SETTLEMENT_SCHEMA_V4: "current-profile-v4", FRESH_MEMORY_SETTLEMENT_SCHEMA_V5: "current-profile-v5", FRESH_MEMORY_SETTLEMENT_SCHEMA_V6: "current-profile-v6", FRESH_MEMORY_SETTLEMENT_SCHEMA_V7: "current-profile-v7", FRESH_MEMORY_SETTLEMENT_SCHEMA_V8: "current-profile-v8"}[value["schema_version"]]
    return {**selected_exit_fields(queue,value), "scope": profile_scope, "raw_memory_parity": value["after"]["raw_memory_parity"], "raw_memory_diff": value["after"]["raw_diff"], "raw_difference_count": value["after"]["raw_difference_count"], "raw_diff_sha256": value["after"]["raw_diff_sha256"], "actor_attribution": "unknown", "package": package, "memory_mutation_authority": False}



# Additive v4: old v3 code and its fixed contract hash retain their meaning.
FRESH_MEMORY_SETTLEMENT_SCHEMA_V4 = "paishu-ceo-agent/fresh-memory-settlement-v4"
SELECTED_CONTRACT_SHA256 = "fd6298638df69be89f1c9f7dd2d90e7d869a5062f65660860bb9c6dee49b6676"
RIGHTS_SELECTION_CODE_SHA256 = "4e0738fac2c06ca93beec4cfa8cf885e5b647a3afc0909d88570306348372ffc"
V4_FIELDS = V3_FIELDS | {"source_selection"}

def selected_module(project):
    import importlib.util
    source=project/"scripts/rights_source_selection.py"
    if source.resolve()!=source or source.is_symlink() or sha256_file(source)!=RIGHTS_SELECTION_CODE_SHA256:
        raise QueueError("v4 selection implementation drift")
    spec=importlib.util.spec_from_file_location("queue_rights_selection",source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def selected_policy(project,value):
    import sys
    source=project/"scripts/current_package_contract.py"
    if source.resolve()!=source or source.is_symlink() or sha256_file(source)!=SELECTED_CONTRACT_SHA256:
        raise QueueError("v4 Current contract drift")
    if str(project/"scripts") not in sys.path:sys.path.insert(0,str(project/"scripts"))
    binding=value.get("source_selection")
    if not isinstance(binding,dict) or set(binding)!={"path","sha256","code_sha256","selected_inventory_sha256"} or binding["code_sha256"]!=RIGHTS_SELECTION_CODE_SHA256:
        raise QueueError("v4 source binding invalid")
    module=selected_module(project);policy=module.Selection(project,Path(binding["path"]),binding["sha256"])
    if policy.policy["selected_source_inventory_sha256"]!=binding["selected_inventory_sha256"]:
        raise QueueError("v4 selected inventory binding drift")
    policy.parity()
    return policy

def selected_profile_binding(project,policy):
    from current_package_contract import render_condensed_runtime_memory
    source=project/"00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
    runtime_path=project/"00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
    projected=policy.project_bytes("00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",runtime_path.read_bytes())
    runtime=json.loads(projected);note=render_condensed_runtime_memory(runtime).encode()
    manifest=json.loads(policy.project_bytes("00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json",source.read_bytes()))
    row={"path":"CURRENT_PACKAGE_RUNTIME.md","type":"file","mode":420,"size":len(note),"sha256":sha256_bytes(note)}
    source_rows_sha256=sha256_bytes(json.dumps([row],ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
    if manifest.get("rows")!=[row] or manifest.get("inventory_digest")!=source_rows_sha256 or manifest.get("mutation_authority") is not False:
        raise QueueError("v4 selected note source manifest drift")
    return {"contract_sha256":SELECTED_CONTRACT_SHA256,"source_manifest_sha256":sha256_file(source),"runtime_manifest_sha256":sha256_file(runtime_path),"note_sha256":sha256_bytes(note),"note_size":len(note)}
