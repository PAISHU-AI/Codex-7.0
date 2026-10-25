#!/usr/bin/env python3
"""Durable STATUS -> AUDIT -> REMEDIATE control-plane queue.

The engine deliberately exposes no generic command runner.  A catalog may name
only a handler in ``HANDLER_BUILDERS`` and every handler expands to fixed argv.
Queue files contain redacted summaries and hashes, never command output.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Iterator


CATALOG_SCHEMA = "paishu-ceo-agent/control-plane-task-catalog-v1"
QUEUE_SCHEMA = "paishu-ceo-agent/control-plane-queue-v1"
RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"
RECEIPT_SCHEMA = "paishu-ceo-agent/queue-command-receipt-v1"
ERROR_RECEIPT_SCHEMA = "paishu-ceo-agent/queue-command-error-v1"
APPROVAL_SCHEMA = "paishu-ceo-agent/task-approval-v1"
PHASE_SLICE_SCHEMA = "paishu-ceo-agent/phase-slice-binding-v1"
PHASE_SLICE_REQUEST_SCHEMA = "paishu-ceo-agent/phase-slice-request-v1"
APPROVAL_CONTRACT_LEGACY = 1
APPROVAL_CONTRACT_CURRENT = 2
CONTINUATION_AUTH_SCHEMA = "paishu-ceo-agent/queue-continuation-authorization-v1"
CONTINUATION_MARKER_SCHEMA = "paishu-ceo-agent/queue-continuation-v1"
CONTINUATION_OPERATION = "continue-to-remediate"
CONTINUATION_EVENT = "QUEUE_CONTINUED_TO_REMEDIATE"
TERMINATION_SCHEMA = "paishu-ceo-agent/queue-termination-v1"
SUPERSEDE_AUTH_SCHEMA = "paishu-ceo-agent/queue-supersede-authorization-v2"
LEGACY_SUPERSEDE_AUTH_SCHEMA = "paishu-ceo-agent/queue-supersede-authorization-v1"
SUPERSEDE_OPERATION = "supersede"
LEGACY_SUPERSEDE_OPERATION = "supersede-via-canonical-cancel"
SUPERSEDE_EVENT = "QUEUE_SUPERSEDED"
STAGES = ("STATUS", "AUDIT", "REMEDIATE", "VERIFY", "CLOSEOUT")
TARGETS = ("STATUS", "AUDIT", "REMEDIATE")
DIRECT_STAGE_PATHS = {
    "STATUS": ("STATUS", "CLOSEOUT"),
    "AUDIT": ("STATUS", "AUDIT", "CLOSEOUT"),
    "REMEDIATE": STAGES,
}
PROMOTED_STAGE_PATH = (
    "STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "VERIFY", "CLOSEOUT",
)
TASK_STATES = {
    "PENDING", "READY", "RUNNING", "WAITING_APPROVAL", "SUCCEEDED",
    "FAILED", "MANUAL_CHECK", "BLOCKED", "CANCELLED", "SKIPPED",
}
TERMINAL = {"SUCCEEDED", "FAILED", "MANUAL_CHECK", "BLOCKED", "CANCELLED", "SKIPPED"}
DEPENDENCY_SUCCESS = {"SUCCEEDED", "MANUAL_CHECK", "SKIPPED"}
DEPENDENCY_FAILURE = {"FAILED", "BLOCKED", "CANCELLED"}
QUEUE_STATES = {"RUNNING", "WAITING_APPROVAL", "PARTIAL", "BLOCKED", "COMPLETE", "CANCELLED"}
KINDS = {"queue-operation", "command", "agent-inspection", "aggregate", "domain-assessment", "approval-gate", "finding-remediation", "finding-remediation-slice"}
ACTIONS = {"A1", "A2", "A3", "A4"}
FAILURE_POLICIES = {"block_dependents"}
FINDING_ACTIONS = {"auto_fix_safe", "approval_required", "manual_only", "accepted_risk"}
FINDING_STATUSES = {"open", "fixed", "manual_check", "accepted_risk"}
SEVERITIES = {"blocker", "high", "medium", "low"}
DOMAINS = {f"G{i:02d}" for i in range(1, 16)}
PHASE_SLICE_ACTIONS = {"A3", "A4"}
SLUG = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
FINDING_ID = re.compile(r"^G(?:0[1-9]|1[0-5])-[A-Z0-9][A-Z0-9-]{1,126}$")
AUDIT_DIR = re.compile(r"^PAISHU-Codex-Global-Audit-\d{8}-\d{6}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
ERROR_CLASS = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
ERROR_CODE = re.compile(r"^[A-Z][A-Z0-9_]{1,127}$")
EVENT_NAME = re.compile(r"^[A-Z][A-Z0-9_]{0,127}$")
EXPECTED_AUDIT_FILES = (
    "GLOBAL-AUDIT-REPORT.md", "G01-G15-STATUS.json", "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl", "INVENTORY-PARITY.json", "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
)
REQUIRED_TASKS = {
    "QUEUE-INIT", "STATUS-USER-PREFERENCES", "STATUS-RESTORE-READINESS",
    "STATUS-PACKAGE-FRESHNESS", "STATUS-AUTHORITY-DRIFT-FRESHNESS", "STATUS-NEXT-TASK",
    "STATUS-CLOSEOUT", "AUDIT-PREFLIGHT", "AUDIT-SYNTHESIZE",
    "AUDIT-GENERATE-ARTIFACTS", "AUDIT-VALIDATE-ARTIFACTS", "AUDIT-CLOSEOUT",
    "AUDIT-COMMERCIAL-CONTENT", "REMEDIATE-INGEST-FINDINGS", "REMEDIATE-PLAN",
    "REMEDIATE-TARGET-BINDINGS", "REMEDIATE-APPROVAL-GATE", "REMEDIATE-PREHASH-CHECK",
    "REMEDIATE-APPLY-BARRIER", "REMEDIATE-PROJECT-RECORD", "REMEDIATE-RUNTIME-MEMORY-SYNC",
    "REMEDIATE-REFRESH-MANIFESTS", "REMEDIATE-SYNC-LIVE", "REMEDIATE-SAFE-CLEANUP",
    "VERIFY-FINDINGS", "VERIFY-POST-AUDIT-PREFLIGHT", "VERIFY-POST-AUDIT-SYNTHESIZE",
    "VERIFY-POST-AUDIT-GENERATE-ARTIFACTS", "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",
    "VERIFY-RUNTIME-PARITY", "VERIFY-REGISTRY-DISCOVERY",
    "VERIFY-POST-FRESH-MEMORY-SETTLEMENT", "VERIFY-BUILD-CURRENT-PACKAGE",
    "VERIFY-RESTORE", "VERIFY-PACKAGE-FRESHNESS", "VERIFY-CHECKSUM",
    "VERIFY-RELEASE", "VERIFY-FINAL-STATUS", "REMEDIATE-CLOSEOUT",
}
CURRENT_PACKAGE_TARGETS = [
    "PAISHU-Codex-Current",
    "PAISHU-Codex-Current.zip",
    "PAISHU-Codex-Current.SHA256.txt",
]
CURRENT_CATALOG_VERSION = "1.4.0"
CURRENT_FIXED_TASK_COUNT = 104
PREVIOUS_COMPLETE_CATALOG_VERSION = "1.3.0"
PREVIOUS_COMPLETE_CATALOG_SHA256 = "e19c155cf199619ed7b28570fb0c061ad95bcb5b56523acdc051ad42b3b133f9"
PREVIOUS_QUEUE_ENGINE_SHA256 = "d349bbb3e39818ae811156aa5af39af0883ab9da5206585323511626e7d82209"
LEGACY_COMPLETE_CATALOG_VERSION = "1.2.0"
LEGACY_COMPLETE_CATALOG_SHA256 = "8874382b127ff41549d5837b01ad66b8643d65876945dab10ea6f261b123dd7b"
LEGACY_QUEUE_ENGINE_SHA256 = "0733a4f10914478544c6872e121dee73387961f5dffe14adc306f132de535bf2"
LEGACY_COMPLETE_CATALOGS = {
    PREVIOUS_COMPLETE_CATALOG_SHA256: {
        "catalog_version": PREVIOUS_COMPLETE_CATALOG_VERSION,
        "task_count": 103,
        "engine_sha256": PREVIOUS_QUEUE_ENGINE_SHA256,
    },
    LEGACY_COMPLETE_CATALOG_SHA256: {
        "catalog_version": LEGACY_COMPLETE_CATALOG_VERSION,
        "task_count": 103,
        "engine_sha256": LEGACY_QUEUE_ENGINE_SHA256,
    },
}
STRICT_SUCCESS_DEPENDENCIES = {
    ("VERIFY-BUILD-CURRENT-PACKAGE", "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"),
}
FRESH_MEMORY_SETTLEMENT_SCHEMA = "paishu-ceo-agent/fresh-memory-settlement-v1"
FRESH_MEMORY_SETTLEMENT_SCHEMA_V2 = "paishu-ceo-agent/fresh-memory-settlement-v2"
FRESH_MEMORY_INVENTORY_SCHEMA = "paishu-ceo-agent/fresh-memory-inventory-evidence-v1"
FRESH_MEMORY_SETTLEMENT_FIELDS = {
    "schema_version", "agent_runtime_mutation", "host_side_effect_observed",
    "before", "after", "settlement_status", "successor_required",
    "durable_memory_union_authorized", "audit_evidence_refs",
}
FRESH_MEMORY_SNAPSHOT_FIELDS = {
    "portable_digest", "live_digest", "difference_count",
}
FRESH_MEMORY_INVENTORY_ENTRY_FIELDS = {
    "path_sha256", "content_sha256", "mode", "size",
}

PHASE_SLICE_REQUEST_FIELDS = {
    "schema_version", "queue_id", "parent_finding_id", "parent_binding_digest",
    "plan_digest", "target_bindings_digest", "binding_revision", "engine_sha256",
    "creator", "rationale", "issued_at", "remediation_authority",
    "sensitive_data_included", "raw_session_content_included", "slices",
}
PHASE_SLICE_REQUEST_SLICE_FIELDS = {"phase", "target_realpaths"}
PHASE_SLICE_BINDING_FIELDS = {
    "schema_version", "queue_id", "catalog_sha256", "parent_finding_id",
    "parent_task_id", "slice_id", "phase", "target_realpaths",
    "current_pre_hashes", "compensation_scope", "parent_binding_digest",
    "slice_plan_digest", "slice_prehash_digest", "idempotency_key",
    "audit_id", "artifact_set_sha256", "finding_snapshot_sha256",
    "created_at",
}

CONTINUATION_AUTH_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "queue_id", "run_id", "queue_path", "source_target_mode", "target_mode",
    "binding_revision", "catalog_sha256", "capability_registry_sha256",
    "audit_id", "audit_artifact_hashes", "audit_artifact_set_sha256",
    "finding_snapshot_sha256", "queue_prefix_sha256", "task_prefix_sha256",
    "event_prefix_sha256", "stage_prefix_sha256", "post_audit_directory",
    "post_audit_pre_hash", "engine_sha256", "idempotency_key",
    "remediation_authority", "plan_digest", "target_bindings_digest",
    "issued_at", "expires_on_drift", "external_side_effect",
    "data_leaves_device", "sensitive_data_included",
    "raw_session_content_included",
}

CONTINUATION_MARKER_FIELDS = {
    "schema_version", "operation", "source_target_mode", "target_mode",
    "queue_id", "run_id", "queue_path",
    "source_revision", "continuation_revision", "source_task_count",
    "source_event_count", "source_stage_count", "source_updated_at",
    "source_counts", "queue_prefix_sha256", "task_prefix_sha256",
    "event_prefix_sha256", "stage_prefix_sha256", "catalog_sha256",
    "capability_registry_sha256", "audit_id",
    "audit_artifact_set_sha256", "finding_snapshot_sha256",
    "post_audit_directory", "engine_sha256", "authorization_sha256",
    "idempotency_key", "remediation_authority", "continued_at",
}

SUPERSEDE_AUTH_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "queue_id", "run_id", "queue_path", "binding_revision",
    "queue_pre_sha256", "catalog_sha256", "capability_registry_sha256",
    "engine_sha256", "audit_id", "audit_artifact_set_sha256",
    "finding_snapshot_sha256", "plan_digest", "target_bindings_digest",
    "phase_slice_bindings_digest", "preserved_successful_result_hashes",
    "approval_evidence_summary", "approval_evidence_sha256", "issued_at",
    "expires_on_drift", "external_side_effect", "data_leaves_device",
    "sensitive_data_included", "raw_session_content_included",
}

LEGACY_SUPERSEDE_AUTH_FIELDS = {
    "schema_version", "operation", "old_queue_path", "old_queue_id",
    "old_run_id", "expected_revision", "expected_state",
    "old_queue_pre_sha256", "catalog_sha256", "engine_sha256", "audit_id",
    "audit_artifact_set_sha256", "plan_digest", "target_bindings_digest",
    "phase_slice_bindings_digest", "event_count",
    "completed_slice_evidence", "supersede_reason",
    "approval_evidence_summary", "approval_evidence_sha256",
    "queue_cancel_authority", "fresh_queue_init_authority",
    "runtime_mutation_authority", "sensitive_data_included",
    "raw_session_content_included", "issued_at",
}

TERMINATION_MARKER_FIELDS = {
    "schema_version", "operation", "disposition", "reason_code",
    "queue_id", "run_id", "queue_path", "source_revision",
    "termination_revision", "source_queue_pre_sha256", "source_updated_at",
    "source_state", "source_current_stage", "source_counts",
    "source_cancel_requested", "source_task_count", "source_event_count",
    "source_event_prefix_sha256", "source_stage_count",
    "source_stage_prefix_sha256", "cancelled_task_statuses",
    "catalog_sha256", "capability_registry_sha256", "engine_sha256",
    "authorization_sha256", "approval_evidence_sha256", "audit_id",
    "audit_artifact_set_sha256", "finding_snapshot_sha256", "plan_digest",
    "target_bindings_digest", "phase_slice_bindings_digest",
    "preserved_successful_result_hashes", "cancel_revision",
    "cancel_event_seq", "legacy_authorized_source_revision",
    "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
    "verification_completed", "closeout_completed", "successor_required",
    "legacy_cancel_recovery", "created_at",
}


class QueueError(ValueError):
    """Fail-closed input, state, authority, dependency, or permission error."""

    def __init__(
        self,
        message: str,
        *,
        error_class: str = "validation",
        error_code: str = "QUEUE_INVALID",
    ) -> None:
        super().__init__(message)
        self.error_class = error_class
        self.error_code = error_code


def _reject_constant(value: str) -> None:
    raise QueueError(f"non-finite JSON constant is forbidden: {value}")


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise QueueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def strict_json_text(text: str, label: str) -> Any:
    try:
        value = json.loads(text, object_pairs_hook=_pairs, parse_constant=_reject_constant)
    except (json.JSONDecodeError, QueueError) as exc:
        raise QueueError(f"invalid JSON in {label}: {exc}") from exc
    return value


def read_json(path: Path, *, require_absolute: bool = True) -> Any:
    if require_absolute and not path.is_absolute():
        raise QueueError(f"path must be absolute: {path}")
    if path.is_symlink() or not path.is_file():
        raise QueueError(f"regular non-symlink file required: {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise QueueError(
            "JSON input is not valid UTF-8",
            error_class="input",
            error_code="JSON_UTF8_INVALID",
        ) from exc
    return strict_json_text(text, str(path))


def read_private_json_with_sha(path: Path) -> tuple[Any, str]:
    """Read and hash one mode-0600 JSON file through the checked descriptor."""
    if not path.is_absolute():
        raise QueueError(f"path must be absolute: {path}")
    try:
        if path.resolve(strict=True) != path:
            raise QueueError(f"path must be canonical: {path}")
        before = os.lstat(path)
    except (FileNotFoundError, OSError) as exc:
        raise QueueError(f"private authorization file is unavailable: {path}") from exc
    if not stat.S_ISREG(before.st_mode) or stat.S_IMODE(before.st_mode) != 0o600:
        raise QueueError("private authorization must be a mode-0600 regular file")
    flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise QueueError(f"private authorization cannot be opened safely: {path}") from exc
    try:
        opened = os.fstat(descriptor)
        if (
            not stat.S_ISREG(opened.st_mode)
            or stat.S_IMODE(opened.st_mode) != 0o600
            or (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino)
        ):
            raise QueueError("private authorization identity or mode changed before open")
        chunks: list[bytes] = []
        while True:
            block = os.read(descriptor, 1024 * 1024)
            if not block:
                break
            chunks.append(block)
        after = os.fstat(descriptor)
        current = os.lstat(path)
        stable_fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        if (
            path.resolve(strict=True) != path
            or any(getattr(opened, field) != getattr(after, field) for field in stable_fields)
            or any(getattr(after, field) != getattr(current, field) for field in stable_fields)
            or not stat.S_ISREG(current.st_mode)
            or stat.S_IMODE(current.st_mode) != 0o600
        ):
            raise QueueError("private authorization changed while it was being read")
    except OSError as exc:
        raise QueueError(f"private authorization changed or became unavailable: {path}") from exc
    finally:
        os.close(descriptor)
    try:
        text = b"".join(chunks).decode("utf-8")
    except UnicodeDecodeError as exc:
        raise QueueError(f"invalid UTF-8 in private authorization: {path}") from exc
    payload = b"".join(chunks)
    return strict_json_text(text, str(path)), sha256_bytes(payload)


def read_private_json(path: Path) -> Any:
    """Read one mode-0600 JSON file through the descriptor that was checked."""
    return read_private_json_with_sha(path)[0]


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_path(path: Path) -> str:
    """Hash one exact file or directory target without following symlinks."""
    if not path.exists():
        return "missing"
    if path.is_symlink():
        raise QueueError(f"exact target may not be a symlink: {path}")
    if path.is_file():
        return sha256_file(path)
    if not path.is_dir():
        raise QueueError(f"exact target must be a file or directory: {path}")
    rows: list[list[str]] = []
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise QueueError(f"exact target tree may not contain symlinks: {item}")
        if item.is_file():
            rows.append([item.relative_to(path).as_posix(), sha256_file(item)])
    return sha256_bytes(canonical_json(rows))


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def parse_time(value: Any, label: str) -> dt.datetime:
    if not isinstance(value, str):
        raise QueueError(f"{label} must be an ISO timestamp")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise QueueError(f"{label} must be an ISO timestamp") from exc
    if parsed.tzinfo is None:
        raise QueueError(f"{label} must include an offset")
    return parsed


def _fixed(project: Path, *argv: str) -> list[str]:
    resolved: list[str] = []
    for item in argv:
        if item.startswith("@/"):
            resolved.append(str(project / item[2:]))
        else:
            resolved.append(item)
    return resolved


def _python(script: str, *args: str) -> Callable[[Path, dict[str, Any]], list[str]]:
    return lambda project, queue: _fixed(project, sys.executable, "-B", f"@/{script}", *args)


def _bound_agent_script(queue: dict[str, Any], script: str) -> str:
    """Resolve an Agent-owned handler from the Queue-bound catalog authority.

    This keeps persisted argv evidence stable when the candidate engine audits a
    ledger created by the canonical Portable Agent, while new candidate queues
    still execute only their own staged Agent script.
    """
    catalog_path = Path(queue["catalog_path"])
    return str(catalog_path.parent.parent / "scripts" / script)


HANDLER_BUILDERS: dict[str, Callable[[Path, dict[str, Any]], list[str]]] = {
    "validate-ceo-agent": _python("scripts/validate_paishu_ceo_agent.py"),
    "audit-runtime-version": _python("scripts/audit_runtime_version_contract.py"),
    "audit-portable-runtime": _python("scripts/audit_portable_runtime.py"),
    "audit-role-activation": _python("scripts/audit_role_activation_contract.py"),
    "audit-skill-lifecycle": _python("scripts/audit_skill_lifecycle.py"),
    "audit-project-memory-evidence": _python("scripts/audit_project_memory_evidence.py"),
    "audit-project-agents": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs"),
    "audit-project-memory": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs"),
    "audit-memory-system": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs"),
    "audit-skill-execution-tiers": _python("scripts/audit_skill_execution_tiers.py"),
    "audit-skill-frontmatter": _python("scripts/audit_skill_frontmatter_yaml.py"),
    "verify-skill-routes": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs"),
    "check-skill-source-review": _python("scripts/generate_skill_source_review.py", "--check"),
    "audit-knowledge-governance": lambda p, q: [
        sys.executable,
        "-B",
        _bound_agent_script(q, "knowledge_governance.py"),
        "audit",
        "--project-root",
        str(p),
        "--service-mode",
        "auto",
    ],
    "audit-commercial-content": _python("scripts/audit_commercial_pack_content.py"),
    "restore-dry-run": lambda p, q: _fixed(p, "bash", "@/scripts/restore_on_new_mac.sh", "--dry-run"),
    "verify-restored-runtime": lambda p, q: _fixed(
        p, "bash", "@/scripts/verify_restored_runtime.sh",
    ),
    "audit-current-package-freshness": _python("scripts/audit_asset_pack_freshness.py", "--package", "PAISHU-Codex-Current"),
    "generate-runtime-governance-manifests": _python("scripts/generate_runtime_governance_manifests.py"),
    "validate-audit-artifacts": lambda p, q: _fixed(
        p,
        sys.executable,
        "-B",
        "@/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        "--directory",
        q["audit_directory"],
    ),
    "validate-post-audit-artifacts": lambda p, q: _fixed(
        p,
        sys.executable,
        "-B",
        "@/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        "--directory",
        q["post_audit_directory"],
    ),
    "verify-current-checksum": lambda p, q: _fixed(p, "bash", "@/scripts/verify_colleague_pack_checksum.sh", "PAISHU-Codex-Current.SHA256.txt"),
    "final-release-check": lambda p, q: _fixed(p, "bash", "@/scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"),
}


HANDLER_PREFLIGHTS: dict[str, str] = {
    "validate-ceo-agent": "project-readonly",
    "audit-runtime-version": "project-readonly",
    "audit-portable-runtime": "project-readonly",
    "audit-role-activation": "project-readonly",
    "audit-skill-lifecycle": "project-readonly",
    "audit-project-memory-evidence": "project-readonly",
    "audit-project-agents": "project-readonly",
    "audit-project-memory": "project-readonly",
    "audit-memory-system": "project-readonly",
    "audit-skill-execution-tiers": "project-readonly",
    "audit-skill-frontmatter": "project-readonly",
    "verify-skill-routes": "project-readonly",
    "check-skill-source-review": "project-readonly",
    "audit-knowledge-governance": "agent-readonly",
    "audit-commercial-content": "project-readonly",
    "restore-dry-run": "project-readonly",
    "verify-restored-runtime": "project-readonly",
    "audit-current-package-freshness": "project-readonly",
    "generate-runtime-governance-manifests": "project-writer-manifests",
    "validate-audit-artifacts": "project-readonly",
    "validate-post-audit-artifacts": "project-readonly",
    "verify-current-checksum": "project-readonly",
    "final-release-check": "project-readonly",
}
HANDLER_PREFLIGHT_PROFILES = {
    "project-readonly", "agent-readonly", "project-writer-manifests",
}


VALIDATOR_HANDLERS = {
    name
    for name in HANDLER_BUILDERS
    if name.startswith(("audit-", "validate-", "verify-", "check-", "final-"))
}


def _fixed_script_preflight(path: Path, allowed_root: Path) -> None:
    """Require a readable fixed script whose resolved identity stays in scope."""
    try:
        metadata = os.lstat(path)
    except FileNotFoundError as exc:
        raise QueueError(
            "fixed handler input is unavailable",
            error_class="dependency",
            error_code="HANDLER_INPUT_NOT_FOUND",
        ) from exc
    except PermissionError as exc:
        raise QueueError(
            "fixed handler input cannot be inspected",
            error_class="permission",
            error_code="HANDLER_INPUT_NOT_READABLE",
        ) from exc
    if stat.S_ISLNK(metadata.st_mode):
        raise QueueError(
            "fixed handler input cannot be a symlink",
            error_class="permission",
            error_code="HANDLER_INPUT_SYMLINK",
        )
    if not stat.S_ISREG(metadata.st_mode):
        raise QueueError(
            "fixed handler input must be a regular file",
            error_class="dependency",
            error_code="HANDLER_INPUT_NOT_REGULAR",
        )
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(allowed_root.resolve(strict=True))
    except (FileNotFoundError, ValueError) as exc:
        raise QueueError(
            "fixed handler input resolves outside its allowlisted root",
            error_class="permission",
            error_code="HANDLER_INPUT_OUTSIDE_ROOT",
        ) from exc
    if not os.access(resolved, os.R_OK):
        raise QueueError(
            "fixed handler input is not readable",
            error_class="permission",
            error_code="HANDLER_INPUT_NOT_READABLE",
        )


def _manifest_writer_preflight(project: Path) -> None:
    """Validate the exact manifest write root without creating any path."""
    governance = project / "00_RUNTIME_GOVERNANCE"
    manifest_root = governance / "manifests"
    for candidate, missing_code in (
        (project, "PROJECT_ROOT_NOT_FOUND"),
        (governance, "MANIFEST_WRITE_PARENT_NOT_FOUND"),
    ):
        try:
            metadata = os.lstat(candidate)
        except FileNotFoundError as exc:
            raise QueueError(
                "manifest write parent is unavailable",
                error_class="dependency",
                error_code=missing_code,
            ) from exc
        if stat.S_ISLNK(metadata.st_mode):
            raise QueueError(
                "manifest write parent cannot be a symlink",
                error_class="permission",
                error_code="MANIFEST_WRITE_PARENT_SYMLINK",
            )
        if not stat.S_ISDIR(metadata.st_mode):
            raise QueueError(
                "manifest write parent must be a directory",
                error_class="dependency",
                error_code="MANIFEST_WRITE_PARENT_NOT_DIRECTORY",
            )
        if not os.access(candidate, os.W_OK | os.X_OK):
            raise QueueError(
                "manifest write parent is not writable",
                error_class="permission",
                error_code="MANIFEST_WRITE_PARENT_NOT_WRITABLE",
            )
    if manifest_root.exists() or manifest_root.is_symlink():
        metadata = os.lstat(manifest_root)
        if stat.S_ISLNK(metadata.st_mode):
            raise QueueError(
                "manifest write root cannot be a symlink",
                error_class="permission",
                error_code="MANIFEST_WRITE_ROOT_SYMLINK",
            )
        if not stat.S_ISDIR(metadata.st_mode):
            raise QueueError(
                "manifest write root must be a directory",
                error_class="dependency",
                error_code="MANIFEST_WRITE_ROOT_NOT_DIRECTORY",
            )
        if not os.access(manifest_root, os.W_OK | os.X_OK):
            raise QueueError(
                "manifest write root is not writable",
                error_class="permission",
                error_code="MANIFEST_WRITE_ROOT_NOT_WRITABLE",
            )


def preflight_handler_argv(
    queue: dict[str, Any], task_id: str, argv: list[str],
) -> None:
    """Fail before claiming when execution authority is unavailable.

    The preflight records no filesystem contents.  It distinguishes a missing
    dependency from a denied executable or unreadable fixed input so a failed
    launch cannot strand a durable Queue lease.
    """
    project = Path(queue["project_root"])
    if not project.is_dir():
        raise QueueError(
            "project root is unavailable",
            error_class="dependency",
            error_code="PROJECT_ROOT_NOT_FOUND",
        )
    if not os.access(project, os.R_OK | os.X_OK):
        raise QueueError(
            "project root is not readable",
            error_class="permission",
            error_code="PROJECT_ROOT_NOT_READABLE",
        )
    executable = Path(argv[0]) if Path(argv[0]).is_absolute() else None
    resolved = str(executable) if executable is not None else shutil.which(argv[0])
    if resolved is None or not Path(resolved).is_file():
        raise QueueError(
            "allowlisted executable is unavailable",
            error_class="dependency",
            error_code="EXECUTABLE_NOT_FOUND",
        )
    if not os.access(resolved, os.X_OK):
        raise QueueError(
            "allowlisted executable is not executable",
            error_class="permission",
            error_code="EXECUTABLE_NOT_ALLOWED",
        )
    record = queue["tasks"][task_id]
    handler = record["definition"].get("handler")
    profile = HANDLER_PREFLIGHTS.get(handler)
    if profile not in HANDLER_PREFLIGHT_PROFILES:
        raise QueueError(
            "allowlisted handler has no fixed preflight profile",
            error_class="dependency",
            error_code="HANDLER_PREFLIGHT_PROFILE_MISSING",
        )
    allowed_script_root = (
        Path(__file__).resolve().parents[1]
        if profile == "agent-readonly"
        else project.resolve(strict=True)
    )
    for item in argv[1:]:
        candidate = Path(item)
        if not candidate.is_absolute():
            continue
        if candidate.suffix in {".py", ".sh", ".mjs"}:
            _fixed_script_preflight(candidate, allowed_script_root)
    if profile == "project-writer-manifests":
        _manifest_writer_preflight(project)


def classify_command_failure(
    handler: str, return_code: int, *, timed_out: bool = False,
) -> tuple[str, str]:
    """Return one stable redacted class/code pair without command output."""
    if timed_out:
        return "timeout", "COMMAND_TIMEOUT"
    if return_code == 126:
        return "permission", "COMMAND_PERMISSION_DENIED"
    if return_code == 127:
        return "dependency", "COMMAND_DEPENDENCY_MISSING"
    if handler in {"restore-dry-run", "verify-restored-runtime"}:
        return "restore", f"RESTORE_EXIT_{return_code}"
    if handler == "audit-current-package-freshness":
        return "freshness", f"FRESHNESS_EXIT_{return_code}"
    if handler in VALIDATOR_HANDLERS:
        return "validator", f"VALIDATOR_EXIT_{return_code}"
    return "command", f"COMMAND_EXIT_{return_code}"


def classify_launch_exception(exc: BaseException) -> tuple[int, str, str]:
    """Classify one post-claim launch failure without persisting exception text."""
    if isinstance(exc, (KeyboardInterrupt, SystemExit)):
        return 130, "interrupted", "COMMAND_INTERRUPTED"
    if isinstance(exc, subprocess.TimeoutExpired):
        return 124, "timeout", "COMMAND_TIMEOUT"
    if isinstance(exc, QueueError):
        return 125, "validator", "COMMAND_FINALIZATION_INVALID"
    if isinstance(exc, FileNotFoundError):
        return 127, "dependency", "COMMAND_EXECUTABLE_DISAPPEARED"
    if isinstance(exc, PermissionError):
        return 126, "permission", "COMMAND_PERMISSION_DENIED"
    if isinstance(exc, OSError):
        return 125, "filesystem", "COMMAND_OS_ERROR"
    if isinstance(exc, subprocess.SubprocessError):
        return 125, "execution", "COMMAND_SUBPROCESS_ERROR"
    return 125, "internal", "COMMAND_INTERNAL_ERROR"


def _exception_stream(value: Any) -> bytes:
    """Normalize TimeoutExpired streams for hashing without retaining content."""
    if isinstance(value, bytes):
        return value
    if isinstance(value, str):
        return value.encode("utf-8", errors="replace")
    return b""


def _string(value: Any, label: str, *, pattern: re.Pattern[str] | None = None, limit: int = 2000) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise QueueError(f"{label} must be a non-empty string up to {limit} characters")
    if pattern and not pattern.fullmatch(value):
        raise QueueError(f"{label} has invalid format")
    return value


def _bool(value: Any, label: str) -> bool:
    if not isinstance(value, bool):
        raise QueueError(f"{label} must be boolean")
    return value


def _int(value: Any, label: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise QueueError(f"{label} must be an integer in {low}..{high}")
    return value


def _str_list(value: Any, label: str, *, nonempty: bool = False) -> list[str]:
    if not isinstance(value, list) or (nonempty and not value):
        raise QueueError(f"{label} must be {'a non-empty' if nonempty else 'an'} array")
    result = []
    for index, item in enumerate(value):
        result.append(_string(item, f"{label}[{index}]", limit=1000))
    if len(result) != len(set(result)):
        raise QueueError(f"{label} contains duplicates")
    return result


def remediation_binding(definition: dict[str, Any]) -> Any:
    """Return the exact executable binding for a remediation task."""
    if "phase_slice_binding" in definition:
        return definition["phase_slice_binding"]
    return definition.get("finding_binding")


def phase_slice_task_id(finding_id: str, slice_id: str) -> str:
    """Use a bounded deterministic ID even when a Finding ID is long."""
    token = sha256_bytes(canonical_json([finding_id, slice_id]))[:32]
    return f"REMEDIATE-SLICE-{token}"


def validate_bound_targets(
    targets: list[str], hashes: Any, *, label: str,
) -> dict[str, str]:
    for target in targets:
        if not Path(target).is_absolute() or os.path.realpath(target) != target:
            raise QueueError(f"{label} must use absolute resolved realpaths: {target}")
    if (
        not isinstance(hashes, dict)
        or set(hashes) != set(targets)
        or any(
            item != "missing"
            and not (isinstance(item, str) and SHA256.fullmatch(item))
            for item in hashes.values()
        )
    ):
        raise QueueError(f"{label} pre-hashes are invalid")
    return hashes


def validate_a3_project_target(project_root: Path, target: str) -> None:
    """A3 slices may change canonical project state, never Live or Current."""
    path = Path(target)
    live_root = Path("/Users/hinchamtsang/.codex")
    if path == live_root or live_root in path.parents:
        raise QueueError(f"A3 phase slice cannot include Live target: {target}")
    if any(part.startswith("PAISHU-Codex-Current") for part in path.parts):
        raise QueueError(f"A3 phase slice cannot include Current delivery target: {target}")
    try:
        relative = path.relative_to(project_root.resolve())
    except ValueError as exc:
        raise QueueError(f"A3 phase slice target is outside the project root: {target}") from exc
    if not relative.parts or relative.parts[0] in set(CURRENT_PACKAGE_TARGETS):
        raise QueueError(f"A3 phase slice cannot include Current delivery target: {target}")


def phase_slice_digest(queue: dict[str, Any]) -> str | None:
    """Digest every immutable parent-to-slice partition in a queue."""
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) == APPROVAL_CONTRACT_CURRENT:
        bindings = queue.get("phase_slice_bindings", [])
        return sha256_bytes(canonical_json(bindings)) if bindings else None
    parents: list[dict[str, Any]] = []
    for record in queue["tasks"].values():
        binding = record["definition"].get("finding_binding")
        if not isinstance(binding, dict) or binding.get("phase_sliced") is not True:
            continue
        parents.append({
            "finding_id": binding.get("finding_id"),
            "finding_plan_digest": binding.get("finding_plan_digest"),
            "slices": sorted(binding.get("phase_slices", []), key=lambda item: item.get("slice_id", "")),
        })
    if not parents:
        return None
    return sha256_bytes(canonical_json(sorted(parents, key=lambda item: item["finding_id"])))


def parent_finding_binding_digest(binding: dict[str, Any]) -> str:
    """Hash only immutable parent Finding authority, targets, and pre-hashes."""
    fields = (
        "audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "finding_id",
        "domain", "severity", "owner", "root_cause", "recommended_fix",
        "finding_action", "verification", "target_realpaths", "current_pre_hashes",
        "compensation_scope", "finding_plan_digest", "prehash_digest", "idempotency_key",
    )
    return sha256_bytes(canonical_json({field: binding.get(field) for field in fields}))


def stable_phase_slice_id(
    parent_finding_id: str, parent_digest: str, phase: str, targets: list[str],
) -> str:
    token = sha256_bytes(canonical_json({
        "parent_finding_id": parent_finding_id,
        "parent_binding_digest": parent_digest,
        "phase": phase,
        "target_realpaths": targets,
    }))[:32]
    return f"slice-{token}"


def phase_slice_plan_digest(binding: dict[str, Any]) -> str:
    return sha256_bytes(canonical_json({
        "schema_version": binding.get("schema_version"),
        "parent_finding_id": binding.get("parent_finding_id"),
        "slice_id": binding.get("slice_id"),
        "phase": binding.get("phase"),
        "parent_binding_digest": binding.get("parent_binding_digest"),
        "target_realpaths": binding.get("target_realpaths"),
        "compensation_scope": binding.get("compensation_scope"),
    }))


def phase_slice_idempotency_key(binding: dict[str, Any]) -> str:
    return sha256_bytes(canonical_json([
        binding.get("queue_id"), binding.get("parent_finding_id"),
        binding.get("slice_id"), binding.get("phase"), binding.get("catalog_sha256"),
        binding.get("parent_binding_digest"), binding.get("slice_plan_digest"),
        binding.get("slice_prehash_digest"),
    ]))


def effective_task(task: dict[str, Any], policy: dict[str, Any]) -> dict[str, Any]:
    result = dict(task)
    for field in ("required", "timeout_seconds", "max_attempts", "failure_policy", "output_contract"):
        result.setdefault(field, policy[field])
    if result.get("kind") == "command":
        result.setdefault("command_semantics", "gate")
        result.setdefault("accepted_exit_codes", [0])
    return result


def validate_catalog_data(
    catalog: Any, *, expected_version: str = CURRENT_CATALOG_VERSION,
) -> dict[str, Any]:
    if not isinstance(catalog, dict) or catalog.get("schema_version") != CATALOG_SCHEMA:
        raise QueueError("catalog schema_version mismatch")
    if (
        set(HANDLER_PREFLIGHTS) != set(HANDLER_BUILDERS)
        or any(
            profile not in HANDLER_PREFLIGHT_PROFILES
            for profile in HANDLER_PREFLIGHTS.values()
        )
    ):
        raise QueueError("handler preflight registry does not exactly cover builders")
    _string(catalog.get("catalog_version"), "catalog_version", pattern=re.compile(r"^\d+\.\d+\.\d+$"))
    if catalog.get("stage_order") != list(STAGES) or catalog.get("target_modes") != list(TARGETS):
        raise QueueError("catalog stage_order or target_modes mismatch")
    capability_registry = catalog.get("capability_registry")
    if (
        not isinstance(capability_registry, dict)
        or capability_registry.get("path") != "contracts/internal-capability-registry.json"
        or not isinstance(capability_registry.get("sha256"), str)
        or re.fullmatch(r"sha256:[0-9a-f]{64}", capability_registry["sha256"]) is None
    ):
        raise QueueError("catalog capability registry binding is invalid")
    policy = catalog.get("default_task_policy")
    if not isinstance(policy, dict):
        raise QueueError("default_task_policy must be an object")
    _bool(policy.get("required"), "default_task_policy.required")
    _int(policy.get("timeout_seconds"), "default timeout", 1, 86400)
    _int(policy.get("max_attempts"), "default max_attempts", 1, 20)
    if policy.get("failure_policy") not in FAILURE_POLICIES or policy.get("output_contract") != "redacted-evidence-v1":
        raise QueueError("unsafe default task policy")
    raw_tasks = catalog.get("tasks")
    if not isinstance(raw_tasks, list) or not raw_tasks:
        raise QueueError("catalog tasks must be a non-empty array")
    tasks: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(raw_tasks):
        if not isinstance(raw, dict):
            raise QueueError(f"tasks[{index}] must be an object")
        task = effective_task(raw, policy)
        task_id = _string(task.get("id"), f"tasks[{index}].id", pattern=SLUG)
        if task_id in tasks:
            raise QueueError(f"duplicate task id: {task_id}")
        _string(task.get("title"), f"{task_id}.title")
        if task.get("stage") not in STAGES or task.get("kind") not in KINDS or task.get("action_class") not in ACTIONS:
            raise QueueError(f"{task_id} has invalid stage, kind, or action_class")
        applies = _str_list(task.get("applies_to"), f"{task_id}.applies_to", nonempty=True)
        if any(mode not in TARGETS for mode in applies):
            raise QueueError(f"{task_id} has invalid applies_to")
        _string(task.get("owner"), f"{task_id}.owner", pattern=SLUG)
        _str_list(task.get("depends_on"), f"{task_id}.depends_on")
        domains = _str_list(task.get("domains"), f"{task_id}.domains")
        if any(domain not in DOMAINS for domain in domains):
            raise QueueError(f"{task_id} has invalid domains")
        _bool(task.get("required"), f"{task_id}.required")
        _int(task.get("timeout_seconds"), f"{task_id}.timeout_seconds", 1, 86400)
        _int(task.get("max_attempts"), f"{task_id}.max_attempts", 1, 20)
        if task.get("failure_policy") not in FAILURE_POLICIES or task.get("output_contract") != "redacted-evidence-v1":
            raise QueueError(f"{task_id} has invalid execution policy")
        handler = task.get("handler")
        if task["kind"] == "command":
            if handler not in HANDLER_BUILDERS:
                raise QueueError(f"{task_id} uses unknown handler: {handler}")
            if task["action_class"] in {"A3", "A4"}:
                raise QueueError(f"{task_id} cannot auto-execute an A3/A4 command")
            semantics = task.get("command_semantics")
            codes = task.get("accepted_exit_codes")
            if semantics not in {"collector", "gate"} or not isinstance(codes, list) or not codes or any(isinstance(code, bool) or not isinstance(code, int) for code in codes) or len(codes) != len(set(codes)):
                raise QueueError(f"{task_id} has invalid command semantics")
            if semantics == "gate" and codes != [0]:
                raise QueueError(f"{task_id} gate must accept only Exit Code 0")
            if semantics == "collector" and codes not in ([0], [0, 1]):
                raise QueueError(f"{task_id} collector may accept only [0] or [0,1]")
        elif handler is not None:
            raise QueueError(f"{task_id} non-command task cannot declare a handler")
        tasks[task_id] = task
    required_tasks = (
        REQUIRED_TASKS
        if expected_version == CURRENT_CATALOG_VERSION
        else REQUIRED_TASKS - {"VERIFY-POST-FRESH-MEMORY-SETTLEMENT"}
    )
    missing = required_tasks - tasks.keys()
    if missing:
        raise QueueError(f"catalog missing required tasks: {sorted(missing)}")
    legacy_counts = {
        profile["catalog_version"]: profile["task_count"]
        for profile in LEGACY_COMPLETE_CATALOGS.values()
    }
    expected_task_count = (
        CURRENT_FIXED_TASK_COUNT
        if expected_version == CURRENT_CATALOG_VERSION
        else legacy_counts.get(expected_version)
    )
    if (
        expected_task_count is None
        or catalog.get("catalog_version") != expected_version
        or len(tasks) != expected_task_count
    ):
        raise QueueError(
            f"canonical queue catalog must be version {expected_version} "
            f"with exactly {expected_task_count} fixed tasks"
        )
    for task in tasks.values():
        if task["kind"] == "command" and task["stage"] in {"STATUS", "AUDIT"}:
            strict_validator = task["id"] == "AUDIT-VALIDATE-ARTIFACTS"
            expected = ("gate", [0]) if strict_validator else ("collector", [0, 1])
            if (task.get("command_semantics"), task.get("accepted_exit_codes")) != expected:
                raise QueueError(f"{task['id']} has invalid STATUS/AUDIT collector semantics")
    if tasks["AUDIT-PRIVACY"].get("handler") == "audit-commercial-content" or tasks["AUDIT-COMMERCIAL-CONTENT"].get("handler") != "audit-commercial-content":
        raise QueueError("G13 privacy and G15 commercial-content evidence handlers must remain separate")
    if tasks["REMEDIATE-APPROVAL-GATE"]["depends_on"] != ["REMEDIATE-TARGET-BINDINGS"]:
        raise QueueError("remediation approval must follow exact target binding")
    post_domains = {task["domains"][0] for task in tasks.values() if task["id"].startswith("VERIFY-POST-AUDIT-G") and task["id"][-2:].isdigit() and len(task["domains"]) == 1}
    if post_domains != DOMAINS or tasks["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"].get("handler") != "validate-post-audit-artifacts":
        raise QueueError("post-remediation audit must contain G01-G15 and the distinct strict validator")
    build = tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
    settlement = tasks.get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT")
    common_build_invalid = (
        build.get("action_class") != "A4"
        or build.get("kind") == "command"
        or build.get("handler") is not None
        or build.get("exact_project_targets") != CURRENT_PACKAGE_TARGETS
        or tasks["VERIFY-PACKAGE-FRESHNESS"]["depends_on"] != [build["id"]]
    )
    current_order_invalid = expected_version == CURRENT_CATALOG_VERSION and (
        not isinstance(settlement, dict)
        or settlement.get("kind") != "agent-inspection"
        or settlement.get("action_class") != "A1"
        or settlement.get("handler") is not None
        or settlement.get("required") is not True
        or settlement.get("depends_on") != ["VERIFY-REGISTRY-DISCOVERY"]
        or not {"G08", "G11", "G14", "G15"}.issubset(set(settlement.get("domains", [])))
        or build.get("depends_on") != ["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
        or tasks["VERIFY-RUNTIME-PARITY"]["depends_on"] != [build["id"]]
        or tasks["VERIFY-RESTORE"]["depends_on"] != [build["id"]]
    )
    previous_order_invalid = expected_version == PREVIOUS_COMPLETE_CATALOG_VERSION and (
        settlement is not None
        or build.get("depends_on") != ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
        or tasks["VERIFY-RUNTIME-PARITY"]["depends_on"] != [build["id"]]
        or tasks["VERIFY-RESTORE"]["depends_on"] != [build["id"]]
    )
    legacy_order_invalid = expected_version == LEGACY_COMPLETE_CATALOG_VERSION and (
        settlement is not None
        or
        build.get("depends_on") != [
            "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",
            "VERIFY-RUNTIME-PARITY", "VERIFY-RESTORE",
        ]
        or tasks["VERIFY-RUNTIME-PARITY"]["depends_on"]
        != ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
        or tasks["VERIFY-RESTORE"]["depends_on"]
        != ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
    )
    if (
        common_build_invalid
        or current_order_invalid
        or previous_order_invalid
        or legacy_order_invalid
    ):
        raise QueueError(
            "fresh discovery must precede fail-closed memory settlement, and "
            "Current build must follow settlement before parity, restore, and freshness"
        )
    for mode in TARGETS:
        prefix = f"{mode}-CLOSEOUT"
        chain = [f"{prefix}-FINGERPRINT", f"{prefix}-REPETITION-RECORD", f"{prefix}-REPETITION-QUERY", f"{prefix}-ITERATION-ROUTE", f"{prefix}-CANDIDATE-HANDOFF", prefix]
        if any(task_id not in tasks for task_id in chain):
            raise QueueError(f"{mode} closeout iteration chain is incomplete")
        for previous, current in zip(chain, chain[1:]):
            if tasks[current]["depends_on"] != [previous]:
                raise QueueError(f"{mode} closeout iteration dependency is invalid: {current}")
        handoff = tasks[f"{prefix}-CANDIDATE-HANDOFF"]
        if handoff.get("required") is not False or handoff.get("action_class") != "A2":
            raise QueueError(f"{mode} candidate handoff must be optional isolated A2 work")
    owners = {domain: [] for domain in DOMAINS}
    for task in tasks.values():
        if task.get("domain_owner") is True:
            if len(task["domains"]) != 1:
                raise QueueError(f"{task['id']} domain owner must own exactly one domain")
            owners[task["domains"][0]].append(task["id"])
        for dependency in task["depends_on"]:
            if dependency not in tasks:
                raise QueueError(f"{task['id']} depends on missing task {dependency}")
            if STAGES.index(tasks[dependency]["stage"]) > STAGES.index(task["stage"]):
                raise QueueError(f"{task['id']} has forward dependency {dependency}")
        for mode in task["applies_to"]:
            for dependency in task["depends_on"]:
                if mode not in tasks[dependency]["applies_to"]:
                    raise QueueError(f"{task['id']} has target-mode dependency gap on {dependency} for {mode}")
    bad_owners = {domain: ids for domain, ids in owners.items() if len(ids) != 1}
    if bad_owners:
        raise QueueError(f"each G01-G15 domain needs exactly one owner task: {bad_owners}")
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise QueueError(f"catalog dependency cycle at {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in tasks[task_id]["depends_on"]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in tasks:
        visit(task_id)
    return {"task_count": len(tasks), "domain_owner_count": sum(map(len, owners.values())), "tasks": tasks}


def load_catalog(path: Path) -> tuple[dict[str, Any], str, dict[str, Any]]:
    path = path.resolve()
    data = read_json(path)
    summary = validate_catalog_data(data)
    binding = data["capability_registry"]
    registry_path = path.parents[1] / binding["path"]
    if not registry_path.is_file():
        raise QueueError("bound internal capability registry is missing")
    if binding["sha256"] != "sha256:" + sha256_file(registry_path):
        raise QueueError("bound internal capability registry hash mismatch")
    return data, sha256_file(path), summary


def load_queue_bound_catalog(
    path: Path, expected_sha256: str, *, allow_complete_legacy: bool,
) -> tuple[dict[str, Any], str, dict[str, Any]]:
    """Load current catalog or reconstruct one sealed terminal legacy catalog.

    The canonical path remains single-authority.  Exact byte reconstruction
    keeps frozen 1.3.0 and 1.2.0 terminal ledgers readable without allowing an
    active old queue to execute a superseded ordering or handler.
    """
    path = path.resolve()
    raw_digest = sha256_file(path)
    if raw_digest == expected_sha256:
        data = read_json(path)
        profile = LEGACY_COMPLETE_CATALOGS.get(raw_digest) if allow_complete_legacy else None
        version = profile["catalog_version"] if profile else CURRENT_CATALOG_VERSION
        summary = validate_catalog_data(data, expected_version=version)
        binding = data["capability_registry"]
        registry_path = path.parents[1] / binding["path"]
        if (
            not registry_path.is_file()
            or binding["sha256"] != "sha256:" + sha256_file(registry_path)
        ):
            raise QueueError("bound internal capability registry hash mismatch")
        return data, raw_digest, summary
    load_catalog(path)
    profile = LEGACY_COMPLETE_CATALOGS.get(expected_sha256)
    if not allow_complete_legacy or profile is None:
        raise QueueError("catalog hash drift")
    legacy_payload = path.read_bytes()

    def replace_once(current: bytes, legacy: bytes) -> None:
        nonlocal legacy_payload
        if legacy_payload.count(current) != 1:
            raise QueueError("legacy completed-catalog reconstruction is unavailable")
        legacy_payload = legacy_payload.replace(current, legacy)

    replace_once(
        b'"catalog_version": "1.4.0"',
        f'"catalog_version": "{profile["catalog_version"]}"'.encode("utf-8"),
    )
    settlement_start = legacy_payload.find(
        b'    {"id":"VERIFY-POST-FRESH-MEMORY-SETTLEMENT"'
    )
    if settlement_start < 0 or legacy_payload.find(
        b'    {"id":"VERIFY-POST-FRESH-MEMORY-SETTLEMENT"',
        settlement_start + 1,
    ) >= 0:
        raise QueueError("legacy completed-catalog settlement task is ambiguous")
    settlement_end = legacy_payload.find(b"\n", settlement_start)
    if settlement_end < 0:
        raise QueueError("legacy completed-catalog settlement task is unterminated")
    legacy_payload = legacy_payload[:settlement_start] + legacy_payload[settlement_end + 1:]
    replace_once(
        b'"depends_on":["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"],',
        b'"depends_on":["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"],',
    )

    if profile["catalog_version"] == LEGACY_COMPLETE_CATALOG_VERSION:
        replacements = (
            (
                b'"owner": "runtime-owner",\n      "action_class": "A1",\n'
                b'      "depends_on": ["VERIFY-BUILD-CURRENT-PACKAGE"],\n'
                b'      "domains": ["G01", "G08", "G15"]',
                b'"owner": "runtime-owner",\n      "action_class": "A1",\n'
                b'      "depends_on": ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"],\n'
                b'      "domains": ["G01", "G08", "G15"]',
            ),
            (
                b'"capability_id": "ceo-runtime-asset-governance",\n'
                b'      "action_class": "A1",\n'
                b'      "depends_on": ["VERIFY-BUILD-CURRENT-PACKAGE"],\n'
                b'      "domains": ["G14", "G15"],\n'
                b'      "handler": "verify-restored-runtime"',
                b'"capability_id": "ceo-runtime-asset-governance",\n'
                b'      "action_class": "A1",\n'
                b'      "depends_on": ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"],\n'
                b'      "domains": ["G14", "G15"],\n'
                b'      "handler": "restore-dry-run"',
            ),
            (
                b'"depends_on":["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"],'
                b'"domains":["G14","G15"]',
                b'"depends_on":["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",'
                b'"VERIFY-RUNTIME-PARITY","VERIFY-RESTORE"],'
                b'"domains":["G14","G15"]',
            ),
            (
                b'"title": "Run the complete active-runtime and Current-contract '
                b'release gate after remediation"',
                b'"title": "Run the complete V5.5 release gate after remediation"',
            ),
        )
        for current, legacy in replacements:
            replace_once(current, legacy)
    if sha256_bytes(legacy_payload) != expected_sha256:
        raise QueueError("legacy completed-catalog hash mismatch")
    try:
        legacy_text = legacy_payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise QueueError("legacy completed-catalog is not UTF-8") from exc
    legacy = strict_json_text(legacy_text, f"legacy:{path}")
    legacy_summary = validate_catalog_data(
        legacy, expected_version=profile["catalog_version"],
    )
    return legacy, expected_sha256, legacy_summary


def catalog_task_ids(catalog: dict[str, Any], mode: str) -> list[str]:
    """Return fixed task IDs for one catalog target in canonical order."""
    return [task["id"] for task in catalog["tasks"] if mode in task["applies_to"]]


def queue_prefix_hashes(queue: dict[str, Any]) -> dict[str, str]:
    """Hash the immutable pre-continuation ledger and its three prefixes."""
    return {
        "queue_prefix_sha256": sha256_bytes(canonical_json(queue)),
        "task_prefix_sha256": sha256_bytes(canonical_json(queue["tasks"])),
        "event_prefix_sha256": sha256_bytes(canonical_json(queue["events"])),
        "stage_prefix_sha256": sha256_bytes(canonical_json(queue["stage_history"])),
    }


def engine_sha256() -> str:
    return sha256_file(Path(__file__).resolve())


def bound_catalog_engine_sha256(catalog_sha256: str) -> str:
    profile = LEGACY_COMPLETE_CATALOGS.get(catalog_sha256)
    return profile["engine_sha256"] if profile else engine_sha256()


def validate_remediation_approval_engine_binding(
    approval: dict[str, Any], queue: dict[str, Any],
    expected_engine_sha256: str | None = None,
) -> None:
    """Fail closed if a v2 REMEDIATE approval predates this engine or slice ledger."""
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) != APPROVAL_CONTRACT_CURRENT:
        return
    if queue.get("target_mode") != "REMEDIATE":
        return
    if approval.get("engine_sha256") != (expected_engine_sha256 or engine_sha256()):
        raise QueueError("REMEDIATE approval engine identity drifted")
    if approval.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest"):
        raise QueueError("REMEDIATE approval phase-slice binding digest drifted")


def capability_registry_sha256(catalog: dict[str, Any]) -> str:
    binding = catalog["capability_registry"]["sha256"]
    return binding.removeprefix("sha256:")


def validate_new_post_audit_directory(
    post_audit: Path,
    *,
    queue_path: Path,
    audit_directory: Path,
) -> Path:
    """Validate an absent canonical post-audit path without creating it."""
    if not post_audit.is_absolute() or not AUDIT_DIR.fullmatch(post_audit.name):
        raise QueueError("post-audit directory must be an absolute canonical audit path")
    if post_audit.exists() or post_audit.is_symlink():
        raise QueueError("post-audit directory must be absent at continuation time")
    if not post_audit.parent.is_dir() or post_audit.parent.is_symlink():
        raise QueueError("post-audit parent must be an existing non-symlink directory")
    resolved = post_audit.resolve(strict=False)
    if resolved != post_audit:
        raise QueueError("post-audit directory must be a normalized non-symlink path")
    if resolved in {queue_path.resolve(), audit_directory.resolve()}:
        raise QueueError("post-audit directory must be distinct from source Queue and audit")
    return resolved


def continuation_authorization_bindings(
    queue: dict[str, Any], post_audit: Path, queue_path: Path,
) -> dict[str, Any]:
    """Return immutable bindings; this helper never grants approval."""
    if not queue_path.is_absolute() or queue_path.resolve() != queue_path:
        raise QueueError("continuation Queue path binding must be absolute and canonical")
    if queue.get("continuation") is not None:
        raise QueueError("queue already has a continuation marker")
    catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
    if digest != queue["catalog_sha256"]:
        raise QueueError("catalog hash drift")
    validate_current_lineage(queue)
    lineage = queue["audit_lineage"]
    prefixes = queue_prefix_hashes(queue)
    bindings: dict[str, Any] = {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "source_target_mode": "AUDIT",
        "target_mode": "REMEDIATE",
        "binding_revision": queue["revision"],
        "catalog_sha256": queue["catalog_sha256"],
        "capability_registry_sha256": capability_registry_sha256(catalog),
        "audit_id": lineage["audit_id"],
        "audit_artifact_hashes": lineage["artifact_hashes"],
        "audit_artifact_set_sha256": lineage["artifact_set_sha256"],
        "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
        **prefixes,
        "post_audit_directory": str(post_audit),
        "post_audit_pre_hash": "missing",
        "engine_sha256": engine_sha256(),
    }
    bindings["idempotency_key"] = sha256_bytes(canonical_json({
        "operation": CONTINUATION_OPERATION,
        "queue_id": bindings["queue_id"],
        "run_id": bindings["run_id"],
        "queue_path": bindings["queue_path"],
        "binding_revision": bindings["binding_revision"],
        "catalog_sha256": bindings["catalog_sha256"],
        "queue_prefix_sha256": bindings["queue_prefix_sha256"],
        "post_audit_directory": bindings["post_audit_directory"],
        "engine_sha256": bindings["engine_sha256"],
    }))
    return bindings


def validate_continuation_authorization(
    value: Any, queue: dict[str, Any], post_audit: Path, queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != CONTINUATION_AUTH_FIELDS:
        raise QueueError("continuation authorization fields mismatch")
    if value.get("schema_version") != CONTINUATION_AUTH_SCHEMA:
        raise QueueError("continuation authorization schema mismatch")
    if value.get("operation") != CONTINUATION_OPERATION or value.get("decision") != "approved":
        raise QueueError("continuation authorization decision is invalid")
    _string(value.get("approver"), "continuation approver", pattern=SLUG)
    _string(value.get("rationale"), "continuation rationale")
    parse_time(value.get("issued_at"), "continuation issued_at")
    expected_false = (
        "remediation_authority", "external_side_effect", "data_leaves_device",
        "sensitive_data_included", "raw_session_content_included",
    )
    if any(value.get(field) is not False for field in expected_false):
        raise QueueError("continuation authorization cannot grant mutation or export authority")
    if value.get("expires_on_drift") is not True:
        raise QueueError("continuation authorization must expire on drift")
    if value.get("plan_digest") is not None or value.get("target_bindings_digest") is not None:
        raise QueueError("continuation authorization cannot carry a remediation plan or targets")
    expected = continuation_authorization_bindings(queue, post_audit, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"continuation authorization binding mismatch: {field}")
    return value


def continuation_event_detail(marker: dict[str, Any], added: int) -> str:
    return (
        f"authorization_sha256={marker['authorization_sha256']}; "
        f"remediation_authority=false; added_fixed_tasks={added}"
    )


def _sha_or_none(value: Any, label: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not SHA256.fullmatch(value):
        raise QueueError(f"{label} must be SHA-256 or null")
    return value


def successful_result_hashes(queue: dict[str, Any]) -> list[dict[str, str]]:
    """Return stable hashes for successful stored results without raw evidence."""
    rows = []
    for task_id, record in sorted(queue["tasks"].items()):
        if record.get("status") != "SUCCEEDED" or record.get("result") is None:
            continue
        rows.append({
            "task_id": task_id,
            "result_sha256": sha256_bytes(canonical_json(record["result"])),
        })
    return rows


def _validate_successful_result_hashes(
    value: Any, queue: dict[str, Any], *, legacy: bool = False,
) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise QueueError("preserved successful result hashes must be a list")
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        if not isinstance(item, dict) or set(item) != {"task_id", "result_sha256"}:
            raise QueueError(f"invalid preserved successful result row {index}")
        task_id = _string(item.get("task_id"), f"preserved result task {index}", pattern=SLUG)
        digest = _sha_or_none(item.get("result_sha256"), f"preserved result hash {index}")
        if task_id in seen or digest is None:
            raise QueueError("duplicate or null preserved successful result hash")
        record = queue["tasks"].get(task_id)
        if not record or record.get("status") != "SUCCEEDED" or record.get("result") is None:
            raise QueueError(f"preserved result is not a successful task: {task_id}")
        if digest != sha256_bytes(canonical_json(record["result"])):
            raise QueueError(f"preserved successful result hash drifted: {task_id}")
        seen.add(task_id)
        rows.append({"task_id": task_id, "result_sha256": digest})
    if not legacy and rows != successful_result_hashes(queue):
        raise QueueError("preserved successful result set is incomplete")
    return rows


def _queue_audit_bindings(queue: dict[str, Any]) -> dict[str, Any]:
    lineage = queue.get("audit_lineage") or {}
    return {
        "audit_id": lineage.get("audit_id"),
        "audit_artifact_set_sha256": lineage.get("artifact_set_sha256"),
        "finding_snapshot_sha256": queue.get("finding_snapshot_sha256"),
        "plan_digest": queue.get("plan_digest"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slice_bindings_digest": queue.get("phase_slice_bindings_digest"),
    }


def supersede_authorization_bindings(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Freeze the exact valid Queue state required by one supersede decision."""
    if (
        not queue_path.is_absolute()
        or queue_path.resolve() != queue_path
        or queue_path.is_symlink()
        or not queue_path.is_file()
    ):
        raise QueueError("supersede Queue path must be absolute and canonical")
    validate_queue_data(queue, path=queue_path)
    catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
    if digest != queue["catalog_sha256"]:
        raise QueueError("supersede catalog drift")
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "binding_revision": queue["revision"],
        "queue_pre_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"],
        "capability_registry_sha256": capability_registry_sha256(catalog),
        "engine_sha256": engine_sha256(),
        **_queue_audit_bindings(queue),
        "preserved_successful_result_hashes": successful_result_hashes(queue),
    }


