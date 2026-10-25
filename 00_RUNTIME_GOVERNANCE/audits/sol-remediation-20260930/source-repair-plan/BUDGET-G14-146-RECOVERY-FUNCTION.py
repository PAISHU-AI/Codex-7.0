def recover_post_exact14_finalization(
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
        or plan.get("plan_digest") != "7cfe28a45d589066a4ac5a9e8cc1f3bd9ccb070302d270cef7967eab95d9f0f3"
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
        target_path = Path(plan["project_root"]) / target["relative_path"]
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
    validate_exact14_manifest_receipt(queue, stdout)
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
