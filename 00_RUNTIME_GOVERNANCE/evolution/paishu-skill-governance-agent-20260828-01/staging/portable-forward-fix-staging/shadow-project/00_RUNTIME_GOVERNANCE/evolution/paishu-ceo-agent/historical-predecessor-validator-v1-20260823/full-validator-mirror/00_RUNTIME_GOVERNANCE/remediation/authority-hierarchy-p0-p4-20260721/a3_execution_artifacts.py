#!/usr/bin/env python3
"""Create exact A3 approval/authorization requests and queue result evidence.

This helper only writes new mode-0600 artifacts inside its remediation bundle.
It never calls ``task_queue.py approve/claim/complete``, never writes a target,
and cannot grant host/platform permission.  ``permission-request`` deliberately
emits ``decision=pending``; a separate platform authority must issue the final
``a3-platform-permission-v1`` artifact.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
import a3_exact_executor as executor


def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def _stamp(value: dt.datetime) -> str:
    return value.isoformat()


def _absolute(value: str, code: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise executor.ExecutorError(code)
    return path


def _write_new(layout: executor.Layout, output: Path, value: dict[str, Any]) -> None:
    executor._relative_under(output, layout.bundle_root, "OUTPUT_OUTSIDE_BUNDLE")
    if output.exists() or output.is_symlink():
        raise executor.ExecutorError("OUTPUT_ALREADY_EXISTS")
    executor._ensure_output_directory(output.parent, layout)
    executor.atomic_write_json(output, value)


def _load_queue(
    layout: executor.Layout, queue_path: Path
) -> tuple[dict[str, Any], bytes]:
    data = executor.secure_read_file(
        queue_path,
        root=layout.queue_root,
        code="QUEUE_UNSAFE",
        require_mode_600=True,
    )
    queue = executor._load_queue_with_engine(layout, queue_path)
    if queue.get("schema_version") != executor.QUEUE_SCHEMA:
        raise executor.ExecutorError("QUEUE_SCHEMA_INVALID")
    if queue.get("approval_contract_version") != 2 or queue.get("target_mode") != "REMEDIATE":
        raise executor.ExecutorError("QUEUE_APPROVAL_CONTRACT_INVALID")
    return queue, data


def approval_payload(
    *,
    layout: executor.Layout,
    queue_path: Path,
    task_id: str,
    approver: str,
    rationale: str,
) -> dict[str, Any]:
    queue, _ = _load_queue(layout, queue_path)
    executor.require_slug(approver, "APPROVER_INVALID")
    executor.require_string(rationale, "APPROVAL_RATIONALE_INVALID")
    record = queue.get("tasks", {}).get(task_id)
    if not isinstance(record, dict) or record.get("status") != "WAITING_APPROVAL":
        raise executor.ExecutorError("TASK_NOT_WAITING_APPROVAL")
    definition = record.get("definition")
    if not isinstance(definition, dict) or definition.get("action_class") != "A3":
        raise executor.ExecutorError("TASK_NOT_A3")
    binding = definition.get("phase_slice_binding")
    if definition.get("kind") != "approval-gate":
        if (
            definition.get("kind") != "finding-remediation-slice"
            or definition.get("handler") is not None
            or not isinstance(binding, dict)
            or binding.get("parent_finding_id") not in executor.ALLOWED_FINDINGS
        ):
            raise executor.ExecutorError("TASK_IS_NOT_EXTERNAL_A3_SLICE")
    value: dict[str, Any] = {
        "schema_version": executor.APPROVAL_SCHEMA,
        "task_id": task_id,
        "decision": "approved",
        "approver": approver,
        "rationale": rationale,
        "queue_id": queue["queue_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "target_mode": queue["target_mode"],
        "binding_revision": queue["revision"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "issued_at": _stamp(_now()),
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "engine_sha256": executor.sha256_bytes(
            executor.secure_read_file(
                layout.engine_path,
                root=layout.project_root,
                code="ENGINE_UNSAFE",
            )
        ),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
    }
    if isinstance(binding, dict):
        for field in (
            "audit_id",
            "artifact_set_sha256",
            "finding_snapshot_sha256",
            "idempotency_key",
            "parent_finding_id",
            "slice_id",
            "phase",
            "parent_binding_digest",
            "slice_plan_digest",
            "slice_prehash_digest",
            "target_realpaths",
            "current_pre_hashes",
        ):
            value[field] = binding[field]
    return value


def _slice_snapshot(
    *,
    layout: executor.Layout,
    queue_path: Path,
    manifest_path: Path,
    approval_path: Path,
    expected_status: str,
) -> tuple[
    dict[str, Any],
    bytes,
    dict[str, Any],
    bytes,
    dict[str, Any],
    bytes,
    dict[str, Any],
    list[dict[str, Any]],
]:
    queue, queue_data = _load_queue(layout, queue_path)
    manifest, manifest_data, indexed = executor.load_manifest(layout, manifest_path)
    approval_data = executor.secure_read_file(
        approval_path,
        root=layout.bundle_root,
        code="APPROVAL_UNSAFE",
        require_mode_600=True,
    )
    approval = executor.decode_json(approval_data, "APPROVAL_JSON_INVALID")
    task_id = approval.get("task_id")
    record = queue.get("tasks", {}).get(task_id)
    if not isinstance(record, dict) or record.get("status") != expected_status:
        raise executor.ExecutorError(
            "TASK_NOT_CLAIMED" if expected_status == "RUNNING" else "TASK_NOT_READY_FOR_PRECLAIM"
        )
    definition = record.get("definition", {})
    binding = definition.get("phase_slice_binding")
    if (
        definition.get("kind") != "finding-remediation-slice"
        or definition.get("action_class") != "A3"
        or definition.get("handler") is not None
        or not isinstance(binding, dict)
        or binding.get("parent_finding_id") not in executor.ALLOWED_FINDINGS
    ):
        raise executor.ExecutorError("TASK_IS_NOT_EXTERNAL_A3_SLICE")
    if record.get("approval") != approval or approval.get("decision") != "approved":
        raise executor.ExecutorError("APPROVAL_PAYLOAD_MISMATCH")
    finding = binding["parent_finding_id"]
    rows: list[dict[str, Any]] = []
    for target_realpath in binding.get("target_realpaths", []):
        relative = executor._relative_under(
            Path(target_realpath), layout.project_root, "TARGET_OUTSIDE_PROJECT"
        )
        row = indexed.get(relative)
        if not isinstance(row, dict) or row.get("finding_id") != finding:
            raise executor.ExecutorError("TARGET_NOT_IN_MANIFEST_SLICE")
        if row.get("pre_sha256") != binding.get("current_pre_hashes", {}).get(target_realpath):
            raise executor.ExecutorError("TARGET_PREHASH_BINDING_MISMATCH")
        source = executor._source_bytes(Path(manifest["candidate_root"]), relative)
        if executor.sha256_bytes(source) != row["candidate_sha256"]:
            raise executor.ExecutorError("SOURCE_HASH_DRIFT")
        current, _ = executor._read_optional_relative(
            layout.project_root, relative, "TARGET_UNSAFE"
        )
        current_sha = "missing" if current is None else executor.sha256_bytes(current)
        if current_sha != row["pre_sha256"]:
            raise executor.ExecutorError("TARGET_PREHASH_DRIFT")
        rows.append(row)
    if not rows:
        raise executor.ExecutorError("PHASE_TARGET_BINDING_INVALID")
    if manifest.get("queue_id") != queue.get("queue_id") or manifest.get("run_id") != queue.get("run_id"):
        raise executor.ExecutorError("MANIFEST_QUEUE_BINDING_MISMATCH")
    return queue, queue_data, manifest, manifest_data, approval, approval_data, binding, rows


def authorization_payload(
    *,
    layout: executor.Layout,
    queue_path: Path,
    manifest_path: Path,
    approval_path: Path,
    permission_path: Path,
    authorizer: str,
    rationale: str,
    ttl_seconds: int,
) -> dict[str, Any]:
    executor.require_slug(authorizer, "AUTHORIZER_INVALID")
    executor.require_string(rationale, "AUTHORIZATION_RATIONALE_INVALID")
    if not isinstance(ttl_seconds, int) or not 30 <= ttl_seconds <= 1800:
        raise executor.ExecutorError("AUTHORIZATION_TTL_INVALID")
    (
        queue,
        queue_data,
        manifest,
        manifest_data,
        approval,
        approval_data,
        binding,
        rows,
    ) = _slice_snapshot(
        layout=layout,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        expected_status="RUNNING",
    )
    record = queue["tasks"][approval["task_id"]]
    lease = record.get("lease")
    if not isinstance(lease, dict):
        raise executor.ExecutorError("TASK_LEASE_INVALID")
    permission_data = executor.secure_read_file(
        permission_path,
        root=layout.bundle_root,
        code="PLATFORM_PERMISSION_UNSAFE",
        require_mode_600=True,
    )
    permission = executor.decode_json(
        permission_data, "PLATFORM_PERMISSION_JSON_INVALID"
    )
    executor._exact_fields(
        permission,
        executor.PLATFORM_PERMISSION_FIELDS,
        "PLATFORM_PERMISSION_FIELDS_INVALID",
    )
    if (
        permission.get("schema_version") != executor.PLATFORM_PERMISSION_SCHEMA
        or permission.get("decision") != "granted"
        or permission.get("permission_scope")
        != executor.PLATFORM_PERMISSION_SCOPE
    ):
        raise executor.ExecutorError("PLATFORM_PERMISSION_NOT_GRANTED")
    preclaim_revision = permission.get("preclaim_queue_revision")
    if (
        not isinstance(preclaim_revision, int)
        or isinstance(preclaim_revision, bool)
        or queue.get("revision") != preclaim_revision + 1
    ):
        raise executor.ExecutorError("CLAIM_REVISION_TRANSITION_INVALID")
    events = queue.get("events")
    if (
        not isinstance(events, list)
        or not events
        or events[-1].get("event") != "TASK_CLAIMED"
        or events[-1].get("task_id") != approval["task_id"]
    ):
        raise executor.ExecutorError("CLAIM_EVENT_MISMATCH")
    issued = _now()
    expires = issued + dt.timedelta(seconds=ttl_seconds)
    lease_expires = executor.parse_time(lease.get("expires_at"), "TASK_LEASE_INVALID")
    permission_expires = executor.parse_time(
        permission.get("expires_at"), "PLATFORM_PERMISSION_TIME_INVALID"
    )
    if expires > lease_expires or expires > permission_expires:
        raise executor.ExecutorError("AUTHORIZATION_EXCEEDS_LEASE")
    engine_data = executor.secure_read_file(
        layout.engine_path,
        root=layout.project_root,
        code="ENGINE_UNSAFE",
    )
    executor_data = executor.secure_read_file(
        layout.executor_path,
        root=layout.bundle_root,
        code="EXECUTOR_UNSAFE",
    )
    target_digest = executor._target_subset_digest(rows)
    stable_permission_bindings = {
        "queue_schema_version": executor.QUEUE_SCHEMA,
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "run_id": queue["run_id"],
        "task_id": approval["task_id"],
        "finding_id": binding["parent_finding_id"],
        "slice_id": binding["slice_id"],
        "phase": "A3",
        "manifest_path": str(manifest_path),
        "manifest_sha256": executor.sha256_bytes(manifest_data),
        "candidate_root": manifest["candidate_root"],
        "executor_sha256": executor.sha256_bytes(executor_data),
        "engine_path": str(layout.engine_path),
        "engine_sha256": executor.sha256_bytes(engine_data),
        "approval_path": str(approval_path),
        "approval_sha256": executor.sha256_bytes(approval_data),
        "approval_payload_sha256": executor.payload_sha256(approval),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "target_realpaths": binding["target_realpaths"],
        "target_subset_sha256": target_digest,
    }
    for field, expected in stable_permission_bindings.items():
        if permission.get(field) != expected:
            raise executor.ExecutorError("PLATFORM_PERMISSION_BINDING_MISMATCH")
    return {
        "schema_version": executor.AUTHORIZATION_SCHEMA,
        "decision": "approved",
        "authorizer": authorizer,
        "rationale": rationale,
        "issued_at": _stamp(issued),
        "expires_at": _stamp(expires),
        "queue_schema_version": executor.QUEUE_SCHEMA,
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_sha256": executor.sha256_bytes(queue_data),
        "queue_revision": queue["revision"],
        "preclaim_queue_sha256": permission["preclaim_queue_sha256"],
        "preclaim_queue_revision": preclaim_revision,
        "run_id": queue["run_id"],
        "task_id": approval["task_id"],
        "finding_id": binding["parent_finding_id"],
        "slice_id": binding["slice_id"],
        "phase": "A3",
        "worker": lease["worker"],
        "lease_token_sha256": executor.sha256_bytes(lease["token"].encode("utf-8")),
        "manifest_path": str(manifest_path),
        "manifest_sha256": executor.sha256_bytes(manifest_data),
        "candidate_root": manifest["candidate_root"],
        "executor_sha256": executor.sha256_bytes(executor_data),
        "engine_path": str(layout.engine_path),
        "engine_sha256": executor.sha256_bytes(engine_data),
        "approval_path": str(approval_path),
        "approval_sha256": executor.sha256_bytes(approval_data),
        "approval_payload_sha256": executor.payload_sha256(approval),
        "platform_permission_path": str(permission_path),
        "platform_permission_sha256": executor.sha256_bytes(permission_data),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "target_realpaths": binding["target_realpaths"],
        "target_subset_sha256": target_digest,
        "scope": executor.SCOPE,
        "mutation_authority": True,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def permission_request_payload(
    *,
    layout: executor.Layout,
    queue_path: Path,
    manifest_path: Path,
    approval_path: Path,
    ttl_seconds: int,
) -> dict[str, Any]:
    if not isinstance(ttl_seconds, int) or not 30 <= ttl_seconds <= 1800:
        raise executor.ExecutorError("PLATFORM_PERMISSION_TTL_INVALID")
    (
        queue,
        queue_data,
        manifest,
        manifest_data,
        approval,
        approval_data,
        binding,
        rows,
    ) = _slice_snapshot(
        layout=layout,
        queue_path=queue_path,
        manifest_path=manifest_path,
        approval_path=approval_path,
        expected_status="READY",
    )
    issued = _now()
    engine_data = executor.secure_read_file(
        layout.engine_path, root=layout.project_root, code="ENGINE_UNSAFE"
    )
    executor_data = executor.secure_read_file(
        layout.executor_path, root=layout.bundle_root, code="EXECUTOR_UNSAFE"
    )
    return {
        "schema_version": executor.PLATFORM_PERMISSION_SCHEMA,
        "decision": "pending",
        "granted_by": "platform-provider-pending",
        "rationale": "Separate host/platform filesystem permission has not yet been granted.",
        "issued_at": _stamp(issued),
        "expires_at": _stamp(issued + dt.timedelta(seconds=ttl_seconds)),
        "queue_schema_version": executor.QUEUE_SCHEMA,
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "preclaim_queue_sha256": executor.sha256_bytes(queue_data),
        "preclaim_queue_revision": queue["revision"],
        "run_id": queue["run_id"],
        "task_id": approval["task_id"],
        "finding_id": binding["parent_finding_id"],
        "slice_id": binding["slice_id"],
        "phase": "A3",
        "manifest_path": str(manifest_path),
        "manifest_sha256": executor.sha256_bytes(manifest_data),
        "candidate_root": manifest["candidate_root"],
        "executor_sha256": executor.sha256_bytes(executor_data),
        "engine_path": str(layout.engine_path),
        "engine_sha256": executor.sha256_bytes(engine_data),
        "approval_path": str(approval_path),
        "approval_sha256": executor.sha256_bytes(approval_data),
        "approval_payload_sha256": executor.payload_sha256(approval),
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "target_realpaths": binding["target_realpaths"],
        "target_subset_sha256": executor._target_subset_digest(rows),
        "permission_scope": executor.PLATFORM_PERMISSION_SCOPE,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)

    approval = sub.add_parser("approval")
    approval.add_argument("--queue", required=True)
    approval.add_argument("--task-id", required=True)
    approval.add_argument("--approver", required=True)
    approval.add_argument("--rationale", required=True)
    approval.add_argument("--output", required=True)

    authorization = sub.add_parser("authorization")
    authorization.add_argument("--queue", required=True)
    authorization.add_argument("--manifest", required=True)
    authorization.add_argument("--approval", required=True)
    authorization.add_argument("--platform-permission", required=True)
    authorization.add_argument("--authorizer", required=True)
    authorization.add_argument("--rationale", required=True)
    authorization.add_argument("--ttl-seconds", type=int, default=120)
    authorization.add_argument(
        "--confirm-exact-project-portable-a3", action="store_true", required=True
    )
    authorization.add_argument("--output", required=True)

    permission = sub.add_parser("permission-request")
    permission.add_argument("--queue", required=True)
    permission.add_argument("--manifest", required=True)
    permission.add_argument("--approval", required=True)
    permission.add_argument("--ttl-seconds", type=int, default=600)
    permission.add_argument("--output", required=True)

    result = sub.add_parser("result")
    result.add_argument("--receipt", required=True)
    result.add_argument("--output", required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    layout = executor.production_layout()
    try:
        output = _absolute(args.output, "OUTPUT_PATH_INVALID")
        if args.command == "approval":
            value = approval_payload(
                layout=layout,
                queue_path=_absolute(args.queue, "QUEUE_PATH_INVALID"),
                task_id=args.task_id,
                approver=args.approver,
                rationale=args.rationale,
            )
        elif args.command == "authorization":
            if not args.confirm_exact_project_portable_a3:
                raise executor.ExecutorError("EXPLICIT_AUTHORIZATION_CONFIRMATION_REQUIRED")
            value = authorization_payload(
                layout=layout,
                queue_path=_absolute(args.queue, "QUEUE_PATH_INVALID"),
                manifest_path=_absolute(args.manifest, "MANIFEST_PATH_INVALID"),
                approval_path=_absolute(args.approval, "APPROVAL_PATH_INVALID"),
                permission_path=_absolute(
                    args.platform_permission, "PLATFORM_PERMISSION_PATH_INVALID"
                ),
                authorizer=args.authorizer,
                rationale=args.rationale,
                ttl_seconds=args.ttl_seconds,
            )
        elif args.command == "permission-request":
            value = permission_request_payload(
                layout=layout,
                queue_path=_absolute(args.queue, "QUEUE_PATH_INVALID"),
                manifest_path=_absolute(args.manifest, "MANIFEST_PATH_INVALID"),
                approval_path=_absolute(args.approval, "APPROVAL_PATH_INVALID"),
                ttl_seconds=args.ttl_seconds,
            )
        else:
            value = executor.result_from_receipt(
                layout, _absolute(args.receipt, "RECEIPT_PATH_INVALID")
            )
        _write_new(layout, output, value)
        print(
            json.dumps(
                {
                    "ok": True,
                    "schema_version": value["schema_version"],
                    "output_sha256": executor.payload_sha256(value),
                    "queue_mutation": False,
                    "target_mutation": False,
                    "platform_permission_granted": False
                    if args.command == "permission-request"
                    else None,
                },
                sort_keys=True,
            )
        )
        return 0
    except executor.ExecutorError as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error_class": "a3_execution_artifacts",
                    "error_code": exc.code,
                    "sensitive_data_included": False,
                    "raw_session_content_included": False,
                },
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