def validate_supersede_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != SUPERSEDE_AUTH_FIELDS:
        raise QueueError("supersede authorization fields mismatch")
    if value.get("schema_version") != SUPERSEDE_AUTH_SCHEMA:
        raise QueueError("supersede authorization schema mismatch")
    if value.get("operation") != SUPERSEDE_OPERATION or value.get("decision") != "approved":
        raise QueueError("supersede authorization decision is invalid")
    _string(value.get("approver"), "supersede approver", pattern=SLUG)
    _string(value.get("rationale"), "supersede rationale")
    summary = _string(value.get("approval_evidence_summary"), "approval evidence summary")
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("supersede approval evidence hash mismatch")
    parse_time(value.get("issued_at"), "supersede issued_at")
    if value.get("expires_on_drift") is not True:
        raise QueueError("supersede authorization must expire on drift")
    for field in (
        "external_side_effect", "data_leaves_device", "sensitive_data_included",
        "raw_session_content_included",
    ):
        if value.get(field) is not False:
            raise QueueError(f"supersede authorization forbids {field}")
    expected = supersede_authorization_bindings(queue, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"supersede authorization binding mismatch: {field}")
    _validate_successful_result_hashes(
        value["preserved_successful_result_hashes"], queue,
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


def validate_continuation_marker(
    queue: dict[str, Any], catalog: dict[str, Any], summary: dict[str, Any],
    path: Path | None = None, expected_engine_sha256: str | None = None,
) -> None:
    marker = queue.get("continuation")
    if not isinstance(marker, dict) or set(marker) != CONTINUATION_MARKER_FIELDS:
        raise QueueError("continued queue requires an exact continuation marker")
    if marker.get("schema_version") != CONTINUATION_MARKER_SCHEMA:
        raise QueueError("continuation marker schema mismatch")
    if (
        marker.get("operation") != CONTINUATION_OPERATION
        or marker.get("source_target_mode") != "AUDIT"
        or marker.get("target_mode") != "REMEDIATE"
        or queue.get("target_mode") != "REMEDIATE"
    ):
        raise QueueError("continuation marker mode transition is invalid")
    if marker.get("remediation_authority") is not False:
        raise QueueError("continuation marker cannot grant remediation authority")
    if marker.get("queue_id") != queue.get("queue_id") or marker.get("run_id") != queue.get("run_id"):
        raise QueueError("continuation Queue/Run identity binding is invalid")
    queue_path = Path(_string(
        marker.get("queue_path"), "continuation.queue_path", limit=4096,
    ))
    if (
        not queue_path.is_absolute()
        or os.path.realpath(queue_path) != str(queue_path)
        or (path is not None and queue_path != path)
    ):
        raise QueueError("continuation Queue path binding is invalid")
    source_revision = _int(
        marker.get("source_revision"), "continuation.source_revision", 0, 2**63 - 2,
    )
    continuation_revision = _int(
        marker.get("continuation_revision"),
        "continuation.continuation_revision",
        1,
        2**63 - 1,
    )
    if continuation_revision != source_revision + 1 or queue["revision"] < continuation_revision:
        raise QueueError("continuation revision lineage is invalid")
    source_task_count = _int(
        marker.get("source_task_count"), "continuation.source_task_count", 1, 100000,
    )
    source_event_count = _int(
        marker.get("source_event_count"), "continuation.source_event_count", 1, 1000000,
    )
    source_stage_count = _int(
        marker.get("source_stage_count"), "continuation.source_stage_count", 1, 100,
    )
    parse_time(marker.get("source_updated_at"), "continuation.source_updated_at")
    parse_time(marker.get("continued_at"), "continuation.continued_at")
    for field in (
        "queue_prefix_sha256", "task_prefix_sha256", "event_prefix_sha256",
        "stage_prefix_sha256", "catalog_sha256",
        "capability_registry_sha256", "audit_artifact_set_sha256",
        "finding_snapshot_sha256", "engine_sha256", "authorization_sha256",
        "idempotency_key",
    ):
        if not isinstance(marker.get(field), str) or not SHA256.fullmatch(marker[field]):
            raise QueueError(f"continuation marker hash is invalid: {field}")
    _string(marker.get("audit_id"), "continuation.audit_id", pattern=SLUG)
    source_counts = marker.get("source_counts")
    if not isinstance(source_counts, dict) or set(source_counts) != TASK_STATES:
        raise QueueError("continuation source_counts must cover every task state")
    for state, count in source_counts.items():
        _int(count, f"continuation.source_counts.{state}", 0, 1000000)

    audit_ids = catalog_task_ids(catalog, "AUDIT")
    remediate_ids = catalog_task_ids(catalog, "REMEDIATE")
    expected_fixed = set(audit_ids) | set(remediate_ids)
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if not record["definition"].get("dynamic")
    }
    if fixed_ids != expected_fixed:
        raise QueueError("continued queue fixed task set does not match AUDIT/REMEDIATE union")
    if source_task_count != len(audit_ids):
        raise QueueError("continuation source task count mismatch")
    source_tasks = {task_id: queue["tasks"][task_id] for task_id in audit_ids}
    if sha256_bytes(canonical_json(source_tasks)) != marker["task_prefix_sha256"]:
        raise QueueError("continued queue source task prefix drifted")
    computed_source_counts = {state: 0 for state in sorted(TASK_STATES)}
    for record in source_tasks.values():
        computed_source_counts[record["status"]] += 1
    if computed_source_counts != source_counts:
        raise QueueError("continued queue source task counts drifted")

    events = queue["events"]
    if len(events) <= source_event_count:
        raise QueueError("continued queue is missing its continuation event")
    event_prefix = events[:source_event_count]
    if sha256_bytes(canonical_json(event_prefix)) != marker["event_prefix_sha256"]:
        raise QueueError("continued queue event prefix drifted")
    continuation_events = [event for event in events if event["event"] == CONTINUATION_EVENT]
    if len(continuation_events) != 1 or continuation_events[0] is not events[source_event_count]:
        raise QueueError("continued queue must contain exactly one event at the bound prefix")
    expected_added = len(set(remediate_ids) - set(audit_ids))
    continuation_event = events[source_event_count]
    if (
        continuation_event["seq"] != source_event_count + 1
        or continuation_event["task_id"] is not None
        or continuation_event["timestamp"] != marker["continued_at"]
        or continuation_event["detail"] != continuation_event_detail(marker, expected_added)
    ):
        raise QueueError("continuation event binding is invalid")

    stages = queue["stage_history"]
    if len(stages) <= source_stage_count:
        raise QueueError("continued queue is missing its REMEDIATE stage entry")
    stage_prefix = stages[:source_stage_count]
    if sha256_bytes(canonical_json(stage_prefix)) != marker["stage_prefix_sha256"]:
        raise QueueError("continued queue stage prefix drifted")
    if [entry["stage"] for entry in stage_prefix] != ["STATUS", "AUDIT", "CLOSEOUT"]:
        raise QueueError("continuation source stage path is not a completed AUDIT")
    promoted_names = [entry["stage"] for entry in stages]
    if (
        promoted_names != list(PROMOTED_STAGE_PATH[:len(promoted_names)])
        or promoted_names[-1] != queue["current_stage"]
        or stages[source_stage_count]["stage"] != "REMEDIATE"
        or stages[source_stage_count]["revision"] != continuation_revision
        or stages[source_stage_count]["entered_at"] != marker["continued_at"]
    ):
        raise QueueError("continued queue stage history is invalid")

    if marker["catalog_sha256"] != queue["catalog_sha256"]:
        raise QueueError("continuation catalog binding drifted")
    if marker["capability_registry_sha256"] != capability_registry_sha256(catalog):
        raise QueueError("continuation capability registry binding drifted")
    expected_engine = expected_engine_sha256 or bound_catalog_engine_sha256(
        queue.get("catalog_sha256", "")
    )
    if marker["engine_sha256"] != expected_engine:
        raise QueueError("continuation engine identity drifted")
    lineage = queue.get("audit_lineage") or {}
    if (
        marker["audit_id"] != lineage.get("audit_id")
        or marker["audit_artifact_set_sha256"] != lineage.get("artifact_set_sha256")
        or marker["finding_snapshot_sha256"] != queue.get("finding_snapshot_sha256")
    ):
        raise QueueError("continuation audit lineage binding drifted")
    post_audit = marker.get("post_audit_directory")
    if (
        not isinstance(post_audit, str)
        or not Path(post_audit).is_absolute()
        or os.path.realpath(post_audit) != post_audit
        or not AUDIT_DIR.fullmatch(Path(post_audit).name)
        or queue.get("post_audit_directory") != post_audit
        or post_audit == queue.get("audit_directory")
    ):
        raise QueueError("continuation post-audit binding is invalid")

    source = json.loads(json.dumps(queue))
    source.pop("continuation", None)
    # ``failure_summary`` is derived from post-continuation REMEDIATE state.
    # It never belonged to the completed AUDIT source ledger represented by
    # ``queue_prefix_sha256`` and must not be replayed into that source.
    source.pop("failure_summary", None)
    source["target_mode"] = "AUDIT"
    source["current_stage"] = "CLOSEOUT"
    source["state"] = "COMPLETE"
    source["revision"] = source_revision
    source["post_audit_directory"] = None
    source["post_audit_lineage"] = None
    source["plan_digest"] = None
    source["target_bindings_digest"] = None
    source["phase_slice_bindings"] = []
    source["phase_slice_bindings_digest"] = sha256_bytes(canonical_json([]))
    source["phase_slices_digest"] = None
    source["cancel_requested"] = False
    source["updated_at"] = marker["source_updated_at"]
    source["tasks"] = source_tasks
    source["events"] = event_prefix
    source["stage_history"] = stage_prefix
    source["counts"] = source_counts
    if sha256_bytes(canonical_json(source)) != marker["queue_prefix_sha256"]:
        raise QueueError("continued queue source ledger prefix drifted")


def _reconstruct_legacy_authorized_source(
    queue: dict[str, Any], catalog: dict[str, Any], *,
    authorized_revision: int, authorized_queue_sha256: str,
    legacy_engine_sha256: str, expected_state: str | None = None,
    expected_event_count: int | None = None,
) -> dict[str, Any]:
    """Deterministically recover the exact source before the legacy cancel.

    The former global-cancel implementation changed every non-terminal task to
    ``CANCELLED``, appended one canonical event, refreshed the derived queue
    fields, and appended one accounting ``CLOSEOUT`` stage.  Recovery is
    accepted only when undoing exactly those operations reproduces the
    authorization-bound canonical Queue hash.
    """
    if queue.get("continuation") is not None or queue.get("termination") is not None:
        raise QueueError("legacy cancel recovery source must be a direct unmarked queue")
    _int(authorized_revision, "legacy authorized source revision", 0, 2**63 - 2)
    if _sha_or_none(
        authorized_queue_sha256, "legacy authorized source Queue SHA-256",
    ) is None:
        raise QueueError("legacy authorized source Queue SHA-256 is required")
    if _sha_or_none(legacy_engine_sha256, "legacy engine SHA-256") is None:
        raise QueueError("legacy engine SHA-256 is required")
    if queue.get("revision") != authorized_revision + 1:
        raise QueueError("legacy cancel authorized revision lineage mismatch")
    if expected_state is not None and expected_state not in QUEUE_STATES:
        raise QueueError("legacy authorized source state is invalid")
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if not record["definition"].get("dynamic")
    }
    if fixed_ids != set(catalog_task_ids(catalog, queue["target_mode"])):
        raise QueueError("legacy cancel fixed task set drifted")
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or any(
            record.get("status") not in TERMINAL or record.get("lease") is not None
            for record in queue["tasks"].values()
        )
    ):
        raise QueueError("legacy cancel source is not terminal and lease-free")

    events = queue.get("events") or []
    authorized_event_count = (
        len(events) - 1 if expected_event_count is None else expected_event_count
    )
    _int(authorized_event_count, "legacy authorized event count", 1, 1000000)
    if (
        len(events) != authorized_event_count + 1
        or events[-1].get("seq") != authorized_event_count + 1
        or events[-1].get("event") != "QUEUE_CANCELLED"
        or events[-1].get("task_id") is not None
        or events[-1].get("detail") != "explicit cancellation"
    ):
        raise QueueError("legacy cancel event signature mismatch")

    names = [entry["stage"] for entry in queue["stage_history"]]
    if len(names) < 2 or names[-1] != "CLOSEOUT":
        raise QueueError("legacy cancel stage signature is invalid")
    source_prefix = names[:-1]
    direct = DIRECT_STAGE_PATHS[queue["target_mode"]]
    final_stage = queue["stage_history"][-1]
    if (
        source_prefix != list(direct[:len(source_prefix)])
        or final_stage.get("revision") != queue["revision"]
        or final_stage.get("entered_at") != events[-1].get("timestamp")
        or queue.get("updated_at") != events[-1].get("timestamp")
    ):
        raise QueueError("legacy cancel source stage prefix is invalid")

    source = json.loads(json.dumps(queue))
    source["events"].pop()
    source["stage_history"].pop()
    if not source["events"] or not source["stage_history"]:
        raise QueueError("legacy cancel source prefix is empty")
    source["revision"] = authorized_revision
    source["updated_at"] = source["events"][-1]["timestamp"]
    source["cancel_requested"] = False
    restored = 0
    for record in source["tasks"].values():
        if record.get("lease") is not None:
            raise QueueError("legacy cancel source carries a lease")
        if record["status"] == "CANCELLED":
            record["status"] = "PENDING"
            restored += 1
    if restored == 0:
        raise QueueError("legacy cancel did not change any task status")
    refresh(source)
    if expected_state is not None and source.get("state") != expected_state:
        raise QueueError("legacy authorized source state drifted")
    if sha256_bytes(canonical_json(source)) != authorized_queue_sha256:
        raise QueueError("legacy authorized source Queue pre-hash drifted")
    validate_queue_data(
        source,
        verify_catalog=True,
        _approval_engine_sha256=legacy_engine_sha256,
        _allow_legacy_catalog=(
            source.get("catalog_sha256") in LEGACY_COMPLETE_CATALOGS
        ),
    )
    return source


def _validate_legacy_cancel_stage_shape(
    queue: dict[str, Any], catalog: dict[str, Any], marker: dict[str, Any],
) -> None:
    if (
        marker.get("legacy_cancel_recovery") is not True
        or marker.get("source_revision") != queue.get("revision")
    ):
        raise QueueError("legacy cancel source signature mismatch")
    cancel_event_seq = _int(
        marker.get("cancel_event_seq"), "legacy cancel event sequence", 2, 1000000,
    )
    _reconstruct_legacy_authorized_source(
        queue,
        catalog,
        authorized_revision=_int(
            marker.get("legacy_authorized_source_revision"),
            "legacy authorized source revision",
            0,
            2**63 - 2,
        ),
        authorized_queue_sha256=_sha_or_none(
            marker.get("legacy_authorized_source_queue_sha256"),
            "legacy authorized source Queue SHA-256",
        ) or "",
        legacy_engine_sha256=_sha_or_none(
            marker.get("legacy_engine_sha256"), "legacy engine SHA-256",
        ) or "",
        expected_state=marker.get("legacy_authorized_source_state"),
        expected_event_count=marker.get(
            "legacy_authorized_event_count", cancel_event_seq - 1,
        ),
    )


def validate_termination_marker(
    queue: dict[str, Any], catalog: dict[str, Any], summary: dict[str, Any],
    path: Path | None = None,
) -> None:
    marker = queue.get("termination")
    if not isinstance(marker, dict) or set(marker) != TERMINATION_MARKER_FIELDS:
        raise QueueError("terminated queue requires an exact queue-termination-v1 marker")
    if marker.get("schema_version") != TERMINATION_SCHEMA or marker.get("operation") != "terminate-queue":
        raise QueueError("termination marker schema or operation mismatch")
    if marker.get("disposition") not in {"cancelled", "superseded"}:
        raise QueueError("termination disposition is invalid")
    _string(marker.get("reason_code"), "termination reason_code", pattern=SLUG)
    if marker.get("queue_id") != queue.get("queue_id") or marker.get("run_id") != queue.get("run_id"):
        raise QueueError("termination Queue/Run binding mismatch")
    queue_path = Path(_string(marker.get("queue_path"), "termination.queue_path", limit=4096))
    if (
        not queue_path.is_absolute()
        or os.path.realpath(queue_path) != str(queue_path)
        or (path is not None and queue_path != path)
    ):
        raise QueueError("termination Queue path binding mismatch")
    source_revision = _int(marker.get("source_revision"), "termination.source_revision", 0, 2**63 - 2)
    termination_revision = _int(marker.get("termination_revision"), "termination.termination_revision", 1, 2**63 - 1)
    if termination_revision != source_revision + 1 or queue.get("revision") != termination_revision:
        raise QueueError("termination revision lineage mismatch")
    parse_time(marker.get("source_updated_at"), "termination.source_updated_at")
    parse_time(marker.get("created_at"), "termination.created_at")
    if marker.get("source_state") not in QUEUE_STATES or marker.get("source_current_stage") not in STAGES:
        raise QueueError("termination source state or stage is invalid")
    _bool(marker.get("source_cancel_requested"), "termination.source_cancel_requested")
    source_task_count = _int(marker.get("source_task_count"), "termination.source_task_count", 1, 100000)
    source_event_count = _int(marker.get("source_event_count"), "termination.source_event_count", 1, 1000000)
    source_stage_count = _int(marker.get("source_stage_count"), "termination.source_stage_count", 1, 100)
    if source_task_count != len(queue["tasks"]):
        raise QueueError("termination source task count mismatch")
    for field in (
        "source_queue_pre_sha256", "source_event_prefix_sha256",
        "source_stage_prefix_sha256", "catalog_sha256",
        "capability_registry_sha256", "engine_sha256", "authorization_sha256",
        "approval_evidence_sha256",
    ):
        _sha_or_none(marker.get(field), f"termination.{field}")
    for field in (
        "audit_artifact_set_sha256", "finding_snapshot_sha256", "plan_digest",
        "target_bindings_digest", "phase_slice_bindings_digest",
        "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
    ):
        _sha_or_none(marker.get(field), f"termination.{field}")
    if marker.get("audit_id") is not None:
        _string(marker.get("audit_id"), "termination.audit_id", pattern=SLUG)
    if marker.get("catalog_sha256") != queue.get("catalog_sha256"):
        raise QueueError("termination catalog binding drifted")
    if marker.get("capability_registry_sha256") != capability_registry_sha256(catalog):
        raise QueueError("termination registry binding drifted")
    expected_engine = bound_catalog_engine_sha256(queue.get("catalog_sha256", ""))
    if marker.get("engine_sha256") != expected_engine:
        raise QueueError("termination engine identity drifted")
    for field, binding in _queue_audit_bindings(queue).items():
        if marker.get(field) != binding:
            raise QueueError(f"termination audit/plan binding drifted: {field}")
    if (
        marker.get("verification_completed") is not False
        or marker.get("closeout_completed") is not False
        or marker.get("successor_required") is not True
    ):
        raise QueueError("termination cannot claim VERIFY/CLOSEOUT success")
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or any(record.get("status") not in TERMINAL or record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise QueueError("terminated queue is not terminal and lease-free")

    source_counts = marker.get("source_counts")
    if not isinstance(source_counts, dict) or set(source_counts) != TASK_STATES:
        raise QueueError("termination source_counts must cover every task state")
    for state, count in source_counts.items():
        _int(count, f"termination.source_counts.{state}", 0, 1000000)
    cancelled = marker.get("cancelled_task_statuses")
    if not isinstance(cancelled, dict):
        raise QueueError("termination cancelled_task_statuses must be an object")
    for task_id, old_status in cancelled.items():
        if task_id not in queue["tasks"] or old_status not in (TASK_STATES - TERMINAL):
            raise QueueError("termination cancelled task binding is invalid")
        if queue["tasks"][task_id]["status"] != "CANCELLED":
            raise QueueError("termination cancelled task no longer has CANCELLED status")

    events = queue["events"]
    if len(events) != source_event_count + 1:
        raise QueueError("terminated queue must append exactly one event")
    event_prefix = events[:source_event_count]
    if sha256_bytes(canonical_json(event_prefix)) != marker["source_event_prefix_sha256"]:
        raise QueueError("termination event prefix drifted")
    event = events[source_event_count]
    expected_event = "QUEUE_CANCELLED" if marker["disposition"] == "cancelled" else SUPERSEDE_EVENT
    if (
        event.get("seq") != source_event_count + 1
        or event.get("event") != expected_event
        or event.get("task_id") is not None
        or event.get("timestamp") != marker["created_at"]
        or event.get("detail") != termination_event_detail(marker)
    ):
        raise QueueError("termination event binding is invalid")
    if sum(item.get("event") == SUPERSEDE_EVENT for item in events) > 1:
        raise QueueError("supersede event replay is forbidden")

    stages = queue["stage_history"]
    if len(stages) < source_stage_count:
        raise QueueError("termination stage prefix is truncated")
    stage_prefix = stages[:source_stage_count]
    if sha256_bytes(canonical_json(stage_prefix)) != marker["source_stage_prefix_sha256"]:
        raise QueueError("termination stage prefix drifted")
    if marker["source_current_stage"] == "CLOSEOUT":
        if len(stages) != source_stage_count:
            raise QueueError("termination appended a duplicate CLOSEOUT stage")
    else:
        if (
            len(stages) != source_stage_count + 1
            or stages[-1] != {
                "stage": "CLOSEOUT",
                "entered_at": marker["created_at"],
                "revision": termination_revision,
            }
        ):
            raise QueueError("termination CLOSEOUT accounting stage is invalid")

    source = json.loads(json.dumps(queue))
    source.pop("termination", None)
    source["revision"] = source_revision
    source["updated_at"] = marker["source_updated_at"]
    source["state"] = marker["source_state"]
    source["current_stage"] = marker["source_current_stage"]
    source["counts"] = source_counts
    source["cancel_requested"] = marker["source_cancel_requested"]
    source["events"] = event_prefix
    source["stage_history"] = stage_prefix
    for task_id, old_status in cancelled.items():
        source["tasks"][task_id]["status"] = old_status
    if sha256_bytes(canonical_json(source)) != marker["source_queue_pre_sha256"]:
        raise QueueError("termination source Queue pre-hash drifted")

    legacy = marker.get("legacy_cancel_recovery") is True
    preserved = _validate_successful_result_hashes(
        marker.get("preserved_successful_result_hashes"), source, legacy=legacy,
    )
    if legacy:
        cancel_revision = _int(marker.get("cancel_revision"), "termination.cancel_revision", 1, 2**63 - 1)
        cancel_event_seq = _int(marker.get("cancel_event_seq"), "termination.cancel_event_seq", 1, 1000000)
        authorized_revision = _int(
            marker.get("legacy_authorized_source_revision"),
            "termination.legacy_authorized_source_revision", 0, 2**63 - 2,
        )
        if (
            marker["disposition"] != "superseded"
            or cancel_revision != source_revision
            or authorized_revision + 1 != cancel_revision
            or cancel_event_seq != source_event_count
            or marker.get("source_cancel_requested") is not True
            or marker.get("legacy_authorized_source_queue_sha256") is None
            or marker.get("legacy_engine_sha256") is None
        ):
            raise QueueError("legacy cancel recovery lineage is invalid")
        validate_queue_data(
            source,
            verify_catalog=True,
            _legacy_cancel_marker=marker,
            # The recovered source was authorized by the retired engine, while
            # the outer termination marker is emitted by this candidate.  Keep
            # those two engine identities distinct during source replay.
            _approval_engine_sha256=marker.get("legacy_engine_sha256"),
        )
    else:
        if any(marker.get(field) is not None for field in (
            "cancel_revision", "cancel_event_seq", "legacy_authorized_source_revision",
            "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
        )):
            raise QueueError("non-legacy termination carries legacy recovery fields")
        validate_queue_data(
            source, verify_catalog=True,
            _approval_engine_sha256=marker.get("engine_sha256"),
        )
        if preserved != successful_result_hashes(source):
            raise QueueError("termination successful-result preservation drifted")


def validate_fixed_task_and_stage_shape(
    queue: dict[str, Any], catalog: dict[str, Any], summary: dict[str, Any],
    path: Path | None = None, _legacy_cancel_marker: dict[str, Any] | None = None,
    _approval_engine_sha256: str | None = None,
) -> None:
    if _legacy_cancel_marker is not None:
        _validate_legacy_cancel_stage_shape(queue, catalog, _legacy_cancel_marker)
        return
    if queue.get("termination") is not None:
        validate_termination_marker(queue, catalog, summary, path)
        return
    continuation = queue.get("continuation")
    if continuation is not None:
        validate_continuation_marker(
            queue, catalog, summary, path, _approval_engine_sha256,
        )
        return
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if not record["definition"].get("dynamic")
    }
    expected = set(catalog_task_ids(catalog, queue["target_mode"]))
    if fixed_ids != expected:
        raise QueueError("queue fixed task set does not match its target mode")
    if any(event["event"] == CONTINUATION_EVENT for event in queue["events"]):
        raise QueueError("unmarked continuation event is forbidden")
    if any(event["event"] in {SUPERSEDE_EVENT, "QUEUE_CANCELLED"} for event in queue["events"]):
        # Historical STATUS cancellations remain valid only when their direct
        # stage path is intact; every newly written global cancellation carries
        # queue-termination-v1.
        names = [entry["stage"] for entry in queue["stage_history"]]
        if not (
            queue.get("target_mode") == "STATUS"
            and queue.get("state") == "CANCELLED"
            and names == ["STATUS", "CLOSEOUT"]
            and queue["events"][-1]["event"] == "QUEUE_CANCELLED"
        ):
            raise QueueError("unmarked termination event is forbidden")
    names = [entry["stage"] for entry in queue["stage_history"]]
    direct = DIRECT_STAGE_PATHS[queue["target_mode"]]
    if names != list(direct[:len(names)]) or names[-1] != queue["current_stage"]:
        raise QueueError("queue stage history is not a direct target-path prefix")


def validate_queue_data(
    queue: Any, *, path: Path | None = None, verify_catalog: bool = True,
    _legacy_cancel_marker: dict[str, Any] | None = None,
    _approval_engine_sha256: str | None = None,
    _allow_legacy_catalog: bool = False,
) -> dict[str, Any]:
    if not isinstance(queue, dict) or queue.get("schema_version") != QUEUE_SCHEMA:
        raise QueueError("queue schema_version mismatch")
    _string(queue.get("queue_id"), "queue_id", pattern=SLUG)
    _string(queue.get("run_id"), "run_id", pattern=SLUG)
    if queue.get("target_mode") not in TARGETS or queue.get("current_stage") not in STAGES or queue.get("state") not in QUEUE_STATES:
        raise QueueError("queue target, stage, or state is invalid")
    _int(queue.get("revision"), "revision", 0, 2**63 - 1)
    approval_contract_version = queue.get(
        "approval_contract_version", APPROVAL_CONTRACT_LEGACY,
    )
    if approval_contract_version not in {
        APPROVAL_CONTRACT_LEGACY, APPROVAL_CONTRACT_CURRENT,
    }:
        raise QueueError("queue approval contract version is invalid")
    if _approval_engine_sha256 is not None:
        _sha_or_none(_approval_engine_sha256, "approval engine override")
    legacy_profile = LEGACY_COMPLETE_CATALOGS.get(queue.get("catalog_sha256", ""))
    if _allow_legacy_catalog and (
        _approval_engine_sha256 is None
        or legacy_profile is None
        or _approval_engine_sha256 != legacy_profile["engine_sha256"]
    ):
        raise QueueError("legacy catalog replay context is invalid")
    if approval_contract_version == APPROVAL_CONTRACT_LEGACY:
        if "phase_slice_bindings" in queue or "phase_slice_bindings_digest" in queue:
            raise QueueError("legacy queue cannot carry phase-slice-binding-v1 data")
    else:
        bindings = queue.get("phase_slice_bindings")
        if not isinstance(bindings, list) or any(not isinstance(item, dict) for item in bindings):
            raise QueueError("phase_slice_bindings must be an append-only array")
        if queue.get("phase_slice_bindings_digest") != sha256_bytes(canonical_json(bindings)):
            raise QueueError("phase_slice_bindings_digest drifted")
    project = Path(_string(queue.get("project_root"), "project_root", limit=4096))
    catalog_path = Path(_string(queue.get("catalog_path"), "catalog_path", limit=4096))
    if not project.is_absolute() or not catalog_path.is_absolute() or not SHA256.fullmatch(str(queue.get("catalog_sha256", ""))):
        raise QueueError("queue authority paths or catalog hash are invalid")
    if verify_catalog:
        raw_tasks = queue.get("tasks")
        legacy_engines = {
            profile["engine_sha256"] for profile in LEGACY_COMPLETE_CATALOGS.values()
        }
        legacy_engine_context = (
            _approval_engine_sha256 in legacy_engines
            or _allow_legacy_catalog
            or (_legacy_cancel_marker or {}).get("engine_sha256")
            in legacy_engines
            or (_legacy_cancel_marker or {}).get("legacy_engine_sha256")
            in legacy_engines
        )
        frozen_terminal_legacy = (
            (
                queue.get("state") == "COMPLETE"
                and queue.get("cancel_requested") is False
            )
            or (
                queue.get("state") == "CANCELLED"
                and queue.get("cancel_requested") is True
                and isinstance(queue.get("termination"), dict)
            )
        ) and (
            queue.get("current_stage") == "CLOSEOUT"
            and isinstance(raw_tasks, dict)
            and bool(raw_tasks)
            and all(
                isinstance(record, dict)
                and record.get("status") in TERMINAL
                and record.get("lease") is None
                for record in raw_tasks.values()
            )
        )
        allow_complete_legacy = frozen_terminal_legacy or legacy_engine_context
        catalog, digest, summary = load_queue_bound_catalog(
            catalog_path, queue["catalog_sha256"],
            allow_complete_legacy=allow_complete_legacy,
        )
    else:
        catalog = None
        summary = None
    if queue["target_mode"] in {"AUDIT", "REMEDIATE"}:
        audit = Path(_string(queue.get("audit_directory"), "audit_directory", limit=4096))
        if not audit.is_absolute() or not AUDIT_DIR.fullmatch(audit.name):
            raise QueueError("bound audit directory is invalid")
    post_audit_value = queue.get("post_audit_directory")
    if queue["target_mode"] == "REMEDIATE":
        post_audit = Path(_string(post_audit_value, "post_audit_directory", limit=4096))
        if not post_audit.is_absolute() or not AUDIT_DIR.fullmatch(post_audit.name) or post_audit == Path(queue["audit_directory"]):
            raise QueueError("bound post-remediation audit directory is invalid or not distinct")
    elif post_audit_value is not None:
        raise QueueError("post_audit_directory is REMEDIATE-only")
    phase_slices_digest = queue.get("phase_slices_digest")
    if phase_slices_digest is not None and (
        not isinstance(phase_slices_digest, str)
        or not SHA256.fullmatch(phase_slices_digest)
    ):
        raise QueueError("phase_slices_digest is invalid")
    if queue["target_mode"] != "REMEDIATE" and phase_slices_digest is not None:
        raise QueueError("phase_slices_digest is REMEDIATE-only")
    tasks = queue.get("tasks")
    if not isinstance(tasks, dict) or not tasks:
        raise QueueError("queue tasks must be a non-empty object")
    dynamic_ids: set[str] = set()
    graph: dict[str, list[str]] = {}
    for task_id, record in tasks.items():
        _string(task_id, "task id", pattern=SLUG)
        if not isinstance(record, dict) or record.get("status") not in TASK_STATES or not isinstance(record.get("definition"), dict):
            raise QueueError(f"invalid task record: {task_id}")
        definition = record["definition"]
        if definition.get("id") != task_id or definition.get("stage") not in STAGES:
            raise QueueError(f"invalid immutable definition: {task_id}")
        _int(record.get("attempts"), f"{task_id}.attempts", 0, definition.get("max_attempts", 0))
        dynamic_dependencies = _str_list(record.get("dynamic_depends_on", []), f"{task_id}.dynamic_depends_on")
        dependencies = definition.get("depends_on", []) + dynamic_dependencies
        graph[task_id] = dependencies
        for dependency in dependencies:
            if dependency not in tasks:
                raise QueueError(f"queue task {task_id} has missing dependency {dependency}")
        if verify_catalog and not definition.get("dynamic"):
            if task_id not in summary["tasks"]:
                raise QueueError(f"unexpected fixed task: {task_id}")
            expected = effective_task(summary["tasks"][task_id], catalog["default_task_policy"])
            if definition != expected:
                raise QueueError(f"fixed task definition drift: {task_id}")
        elif definition.get("dynamic"):
            dynamic_ids.add(task_id)
            phase_slice = definition.get("phase_slice_binding")
            if phase_slice is not None:
                expected_slice_kind = (
                    "finding-remediation-slice"
                    if approval_contract_version == APPROVAL_CONTRACT_CURRENT
                    else "finding-remediation"
                )
                if (
                    definition.get("finding_binding") is not None
                    or not isinstance(phase_slice, dict)
                    or definition.get("kind") != expected_slice_kind
                    or definition.get("handler") is not None
                    or definition.get("stage") != "REMEDIATE"
                    or definition.get("applies_to") != ["REMEDIATE"]
                    or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]
                ):
                    raise QueueError(f"unsafe dynamic phase slice task: {task_id}")
            else:
                binding = definition.get("finding_binding")
                if not isinstance(binding, dict) or task_id != f"REMEDIATE-FINDING-{binding.get('finding_id')}":
                    raise QueueError(f"invalid dynamic Finding definition: {task_id}")
                if definition.get("kind") != "finding-remediation" or definition.get("handler") is not None or definition.get("stage") != "REMEDIATE" or definition.get("applies_to") != ["REMEDIATE"]:
                    raise QueueError(f"unsafe dynamic Finding task: {task_id}")
                action = binding.get("finding_action")
                expected_action = "A2" if action in {"auto_fix_safe", "manual_only"} else "A3"
                if action not in FINDING_ACTIONS or definition.get("action_class") != expected_action or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]:
                    raise QueueError(f"invalid dynamic Finding lifecycle: {task_id}")
                expected_key = sha256_bytes(canonical_json([queue["queue_id"], binding.get("finding_id"), queue["catalog_sha256"], binding.get("finding_snapshot_sha256")]))
                expected_plan = sha256_bytes(canonical_json({
                    "recommended_fix": binding.get("recommended_fix"), "verification": binding.get("verification"),
                    "target_realpaths": binding.get("target_realpaths"), "compensation_scope": binding.get("compensation_scope"),
                }))
                expected_prehash = sha256_bytes(canonical_json(binding.get("current_pre_hashes")))
                if binding.get("idempotency_key") != expected_key or binding.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id") or binding.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256") or binding.get("finding_plan_digest") != expected_plan or binding.get("prehash_digest") != expected_prehash:
                    raise QueueError(f"dynamic Finding lineage mismatch: {task_id}")
        evidence = record.get("command_evidence")
        if definition.get("kind") == "command" and record["status"] == "SUCCEEDED":
            if not isinstance(evidence, dict) or evidence.get("exit_code") not in definition.get("accepted_exit_codes", [0]) or evidence.get("handler") != definition.get("handler"):
                raise QueueError(f"successful command lacks canonical execution evidence: {task_id}")
            if evidence.get("argv") != handler_argv(queue, task_id):
                raise QueueError(f"successful command argv drift: {task_id}")
            for field in ("stdout_sha256", "stderr_sha256"):
                if not isinstance(evidence.get(field), str) or not SHA256.fullmatch(evidence[field]):
                    raise QueueError(f"invalid command evidence hash: {task_id}.{field}")
            for field in ("stdout_bytes", "stderr_bytes"):
                _int(evidence.get(field), f"{task_id}.{field}", 0, 2**63 - 1)
            expected_signal = (
                definition.get("command_semantics") == "collector"
                and evidence.get("exit_code") != 0
            )
            # New executions always persist this redacted signal.  Historical
            # valid ledgers may omit it; their value remains derivable from the
            # immutable exit code and catalog semantics.
            if (
                "finding_signal" in evidence
                and evidence.get("finding_signal") is not expected_signal
            ):
                raise QueueError(f"command finding signal drift: {task_id}")
        if definition.get("kind") == "command" and record["status"] == "FAILED":
            if not isinstance(evidence, dict) or set(evidence) != {
                "handler", "exit_code", "stdout_bytes", "stderr_bytes",
                "stdout_sha256", "stderr_sha256", "error_class", "error_code",
            }:
                raise QueueError(f"failed command evidence is not redacted: {task_id}")
            if evidence.get("handler") != definition.get("handler"):
                raise QueueError(f"failed command handler drift: {task_id}")
            _int(evidence.get("exit_code"), f"{task_id}.exit_code", 0, 255)
            for field in ("stdout_sha256", "stderr_sha256"):
                if not isinstance(evidence.get(field), str) or not SHA256.fullmatch(evidence[field]):
                    raise QueueError(f"invalid failed command evidence hash: {task_id}.{field}")
            for field in ("stdout_bytes", "stderr_bytes"):
                _int(evidence.get(field), f"{task_id}.{field}", 0, 2**63 - 1)
            _string(evidence.get("error_class"), f"{task_id}.error_class", pattern=ERROR_CLASS)
            _string(evidence.get("error_code"), f"{task_id}.error_code", pattern=ERROR_CODE)
        stored_result = record.get("result")
        if stored_result is not None:
            if not isinstance(stored_result, dict) or stored_result.get("task_id") != task_id or stored_result.get("schema_version") != RESULT_SCHEMA or stored_result.get("outcome") != record["status"]:
                raise QueueError(f"stored task result mismatch: {task_id}")
            _string(stored_result.get("redacted_summary"), f"{task_id}.redacted_summary")
            if stored_result.get("sensitive_data_included") is not False or stored_result.get("raw_session_content_included") is not False:
                raise QueueError(f"stored task result leaks governed content: {task_id}")
            if definition.get("kind") not in {"command", "approval-gate"} and task_id != "REMEDIATE-INGEST-FINDINGS":
                validate_result(stored_result, task_id, record)
        approval = record.get("approval")
        if approval is not None:
            if not isinstance(approval, dict) or approval.get("schema_version") != APPROVAL_SCHEMA or approval.get("task_id") != task_id or approval.get("sensitive_data_included") is not False or approval.get("raw_session_content_included") is not False:
                raise QueueError(f"stored approval is invalid: {task_id}")
            if (
                approval_contract_version == APPROVAL_CONTRACT_CURRENT
                and queue["target_mode"] == "REMEDIATE"
                and definition.get("action_class") in {"A3", "A4"}
            ):
                legacy_engine = _approval_engine_sha256
                termination = queue.get("termination")
                if isinstance(termination, dict) and termination.get("legacy_cancel_recovery") is True:
                    marker_engine = termination.get("legacy_engine_sha256")
                    if legacy_engine is not None and legacy_engine != marker_engine:
                        raise QueueError("legacy approval engine override drifted")
                    legacy_engine = marker_engine
                elif isinstance(termination, dict):
                    marker_engine = termination.get("engine_sha256")
                    if legacy_engine is not None and legacy_engine != marker_engine:
                        raise QueueError("termination approval engine override drifted")
                    legacy_engine = marker_engine
                elif _legacy_cancel_marker is not None:
                    marker_engine = _legacy_cancel_marker.get("legacy_engine_sha256")
                    if legacy_engine is not None and legacy_engine != marker_engine:
                        raise QueueError("legacy approval engine override drifted")
                    legacy_engine = marker_engine
                elif (
                    legacy_engine is None
                    and queue.get("catalog_sha256") in LEGACY_COMPLETE_CATALOGS
                    and queue.get("state") == "COMPLETE"
                ):
                    legacy_engine = LEGACY_COMPLETE_CATALOGS[
                        queue["catalog_sha256"]
                    ]["engine_sha256"]
                validate_remediation_approval_engine_binding(
                    approval, queue, expected_engine_sha256=legacy_engine,
                )
    if queue.get("audit_lineage"):
        validate_current_lineage(queue)
    if queue.get("post_audit_lineage"):
        current_post = _audit_lineage(Path(queue["post_audit_directory"]).resolve())
        if current_post != queue["post_audit_lineage"]:
            raise QueueError("bound post-remediation audit artifacts drifted")
    phase_sliced_parents = validate_phase_slice_state(queue)
    barrier_dynamic = set(tasks.get("REMEDIATE-APPLY-BARRIER", {}).get("dynamic_depends_on", []))
    if dynamic_ids - phase_sliced_parents != barrier_dynamic or any(record.get("dynamic_depends_on") for task_id, record in tasks.items() if task_id != "REMEDIATE-APPLY-BARRIER"):
        raise QueueError("dynamic dependencies must exactly bind Finding tasks to the apply barrier")
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise QueueError(f"queue dependency cycle at {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in graph[task_id]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)
    for task_id in graph:
        visit(task_id)
    events = queue.get("events")
    if not isinstance(events, list) or any(not isinstance(event, dict) or set(event) != {"seq", "timestamp", "event", "task_id", "detail"} or event.get("seq") != index or not isinstance(event.get("event"), str) or not event["event"] or (event.get("task_id") is not None and event["task_id"] not in tasks) or not isinstance(event.get("detail"), str) or len(event["detail"]) > 500 for index, event in enumerate(events, 1)):
        raise QueueError("queue event sequence is invalid")
    for index, event in enumerate(events):
        parse_time(event["timestamp"], f"events[{index}].timestamp")
    failure_summary = queue.get("failure_summary")
    if failure_summary is not None:
        if not isinstance(failure_summary, dict) or set(failure_summary) != {
            "error_class", "error_code", "last_failed_task", "event_window",
        }:
            raise QueueError("failure summary fields mismatch")
        _string(failure_summary.get("error_class"), "failure error_class", pattern=ERROR_CLASS)
        _string(failure_summary.get("error_code"), "failure error_code", pattern=ERROR_CODE)
        last_failed_task = _string(
            failure_summary.get("last_failed_task"), "failure last_failed_task", pattern=SLUG,
        )
        if last_failed_task not in tasks:
            raise QueueError("failure summary task is unknown")
        window = failure_summary.get("event_window")
        if not isinstance(window, list) or len(window) > 5:
            raise QueueError("failure event window must contain at most five events")
        for item in window:
            if not isinstance(item, dict) or set(item) != {
                "seq", "timestamp", "event", "task_id",
            }:
                raise QueueError("failure event window fields mismatch")
            _int(item.get("seq"), "failure event seq", 1, len(events))
            parse_time(item.get("timestamp"), "failure event timestamp")
            _string(item.get("event"), "failure event name", pattern=EVENT_NAME)
            if item.get("task_id") is not None and item["task_id"] not in tasks:
                raise QueueError("failure event task is unknown")
    history = queue.get("stage_history")
    if not isinstance(history, list) or not history or history[0].get("stage") != "STATUS":
        raise QueueError("queue stage_history must begin with STATUS")
    previous_revision = -1
    for index, entry in enumerate(history):
        if not isinstance(entry, dict) or set(entry) != {"stage", "entered_at", "revision"} or entry.get("stage") not in STAGES:
            raise QueueError(f"invalid stage_history entry {index}")
        parse_time(entry.get("entered_at"), f"stage_history[{index}].entered_at")
        revision = _int(entry.get("revision"), f"stage_history[{index}].revision", 0, queue["revision"])
        if revision <= previous_revision:
            raise QueueError("stage_history revisions must be strictly ordered")
        if index and entry["stage"] == history[index - 1]["stage"]:
            raise QueueError("stage_history cannot contain adjacent duplicates")
        previous_revision = revision
    if verify_catalog:
        validate_fixed_task_and_stage_shape(
            queue, catalog, summary, path, _legacy_cancel_marker,
            _approval_engine_sha256,
        )
    if path is not None:
        if not path.is_absolute() or path.is_symlink() or not path.is_file() or stat.S_IMODE(path.stat().st_mode) != 0o600:
            raise QueueError("queue must be an absolute mode-0600 regular non-symlink file")
    clone = json.loads(json.dumps(queue))
    refresh(clone)
    for field in ("state", "current_stage", "counts"):
        if clone[field] != queue.get(field):
            raise QueueError(f"queue derived field is stale: {field}")
    return {"ok": True, "task_count": len(tasks), "revision": queue["revision"], "state": queue["state"]}


def atomic_write(path: Path, value: dict[str, Any], *, create: bool = False) -> None:
    if not path.is_absolute():
        raise QueueError("queue path must be absolute")
    if create and path.exists():
        raise QueueError(f"queue output already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        payload = canonical_json(value)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        if create:
            # Hard-link creation is an atomic O_EXCL-style publish.  Unlike
            # os.replace it cannot overwrite a writer that won the init race.
            try:
                os.link(name, path, follow_symlinks=False)
            except FileExistsError as exc:
                raise QueueError(f"queue output already exists: {path}") from exc
            os.unlink(name)
        else:
            os.replace(name, path)
        os.chmod(path, 0o600)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(name)


@contextlib.contextmanager
def locked(queue_path: Path) -> Iterator[None]:
    lock_path = queue_path.with_name(queue_path.name + ".lock")
    descriptor = os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


def load_queue(path: Path) -> dict[str, Any]:
    value = read_json(path)
    validate_queue_data(value, path=path)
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
        raise QueueError("queue stage transition is not on its target path")
    crossed = list(path[len(names):stop + 1])
    for offset, stage in enumerate(crossed, 1):
        queue["stage_history"].append({
            "stage": stage,
            "entered_at": stamp,
            "revision": queue["revision"] + offset,
        })
    return len(crossed)


def mutate(path: Path, expected_revision: int, operation: Callable[[dict[str, Any]], Any]) -> tuple[dict[str, Any], Any]:
    with locked(path):
        queue = load_queue(path)
        if queue["revision"] != expected_revision:
            raise QueueError(f"stale revision: expected {expected_revision}, current {queue['revision']}")
        previous_stage = queue["current_stage"]
        result = operation(queue)
        refresh(queue)
        stamp = now()
        stage_revisions = record_stage_progression(queue, previous_stage, stamp)
        queue["revision"] += max(1, stage_revisions)
        queue["updated_at"] = stamp
        validate_queue_data(queue, path=path)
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
        validate_queue_data(queue, path=path)
        atomic_write(path, queue)
        return queue, result


def init_queue(catalog_path: Path, project_root: Path, output: Path, run_id: str, target: str, audit_directory: Path | None, post_audit_directory: Path | None = None) -> dict[str, Any]:
    catalog_path = catalog_path.resolve()
    project_root = project_root.resolve()
    if not project_root.is_dir() or not output.is_absolute() or output.exists() or output.is_symlink():
        raise QueueError("project root must exist and output must be a new absolute path")
    _string(run_id, "run_id", pattern=SLUG)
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
        "queue_id": f"queue-{secrets.token_hex(12)}",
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
    append_event(queue, "QUEUE_CREATED", "QUEUE-INIT", f"target={target}; catalog_tasks={summary['task_count']}")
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
    """Promote one completed AUDIT ledger without granting remediation authority."""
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
        if (
            queue["target_mode"] != "AUDIT"
            or queue["state"] != "COMPLETE"
            or queue["current_stage"] != "CLOSEOUT"
            or queue.get("cancel_requested") is not False
        ):
            raise QueueError("only a non-cancelled COMPLETE AUDIT/CLOSEOUT queue may continue")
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
            or queue["tasks"].get("AUDIT-CLOSEOUT", {}).get("status") != "SUCCEEDED"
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
                != FRESH_MEMORY_SETTLEMENT_SCHEMA_V2
            ):
                raise QueueError("Current build requires the latest successful settlement v2")
            validate_fresh_memory_settlement(settlement, "SUCCEEDED")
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
        record["lease"] = {"worker": worker, "token": secrets.token_hex(16), "claimed_at": now(), "expires_at": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=lease_seconds)).isoformat(timespec="seconds")}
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


def validate_result(value: Any, task_id: str, record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("schema_version") != RESULT_SCHEMA or value.get("task_id") != task_id:
        raise QueueError("task result schema or task_id mismatch")
    required = {"schema_version", "task_id", "outcome", "redacted_summary", "evidence_refs", "sensitive_data_included", "raw_session_content_included", "runtime_mutation"}
    binding = remediation_binding(record["definition"])
    allowed = required | ({"verification_evidence"} if isinstance(binding, dict) else set())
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
    if isinstance(binding, dict) and outcome == "SUCCEEDED":
        _str_list(value.get("verification_evidence"), "verification_evidence", nonempty=True)
        if value["runtime_mutation"] is not True:
            raise QueueError("successful Finding remediation must report the scoped Runtime mutation")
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
    return value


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
        validated = validate_result(result, task_id, record)
        if task_id == "VERIFY-POST-FRESH-MEMORY-SETTLEMENT":
            if (
                validated["memory_settlement"].get("schema_version")
                != FRESH_MEMORY_SETTLEMENT_SCHEMA_V2
            ):
                raise QueueError(
                    "new fresh memory settlement completion requires schema v2"
                )
            validate_current_settlement_snapshot(
                queue, validated["memory_settlement"], validated["outcome"],
            )
        if task_id == "REMEDIATE-TARGET-BINDINGS" and validated["outcome"] == "SUCCEEDED":
            apply_target_bindings(queue, validated.get("finding_bindings"))
        record["status"] = validated["outcome"]
        record["result"] = validated
        record["lease"] = None
        if task_id == "REMEDIATE-PLAN" and validated["outcome"] == "SUCCEEDED":
            queue["plan_digest"] = sha256_bytes(canonical_json(validated))
        append_event(queue, "TASK_COMPLETED", task_id, f"outcome={validated['outcome']}")
    return mutate(path, revision, operation)[0]


def validate_approval(value: Any, queue: dict[str, Any], task_id: str) -> dict[str, Any]:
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
        | ({"phase_slices_digest"} if not current_contract and task_id == "REMEDIATE-APPROVAL-GATE" and queue.get("phase_slices_digest") is not None else set())
    )
    if set(value) != expected_fields:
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
    parse_time(value.get("issued_at"), "approval.issued_at")
    if value.get("sensitive_data_included") is not False or value.get("raw_session_content_included") is not False:
        raise QueueError("approval must exclude sensitive and raw session data")
    if task_id == "REMEDIATE-APPROVAL-GATE":
        validate_current_lineage(queue)
        actionable = [
            item["definition"]["finding_binding"]
            for item in queue["tasks"].values()
            if item["definition"].get("finding_binding", {}).get("finding_action") in {"auto_fix_safe", "approval_required"}
        ]
        if any(item.get("targets_bound") is not True for item in actionable):
            raise QueueError("remediation plan cannot be approved before all actionable targets are frozen")
        if current_contract:
            phase_sliced_parent_ids = {
                binding.get("parent_finding_id")
                for binding in queue.get("phase_slice_bindings", [])
                if isinstance(binding, dict)
            }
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
            raise QueueError("Current build approval must bind exactly the three canonical project targets")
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
        validated = validate_approval(approval, queue, task_id)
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


def handler_argv(queue: dict[str, Any], task_id: str) -> list[str]:
    record = queue["tasks"].get(task_id)
    if not record or record["definition"].get("kind") != "command":
        raise QueueError(f"task is not an allowlisted command: {task_id}")
    handler = record["definition"].get("handler")
    builder = HANDLER_BUILDERS.get(handler)
    if builder is None:
        raise QueueError(f"unknown handler: {handler}")
    argv = builder(Path(queue["project_root"]), queue)
    if not argv or any(not isinstance(item, str) or not item for item in argv):
        raise QueueError("handler produced invalid argv")
    return argv


def execute_task(path: Path, task_id: str, revision: int) -> dict[str, Any]:
    queue = load_queue(path)
    if queue["revision"] != revision:
        raise QueueError(f"stale revision: expected {revision}, current {queue['revision']}")
    record = queue["tasks"].get(task_id)
    if not record or record["status"] != "READY" or record["definition"]["action_class"] in {"A3", "A4"}:
        raise QueueError("execute requires a READY A1/A2 allowlisted command")
    argv = handler_argv(queue, task_id)
    preflight_handler_argv(queue, task_id, argv)
    claimed = claim_task(path, task_id, "queue-engine", record["definition"]["timeout_seconds"], revision)
    timeout = claimed["tasks"][task_id]["definition"]["timeout_seconds"]
    failure_override: tuple[str, str] | None = None
    pending_interrupt: BaseException | None = None
    try:
        completed = subprocess.run(argv, cwd=claimed["project_root"], shell=False, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, check=False)
        raw_return_code = completed.returncode
        stdout, stderr = completed.stdout, completed.stderr
        if raw_return_code < 0:
            signal_number = abs(raw_return_code)
            return_code = min(255, 128 + signal_number)
            outcome = "FAILED"
            failure_override = ("signal", f"COMMAND_SIGNAL_{signal_number}")
        else:
            return_code = min(255, raw_return_code)
            outcome = "SUCCEEDED" if raw_return_code in claimed["tasks"][task_id]["definition"].get("accepted_exit_codes", [0]) else "FAILED"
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
        if outcome == "SUCCEEDED":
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
        if outcome == "SUCCEEDED" and task_id == "AUDIT-VALIDATE-ARTIFACTS":
            lineage = _audit_lineage(Path(current["audit_directory"]).resolve())
            current["audit_lineage"] = lineage
            current["finding_snapshot_sha256"] = lineage["artifact_hashes"]["FINDINGS.jsonl"]
        if outcome == "SUCCEEDED" and rec["definition"].get("handler") == "validate-post-audit-artifacts":
            current["post_audit_lineage"] = _audit_lineage(Path(current["post_audit_directory"]).resolve())
        append_event(current, "COMMAND_COMPLETED", task_id, f"handler={rec['definition']['handler']}; exit_code={return_code}")
    try:
        finished_state = mutate_owned_lease(path, task_id, lease_token, finish)[0]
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
) -> tuple[dict[str, Any], dict[str, str]]:
    if queue.get("termination") is not None:
        raise QueueError("queue already has a termination marker")
    if any(record.get("lease") is not None for record in queue["tasks"].values()):
        raise QueueError("queue termination requires every lease to be absent")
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
    if digest != queue["catalog_sha256"]:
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
    if sha256_bytes(canonical_json(source)) != source_sha256:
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
        validate_queue_data(queue, path=path)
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


def validate_current_prehashes(binding: dict[str, Any]) -> None:
    if binding.get("finding_action") in {"auto_fix_safe", "approval_required"} and binding.get("targets_bound") is not True:
        raise QueueError(f"Finding targets were not frozen by REMEDIATE-TARGET-BINDINGS: {binding.get('finding_id')}")
    for target, expected in binding.get("current_pre_hashes", {}).items():
        path = Path(target)
        actual = sha256_path(path)
        if actual != expected:
            raise QueueError(f"current target pre-hash drift: {target}")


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
    if set(binding) != PHASE_SLICE_BINDING_FIELDS:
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
    parent_digest = parent_finding_binding_digest(parent)
    if binding.get("parent_binding_digest") != parent_digest:
        raise QueueError("phase-slice-binding-v1 parent binding drifted")
    targets = _str_list(
        binding.get("target_realpaths"), "phase slice target_realpaths", nonempty=True,
    )
    hashes = validate_bound_targets(
        targets, binding.get("current_pre_hashes"), label="phase-slice-binding-v1",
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
    expected_slice_id = stable_phase_slice_id(finding_id, parent_digest, phase, targets)
    if slice_id != expected_slice_id:
        raise QueueError("phase slice ID is not the stable parent-derived ID")
    if binding.get("slice_plan_digest") != phase_slice_plan_digest(binding):
        raise QueueError("phase slice plan digest drifted")
    if binding.get("slice_prehash_digest") != sha256_bytes(canonical_json(hashes)):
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
        covered: set[str] = set()
        for binding in members:
            targets = set(binding["target_realpaths"])
            if covered.intersection(targets):
                raise QueueError(f"phase slice target partition overlaps: {finding_id}")
            covered.update(targets)
        if covered != parent_targets:
            raise QueueError(f"phase slice target partition is incomplete: {finding_id}")
        if (
            parent_record["status"] != "SKIPPED"
            or parent_record.get("approval") is not None
            or parent_record.get("lease") is not None
            or parent_record["definition"].get("required") is not True
        ):
            raise QueueError(f"v1 phase-sliced parent is not safely superseded: {parent_task_id}")
    return parents_with_slices


def validate_phase_slice_state(queue: dict[str, Any]) -> set[str]:
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) == APPROVAL_CONTRACT_CURRENT:
        return validate_phase_slice_bindings_v1(queue)
    return validate_legacy_phase_slice_state(queue)


def apply_target_bindings(queue: dict[str, Any], value: Any) -> None:
    """Freeze exact mutation targets after planning, never during audit intake."""
    if not isinstance(value, list):
        raise QueueError("finding_bindings must be an array")
    actionable: dict[str, tuple[str, dict[str, Any]]] = {}
    for task_id, record in queue["tasks"].items():
        binding = record["definition"].get("finding_binding")
        if isinstance(binding, dict) and binding.get("finding_action") in {"auto_fix_safe", "approval_required"}:
            actionable[binding["finding_id"]] = (task_id, binding)
    rows: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(value):
        if not isinstance(row, dict):
            raise QueueError(f"finding_bindings[{index}] must be an object")
        finding_id = _string(row.get("finding_id"), f"finding_bindings[{index}].finding_id", pattern=FINDING_ID)
        action = actionable.get(finding_id, (None, {}))[1].get("finding_action")
        fields = {"finding_id", "target_realpaths", "current_pre_hashes", "compensation_scope"}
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
        _string(row.get("compensation_scope"), f"finding_bindings[{index}].compensation_scope")
        rows[finding_id] = row
    if set(rows) != set(actionable):
        raise QueueError("target bindings must cover every actionable Finding exactly")
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) == APPROVAL_CONTRACT_CURRENT:
        if queue.get("phase_slice_bindings"):
            raise QueueError("target bindings cannot overwrite an append-only phase-slice ledger")
        for finding_id, (_, binding) in actionable.items():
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
        parent_hashes = parent.get("current_pre_hashes")
        if not isinstance(parent_hashes, dict):
            raise QueueError("phase-slice parent pre-hashes are unavailable")
        covered: set[str] = set()
        children: list[dict[str, Any]] = []
        stamp = now()
        for index, raw_slice in enumerate(raw_slices):
            if not isinstance(raw_slice, dict) or set(raw_slice) != PHASE_SLICE_REQUEST_SLICE_FIELDS:
                raise QueueError(f"phase-slice request slice[{index}] fields mismatch")
            phase = raw_slice.get("phase")
            if phase not in PHASE_SLICE_ACTIONS:
                raise QueueError(f"phase-slice request slice[{index}] phase is invalid")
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
            if phase == "A3":
                for target in targets:
                    validate_a3_project_target(Path(queue["project_root"]), target)
            child = {
                "schema_version": PHASE_SLICE_SCHEMA,
                "queue_id": queue["queue_id"],
                "catalog_sha256": queue["catalog_sha256"],
                "parent_finding_id": finding_id,
                "parent_task_id": parent_task_id,
                "slice_id": stable_phase_slice_id(finding_id, parent_digest, phase, targets),
                "phase": phase,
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
            child["slice_plan_digest"] = phase_slice_plan_digest(child)
            child["slice_prehash_digest"] = sha256_bytes(canonical_json(child["current_pre_hashes"]))
            child["idempotency_key"] = phase_slice_idempotency_key(child)
            children.append(child)
        if covered != set(parent_targets):
            raise QueueError("phase-slice request must partition every frozen parent target")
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
    if args.command == "init":
        catalog, _, _ = load_catalog(args.catalog)
        allowed = {
            item["id"] for item in catalog["tasks"]
            if args.target_mode in item["applies_to"]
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


def error_receipt(args: argparse.Namespace, exc: BaseException) -> dict[str, Any]:
    error_class = getattr(exc, "error_class", None)
    error_code = getattr(exc, "error_code", None)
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
    one = sub.add_parser("validate-catalog"); one.add_argument("--catalog", type=Path, required=True)
    one = sub.add_parser("init"); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--target-mode", choices=TARGETS, required=True); one.add_argument("--audit-directory", type=Path); one.add_argument("--post-audit-directory", type=Path)
    add_output_options(one)
    one = sub.add_parser("inspect"); one.add_argument("--queue", type=Path, required=True); add_output_options(one)
    for name in ("next", "validate-queue"):
        one = sub.add_parser(name); one.add_argument("--queue", type=Path, required=True)
    one = sub.add_parser("claim"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--worker", required=True); one.add_argument("--lease-seconds", type=int, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("complete"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--result", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("approve"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--approval", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("execute"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("retry"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("retry-restore"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("cancel"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id"); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    for name in ("supersede", "recover-superseded-cancel"):
        one = sub.add_parser(name)
        one.add_argument("--queue", type=Path, required=True)
        one.add_argument("--authorization", type=Path, required=True)
        one.add_argument("--expected-revision", type=int, required=True)
        one.add_argument("--expected-queue-sha256", required=True)
        add_output_options(one)
    one = sub.add_parser("reconcile"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("enqueue-findings"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--findings", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("bind-phase-slices"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--request", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("continue-to-remediate"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--post-audit-directory", type=Path, required=True); one.add_argument("--authorization", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    return root


def main(argv: list[str] | None = None) -> int:
    args = argparse.Namespace(command="parse")
    try:
        args = parser().parse_args(argv)
        prevalidate_cli_output(args)
        if args.command == "validate-catalog":
            catalog, digest, summary = load_catalog(args.catalog); output({"ok": True, "catalog_sha256": digest, "task_count": summary["task_count"], "domain_owner_count": summary["domain_owner_count"]})
        elif args.command == "init":
            emit_queue(init_queue(args.catalog, args.project_root, args.output, args.run_id, args.target_mode, args.audit_directory, args.post_audit_directory), args.output, args.command, args)
        elif args.command == "inspect":
            emit_queue(load_queue(args.queue), args.queue, args.command, args)
        elif args.command == "next":
            queue = load_queue(args.queue); output({"queue_id": queue["queue_id"], "revision": queue["revision"], "state": queue["state"], "tasks": next_tasks(queue)})
        elif args.command == "validate-queue":
            output(validate_queue_data(load_queue(args.queue), path=args.queue))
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
        elif args.command == "recover-superseded-cancel":
            emit_queue(recover_superseded_cancel(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "reconcile":
            emit_queue(reconcile(args.queue, args.expected_revision), args.queue, args.command, args)
        elif args.command == "enqueue-findings":
            emit_queue(enqueue_findings(args.queue, args.findings, args.expected_revision), args.queue, args.command, args)
        elif args.command == "bind-phase-slices":
            queue, bindings = bind_phase_slices(args.queue, args.request, args.expected_revision)
            emit_queue(queue, args.queue, args.command, args, extra={"phase_slice_bindings": bindings})
        elif args.command == "continue-to-remediate":
            emit_queue(continue_to_remediate(args.queue, args.post_audit_directory, args.authorization, args.expected_revision), args.queue, args.command, args)
        else:
            raise QueueError("unknown command")
    except (QueueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps(error_receipt(args, exc), sort_keys=True), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
