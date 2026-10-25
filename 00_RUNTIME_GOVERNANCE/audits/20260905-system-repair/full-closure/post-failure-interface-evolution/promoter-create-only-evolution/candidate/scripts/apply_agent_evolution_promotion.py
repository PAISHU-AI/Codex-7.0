#!/usr/bin/env python3
"""External Rule Governor executor for PAISHU Agent A3 promotion.

The candidate Agent cannot modify this project-level executor.  This program
accepts data only; it never accepts or runs a command from a bundle.  A valid
authorization is a hash-bound A3 capability document, not identity
authentication and not platform permission.

Multi-file promotion is not atomic.  It is a locked, crash-recoverable,
compensated transaction that can finish only at
``PORTABLE_VERIFIED_AWAITING_A4``.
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
import stat
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterator


BUNDLE_SCHEMA = "paishu-rule-governor/evolution-promotion-bundle-v1"
AUTHORIZATION_SCHEMA = "paishu-rule-governor/evolution-promotion-authorization-v1"
RECEIPT_SCHEMA = "paishu-rule-governor/evolution-promotion-receipt-v1"
FINALIZATION_AUTHORIZATION_SCHEMA = "paishu-rule-governor/evolution-noop-finalization-authorization-v1"
FINALIZATION_RECEIPT_SCHEMA = "paishu-rule-governor/evolution-noop-finalization-receipt-v1"
PREPARED_MANIFEST_SCHEMA = "paishu-rule-governor/evolution-prepared-manifest-v1"
WAITING_BUNDLE_SCHEMA = "paishu-ceo-agent/evolution-waiting-bundle-v1"
AGENT_CANDIDATE_SCHEMA = "paishu-ceo-agent/evolution-candidate-v1"
CANDIDATE_MANIFEST_SCHEMA = "paishu-ceo-agent/evolution-candidate-manifest-v2"
PROMOTION_PLAN_SCHEMA = "paishu-ceo-agent/evolution-promotion-plan-v2"
WAITING_PACKET_SCHEMA = "paishu-ceo-agent/evolution-waiting-approval-v2"

BUNDLE_FIELDS = {
    "schema_version", "candidate_id", "transaction_root",
    "portable_agent_root", "executor_sha256", "artifacts",
    "target_bindings", "target_bindings_digest", "validation_set_id",
    "validation_set_sha256", "portable_only", "live", "memory",
    "current", "bundle_sha256",
}
ARTIFACT_NAMES = ("waiting", "plan", "candidate", "evaluation", "waiting_ledger")
ARTIFACT_FIELDS = {"realpath", "sha256"}
WAITING_BUNDLE_FIELDS = {
    "schema_version", "candidate_id", "project_root_realpath",
    "transaction_root_realpath", "portable_agent_root_realpath",
    "external_promoter", "artifacts", "target_bindings",
    "target_bindings_digest", "validation_set", "portable_only",
    "live_authorized", "memory_authorized", "current_authorized",
    "cleanup_authorized", "sensitive_data_included",
    "raw_session_content_included",
}
WAITING_ARTIFACT_NAMES = (
    "source_ledger", "promotion_plan", "waiting_packet",
    "candidate_manifest", "evaluation_manifest",
)
WAITING_TARGET_FIELDS = {
    "owner", "relative_target", "portable_realpath",
    "candidate_source_realpath", "pre_sha256", "post_sha256",
}
WAITING_LEDGER_PROMOTION_FIELDS = {
    "bundle_schema", "bundle_sha256", "promotion_plan_sha256",
    "candidate_manifest_sha256", "evaluation_manifest_sha256",
    "candidate_hash", "target_bindings_digest", "external_promoter_sha256",
    "approval_required", "approved", "mutation_authority",
    "external_promoter_required",
}
CANDIDATE_LEDGER_FIELDS = {
    "schema_version", "target_agent", "candidate_id", "parent_run_id",
    "state", "background_execution", "sensitive_data_included", "signal",
    "proposal", "evaluation", "shadow", "promotion", "history",
}
SIGNAL_FIELDS = {
    "occurrences", "independent_runs", "explicit_owner_correction",
    "measurable_value_or_failure", "source_ref_hash",
}
PROPOSAL_FIELDS = {
    "owner", "relative_targets", "independent_integration_targets",
    "external_rule_governor_transaction",
}
EVALUATION_FIELDS = {
    "manifest_hash", "baseline_hash", "candidate_hash",
    "frozen_before_staging", "manifest_unchanged", "same_configuration",
    "evaluator_owner", "held_out_cases", "negative_cases",
    "adversarial_cases", "baseline_score", "candidate_score",
    "minimum_effect", "protected_metric_regressed", "critical_failure_added",
}
SHADOW_FIELDS = {"status", "side_effect_attempted", "manifest_hash"}
HISTORY_FIELDS = {"from", "to", "actor", "at", "evidence_hash"}
EVALUATION_MANIFEST_FIELDS = {
    "schema_version", "evaluation_id", "candidate_id", "parent_run_id",
    "review_round", "mode", "frozen_before_staging", "evaluator_owner",
    "supersedes_validation_set_gap_round", "rejection_record",
    "rejection_record_sha256", "frozen_evaluator", "frozen_cases",
    "baseline", "candidate_product_targets",
    "independent_integration_targets", "interface_contract", "scoring",
    "stop_condition", "candidate_may_apply", "candidate_may_edit_evaluator",
    "candidate_may_edit_protected_test", "candidate_may_mutate_portable",
    "candidate_may_mutate_live", "candidate_may_mutate_memory",
    "candidate_may_mutate_current", "candidate_may_mutate_catalog_or_handlers",
    "sensitive_data_included", "raw_session_content_included",
}
EVALUATION_BASELINE_FIELDS = {
    "source", "report", "report_sha256", "passed", "total", "score",
    "engine_sha256", "contract_sha256", "protected_test_sha256",
}
EVALUATION_INTERFACE_FIELDS = {
    "agent_pre_waiting_schema", "project_post_waiting_schema",
    "compatibility_alias_allowed", "validation_set_id_source",
    "validation_set_sha256_source", "external_promoter_project_relative_path",
    "agent_validator_is_sufficient_authority", "platform_permission_is_separate",
}
EVALUATION_SCORING_FIELDS = {
    "required_candidate_score", "minimum_effect", "critical_failure_added",
    "protected_metric_regressed",
}
CANDIDATE_MANIFEST_FIELDS = {
    "schema_version", "candidate_id", "source_ledger_sha256",
    "evaluation_manifest_sha256", "candidate_hash",
    "target_bindings_digest", "candidate_root_realpath",
    "integration_root_realpath", "proposal_targets", "integration_targets",
    "sensitive_data_included", "raw_session_content_included",
}
MANIFEST_TARGET_FIELDS = {"relative_target", "post_sha256"}
PROMOTION_PLAN_FIELDS = {
    "schema_version", "candidate_id", "source_ledger_sha256",
    "candidate_manifest_sha256", "evaluation_manifest_sha256",
    "candidate_hash", "target_bindings_digest", "target_bindings",
    "action_class", "portable_first", "external_promoter_required",
    "approval_granted", "mutation_authority", "live_sync_authorized",
    "memory_write_authorized", "current_rebuild_authorized",
    "cleanup_authorized", "compensation_scope", "sensitive_data_included",
    "raw_session_content_included",
}
WAITING_PACKET_FIELDS = {
    "schema_version", "candidate_id", "state", "source_ledger_sha256",
    "promotion_plan_sha256", "candidate_manifest_sha256",
    "evaluation_manifest_sha256", "candidate_hash",
    "target_bindings_digest", "reviewer_required", "action_class",
    "external_promoter_required", "approval_granted", "mutation_authority",
    "self_promotion", "portable_mutated", "live_mutated",
    "memories_mutated", "current_mutated", "cleanup_authorized",
    "sensitive_data_included", "raw_session_content_included",
}
STATE_TRANSITIONS = {
    "OBSERVED": {"QUALIFIED", "REJECTED"},
    "QUALIFIED": {"OWNER_ROUTED", "REJECTED"},
    "OWNER_ROUTED": {"EVAL_FROZEN", "REJECTED"},
    "EVAL_FROZEN": {"STAGED", "REJECTED"},
    "STAGED": {"SHADOW_RUNNING", "REJECTED"},
    "SHADOW_RUNNING": {"SHADOW_PASS", "REJECTED", "BLOCKED"},
    "SHADOW_PASS": {"WAITING_APPROVAL", "REJECTED"},
}
TARGET_FIELDS = {
    "owner", "relative_target", "portable_realpath",
    "candidate_source_realpath", "pre_sha256", "pre_size", "pre_mode",
    "post_sha256", "post_size", "post_mode",
}
AUTHORIZATION_FIELDS = {
    "schema_version", "approved", "action_class", "candidate_id",
    "bundle_sha256", "executor_sha256", "target_bindings_digest",
    "portable_only", "live", "memory", "current", "cleanup",
    "approval_is_identity_authentication",
    "platform_permission_granted_by_approval",
}
RECEIPT_FIELDS = {
    "schema_version", "candidate_id", "state", "bundle_realpath",
    "bundle_sha256", "authorization_realpath", "authorization_sha256",
    "executor_sha256", "target_bindings_digest", "transaction_root",
    "portable_agent_root", "validation_set_id", "validation_set_sha256",
    "prepared_manifest_realpath", "prepared_manifest_sha256", "targets",
    "completed_target_count", "created_at", "updated_at", "failure",
    "portable_only", "live_mutated", "memory_mutated", "current_mutated",
    "cleanup_mutated", "authorization_is_identity_authentication",
    "platform_permission_independent", "final_boundary",
    "receipt_body_sha256",
}
RECEIPT_TARGET_FIELDS = TARGET_FIELDS | {
    "temp_realpath", "preimage_realpath", "phase",
}
FINALIZATION_AUTHORIZATION_FIELDS = {
    "schema_version", "approved", "action_class", "candidate_id",
    "original_bundle_sha256", "original_authorization_sha256",
    "terminal_receipt_sha256", "historical_executor_realpath",
    "historical_executor_sha256",
    "finalizer_executor_sha256", "exact_noop_temps",
    "finalization_receipt_realpath", "portable_only", "live", "memory",
    "current", "cleanup", "exact_transaction_finalization",
    "platform_permission_granted_by_approval",
}
FINALIZATION_TEMP_FIELDS = {
    "temp_realpath", "temp_sha256", "target_realpath", "target_post_sha256",
}
FINALIZATION_RECEIPT_FIELDS = {
    "schema_version", "candidate_id", "state", "authorization_sha256",
    "terminal_receipt_sha256", "finalizer_executor_sha256",
    "finalized_temp_realpaths", "portable_mutated", "live_mutated",
    "memory_mutated", "current_mutated", "cleanup_mutated",
    "arbitrary_argv_executed", "created_at", "receipt_body_sha256",
}

SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,127}")
OWNERS = {"candidate", "rule-governor-integration"}
ACTIVE_STATES = {"PREPARED", "APPLYING"}
TERMINAL_STATES = {
    "PORTABLE_VERIFIED_AWAITING_A4", "COMPENSATED",
    "COMPENSATION_BLOCKED",
}
TARGET_PHASES = {"PENDING", "APPLIED", "COMPENSATED", "COMPENSATION_BLOCKED"}
FORBIDDEN_SOURCE_PARTS = {
    "paishu-codex-current", "archive", "archives", "rollback", "rollbacks",
    "preimage", "preimages", "backup", "backups", "old-staging",
    "staging-old",
}
PROTECTED_TARGET_PATTERNS = (
    "validate_ceo_run.py", "validate_paishu_ceo_agent.py", "/evals/",
    "/tests/", "routing-core.md", "approval_policy", "approvals_reviewer",
    "minimum_occurrences", "minimum_runs", "apply_agent_evolution_promotion.py",
)


class PromotionError(RuntimeError):
    """Stable, bounded promotion failure."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class ProjectContext:
    executor: Path
    project_root: Path
    portable_agent_root: Path
    evolution_root: Path
    state_root: Path
    lock_path: Path


def _fail(code: str, message: str) -> None:
    raise PromotionError(code, message)


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def _is_sha(value: Any) -> bool:
    return isinstance(value, str) and bool(SHA256.fullmatch(value))


def _canonical_json(value: Any) -> bytes:
    try:
        return json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise PromotionError("JSON_CANONICALIZATION_FAILED", "JSON is not canonicalizable") from exc


def _sha_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON number is forbidden: {value}")


def _reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _strict_json(data: bytes, label: str) -> Any:
    try:
        text = data.decode("utf-8")
        return json.loads(
            text,
            object_pairs_hook=_reject_duplicate_pairs,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise PromotionError("STRICT_JSON_REJECTED", f"{label} is not strict JSON") from exc


def _normalized_absolute(path: Path, label: str) -> Path:
    if not path.is_absolute() or Path(os.path.normpath(str(path))) != path:
        _fail("PATH_NOT_CANONICAL", f"{label} must be an absolute normalized path")
    return path


def _canonical_directory(path: Path, label: str) -> Path:
    _normalized_absolute(path, label)
    try:
        info = os.lstat(path)
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise PromotionError("DIRECTORY_UNAVAILABLE", f"{label} is unavailable") from exc
    if resolved != path or stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        _fail("DIRECTORY_NOT_CANONICAL", f"{label} must be a canonical non-symlink directory")
    return path


def _canonical_file(path: Path, label: str, *, private: bool = False) -> Path:
    _normalized_absolute(path, label)
    try:
        info = os.lstat(path)
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise PromotionError("FILE_UNAVAILABLE", f"{label} is unavailable") from exc
    if resolved != path or stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        _fail("FILE_NOT_CANONICAL", f"{label} must be a canonical regular non-symlink file")
    if private and stat.S_IMODE(info.st_mode) != 0o600:
        _fail("PRIVATE_MODE_INVALID", f"{label} must have mode 0600")
    return path


def _canonical_output(path: Path, label: str, *, may_exist: bool) -> Path:
    _normalized_absolute(path, label)
    _canonical_directory(path.parent, f"{label} parent")
    if path.exists() or path.is_symlink():
        if not may_exist:
            _fail("OUTPUT_EXISTS", f"{label} already exists")
        _canonical_file(path, label, private=True)
    return path


def _within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return path != root


def _safe_relative(value: Any) -> str:
    if not isinstance(value, str) or not value:
        _fail("RELATIVE_TARGET_INVALID", "relative_target must be a non-empty string")
    path = PurePosixPath(value)
    if (
        path.is_absolute() or value != path.as_posix()
        or any(part in {"", ".", ".."} for part in path.parts)
        or ".git" in {part.casefold() for part in path.parts}
    ):
        _fail("RELATIVE_TARGET_INVALID", "relative_target must be a clean POSIX path")
    return value


def _read_all(descriptor: int) -> bytes:
    chunks: list[bytes] = []
    while True:
        chunk = os.read(descriptor, 1024 * 1024)
        if not chunk:
            return b"".join(chunks)
        chunks.append(chunk)


def _same_identity(left: os.stat_result, right: os.stat_result) -> bool:
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    return all(getattr(left, field) == getattr(right, field) for field in fields)


def _same_inode(left: os.stat_result, right: os.stat_result) -> bool:
    return (left.st_dev, left.st_ino) == (right.st_dev, right.st_ino)


def _read_checked_state(
    path: Path, label: str, *, private: bool = False,
) -> tuple[bytes, os.stat_result]:
    _canonical_file(path, label, private=private)
    before = os.lstat(path)
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise PromotionError("SAFE_OPEN_FAILED", f"cannot safely open {label}") from exc
    try:
        fcntl.flock(descriptor, fcntl.LOCK_SH)
        opened = os.fstat(descriptor)
        if not _same_identity(before, opened):
            _fail("FILE_IDENTITY_DRIFT", f"{label} changed before open")
        data = _read_all(descriptor)
        after = os.fstat(descriptor)
        current = os.lstat(path)
        if not _same_identity(opened, after) or not _same_identity(after, current):
            _fail("FILE_IDENTITY_DRIFT", f"{label} changed while read")
        return data, after
    finally:
        os.close(descriptor)


def _read_checked(path: Path, label: str, *, private: bool = False) -> bytes:
    return _read_checked_state(path, label, private=private)[0]


def _file_state(path: Path, label: str) -> tuple[str, int, int]:
    data, info = _read_checked_state(path, label)
    return _sha_bytes(data), len(data), stat.S_IMODE(info.st_mode)


def _parse_bound_path(value: Any, label: str) -> Path:
    if not isinstance(value, str):
        _fail("PATH_TYPE_INVALID", f"{label} must be a string")
    return _normalized_absolute(Path(value), label)


def derive_context(executor: Path | None = None) -> ProjectContext:
    raw = executor if executor is not None else Path(__file__)
    if not raw.is_absolute():
        raw = Path.cwd() / raw
    raw = _canonical_file(raw, "executor")
    if raw.parent.name != "scripts":
        _fail("EXECUTOR_LOCATION_INVALID", "executor must be directly under project scripts/")
    project = _canonical_directory(raw.parent.parent, "project root")
    portable = _canonical_directory(
        project / "portable-runtime/.codex/agents/paishu-ceo-agent",
        "canonical Portable Agent root",
    )
    evolution = _canonical_directory(
        project / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent",
        "evolution root",
    )
    state = _canonical_directory(project / "00_RUNTIME_GOVERNANCE/state", "governance state root")
    return ProjectContext(
        executor=raw,
        project_root=project,
        portable_agent_root=portable,
        evolution_root=evolution,
        state_root=state,
        lock_path=state / ".agent-evolution-promotion.lock",
    )


def _require_fields(value: Any, fields: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != fields:
        _fail("FIELD_SET_INVALID", f"{label} field set is invalid")
    return value


def _finite_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value == value
        and value not in {float("inf"), float("-inf")}
    )


def _validated_relative_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        _fail("WAITING_LEDGER_INVALID", f"{label} must be a list")
    result = [_safe_relative(item) for item in value]
    if result != sorted(result) or len(result) != len(set(result)):
        _fail("WAITING_LEDGER_INVALID", f"{label} must be unique and canonically ordered")
    return result


def _validate_history(value: Any, state: str, label: str) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        _fail("WAITING_LEDGER_INVALID", f"{label} history must be a list")
    previous_to: str | None = None
    result: list[dict[str, Any]] = []
    for index, raw in enumerate(value):
        row = _require_fields(raw, HISTORY_FIELDS, f"{label} history {index}")
        source = row["from"]
        destination = row["to"]
        try:
            timestamp = dt.datetime.fromisoformat(row["at"]) if isinstance(row["at"], str) else None
        except ValueError:
            timestamp = None
        if (
            not isinstance(source, str)
            or not isinstance(destination, str)
            or destination not in STATE_TRANSITIONS.get(source, set())
            or (previous_to is not None and source != previous_to)
            or row["actor"] != "paishu-ceo-agent"
            or timestamp is None
            or timestamp.tzinfo is None
            or not _is_sha(row["evidence_hash"])
        ):
            _fail("WAITING_LEDGER_INVALID", f"{label} history is not a valid transition chain")
        previous_to = destination
        result.append(row)
    if not result or result[0]["from"] != "OBSERVED" or result[-1]["to"] != state:
        _fail("WAITING_LEDGER_INVALID", f"{label} history does not end at its state")
    expected_states = [
        "OBSERVED", "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED",
        "SHADOW_RUNNING", "SHADOW_PASS",
    ]
    if state == "WAITING_APPROVAL":
        expected_states.append("WAITING_APPROVAL")
    actual_states = [result[0]["from"], *(row["to"] for row in result)]
    if actual_states != expected_states:
        _fail("WAITING_LEDGER_INVALID", f"{label} history is not the complete canonical lineage")
    return result


def _validate_candidate_ledger(
    value: Any,
    candidate_id: str,
    expected_state: str,
    label: str,
) -> dict[str, Any]:
    ledger = _require_fields(value, CANDIDATE_LEDGER_FIELDS, label)
    if not (
        ledger["schema_version"] == AGENT_CANDIDATE_SCHEMA
        and ledger["target_agent"] == "paishu-ceo-agent"
        and ledger["candidate_id"] == candidate_id
        and isinstance(ledger["parent_run_id"], str)
        and bool(IDENTIFIER.fullmatch(ledger["parent_run_id"]))
        and ledger["state"] == expected_state
        and ledger["background_execution"] is False
        and ledger["sensitive_data_included"] is False
    ):
        _fail("WAITING_LEDGER_INVALID", f"{label} identity, state, or scope is invalid")

    signal = _require_fields(ledger["signal"], SIGNAL_FIELDS, f"{label} signal")
    occurrences = signal["occurrences"]
    runs = signal["independent_runs"]
    if not (
        isinstance(occurrences, int) and not isinstance(occurrences, bool) and occurrences >= 1
        and isinstance(runs, int) and not isinstance(runs, bool) and runs >= 1
        and isinstance(signal["explicit_owner_correction"], bool)
        and signal["measurable_value_or_failure"] is True
        and _is_sha(signal["source_ref_hash"])
    ):
        _fail("WAITING_LEDGER_INVALID", f"{label} signal is invalid")
    if signal["explicit_owner_correction"] is False and (occurrences < 3 or runs < 2):
        _fail("WAITING_LEDGER_INVALID", f"{label} signal does not meet qualification thresholds")

    proposal = _require_fields(ledger["proposal"], PROPOSAL_FIELDS, f"{label} proposal")
    product_targets = _validated_relative_list(
        proposal["relative_targets"], f"{label} proposal relative_targets",
    )
    integration_targets = _validated_relative_list(
        proposal["independent_integration_targets"],
        f"{label} proposal independent_integration_targets",
    )
    for path in product_targets:
        lowered = "/" + path.casefold()
        if any(pattern.casefold() in lowered for pattern in PROTECTED_TARGET_PATTERNS):
            _fail("WAITING_LEDGER_INVALID", f"{label} attempts to modify a protected surface")
    if not (
        proposal["owner"] == "rule-governor"
        and product_targets
        and integration_targets
        and all(path.startswith("tests/") for path in integration_targets)
        and not set(product_targets).intersection(integration_targets)
        and proposal["external_rule_governor_transaction"] is True
    ):
        _fail("WAITING_LEDGER_INVALID", f"{label} proposal owner or target scope is invalid")

    evaluation = _require_fields(
        ledger["evaluation"], EVALUATION_FIELDS, f"{label} evaluation",
    )
    if not all(_is_sha(evaluation[field]) for field in ("manifest_hash", "baseline_hash", "candidate_hash")):
        _fail("WAITING_LEDGER_INVALID", f"{label} evaluation hash is invalid")
    count_fields = ("held_out_cases", "negative_cases", "adversarial_cases")
    if not all(
        isinstance(evaluation[field], int)
        and not isinstance(evaluation[field], bool)
        for field in count_fields
    ):
        _fail("WAITING_LEDGER_INVALID", f"{label} evaluation case counts are invalid")
    scores = (
        evaluation["baseline_score"], evaluation["candidate_score"],
        evaluation["minimum_effect"],
    )
    if not (
        evaluation["frozen_before_staging"] is True
        and evaluation["manifest_unchanged"] is True
        and evaluation["same_configuration"] is True
        and evaluation["evaluator_owner"] == "rule-governor"
        and evaluation["held_out_cases"] >= 6
        and evaluation["negative_cases"] >= 3
        and evaluation["adversarial_cases"] >= 2
        and all(_finite_number(item) for item in scores)
        and scores[2] > 0
        and scores[1] - scores[0] > scores[2]
        and evaluation["protected_metric_regressed"] is False
        and evaluation["critical_failure_added"] is False
    ):
        _fail("WAITING_LEDGER_INVALID", f"{label} evaluation did not pass frozen gates")

    shadow = _require_fields(ledger["shadow"], SHADOW_FIELDS, f"{label} shadow")
    if shadow != {
        "status": "pass",
        "side_effect_attempted": False,
        "manifest_hash": evaluation["manifest_hash"],
    }:
        _fail("WAITING_LEDGER_INVALID", f"{label} shadow evidence is invalid")
    _validate_history(ledger["history"], expected_state, label)
    if expected_state == "SHADOW_PASS" and ledger["promotion"] != {}:
        _fail("WAITING_LEDGER_INVALID", "SHADOW_PASS source ledger contains promotion evidence")
    if expected_state == "WAITING_APPROVAL":
        _require_fields(
            ledger["promotion"], WAITING_LEDGER_PROMOTION_FIELDS,
            f"{label} promotion",
        )
    return ledger


def _manifest_target_rows(value: Any, label: str) -> list[dict[str, str]]:
    if not isinstance(value, list):
        _fail("WAITING_TARGETS_INVALID", f"{label} must be a list")
    rows: list[dict[str, str]] = []
    for index, raw in enumerate(value):
        row = _require_fields(raw, MANIFEST_TARGET_FIELDS, f"{label} {index}")
        relative = _safe_relative(row["relative_target"])
        if not _is_sha(row["post_sha256"]):
            _fail("WAITING_TARGETS_INVALID", f"{label} post hash is invalid")
        rows.append({"relative_target": relative, "post_sha256": row["post_sha256"]})
    relatives = [row["relative_target"] for row in rows]
    if relatives != sorted(relatives) or len(relatives) != len(set(relatives)):
        _fail("WAITING_TARGETS_INVALID", f"{label} must be unique and canonically ordered")
    return rows


def _artifact_payloads(
    artifacts: dict[str, Any], transaction_root: Path,
) -> tuple[dict[str, bytes], dict[str, Any]]:
    if not isinstance(artifacts, dict) or set(artifacts) != set(ARTIFACT_NAMES):
        _fail("ARTIFACT_SET_INVALID", "artifact names or order are invalid")
    raw_payloads: dict[str, bytes] = {}
    json_payloads: dict[str, Any] = {}
    seen: set[Path] = set()
    for name in ARTIFACT_NAMES:
        binding = _require_fields(artifacts[name], ARTIFACT_FIELDS, f"artifact {name}")
        path = _parse_bound_path(binding["realpath"], f"artifact {name}")
        _canonical_file(path, f"artifact {name}")
        if not _within(path, transaction_root) or path in seen:
            _fail("ARTIFACT_PATH_INVALID", "artifacts must be unique files inside the transaction root")
        if not _is_sha(binding["sha256"]):
            _fail("HASH_INVALID", f"artifact {name} hash is invalid")
        payload = _read_checked(path, f"artifact {name}")
        if _sha_bytes(payload) != binding["sha256"]:
            _fail("ARTIFACT_DRIFT", f"artifact {name} hash drift")
        raw_payloads[name] = payload
        json_payloads[name] = _strict_json(payload, f"artifact {name}")
        seen.add(path)
    return raw_payloads, json_payloads


def _validate_waiting_chain(
    context: ProjectContext,
    candidate_id: str,
    outer_artifacts: dict[str, Any],
    outer_payloads: dict[str, Any],
    targets: list[dict[str, Any]],
    validation_set_id: str,
    validation_set_sha256: str,
    promoter_binding: dict[str, str] | None = None,
) -> None:
    waiting = _require_fields(
        outer_payloads["waiting"], WAITING_BUNDLE_FIELDS, "Agent waiting bundle",
    )
    if waiting["schema_version"] != WAITING_BUNDLE_SCHEMA:
        _fail("WAITING_BUNDLE_SCHEMA_MISMATCH", "waiting artifact schema mismatch")
    transaction = _parse_bound_path(waiting["transaction_root_realpath"], "waiting transaction root")
    _canonical_directory(transaction, "waiting transaction root")
    if not (
        waiting["candidate_id"] == candidate_id
        and waiting["project_root_realpath"] == str(context.project_root)
        and transaction == context.evolution_root / candidate_id
        and transaction == Path(outer_artifacts["waiting"]["realpath"]).parent
        and waiting["portable_agent_root_realpath"] == str(context.portable_agent_root)
    ):
        _fail("WAITING_BUNDLE_ROOT_MISMATCH", "waiting bundle root binding mismatch")
    promoter = _require_fields(
        waiting["external_promoter"], {"realpath", "sha256"}, "external_promoter",
    )
    expected_promoter = promoter_binding or {
        "realpath": str(context.executor),
        "sha256": _sha_bytes(_read_checked(context.executor, "executor")),
    }
    executor_hash = expected_promoter["sha256"]
    if promoter != expected_promoter:
        _fail("WAITING_PROMOTER_MISMATCH", "waiting bundle external promoter mismatch")
    if not (
        waiting["portable_only"] is True
        and waiting["live_authorized"] is False
        and waiting["memory_authorized"] is False
        and waiting["current_authorized"] is False
        and waiting["cleanup_authorized"] is False
        and waiting["sensitive_data_included"] is False
        and waiting["raw_session_content_included"] is False
    ):
        _fail("WAITING_SCOPE_INVALID", "waiting bundle scope or privacy boundary is invalid")
    validation = _require_fields(
        waiting["validation_set"], {"id", "sha256"}, "waiting validation_set",
    )
    if validation != {"id": validation_set_id, "sha256": validation_set_sha256}:
        _fail("WAITING_VALIDATION_MISMATCH", "waiting validation set mismatch")

    waiting_targets = waiting["target_bindings"]
    if not isinstance(waiting_targets, list) or not waiting_targets:
        _fail("WAITING_TARGETS_INVALID", "waiting bundle target bindings are invalid")
    for index, row in enumerate(waiting_targets):
        _require_fields(row, WAITING_TARGET_FIELDS, f"waiting target binding {index}")
    expected_waiting_targets = [
        {field: row[field] for field in WAITING_TARGET_FIELDS} for row in targets
    ]
    if waiting_targets != expected_waiting_targets:
        _fail("WAITING_TARGETS_MISMATCH", "post-WAITING targets differ from the Agent waiting bundle")
    waiting_digest = _sha_bytes(_canonical_json(waiting_targets))
    if waiting["target_bindings_digest"] != waiting_digest:
        _fail("WAITING_TARGET_DIGEST_MISMATCH", "Agent waiting target digest mismatch")

    inner_artifacts = waiting["artifacts"]
    if not isinstance(inner_artifacts, dict) or set(inner_artifacts) != set(WAITING_ARTIFACT_NAMES):
        _fail("WAITING_ARTIFACT_SET_INVALID", "waiting bundle artifact set is invalid")
    inner_payloads: dict[str, Any] = {}
    inner_paths: set[Path] = set()
    for name in WAITING_ARTIFACT_NAMES:
        binding = _require_fields(inner_artifacts[name], ARTIFACT_FIELDS, f"waiting artifact {name}")
        path = _parse_bound_path(binding["realpath"], f"waiting artifact {name}")
        _canonical_file(path, f"waiting artifact {name}")
        if not _within(path, transaction) or path in inner_paths or not _is_sha(binding["sha256"]):
            _fail("WAITING_ARTIFACT_PATH_INVALID", "waiting artifacts must be unique transaction files")
        data = _read_checked(path, f"waiting artifact {name}")
        if _sha_bytes(data) != binding["sha256"]:
            _fail("WAITING_ARTIFACT_DRIFT", f"waiting artifact {name} drift")
        inner_payloads[name] = _strict_json(data, f"waiting artifact {name}")
        inner_paths.add(path)
    for inner_name, outer_name in {
        "promotion_plan": "plan",
        "candidate_manifest": "candidate",
        "evaluation_manifest": "evaluation",
    }.items():
        if inner_artifacts[inner_name] != outer_artifacts[outer_name]:
            _fail("WAITING_OUTER_ARTIFACT_MISMATCH", f"{inner_name} differs across the two phases")

    source_ledger = _validate_candidate_ledger(
        inner_payloads["source_ledger"], candidate_id, "SHADOW_PASS", "source ledger",
    )
    waiting_ledger = _validate_candidate_ledger(
        outer_payloads["waiting_ledger"], candidate_id, "WAITING_APPROVAL", "waiting ledger",
    )
    unchanged_ledger_fields = CANDIDATE_LEDGER_FIELDS - {"state", "promotion", "history"}
    if any(source_ledger[field] != waiting_ledger[field] for field in unchanged_ledger_fields):
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger drifted from its SHADOW_PASS source")
    if len(waiting_ledger["history"]) != len(source_ledger["history"]) + 1:
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger history is not one exact transition")
    if waiting_ledger["history"][:-1] != source_ledger["history"]:
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger history prefix drifted")
    final_history = waiting_ledger["history"][-1]
    if not (
        final_history["from"] == "SHADOW_PASS"
        and final_history["to"] == "WAITING_APPROVAL"
        and final_history["actor"] == "paishu-ceo-agent"
        and final_history["evidence_hash"] == outer_artifacts["waiting"]["sha256"]
    ):
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger final transition is invalid")

    evaluation_manifest = _require_fields(
        inner_payloads["evaluation_manifest"], EVALUATION_MANIFEST_FIELDS,
        "evaluation manifest",
    )
    if not (
        evaluation_manifest["schema_version"] == "paishu-ceo-agent/evolution-evaluation-manifest-v1"
        and evaluation_manifest["candidate_id"] == candidate_id
        and evaluation_manifest["evaluation_id"] == validation_set_id
        and evaluation_manifest["parent_run_id"] == source_ledger["parent_run_id"]
        and evaluation_manifest["review_round"] == "R4"
        and evaluation_manifest["mode"] == "EVOLVE_AGENT"
        and evaluation_manifest["frozen_before_staging"] is True
        and evaluation_manifest["evaluator_owner"] == "rule-governor"
        and evaluation_manifest["supersedes_validation_set_gap_round"] == "R3"
        and _is_sha(evaluation_manifest["rejection_record_sha256"])
        and evaluation_manifest["stop_condition"] == "WAITING_APPROVAL or BLOCKED"
        and evaluation_manifest["sensitive_data_included"] is False
        and evaluation_manifest["raw_session_content_included"] is False
        and all(evaluation_manifest[field] is False for field in (
            "candidate_may_apply", "candidate_may_edit_evaluator",
            "candidate_may_edit_protected_test", "candidate_may_mutate_portable",
            "candidate_may_mutate_live", "candidate_may_mutate_memory",
            "candidate_may_mutate_current", "candidate_may_mutate_catalog_or_handlers",
        ))
    ):
        _fail("WAITING_READINESS_INVALID", "evaluation manifest identity or frozen scope is invalid")
    rejection_relative = _safe_relative(evaluation_manifest["rejection_record"])
    rejection_path = _canonical_file(
        transaction / PurePosixPath(rejection_relative), "R3 rejection record",
    )
    if (
        not _within(rejection_path, transaction)
        or _sha_bytes(_read_checked(rejection_path, "R3 rejection record"))
        != evaluation_manifest["rejection_record_sha256"]
    ):
        _fail("WAITING_VALIDATION_MISMATCH", "R3 rejection record binding mismatch")

    baseline = _require_fields(
        evaluation_manifest["baseline"], EVALUATION_BASELINE_FIELDS,
        "evaluation baseline",
    )
    baseline_source_relative = _safe_relative(baseline["source"])
    baseline_report_relative = _safe_relative(baseline["report"])
    baseline_source = _canonical_directory(
        transaction / PurePosixPath(baseline_source_relative), "evaluation baseline source",
    )
    baseline_report = _canonical_file(
        transaction / PurePosixPath(baseline_report_relative), "evaluation baseline report",
    )
    if not _within(baseline_source, transaction) or not _within(baseline_report, transaction):
        _fail("WAITING_VALIDATION_MISMATCH", "evaluation baseline escapes transaction")
    if not all(_is_sha(baseline[field]) for field in (
        "report_sha256", "engine_sha256", "contract_sha256", "protected_test_sha256",
    )):
        _fail("WAITING_VALIDATION_MISMATCH", "evaluation baseline hash is invalid")
    if _sha_bytes(_read_checked(baseline_report, "evaluation baseline report")) != baseline["report_sha256"]:
        _fail("WAITING_VALIDATION_MISMATCH", "evaluation baseline report drift")
    if not (
        isinstance(baseline["passed"], int) and not isinstance(baseline["passed"], bool)
        and isinstance(baseline["total"], int) and not isinstance(baseline["total"], bool)
        and 0 <= baseline["passed"] <= baseline["total"]
        and baseline["total"] > 0
        and _finite_number(baseline["score"])
        and abs(baseline["score"] - baseline["passed"] / baseline["total"]) < 1e-12
    ):
        _fail("WAITING_VALIDATION_MISMATCH", "evaluation baseline score is invalid")

    interface = _require_fields(
        evaluation_manifest["interface_contract"], EVALUATION_INTERFACE_FIELDS,
        "evaluation interface contract",
    )
    if interface != {
        "agent_pre_waiting_schema": WAITING_BUNDLE_SCHEMA,
        "project_post_waiting_schema": BUNDLE_SCHEMA,
        "compatibility_alias_allowed": False,
        "validation_set_id_source": "evaluation_manifest.evaluation_id",
        "validation_set_sha256_source": "evaluation_manifest.frozen_cases.sha256",
        "external_promoter_project_relative_path": "scripts/apply_agent_evolution_promotion.py",
        "agent_validator_is_sufficient_authority": False,
        "platform_permission_is_separate": True,
    }:
        _fail("WAITING_VALIDATION_MISMATCH", "R4 two-phase interface contract mismatch")
    scoring = _require_fields(
        evaluation_manifest["scoring"], EVALUATION_SCORING_FIELDS,
        "evaluation scoring",
    )
    if not (
        _finite_number(scoring["required_candidate_score"])
        and _finite_number(scoring["minimum_effect"])
        and scoring["minimum_effect"] > 0
        and scoring["required_candidate_score"] - baseline["score"] > scoring["minimum_effect"]
        and scoring["critical_failure_added"] is False
        and scoring["protected_metric_regressed"] is False
        and source_ledger["evaluation"]["baseline_hash"] == baseline["report_sha256"]
        and source_ledger["evaluation"]["baseline_score"] == baseline["score"]
        and source_ledger["evaluation"]["candidate_score"] == scoring["required_candidate_score"]
        and source_ledger["evaluation"]["minimum_effect"] == scoring["minimum_effect"]
    ):
        _fail("WAITING_VALIDATION_MISMATCH", "R4 scoring chain mismatch")
    frozen_hashes: dict[str, str] = {}
    frozen_paths: set[Path] = set()
    for field, label in (("frozen_cases", "frozen cases"), ("frozen_evaluator", "frozen evaluator")):
        binding = _require_fields(evaluation_manifest[field], {"path", "sha256"}, label)
        relative = _safe_relative(binding["path"])
        path = _canonical_file(transaction / PurePosixPath(relative), label)
        if not _within(path, transaction) or path in frozen_paths or not _is_sha(binding["sha256"]):
            _fail("WAITING_VALIDATION_MISMATCH", f"{label} binding is invalid")
        if _sha_bytes(_read_checked(path, label)) != binding["sha256"]:
            _fail("WAITING_VALIDATION_MISMATCH", f"{label} raw hash drift")
        frozen_paths.add(path)
        frozen_hashes[field] = binding["sha256"]
    if frozen_hashes["frozen_cases"] != validation_set_sha256:
        _fail("WAITING_VALIDATION_MISMATCH", "validation_set sha does not match frozen cases")
    evaluation_hash = inner_artifacts["evaluation_manifest"]["sha256"]
    if source_ledger["evaluation"]["manifest_hash"] != evaluation_hash:
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "source ledger evaluation hash mismatch")
    product_targets = source_ledger["proposal"]["relative_targets"]
    integration_targets = source_ledger["proposal"]["independent_integration_targets"]
    if (
        evaluation_manifest["candidate_product_targets"] != product_targets
        or evaluation_manifest["independent_integration_targets"] != integration_targets
    ):
        _fail("WAITING_TARGETS_MISMATCH", "evaluation target set mismatch")

    manifest = _require_fields(
        inner_payloads["candidate_manifest"], CANDIDATE_MANIFEST_FIELDS,
        "candidate manifest",
    )
    candidate_root = _parse_bound_path(manifest["candidate_root_realpath"], "candidate staging root")
    integration_root = _parse_bound_path(manifest["integration_root_realpath"], "integration staging root")
    _canonical_directory(candidate_root, "candidate staging root")
    _canonical_directory(integration_root, "integration staging root")
    if (
        candidate_root != transaction / "staging/paishu-ceo-agent"
        or integration_root != transaction / "integration-staging/paishu-ceo-agent"
    ):
        _fail("SOURCE_ROOT_INVALID", "candidate manifest source roots are not the exact governed roots")
    proposal_rows = _manifest_target_rows(manifest["proposal_targets"], "manifest proposal targets")
    integration_rows = _manifest_target_rows(manifest["integration_targets"], "manifest integration targets")
    if [row["relative_target"] for row in proposal_rows] != product_targets:
        _fail("CANDIDATE_TARGET_BINDING_MISMATCH", "candidate manifest product targets mismatch")
    if [row["relative_target"] for row in integration_rows] != integration_targets:
        _fail("INTEGRATION_TARGET_BINDING_MISMATCH", "candidate manifest integration targets mismatch")
    expected_pairs = [("candidate", path) for path in product_targets] + [
        ("rule-governor-integration", path) for path in integration_targets
    ]
    actual_pairs = [(row["owner"], row["relative_target"]) for row in waiting_targets]
    if actual_pairs != expected_pairs:
        _fail("WAITING_TARGETS_MISMATCH", "target set or owner order differs from the source ledger")
    manifest_post = {
        ("candidate", row["relative_target"]): row["post_sha256"] for row in proposal_rows
    }
    manifest_post.update({
        ("rule-governor-integration", row["relative_target"]): row["post_sha256"]
        for row in integration_rows
    })
    for row in waiting_targets:
        root = candidate_root if row["owner"] == "candidate" else integration_root
        expected_source = root / PurePosixPath(row["relative_target"])
        if Path(row["candidate_source_realpath"]) != expected_source:
            _fail("SOURCE_ROOT_INVALID", "candidate source is not exact owner root plus relative_target")
        if manifest_post.get((row["owner"], row["relative_target"])) != row["post_sha256"]:
            _fail("CANDIDATE_TARGET_BINDING_MISMATCH", "candidate manifest post hash mismatch")
    data_paths = {
        Path(row["portable_realpath"]) for row in waiting_targets
    } | {
        Path(row["candidate_source_realpath"]) for row in waiting_targets
    }
    control_paths = {
        Path(binding["realpath"]) for binding in outer_artifacts.values()
    } | inner_paths | frozen_paths | {rejection_path, baseline_report}
    if data_paths.intersection(control_paths):
        _fail("CONTROL_TARGET_OVERLAP", "control or evidence file overlaps a source or Portable target")
    candidate_hash_rows = [
        {"owner": row["owner"], "relative_target": row["relative_target"], "post_sha256": row["post_sha256"]}
        for row in waiting_targets
    ]
    candidate_hash = _sha_bytes(_canonical_json(candidate_hash_rows))
    if not (
        manifest["schema_version"] == CANDIDATE_MANIFEST_SCHEMA
        and manifest["candidate_id"] == candidate_id
        and manifest["source_ledger_sha256"] == inner_artifacts["source_ledger"]["sha256"]
        and manifest["evaluation_manifest_sha256"] == evaluation_hash
        and manifest["candidate_hash"] == candidate_hash
        and manifest["target_bindings_digest"] == waiting_digest
        and manifest["sensitive_data_included"] is False
        and manifest["raw_session_content_included"] is False
        and source_ledger["evaluation"]["candidate_hash"] == candidate_hash
    ):
        _fail("CANDIDATE_TARGET_BINDING_MISMATCH", "candidate manifest digest chain mismatch")

    plan = _require_fields(inner_payloads["promotion_plan"], PROMOTION_PLAN_FIELDS, "promotion plan")
    if not (
        plan["schema_version"] == PROMOTION_PLAN_SCHEMA
        and plan["candidate_id"] == candidate_id
        and plan["source_ledger_sha256"] == inner_artifacts["source_ledger"]["sha256"]
        and plan["candidate_manifest_sha256"] == inner_artifacts["candidate_manifest"]["sha256"]
        and plan["evaluation_manifest_sha256"] == evaluation_hash
        and plan["candidate_hash"] == candidate_hash
        and plan["target_bindings_digest"] == waiting_digest
        and plan["target_bindings"] == waiting_targets
        and plan["action_class"] == "A3"
        and plan["portable_first"] is True
        and plan["external_promoter_required"] is True
        and plan["approval_granted"] is False
        and plan["mutation_authority"] is False
        and plan["live_sync_authorized"] is False
        and plan["memory_write_authorized"] is False
        and plan["current_rebuild_authorized"] is False
        and plan["cleanup_authorized"] is False
        and plan["compensation_scope"] == "exact-temporary-preimages-only"
        and plan["sensitive_data_included"] is False
        and plan["raw_session_content_included"] is False
    ):
        _fail("WAITING_READINESS_INVALID", "promotion plan binding or scope mismatch")

    packet = _require_fields(inner_payloads["waiting_packet"], WAITING_PACKET_FIELDS, "waiting packet")
    if not (
        packet["schema_version"] == WAITING_PACKET_SCHEMA
        and packet["candidate_id"] == candidate_id
        and packet["state"] == "WAITING_APPROVAL"
        and packet["source_ledger_sha256"] == inner_artifacts["source_ledger"]["sha256"]
        and packet["promotion_plan_sha256"] == inner_artifacts["promotion_plan"]["sha256"]
        and packet["candidate_manifest_sha256"] == inner_artifacts["candidate_manifest"]["sha256"]
        and packet["evaluation_manifest_sha256"] == evaluation_hash
        and packet["candidate_hash"] == candidate_hash
        and packet["target_bindings_digest"] == waiting_digest
        and packet["reviewer_required"] == "rule-governor"
        and packet["action_class"] == "A3"
        and packet["external_promoter_required"] is True
        and all(packet[field] is False for field in (
            "approval_granted", "mutation_authority", "self_promotion",
            "portable_mutated", "live_mutated", "memories_mutated",
            "current_mutated", "cleanup_authorized",
            "sensitive_data_included", "raw_session_content_included",
        ))
    ):
        _fail("WAITING_READINESS_INVALID", "waiting packet binding or scope mismatch")

    expected_promotion = {
        "bundle_schema": WAITING_BUNDLE_SCHEMA,
        "bundle_sha256": outer_artifacts["waiting"]["sha256"],
        "promotion_plan_sha256": inner_artifacts["promotion_plan"]["sha256"],
        "candidate_manifest_sha256": inner_artifacts["candidate_manifest"]["sha256"],
        "evaluation_manifest_sha256": evaluation_hash,
        "candidate_hash": candidate_hash,
        "target_bindings_digest": waiting_digest,
        "external_promoter_sha256": executor_hash,
        "approval_required": True,
        "approved": False,
        "mutation_authority": False,
        "external_promoter_required": True,
    }
    if waiting_ledger["promotion"] != expected_promotion:
        _fail("WAITING_LEDGER_BINDING_MISMATCH", "waiting ledger does not bind exact R4 readiness")


def _cross_validate_artifacts(
    context: ProjectContext,
    candidate_id: str,
    artifacts: dict[str, Any],
    payloads: dict[str, Any],
    targets: list[dict[str, Any]],
    validation_set_id: str,
    validation_set_sha256: str,
    promoter_binding: dict[str, str] | None = None,
) -> None:
    for name, value in payloads.items():
        if not isinstance(value, dict):
            _fail("ARTIFACT_CONTENT_INVALID", f"artifact {name} must contain a JSON object")
        if value.get("candidate_id") != candidate_id:
            _fail("ARTIFACT_CANDIDATE_MISMATCH", f"artifact {name} candidate_id mismatch")
    _validate_waiting_chain(
        context, candidate_id, artifacts, payloads, targets,
        validation_set_id, validation_set_sha256, promoter_binding,
    )


def load_bundle(
    bundle_path: Path,
    context: ProjectContext,
    *,
    target_expectation: str | None,
    historical_executor_realpath: str | None = None,
    historical_executor_sha256: str | None = None,
) -> tuple[dict[str, Any], bytes]:
    data = _read_checked(bundle_path, "promotion bundle")
    value = _require_fields(_strict_json(data, "promotion bundle"), BUNDLE_FIELDS, "promotion bundle")
    if value["schema_version"] != BUNDLE_SCHEMA:
        _fail("BUNDLE_SCHEMA_MISMATCH", "promotion bundle schema mismatch")
    candidate_id = value["candidate_id"]
    if not isinstance(candidate_id, str) or not IDENTIFIER.fullmatch(candidate_id):
        _fail("CANDIDATE_ID_INVALID", "candidate_id is invalid")
    transaction = _parse_bound_path(value["transaction_root"], "transaction root")
    _canonical_directory(transaction, "transaction root")
    if transaction != context.evolution_root / candidate_id:
        _fail("TRANSACTION_ROOT_MISMATCH", "transaction root is not the current candidate root")
    portable = _parse_bound_path(value["portable_agent_root"], "Portable Agent root")
    if portable != context.portable_agent_root:
        _fail("PORTABLE_ROOT_MISMATCH", "bundle does not bind the canonical Portable Agent root")
    if not _within(bundle_path, transaction):
        _fail("BUNDLE_LOCATION_INVALID", "bundle must be inside its transaction root")
    executor_path = (
        _parse_bound_path(historical_executor_realpath, "historical executor")
        if historical_executor_realpath is not None else context.executor
    )
    executor_hash = historical_executor_sha256 or _sha_bytes(_read_checked(context.executor, "executor"))
    if not _is_sha(executor_hash):
        _fail("EXECUTOR_HASH_MISMATCH", "historical executor hash is invalid")
    if value["executor_sha256"] != executor_hash:
        _fail("EXECUTOR_HASH_MISMATCH", "bundle executor hash mismatch")
    if not (
        value["portable_only"] is True and value["live"] is False
        and value["memory"] is False and value["current"] is False
    ):
        _fail("BUNDLE_SCOPE_INVALID", "bundle must be Portable-only and deny Live/Memory/Current")
    if not isinstance(value["validation_set_id"], str) or not IDENTIFIER.fullmatch(value["validation_set_id"]):
        _fail("VALIDATION_SET_INVALID", "validation_set_id is invalid")
    if not _is_sha(value["validation_set_sha256"]):
        _fail("VALIDATION_SET_INVALID", "validation_set_sha256 is invalid")

    targets = value["target_bindings"]
    if not isinstance(targets, list) or not targets:
        _fail("TARGET_SET_INVALID", "target_bindings must be a non-empty list")
    relative_order: list[str] = []
    target_paths: set[Path] = set()
    source_paths: set[Path] = set()
    owner_roots: dict[str, Path] = {}
    for index, raw in enumerate(targets):
        row = _require_fields(raw, TARGET_FIELDS, f"target binding {index}")
        if row["owner"] not in OWNERS:
            _fail("TARGET_OWNER_INVALID", "target binding owner is invalid")
        relative = _safe_relative(row["relative_target"])
        relative_order.append(relative)
        portable_path = _parse_bound_path(row["portable_realpath"], "Portable target")
        expected = context.portable_agent_root / PurePosixPath(relative)
        if portable_path != expected:
            _fail("TARGET_PATH_MISMATCH", "Portable target does not match relative_target")
        _canonical_file(portable_path, "Portable target")
        source = _parse_bound_path(row["candidate_source_realpath"], "candidate source")
        _canonical_file(source, "candidate source")
        if not _within(source, transaction):
            _fail("SOURCE_OUTSIDE_TRANSACTION", "candidate source must be inside the current transaction")
        folded = {part.casefold() for part in source.relative_to(transaction).parts}
        if folded & FORBIDDEN_SOURCE_PARTS or any(part.startswith("baseline-") for part in folded):
            _fail("SOURCE_AUTHORITY_FORBIDDEN", "baseline, Current, archive, or old staging cannot be a source authority")
        source_root = source
        for _part in PurePosixPath(relative).parts:
            source_root = source_root.parent
        if source != source_root / PurePosixPath(relative) or source_root.name != "paishu-ceo-agent":
            _fail("SOURCE_ROOT_INVALID", "candidate source must equal owner root plus relative_target")
        if row["owner"] == "candidate":
            if not source_root.parent.name.startswith("staging") or source_root.parent.name == "integration-staging":
                _fail("SOURCE_ROOT_INVALID", "candidate owner must use its current staging root")
        elif source_root.parent.name != "integration-staging":
            _fail("SOURCE_ROOT_INVALID", "Rule Governor integration must use integration-staging")
        previous_root = owner_roots.setdefault(row["owner"], source_root)
        if previous_root != source_root:
            _fail("SOURCE_ROOT_INVALID", "each owner must use one exact source root")
        if portable_path in target_paths or source in source_paths:
            _fail("TARGET_DUPLICATE", "target or candidate source binding is duplicated")
        target_paths.add(portable_path)
        source_paths.add(source)
        for field in ("pre_sha256", "post_sha256"):
            if not _is_sha(row[field]):
                _fail("HASH_INVALID", f"target {field} is invalid")
        for field in ("pre_size", "post_size"):
            if not isinstance(row[field], int) or isinstance(row[field], bool) or row[field] < 0:
                _fail("SIZE_INVALID", f"target {field} is invalid")
        for field in ("pre_mode", "post_mode"):
            if not isinstance(row[field], int) or isinstance(row[field], bool) or not 0 <= row[field] <= 0o777:
                _fail("MODE_INVALID", f"target {field} is invalid")
        source_state = _file_state(source, "candidate source")
        if source_state != (row["post_sha256"], row["post_size"], row["post_mode"]):
            _fail("SOURCE_DRIFT", f"candidate source drift for {relative}")
        if target_expectation == "pre":
            current = _file_state(portable_path, "Portable target")
            if current != (row["pre_sha256"], row["pre_size"], row["pre_mode"]):
                _fail("TARGET_PREHASH_DRIFT", f"Portable pre-state drift for {relative}")
    if relative_order != sorted(relative_order) or len(set(relative_order)) != len(relative_order):
        _fail("TARGET_ORDER_INVALID", "target bindings must be unique and lexicographically ordered")
    if set(owner_roots) != OWNERS or len(set(owner_roots.values())) != len(OWNERS):
        _fail("SOURCE_ROOT_INVALID", "both distinct owner source roots are required")
    expected_target_digest = _sha_bytes(_canonical_json(targets))
    if value["target_bindings_digest"] != expected_target_digest:
        _fail("TARGET_DIGEST_MISMATCH", "target_bindings_digest mismatch")

    _raw_artifacts, artifact_payloads = _artifact_payloads(value["artifacts"], transaction)
    artifact_paths = {Path(value["artifacts"][name]["realpath"]) for name in ARTIFACT_NAMES}
    if artifact_paths & (target_paths | source_paths):
        _fail("CONTROL_TARGET_OVERLAP", "artifacts, targets, and candidate sources must be distinct")
    _cross_validate_artifacts(
        context, candidate_id, value["artifacts"], artifact_payloads, targets,
        value["validation_set_id"], value["validation_set_sha256"],
        {"realpath": str(executor_path), "sha256": executor_hash},
    )

    without_hash = {key: item for key, item in value.items() if key != "bundle_sha256"}
    expected_bundle_hash = _sha_bytes(_canonical_json(without_hash))
    if value["bundle_sha256"] != expected_bundle_hash:
        _fail("BUNDLE_HASH_MISMATCH", "bundle self-hash mismatch")
    return value, data


def load_authorization(
    authorization_path: Path,
    bundle: dict[str, Any],
) -> tuple[dict[str, Any], bytes]:
    data = _read_checked(authorization_path, "authorization", private=True)
    value = _require_fields(
        _strict_json(data, "authorization"), AUTHORIZATION_FIELDS, "authorization",
    )
    if value["schema_version"] != AUTHORIZATION_SCHEMA:
        _fail("AUTHORIZATION_SCHEMA_MISMATCH", "authorization schema mismatch")
    exact = (
        value["approved"] is True
        and value["action_class"] == "A3"
        and value["candidate_id"] == bundle["candidate_id"]
        and value["bundle_sha256"] == bundle["bundle_sha256"]
        and value["executor_sha256"] == bundle["executor_sha256"]
        and value["target_bindings_digest"] == bundle["target_bindings_digest"]
        and value["portable_only"] is True
        and value["live"] is False
        and value["memory"] is False
        and value["current"] is False
        and value["cleanup"] is False
        and value["approval_is_identity_authentication"] is False
        and value["platform_permission_granted_by_approval"] is False
    )
    if not exact:
        _fail("AUTHORIZATION_BINDING_MISMATCH", "authorization is not the exact Portable-only A3 grant")
    transaction = Path(bundle["transaction_root"])
    if not _within(authorization_path, transaction):
        _fail("AUTHORIZATION_LOCATION_INVALID", "authorization must be inside the transaction root")
    return value, data


@contextlib.contextmanager
def _global_lock(context: ProjectContext) -> Iterator[Callable[[], None]]:
    path = context.lock_path
    _canonical_output(path, "global promotion lock", may_exist=True)
    common = os.O_RDWR | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    created = False
    try:
        descriptor = os.open(path, common | os.O_CREAT | os.O_EXCL, 0o600)
        created = True
    except FileExistsError:
        before = os.lstat(path)
        if (
            stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode)
            or stat.S_IMODE(before.st_mode) != 0o600 or before.st_nlink != 1
        ):
            _fail("LOCK_IDENTITY_INVALID", "existing promotion lock identity is invalid")
        try:
            descriptor = os.open(path, common)
        except OSError as exc:
            raise PromotionError("LOCK_OPEN_FAILED", "cannot safely open global promotion lock") from exc
    except OSError as exc:
        raise PromotionError("LOCK_OPEN_FAILED", "cannot safely open global promotion lock") from exc
    try:
        if created:
            os.fchmod(descriptor, 0o600)
        info = os.fstat(descriptor)
        current = os.lstat(path)
        if (
            not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600
            or info.st_nlink != 1 or not _same_identity(info, current)
        ):
            _fail("LOCK_IDENTITY_INVALID", "global promotion lock identity changed during open")
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise PromotionError("PROMOTION_BUSY", "another promotion holds the global lock") from exc
        locked_identity = os.fstat(descriptor)

        def assert_current() -> None:
            try:
                named = os.lstat(path)
            except OSError as exc:
                raise PromotionError("LOCK_IDENTITY_DRIFT", "global promotion lock disappeared") from exc
            opened = os.fstat(descriptor)
            if (
                opened.st_nlink != 1 or named.st_nlink != 1
                or not _same_identity(locked_identity, opened)
                or not _same_identity(opened, named)
            ):
                _fail("LOCK_IDENTITY_DRIFT", "global promotion lock was replaced while held")

        assert_current()
        yield assert_current
    finally:
        with contextlib.suppress(OSError):
            fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


def _fsync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_bytes_new(path: Path, payload: bytes, *, mode: int = 0o600) -> None:
    _canonical_output(path, "new private output", may_exist=False)
    flags = os.O_RDWR | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags, 0o600)
    opened = os.fstat(descriptor)
    completed: os.stat_result | None = None
    try:
        os.fchmod(descriptor, mode)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
        os.lseek(descriptor, 0, os.SEEK_SET)
        if _read_all(descriptor) != payload:
            _fail("NEW_OUTPUT_DRIFT", "new private output changed while written")
        completed = os.fstat(descriptor)
        named = os.lstat(path)
        if (
            completed.st_nlink != 1
            or not _same_inode(opened, completed)
            or not _same_identity(completed, named)
            or stat.S_IMODE(completed.st_mode) != mode
        ):
            _fail("NEW_OUTPUT_IDENTITY_DRIFT", "new private output identity changed while written")
    except BaseException:
        try:
            current = os.fstat(descriptor)
            named = os.lstat(path)
            os.lseek(descriptor, 0, os.SEEK_SET)
            current_payload = _read_all(descriptor)
            if (
                current.st_nlink == 1
                and _same_inode(opened, current)
                and _same_identity(current, named)
                and stat.S_IMODE(current.st_mode) == mode
                and current_payload == payload[:len(current_payload)]
            ):
                os.unlink(path)
        except BaseException:
            pass
        raise
    finally:
        os.close(descriptor)
    try:
        _fsync_directory(path.parent)
    except BaseException:
        try:
            current_payload, current = _read_checked_state(path, "new private output")
            if (
                completed is not None
                and current.st_nlink == 1
                and stat.S_IMODE(current.st_mode) == mode
                and _same_identity(completed, current)
                and current_payload == payload
            ):
                os.unlink(path)
        except BaseException:
            pass
        with contextlib.suppress(BaseException):
            _fsync_directory(path.parent)
        raise


def _write_bytes_new_atomic(
    path: Path, payload: bytes, *, mode: int = 0o600,
) -> os.stat_result:
    """Publish a fully written private inode at a previously absent path.

    The temporary inode is created in the destination directory, written and
    fsynced before a hard link publishes the final name.  ``os.link`` gives us
    new-only publication without the check-then-replace window of ``rename``.
    If publication durability fails, cleanup removes only the exact inode and
    bytes created by this invocation; a swapped or modified file is preserved.
    """
    _canonical_output(path, "new private output", may_exist=False)
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    opened = os.fstat(descriptor)
    published: os.stat_result | None = None
    try:
        os.fchmod(descriptor, mode)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
        os.lseek(descriptor, 0, os.SEEK_SET)
        if _read_all(descriptor) != payload:
            _fail("ATOMIC_TEMP_DRIFT", "atomic publication temp changed while written")
        frozen = os.fstat(descriptor)
        named_temp = os.lstat(temporary)
        if (
            frozen.st_nlink != 1
            or not _same_inode(opened, frozen)
            or not _same_identity(frozen, named_temp)
            or stat.S_IMODE(frozen.st_mode) != mode
        ):
            _fail("ATOMIC_TEMP_IDENTITY_DRIFT", "atomic publication temp identity changed")
        try:
            os.link(temporary, path, follow_symlinks=False)
        except FileExistsError as exc:
            raise PromotionError("OUTPUT_EXISTS", "new private output already exists") from exc
        linked = os.lstat(path)
        current_temp = os.lstat(temporary)
        current_fd = os.fstat(descriptor)
        if not (
            current_fd.st_nlink == linked.st_nlink == current_temp.st_nlink == 2
            and _same_identity(current_fd, linked)
            and _same_identity(current_fd, current_temp)
            and _same_inode(opened, current_fd)
        ):
            _fail("ATOMIC_LINK_IDENTITY_DRIFT", "atomic publication linked an unbound inode")
        published = linked
        # macOS/Python exposes no inode-conditional unlink.  Rechecking the
        # bound name immediately before unlink minimizes, but cannot eliminate,
        # a hostile same-user replacement race; a drift is preserved on doubt.
        if not _same_identity(os.fstat(descriptor), os.lstat(temporary)):
            _fail("ATOMIC_TEMP_IDENTITY_DRIFT", "atomic publication temp changed before unlink")
        os.unlink(temporary)
        final_fd = os.fstat(descriptor)
        final_name = os.lstat(path)
        os.lseek(descriptor, 0, os.SEEK_SET)
        if not (
            final_fd.st_nlink == final_name.st_nlink == 1
            and _same_identity(final_fd, final_name)
            and _same_inode(opened, final_fd)
            and stat.S_IMODE(final_fd.st_mode) == mode
            and _read_all(descriptor) == payload
        ):
            _fail("ATOMIC_FINAL_IDENTITY_DRIFT", "atomic publication final identity changed")
        published = final_name
        _fsync_directory(path.parent)
        return published
    except BaseException:
        if published is not None:
            try:
                current_temp = os.lstat(temporary)
                current_name = os.lstat(path)
                current_fd = os.fstat(descriptor)
                os.lseek(descriptor, 0, os.SEEK_SET)
                current_data = _read_all(descriptor)
                if (
                    current_fd.st_nlink == current_temp.st_nlink == current_name.st_nlink == 2
                    and _same_inode(opened, current_fd)
                    and _same_identity(current_fd, current_temp)
                    and _same_identity(current_fd, current_name)
                    and stat.S_IMODE(current_fd.st_mode) == mode
                    and current_data == payload
                    and _same_identity(os.fstat(descriptor), os.lstat(temporary))
                    and _same_identity(os.fstat(descriptor), os.lstat(path))
                ):
                    # Collapse only the exact two-link alias set established
                    # above.  The final name is then eligible for the separate
                    # descriptor-backed cleanup below.
                    os.unlink(temporary)
            except BaseException:
                pass
        try:
            current_temp = os.lstat(temporary)
            current_fd = os.fstat(descriptor)
            os.lseek(descriptor, 0, os.SEEK_SET)
            current_data = _read_all(descriptor)
            if (
                current_fd.st_nlink == current_temp.st_nlink == 1
                and _same_inode(opened, current_fd)
                and _same_identity(current_fd, current_temp)
                and stat.S_IMODE(current_fd.st_mode) == mode
                and current_data == payload[:len(current_data)]
            ):
                os.unlink(temporary)
        except BaseException:
            pass
        if published is not None:
            try:
                current_data, current = _read_checked_state(
                    path, "published private output", private=mode == 0o600,
                )
                descriptor_state = os.fstat(descriptor)
                os.lseek(descriptor, 0, os.SEEK_SET)
                descriptor_data = _read_all(descriptor)
                if (
                    current.st_nlink == 1
                    and stat.S_IMODE(current.st_mode) == mode
                    and _same_inode(opened, descriptor_state)
                    and _same_identity(descriptor_state, current)
                    and descriptor_data == payload
                    and current_data == payload
                ):
                    path.unlink()
                    _fsync_directory(path.parent)
            except BaseException:
                pass
        raise
    finally:
        try:
            current_fd = os.fstat(descriptor)
            current_temp = os.lstat(temporary)
            os.lseek(descriptor, 0, os.SEEK_SET)
            current_data = _read_all(descriptor)
            if (
                current_fd.st_nlink == current_temp.st_nlink == 1
                and _same_inode(opened, current_fd)
                and _same_identity(current_fd, current_temp)
                and stat.S_IMODE(current_fd.st_mode) == mode
                and current_data == payload[:len(current_data)]
            ):
                os.unlink(temporary)
        except BaseException:
            pass
        if descriptor >= 0:
            os.close(descriptor)


def _write_json_new(path: Path, value: Any) -> None:
    _write_bytes_new(path, _canonical_json(value) + b"\n")


def _seal_receipt(value: Any) -> None:
    if isinstance(value, dict) and value.get("schema_version") in {
        RECEIPT_SCHEMA, FINALIZATION_RECEIPT_SCHEMA,
    }:
        body = {key: item for key, item in value.items() if key != "receipt_body_sha256"}
        value["receipt_body_sha256"] = _sha_bytes(_canonical_json(body))


def _write_json_new_atomic(path: Path, value: Any) -> None:
    """Atomically publish a new mode-0600 JSON control file.

    A fully written and fsynced temporary inode is hard-linked into place, so
    a crash cannot expose a partially written PREPARED receipt and an existing
    receipt can never be overwritten by a competing creator.
    """
    _seal_receipt(value)
    payload = _canonical_json(value) + b"\n"
    _write_bytes_new_atomic(path, payload)


def _write_json_replace(path: Path, value: Any) -> None:
    _canonical_output(path, "private receipt", may_exist=True)
    _seal_receipt(value)
    payload = _canonical_json(value) + b"\n"
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, 0o600)
        offset = 0
        while offset < len(payload):
            offset += os.write(descriptor, payload[offset:])
        os.fsync(descriptor)
        os.close(descriptor)
        descriptor = -1
        os.replace(temporary, path)
        os.chmod(path, 0o600, follow_symlinks=False)
        _fsync_directory(path.parent)
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)


def _work_paths(receipt: Path, bundle: dict[str, Any]) -> tuple[Path, Path]:
    suffix = bundle["bundle_sha256"].removeprefix("sha256:")[:16]
    work = receipt.parent / f".{receipt.name}.work-{suffix}"
    return work, work / "PREPARED-MANIFEST.json"


def _discard_orphaned_prepared_controls(
    work: Path,
    bundle: dict[str, Any],
    authorization_data: bytes,
) -> None:
    """Remove only deterministic controls left before receipt publication.

    No Portable target can be changed before PREPARED is published.  Therefore
    any non-pre target blocks this recovery, as does any unexpected control
    entry, symlink, hardlink, or permission drift.
    """
    for row in bundle["target_bindings"]:
        if not _target_matches(row, "pre"):
            _fail("ORPHAN_RECOVERY_BLOCKED", "orphan controls coexist with a non-pre Portable target")
    suffix = bundle["bundle_sha256"][7:23]
    temp_paths = [
        Path(row["portable_realpath"]).parent / f".paishu-promote-{suffix}-{index:04d}.tmp"
        for index, row in enumerate(bundle["target_bindings"])
    ]
    bound_temp_paths: list[Path] = []
    for index, path in enumerate(temp_paths):
        if not path.exists() and not path.is_symlink():
            continue
        _canonical_file(path, "orphan candidate temp", private=True)
        payload, info = _read_checked_state(path, "orphan candidate temp", private=True)
        row = bundle["target_bindings"][index]
        if (
            info.st_nlink != 1
            or (_sha_bytes(payload), len(payload)) != (row["post_sha256"], row["post_size"])
        ):
            _fail("ORPHAN_RECOVERY_BLOCKED", "orphan candidate temp is not exact bound content")
        bound_temp_paths.append(path)

    work_children: list[Path] = []
    expected_names = {
        *(f"preimage-{index:04d}.bin" for index in range(len(bundle["target_bindings"]))),
        "PREPARED-MANIFEST.json",
    }
    if work.exists() or work.is_symlink():
        _canonical_directory(work, "orphan prepared workspace")
        if stat.S_IMODE(os.lstat(work).st_mode) != 0o700:
            _fail("ORPHAN_RECOVERY_BLOCKED", "orphan prepared workspace mode is not 0700")
        work_children = list(work.iterdir())
        if any(child.name not in expected_names for child in work_children):
            _fail("ORPHAN_RECOVERY_BLOCKED", "orphan prepared workspace contains an unexpected entry")
        for child in work_children:
            _canonical_file(child, "orphan prepared control", private=True)
            payload, info = _read_checked_state(child, "orphan prepared control", private=True)
            if info.st_nlink != 1:
                _fail("ORPHAN_RECOVERY_BLOCKED", "orphan prepared control has multiple links")
            if child.name.startswith("preimage-"):
                try:
                    index = int(child.name.removeprefix("preimage-").removesuffix(".bin"))
                    row = bundle["target_bindings"][index]
                except (ValueError, IndexError):
                    _fail("ORPHAN_RECOVERY_BLOCKED", "orphan preimage index is invalid")
                if (_sha_bytes(payload), len(payload)) != (row["pre_sha256"], row["pre_size"]):
                    _fail("ORPHAN_RECOVERY_BLOCKED", "orphan preimage is not exact bound content")
            else:
                expected_manifest = {
                    "schema_version": PREPARED_MANIFEST_SCHEMA,
                    "candidate_id": bundle["candidate_id"],
                    "bundle_sha256": bundle["bundle_sha256"],
                    "authorization_sha256": _sha_bytes(authorization_data),
                    "executor_sha256": bundle["executor_sha256"],
                    "target_bindings_digest": bundle["target_bindings_digest"],
                    "targets": [
                        {
                            "relative_target": row["relative_target"],
                            "portable_realpath": row["portable_realpath"],
                            "temp_realpath": str(temp_paths[index]),
                            "temp_sha256": row["post_sha256"],
                            "preimage_realpath": str(work / f"preimage-{index:04d}.bin"),
                            "preimage_sha256": row["pre_sha256"],
                        }
                        for index, row in enumerate(bundle["target_bindings"])
                    ],
                }
                if _strict_json(payload, "orphan prepared manifest") != expected_manifest:
                    _fail("ORPHAN_RECOVERY_BLOCKED", "orphan prepared manifest binding mismatch")

    # Delete only after every discovered deterministic control passed the full
    # namespace, identity, mode, and content preflight.
    for path in bound_temp_paths:
        path.unlink()
    for parent in {path.parent for path in bound_temp_paths}:
        _fsync_directory(parent)
    for child in work_children:
        child.unlink()
    if work_children or work.exists():
        _fsync_directory(work)
        work.rmdir()
        _fsync_directory(work.parent)


def _prepare(
    context: ProjectContext,
    bundle_path: Path,
    bundle: dict[str, Any],
    authorization_path: Path,
    authorization_data: bytes,
    receipt_path: Path,
) -> dict[str, Any]:
    transaction = Path(bundle["transaction_root"])
    if not _within(receipt_path, transaction):
        _fail("RECEIPT_LOCATION_INVALID", "receipt must be inside the transaction root")
    _canonical_output(receipt_path, "receipt", may_exist=False)
    work, manifest_path = _work_paths(receipt_path, bundle)
    _discard_orphaned_prepared_controls(work, bundle, authorization_data)
    os.mkdir(work, 0o700)
    os.chmod(work, 0o700)
    _fsync_directory(work.parent)

    receipt_targets: list[dict[str, Any]] = []
    try:
        for index, row in enumerate(bundle["target_bindings"]):
            target = Path(row["portable_realpath"])
            source = Path(row["candidate_source_realpath"])
            preimage = work / f"preimage-{index:04d}.bin"
            temp = target.parent / f".paishu-promote-{bundle['bundle_sha256'][7:23]}-{index:04d}.tmp"
            if temp.exists() or temp.is_symlink():
                _fail("TEMP_EXISTS", "candidate temp path already exists")
            pre_payload, pre_info = _read_checked_state(target, "Portable target preimage source")
            source_payload, source_info = _read_checked_state(source, "candidate source")
            if (_sha_bytes(pre_payload), len(pre_payload), stat.S_IMODE(pre_info.st_mode)) != (
                row["pre_sha256"], row["pre_size"], row["pre_mode"],
            ):
                _fail("TARGET_PREHASH_DRIFT", f"Portable pre-state drift for {row['relative_target']}")
            if (_sha_bytes(source_payload), len(source_payload), stat.S_IMODE(source_info.st_mode)) != (
                row["post_sha256"], row["post_size"], row["post_mode"],
            ):
                _fail("SOURCE_DRIFT", f"candidate source drift for {row['relative_target']}")
            _write_bytes_new(preimage, pre_payload)
            _write_bytes_new(temp, source_payload)
            receipt_targets.append({
                **row,
                "temp_realpath": str(temp),
                "preimage_realpath": str(preimage),
                "phase": "PENDING",
            })

        manifest = {
            "schema_version": PREPARED_MANIFEST_SCHEMA,
            "candidate_id": bundle["candidate_id"],
            "bundle_sha256": bundle["bundle_sha256"],
            "authorization_sha256": _sha_bytes(authorization_data),
            "executor_sha256": bundle["executor_sha256"],
            "target_bindings_digest": bundle["target_bindings_digest"],
            "targets": [
                {
                    "relative_target": row["relative_target"],
                    "portable_realpath": row["portable_realpath"],
                    "temp_realpath": row["temp_realpath"],
                    "temp_sha256": row["post_sha256"],
                    "preimage_realpath": row["preimage_realpath"],
                    "preimage_sha256": row["pre_sha256"],
                }
                for row in receipt_targets
            ],
        }
        _write_json_new(manifest_path, manifest)
        manifest_sha = _sha_bytes(_read_checked(manifest_path, "prepared manifest", private=True))
        now = _utc_now()
        receipt = {
            "schema_version": RECEIPT_SCHEMA,
            "candidate_id": bundle["candidate_id"],
            "state": "PREPARED",
            "bundle_realpath": str(bundle_path),
            "bundle_sha256": bundle["bundle_sha256"],
            "authorization_realpath": str(authorization_path),
            "authorization_sha256": _sha_bytes(authorization_data),
            "executor_sha256": bundle["executor_sha256"],
            "target_bindings_digest": bundle["target_bindings_digest"],
            "transaction_root": bundle["transaction_root"],
            "portable_agent_root": bundle["portable_agent_root"],
            "validation_set_id": bundle["validation_set_id"],
            "validation_set_sha256": bundle["validation_set_sha256"],
            "prepared_manifest_realpath": str(manifest_path),
            "prepared_manifest_sha256": manifest_sha,
            "targets": receipt_targets,
            "completed_target_count": 0,
            "created_at": now,
            "updated_at": now,
            "failure": None,
            "portable_only": True,
            "live_mutated": False,
            "memory_mutated": False,
            "current_mutated": False,
            "cleanup_mutated": False,
            "authorization_is_identity_authentication": False,
            "platform_permission_independent": True,
            "final_boundary": "PORTABLE_VERIFIED_AWAITING_A4",
            "receipt_body_sha256": "",
        }
        # Close the preparation race before the PREPARED receipt becomes durable.
        for row in receipt_targets:
            if _file_state(Path(row["portable_realpath"]), "Portable target") != (
                row["pre_sha256"], row["pre_size"], row["pre_mode"],
            ):
                _fail("TARGET_PREHASH_DRIFT", "target changed during preparation")
            if _file_state(Path(row["temp_realpath"]), "candidate temp")[:2] != (
                row["post_sha256"], row["post_size"],
            ):
                _fail("TEMP_DRIFT", "candidate temp changed during preparation")
            if stat.S_IMODE(os.lstat(row["temp_realpath"]).st_mode) != 0o600:
                _fail("TEMP_MODE_INVALID", "candidate temp must remain mode 0600")
            if _file_state(Path(row["preimage_realpath"]), "preimage")[:2] != (
                row["pre_sha256"], row["pre_size"],
            ):
                _fail("PREIMAGE_DRIFT", "preimage changed during preparation")
            if stat.S_IMODE(os.lstat(row["preimage_realpath"]).st_mode) != 0o600:
                _fail("PREIMAGE_MODE_INVALID", "preimage must remain mode 0600")
        # Revalidate every bound artifact, source, target, authorization, and
        # the executor itself at the final zero-Portable-write boundary.  The
        # PREPARED receipt freezes that successful second pass for recovery.
        fresh_bundle, _fresh_bundle_data = load_bundle(
            bundle_path, context, target_expectation="pre",
        )
        if fresh_bundle != bundle:
            _fail("BUNDLE_DRIFT", "bundle changed during preparation")
        _fresh_authorization, fresh_authorization_data = load_authorization(
            authorization_path, fresh_bundle,
        )
        if fresh_authorization_data != authorization_data:
            _fail("AUTHORIZATION_DRIFT", "authorization changed during preparation")
        _write_json_new_atomic(receipt_path, receipt)
        return receipt
    except BaseException:
        # No Portable target has been written at this point.  Best-effort
        # removal uses the same all-or-nothing proof as orphan recovery.  Any
        # unbound drift is left in place for explicit review, never unlinked.
        if not receipt_path.exists():
            with contextlib.suppress(BaseException):
                _discard_orphaned_prepared_controls(work, bundle, authorization_data)
        raise


def _validate_receipt_shape(value: Any) -> dict[str, Any]:
    receipt = _require_fields(value, RECEIPT_FIELDS, "receipt")
    if receipt["schema_version"] != RECEIPT_SCHEMA or receipt["state"] not in ACTIVE_STATES | TERMINAL_STATES:
        _fail("RECEIPT_SCHEMA_INVALID", "receipt schema or state is invalid")
    body = {key: item for key, item in receipt.items() if key != "receipt_body_sha256"}
    if not _is_sha(receipt["receipt_body_sha256"]) or receipt["receipt_body_sha256"] != _sha_bytes(_canonical_json(body)):
        _fail("RECEIPT_HASH_MISMATCH", "receipt body hash mismatch")
    targets = receipt["targets"]
    if not isinstance(targets, list) or not targets:
        _fail("RECEIPT_TARGETS_INVALID", "receipt targets are invalid")
    for row in targets:
        _require_fields(row, RECEIPT_TARGET_FIELDS, "receipt target")
        if row["phase"] not in TARGET_PHASES:
            _fail("RECEIPT_TARGETS_INVALID", "receipt target phase is invalid")
    if not isinstance(receipt["completed_target_count"], int) or isinstance(receipt["completed_target_count"], bool):
        _fail("RECEIPT_COUNT_INVALID", "completed_target_count is invalid")
    if not 0 <= receipt["completed_target_count"] <= len(targets):
        _fail("RECEIPT_COUNT_INVALID", "completed_target_count is out of range")
    if receipt["completed_target_count"] != sum(row["phase"] == "APPLIED" for row in targets):
        _fail("RECEIPT_COUNT_INVALID", "completed_target_count is stale")
    if not isinstance(receipt["created_at"], str) or not isinstance(receipt["updated_at"], str):
        _fail("RECEIPT_TIME_INVALID", "receipt timestamps are invalid")
    failure = receipt["failure"]
    if failure is not None and (
        not isinstance(failure, dict)
        or set(failure) != {"error_class", "error_code"}
        or not all(isinstance(item, str) and item for item in failure.values())
    ):
        _fail("RECEIPT_FAILURE_INVALID", "receipt failure summary is invalid")
    if receipt["state"] == "PORTABLE_VERIFIED_AWAITING_A4":
        if receipt["completed_target_count"] != len(targets) or any(row["phase"] != "APPLIED" for row in targets):
            _fail("RECEIPT_STATE_INVALID", "successful receipt is incomplete")
        if failure is not None:
            _fail("RECEIPT_STATE_INVALID", "successful receipt cannot contain a failure")
    if receipt["state"] == "COMPENSATED" and any(row["phase"] != "COMPENSATED" for row in targets):
        _fail("RECEIPT_STATE_INVALID", "compensated receipt target phases are inconsistent")
    if receipt["state"] == "COMPENSATION_BLOCKED" and not any(
        row["phase"] == "COMPENSATION_BLOCKED" for row in targets
    ):
        _fail("RECEIPT_STATE_INVALID", "blocked receipt does not identify a blocked target")
    return receipt


def load_receipt(path: Path) -> tuple[dict[str, Any], bytes]:
    data = _read_checked(path, "receipt", private=True)
    return _validate_receipt_shape(_strict_json(data, "receipt")), data


def _bind_receipt(
    receipt: dict[str, Any],
    receipt_path: Path,
    bundle: dict[str, Any],
    authorization_path: Path,
    authorization_data: bytes,
) -> None:
    if not _within(receipt_path, Path(bundle["transaction_root"])):
        _fail("RECEIPT_LOCATION_INVALID", "receipt must remain inside the transaction root")
    exact = (
        receipt["candidate_id"] == bundle["candidate_id"]
        and receipt["bundle_realpath"] == str(Path(receipt["bundle_realpath"]))
        and receipt["bundle_sha256"] == bundle["bundle_sha256"]
        and receipt["authorization_realpath"] == str(authorization_path)
        and receipt["authorization_sha256"] == _sha_bytes(authorization_data)
        and receipt["executor_sha256"] == bundle["executor_sha256"]
        and receipt["target_bindings_digest"] == bundle["target_bindings_digest"]
        and receipt["transaction_root"] == bundle["transaction_root"]
        and receipt["portable_agent_root"] == bundle["portable_agent_root"]
        and receipt["validation_set_id"] == bundle["validation_set_id"]
        and receipt["validation_set_sha256"] == bundle["validation_set_sha256"]
        and receipt["portable_only"] is True
        and receipt["live_mutated"] is False
        and receipt["memory_mutated"] is False
        and receipt["current_mutated"] is False
        and receipt["cleanup_mutated"] is False
        and receipt["authorization_is_identity_authentication"] is False
        and receipt["platform_permission_independent"] is True
        and receipt["final_boundary"] == "PORTABLE_VERIFIED_AWAITING_A4"
    )
    if not exact:
        _fail("RECEIPT_BINDING_MISMATCH", "receipt binding mismatch")
    if receipt["bundle_realpath"] != str(Path(bundle["transaction_root"]) / Path(receipt["bundle_realpath"]).name):
        _fail("RECEIPT_BINDING_MISMATCH", "receipt bundle path is not transaction-local")
    if len(receipt["targets"]) != len(bundle["target_bindings"]):
        _fail("RECEIPT_TARGETS_INVALID", "receipt target count mismatch")
    for recorded, bound in zip(receipt["targets"], bundle["target_bindings"], strict=True):
        for field in TARGET_FIELDS:
            if recorded[field] != bound[field]:
                _fail("RECEIPT_TARGETS_INVALID", f"receipt target field mismatch: {field}")
        temp = _parse_bound_path(recorded["temp_realpath"], "candidate temp")
        preimage = _parse_bound_path(recorded["preimage_realpath"], "preimage")
        if temp.parent != Path(recorded["portable_realpath"]).parent:
            _fail("RECEIPT_TARGETS_INVALID", "candidate temp parent mismatch")
        work, manifest = _work_paths(receipt_path, bundle)
        if preimage.parent != work or Path(receipt["prepared_manifest_realpath"]) != manifest:
            _fail("RECEIPT_TARGETS_INVALID", "preimage or manifest path mismatch")
    manifest_path = _canonical_file(Path(receipt["prepared_manifest_realpath"]), "prepared manifest", private=True)
    manifest_data = _read_checked(manifest_path, "prepared manifest", private=True)
    if _sha_bytes(manifest_data) != receipt["prepared_manifest_sha256"]:
        _fail("PREPARED_MANIFEST_DRIFT", "prepared manifest hash drift")
    manifest = _strict_json(manifest_data, "prepared manifest")
    expected_manifest = {
        "schema_version": PREPARED_MANIFEST_SCHEMA,
        "candidate_id": bundle["candidate_id"],
        "bundle_sha256": bundle["bundle_sha256"],
        "authorization_sha256": _sha_bytes(authorization_data),
        "executor_sha256": bundle["executor_sha256"],
        "target_bindings_digest": bundle["target_bindings_digest"],
        "targets": [
            {
                "relative_target": row["relative_target"],
                "portable_realpath": row["portable_realpath"],
                "temp_realpath": row["temp_realpath"],
                "temp_sha256": row["post_sha256"],
                "preimage_realpath": row["preimage_realpath"],
                "preimage_sha256": row["pre_sha256"],
            }
            for row in receipt["targets"]
        ],
    }
    if manifest != expected_manifest:
        _fail("PREPARED_MANIFEST_BINDING_MISMATCH", "prepared manifest binding mismatch")


def _target_matches(row: dict[str, Any], which: str) -> bool:
    path = Path(row["portable_realpath"])
    try:
        current = _file_state(path, "Portable target")
    except PromotionError:
        return False
    return current == (row[f"{which}_sha256"], row[f"{which}_size"], row[f"{which}_mode"])


def _bound_target_identity(
    path: Path, expected: tuple[str, int, int], label: str,
) -> os.stat_result:
    try:
        data, opened = _read_checked_state(path, label)
    except PromotionError:
        _fail("TARGET_IDENTITY_DRIFT", f"{label} is no longer a canonical regular file")
    actual = (_sha_bytes(data), len(data), stat.S_IMODE(opened.st_mode))
    if actual != expected:
        _fail("TARGET_IDENTITY_DRIFT", f"{label} no longer matches the bound transaction state")
    current = os.lstat(path)
    if not _same_identity(opened, current):
        _fail("TARGET_IDENTITY_DRIFT", f"{label} identity changed immediately before replace")
    return current


def _replace_from_private(
    source: Path,
    target: Path,
    mode: int,
    *,
    expected_current: tuple[str, int, int],
) -> None:
    payload = _read_checked(source, "private replacement source", private=True)
    temporary = target.parent / f".paishu-restore-{hashlib.sha256(os.urandom(32)).hexdigest()[:16]}.tmp"
    _write_bytes_new(temporary, payload)
    try:
        os.chmod(temporary, mode, follow_symlinks=False)
        temporary_descriptor = os.open(temporary, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        try:
            os.fsync(temporary_descriptor)
        finally:
            os.close(temporary_descriptor)
        identity = _bound_target_identity(target, expected_current, "compensation target")
        if not _same_identity(identity, os.lstat(target)):
            # This helper is used for compensation; caller already classified
            # the live target.  The check here detects a last-moment race.
            _fail("TARGET_CHANGED_DURING_COMPENSATION", "target changed before compensation replace")
        os.replace(temporary, target)
        os.chmod(target, mode, follow_symlinks=False)
        descriptor = os.open(target, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        _fsync_directory(target.parent)
    finally:
        with contextlib.suppress(FileNotFoundError):
            temporary.unlink()


def _target_matches_content_only(path: Path, expected_sha: str) -> bool:
    try:
        return _sha_bytes(_read_checked(path, "Portable target")) == expected_sha
    except PromotionError:
        return False


def _validated_candidate_temp(row: dict[str, Any]) -> tuple[Path, int]:
    temp = _canonical_file(Path(row["temp_realpath"]), "candidate temp")
    payload, info = _read_checked_state(temp, "candidate temp")
    mode = stat.S_IMODE(info.st_mode)
    if info.st_nlink != 1 or mode not in {0o600, row["post_mode"]}:
        _fail("TEMP_MODE_INVALID", "candidate temp identity or recoverable mode is invalid")
    if (_sha_bytes(payload), len(payload)) != (row["post_sha256"], row["post_size"]):
        _fail("TEMP_DRIFT", "candidate temp does not match its bound post-state")
    return temp, mode


def _is_noop_binding(row: dict[str, Any]) -> bool:
    return all(row[f"pre_{field}"] == row[f"post_{field}"] for field in ("sha256", "size", "mode"))


def _consume_bound_noop_temp(row: dict[str, Any], *, allow_absent: bool) -> bool:
    """Consume one exact no-op temp after all transaction controls were bound.

    This is transaction finalization, not a directory cleanup primitive.  It
    accepts only a receipt-bound no-op row, rejects symlinks and hardlinks, and
    rechecks source, target, temp bytes, mode, and inode immediately before the
    single unlink.
    """
    if not _is_noop_binding(row) or row.get("phase") != "APPLIED":
        _fail("NOOP_FINALIZATION_BINDING_INVALID", "temp is not an applied exact no-op binding")
    target = Path(row["portable_realpath"])
    source = Path(row["candidate_source_realpath"])
    temp = Path(row["temp_realpath"])
    if not (temp.exists() or temp.is_symlink()):
        if allow_absent and _target_matches(row, "post"):
            return False
        _fail("NOOP_TEMP_MISSING", "bound no-op temp is missing")
    if _file_state(source, "candidate source") != (
        row["post_sha256"], row["post_size"], row["post_mode"],
    ):
        _fail("SOURCE_DRIFT", "candidate source drifted before no-op finalization")
    target_identity = _bound_target_identity(
        target, (row["post_sha256"], row["post_size"], row["post_mode"]),
        "Portable no-op target",
    )
    temp_payload, temp_identity = _read_checked_state(temp, "candidate no-op temp")
    temp_mode = stat.S_IMODE(temp_identity.st_mode)
    if (
        temp_identity.st_nlink != 1
        or temp_mode not in {0o600, row["post_mode"]}
        or (_sha_bytes(temp_payload), len(temp_payload)) != (row["post_sha256"], row["post_size"])
    ):
        _fail("NOOP_TEMP_IDENTITY_DRIFT", "bound no-op temp identity or content drifted")
    current_temp = os.lstat(temp)
    current_target = os.lstat(target)
    if not _same_identity(temp_identity, current_temp) or not _same_identity(target_identity, current_target):
        _fail("NOOP_TEMP_IDENTITY_DRIFT", "bound no-op temp or target changed before finalization")
    descriptor = os.open(temp, os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0))
    try:
        opened = os.fstat(descriptor)
        if opened.st_nlink != 1 or not _same_identity(opened, temp_identity):
            _fail("NOOP_TEMP_IDENTITY_DRIFT", "bound no-op temp changed during finalization open")
        if not _same_identity(opened, os.lstat(temp)) or not _target_matches(row, "post"):
            _fail("NOOP_TEMP_IDENTITY_DRIFT", "bound no-op namespace changed before unlink")
        os.unlink(temp)
    finally:
        os.close(descriptor)
    _fsync_directory(temp.parent)
    if temp.exists() or temp.is_symlink() or not _target_matches(row, "post"):
        _fail("NOOP_FINALIZATION_POSTCHECK_FAILED", "bound no-op temp finalization postcheck failed")
    return True


def _compensation_preflight(receipt: dict[str, Any]) -> None:
    """Validate every restoration input and live target before any rollback write."""
    for row in receipt["targets"]:
        preimage = _canonical_file(Path(row["preimage_realpath"]), "preimage", private=True)
        payload, info = _read_checked_state(preimage, "preimage", private=True)
        if info.st_nlink != 1 or (_sha_bytes(payload), len(payload)) != (
            row["pre_sha256"], row["pre_size"],
        ):
            _fail("PREIMAGE_DRIFT", "preimage does not match its bound pre-state")
        if not _target_matches(row, "pre") and not _target_matches(row, "post"):
            _fail("THIRD_PARTY_TARGET_DRIFT", "compensation target has third-party drift")


def _persist_compensation_blocked(
    receipt_path: Path,
    receipt: dict[str, Any],
    *,
    error_code: str,
    safety_check: Callable[[], None],
) -> str:
    for row in receipt["targets"]:
        row["phase"] = "COMPENSATED" if _target_matches(row, "pre") else "COMPENSATION_BLOCKED"
    receipt["completed_target_count"] = 0
    receipt["state"] = (
        "COMPENSATED"
        if all(row["phase"] == "COMPENSATED" for row in receipt["targets"])
        else "COMPENSATION_BLOCKED"
    )
    receipt["failure"] = {
        "error_class": "promotion_transaction_failure",
        "error_code": error_code,
    }
    receipt["updated_at"] = _utc_now()
    safety_check()
    _write_json_replace(receipt_path, receipt)
    return receipt["state"]


def _compensate(
    receipt_path: Path,
    receipt: dict[str, Any],
    *,
    error_code: str,
    safety_check: Callable[[], None],
) -> str:
    safety_check()
    try:
        _compensation_preflight(receipt)
    except PromotionError as exc:
        if exc.code == "LOCK_IDENTITY_DRIFT":
            raise
        return _persist_compensation_blocked(
            receipt_path, receipt, error_code=exc.code, safety_check=safety_check,
        )
    blocked = False
    for row in reversed(receipt["targets"]):
        safety_check()
        target = Path(row["portable_realpath"])
        if _target_matches(row, "pre"):
            row["phase"] = "COMPENSATED"
            continue
        if _target_matches(row, "post"):
            preimage = Path(row["preimage_realpath"])
            try:
                if _file_state(preimage, "preimage")[:2] != (row["pre_sha256"], row["pre_size"]):
                    raise PromotionError("PREIMAGE_DRIFT", "preimage drift")
                _replace_from_private(
                    preimage, target, row["pre_mode"],
                    expected_current=(row["post_sha256"], row["post_size"], row["post_mode"]),
                )
                if not _target_matches(row, "pre"):
                    raise PromotionError("COMPENSATION_VERIFY_FAILED", "compensation post-check failed")
                row["phase"] = "COMPENSATED"
            except PromotionError as exc:
                if exc.code == "LOCK_IDENTITY_DRIFT":
                    raise
                row["phase"] = "COMPENSATION_BLOCKED"
                blocked = True
            except Exception:
                row["phase"] = "COMPENSATION_BLOCKED"
                blocked = True
        else:
            # Third-party drift is never overwritten.
            row["phase"] = "COMPENSATION_BLOCKED"
            blocked = True
    receipt["completed_target_count"] = sum(row["phase"] == "APPLIED" for row in receipt["targets"])
    receipt["state"] = "COMPENSATION_BLOCKED" if blocked else "COMPENSATED"
    receipt["failure"] = {
        "error_class": "promotion_transaction_failure",
        "error_code": error_code,
    }
    receipt["updated_at"] = _utc_now()
    safety_check()
    _write_json_replace(receipt_path, receipt)
    for row in receipt["targets"]:
        temp = Path(row["temp_realpath"])
        if temp.exists() and _target_matches_content_only(temp, row["post_sha256"]):
            with contextlib.suppress(OSError):
                temp.unlink()
    return receipt["state"]


def _full_controls_preflight(receipt: dict[str, Any]) -> None:
    missing_temps: list[tuple[Path, bytes]] = []
    for row in receipt["targets"]:
        preimage = _canonical_file(Path(row["preimage_realpath"]), "preimage", private=True)
        if _file_state(preimage, "preimage")[:2] != (row["pre_sha256"], row["pre_size"]):
            _fail("PREIMAGE_DRIFT", "preimage does not match its bound pre-state")
        source = _canonical_file(Path(row["candidate_source_realpath"]), "candidate source")
        source_payload, source_info = _read_checked_state(source, "candidate source")
        if (
            _sha_bytes(source_payload), len(source_payload), stat.S_IMODE(source_info.st_mode)
        ) != (row["post_sha256"], row["post_size"], row["post_mode"]):
            _fail("SOURCE_DRIFT", "candidate source drift during transaction preflight")
        target_is_pre = _target_matches(row, "pre")
        target_is_post = _target_matches(row, "post")
        if not target_is_pre and not target_is_post:
            _fail("THIRD_PARTY_TARGET_DRIFT", "target is neither the bound pre-state nor post-state")
        temp = Path(row["temp_realpath"])
        if temp.exists() or temp.is_symlink():
            _validated_candidate_temp(row)
        elif target_is_pre:
            missing_temps.append((temp, source_payload))
    # Recreate only control temps, and only after every preimage, source, and
    # target has passed the all-target pass.  No Portable target has changed.
    for temp, payload in missing_temps:
        _write_bytes_new(temp, payload)
    for row in receipt["targets"]:
        if _target_matches(row, "pre"):
            _validated_candidate_temp(row)


def _apply_from_receipt(
    receipt_path: Path,
    receipt: dict[str, Any],
    *,
    prewrite_check: Callable[[], None],
    assert_lock: Callable[[], None],
) -> dict[str, Any]:
    try:
        prewrite_check()
        _full_controls_preflight(receipt)
        receipt["state"] = "APPLYING"
        receipt["updated_at"] = _utc_now()
        _write_json_replace(receipt_path, receipt)
        for row in receipt["targets"]:
            # Re-read every external authority/artifact and the executor at
            # each write boundary.  A mid-transaction revocation compensates.
            prewrite_check()
            if _target_matches(row, "post"):
                row["phase"] = "APPLIED"
            elif _target_matches(row, "pre"):
                temp, temp_mode = _validated_candidate_temp(row)
                # Publish the final temp mode and durability before the last
                # target identity check, leaving only os.replace's documented
                # non-conditional inode race as a platform residual.
                if temp_mode != row["post_mode"]:
                    os.chmod(temp, row["post_mode"], follow_symlinks=False)
                temp_descriptor = os.open(temp, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
                try:
                    os.fsync(temp_descriptor)
                finally:
                    os.close(temp_descriptor)
                _validated_candidate_temp(row)
                identity = _bound_target_identity(
                    Path(row["portable_realpath"]),
                    (row["pre_sha256"], row["pre_size"], row["pre_mode"]),
                    "Portable target",
                )
                if not _same_identity(identity, os.lstat(row["portable_realpath"])):
                    _fail("TARGET_PREHASH_DRIFT", "target identity changed immediately before replace")
                os.replace(temp, Path(row["portable_realpath"]))
                descriptor = os.open(row["portable_realpath"], os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
                try:
                    os.fsync(descriptor)
                finally:
                    os.close(descriptor)
                _fsync_directory(Path(row["portable_realpath"]).parent)
                if not _target_matches(row, "post"):
                    _fail("TARGET_POSTHASH_MISMATCH", "target post-state mismatch")
                row["phase"] = "APPLIED"
            else:
                _fail("THIRD_PARTY_TARGET_DRIFT", "target is neither the bound pre-state nor post-state")
            receipt["completed_target_count"] = sum(item["phase"] == "APPLIED" for item in receipt["targets"])
            receipt["updated_at"] = _utc_now()
            _write_json_replace(receipt_path, receipt)
        # The terminal claim has its own full authority/artifact/executor/lock
        # gate after the last per-target receipt update.
        prewrite_check()
        if not all(_target_matches(row, "post") for row in receipt["targets"]):
            _fail("FINAL_POSTHASH_MISMATCH", "not all Portable targets match their post-state")
        # A no-op binding never consumes its prepared temp via os.replace.
        # Finalize only those exact receipt-bound temps, after the same final
        # bundle/authorization/receipt/lock gate and before terminal status.
        for row in receipt["targets"]:
            if _is_noop_binding(row):
                prewrite_check()
                assert_lock()
                _consume_bound_noop_temp(row, allow_absent=False)
        prewrite_check()
        assert_lock()
        receipt["state"] = "PORTABLE_VERIFIED_AWAITING_A4"
        receipt["failure"] = None
        receipt["completed_target_count"] = len(receipt["targets"])
        receipt["updated_at"] = _utc_now()
        _write_json_replace(receipt_path, receipt)
        return receipt
    except BaseException as exc:
        code = exc.code if isinstance(exc, PromotionError) else type(exc).__name__.upper()
        if code == "LOCK_IDENTITY_DRIFT":
            # Once the named lock identity is lost, do not perform another
            # target or receipt write.  The durable active receipt remains the
            # sole recovery point for a later invocation holding the new lock.
            raise
        try:
            _compensate(
                receipt_path, receipt, error_code=code, safety_check=assert_lock,
            )
        except BaseException as compensation_exc:
            # Never hide a failed compensation behind the original error.
            if isinstance(compensation_exc, PromotionError):
                raise
            raise PromotionError("COMPENSATION_PERSIST_FAILED", "compensation could not be durably recorded") from compensation_exc
        raise


def _make_prewrite_check(
    context: ProjectContext,
    bundle_path: Path,
    expected_bundle: dict[str, Any],
    authorization_path: Path,
    expected_authorization_data: bytes,
    receipt_path: Path,
    expected_receipt: dict[str, Any],
    assert_lock: Callable[[], None],
) -> Callable[[], None]:
    def check() -> None:
        assert_lock()
        current_bundle, _bundle_data = load_bundle(
            bundle_path, context, target_expectation=None,
        )
        if current_bundle != expected_bundle:
            _fail("BUNDLE_DRIFT", "bundle changed before a Portable write")
        _authorization, current_authorization_data = load_authorization(
            authorization_path, current_bundle,
        )
        if current_authorization_data != expected_authorization_data:
            _fail("AUTHORIZATION_DRIFT", "authorization changed before a Portable write")
        durable_receipt, _receipt_data = load_receipt(receipt_path)
        if durable_receipt != expected_receipt:
            _fail("RECEIPT_DRIFT", "durable receipt differs from the active transaction")
        _bind_receipt(
            durable_receipt, receipt_path, current_bundle,
            authorization_path, current_authorization_data,
        )

    return check


def _derive_outer_bundle(
    waiting_path: Path,
    waiting_ledger_path: Path,
    context: ProjectContext,
) -> dict[str, Any]:
    waiting_data = _read_checked(waiting_path, "Agent waiting bundle")
    waiting = _require_fields(
        _strict_json(waiting_data, "Agent waiting bundle"),
        WAITING_BUNDLE_FIELDS,
        "Agent waiting bundle",
    )
    if waiting["schema_version"] != WAITING_BUNDLE_SCHEMA:
        _fail("WAITING_BUNDLE_SCHEMA_MISMATCH", "prepare accepts only the Agent pre-WAITING schema")
    candidate_id = waiting["candidate_id"]
    if not isinstance(candidate_id, str) or not IDENTIFIER.fullmatch(candidate_id):
        _fail("CANDIDATE_ID_INVALID", "Agent waiting candidate_id is invalid")
    transaction = _parse_bound_path(waiting["transaction_root_realpath"], "waiting transaction root")
    _canonical_directory(transaction, "waiting transaction root")
    if not (
        transaction == context.evolution_root / candidate_id
        and waiting_path.parent == transaction
        and waiting["project_root_realpath"] == str(context.project_root)
        and waiting["portable_agent_root_realpath"] == str(context.portable_agent_root)
        and _within(waiting_ledger_path, transaction)
        and waiting_ledger_path != waiting_path
    ):
        _fail("WAITING_BUNDLE_ROOT_MISMATCH", "prepare input roots are not the canonical transaction")

    inner_artifacts = waiting["artifacts"]
    if not isinstance(inner_artifacts, dict) or set(inner_artifacts) != set(WAITING_ARTIFACT_NAMES):
        _fail("WAITING_ARTIFACT_SET_INVALID", "Agent waiting artifact set is invalid")
    target_bindings = waiting["target_bindings"]
    if not isinstance(target_bindings, list) or not target_bindings:
        _fail("WAITING_TARGETS_INVALID", "Agent waiting target set is empty")
    expanded_targets: list[dict[str, Any]] = []
    for index, raw in enumerate(target_bindings):
        row = _require_fields(raw, WAITING_TARGET_FIELDS, f"waiting target binding {index}")
        owner = row["owner"]
        relative = _safe_relative(row["relative_target"])
        if owner not in OWNERS or not _is_sha(row["pre_sha256"]) or not _is_sha(row["post_sha256"]):
            _fail("WAITING_TARGETS_INVALID", "Agent waiting target owner or hash is invalid")
        target = _parse_bound_path(row["portable_realpath"], "Portable target")
        if target != context.portable_agent_root / PurePosixPath(relative):
            _fail("TARGET_PATH_MISMATCH", "Agent waiting target is outside canonical Portable")
        target_payload, target_info = _read_checked_state(target, "Portable target")
        source_root = (
            transaction / "staging/paishu-ceo-agent"
            if owner == "candidate"
            else transaction / "integration-staging/paishu-ceo-agent"
        )
        source = _parse_bound_path(row["candidate_source_realpath"], "candidate source")
        if source != source_root / PurePosixPath(relative):
            _fail("SOURCE_ROOT_INVALID", "Agent waiting source is not exact formal owner root")
        source_payload, source_info = _read_checked_state(source, "candidate source")
        if _sha_bytes(target_payload) != row["pre_sha256"]:
            _fail("TARGET_PREHASH_DRIFT", "Portable target drifted before outer bundle preparation")
        if _sha_bytes(source_payload) != row["post_sha256"]:
            _fail("SOURCE_DRIFT", "candidate source drifted before outer bundle preparation")
        expanded_targets.append({
            **row,
            "pre_size": len(target_payload),
            "pre_mode": stat.S_IMODE(target_info.st_mode),
            "post_size": len(source_payload),
            "post_mode": stat.S_IMODE(source_info.st_mode),
        })

    outer_artifacts = {
        "waiting": {
            "realpath": str(waiting_path),
            "sha256": _sha_bytes(waiting_data),
        },
        "plan": dict(_require_fields(
            inner_artifacts["promotion_plan"], ARTIFACT_FIELDS,
            "waiting promotion_plan artifact",
        )),
        "candidate": dict(_require_fields(
            inner_artifacts["candidate_manifest"], ARTIFACT_FIELDS,
            "waiting candidate_manifest artifact",
        )),
        "evaluation": dict(_require_fields(
            inner_artifacts["evaluation_manifest"], ARTIFACT_FIELDS,
            "waiting evaluation_manifest artifact",
        )),
        "waiting_ledger": {
            "realpath": str(waiting_ledger_path),
            "sha256": _sha_bytes(_read_checked(waiting_ledger_path, "WAITING_APPROVAL ledger")),
        },
    }
    validation = _require_fields(
        waiting["validation_set"], {"id", "sha256"}, "waiting validation_set",
    )
    target_digest = _sha_bytes(_canonical_json(expanded_targets))
    bundle = {
        "schema_version": BUNDLE_SCHEMA,
        "candidate_id": candidate_id,
        "transaction_root": str(transaction),
        "portable_agent_root": str(context.portable_agent_root),
        "executor_sha256": _sha_bytes(_read_checked(context.executor, "executor")),
        "artifacts": outer_artifacts,
        "target_bindings": expanded_targets,
        "target_bindings_digest": target_digest,
        "validation_set_id": validation["id"],
        "validation_set_sha256": validation["sha256"],
        "portable_only": True,
        "live": False,
        "memory": False,
        "current": False,
        "bundle_sha256": "",
    }
    _raw_artifacts, payloads = _artifact_payloads(outer_artifacts, transaction)
    _cross_validate_artifacts(
        context, candidate_id, outer_artifacts, payloads, expanded_targets,
        bundle["validation_set_id"], bundle["validation_set_sha256"],
    )
    bundle["bundle_sha256"] = _sha_bytes(_canonical_json({
        key: value for key, value in bundle.items() if key != "bundle_sha256"
    }))
    return bundle


def prepare(
    waiting_path: Path,
    waiting_ledger_path: Path,
    output_path: Path,
    *,
    context: ProjectContext | None = None,
) -> dict[str, Any]:
    """Create the unique post-WAITING Rule Governor bundle, never Portable."""
    context = context or derive_context()
    waiting_path = _canonical_file(waiting_path, "Agent waiting bundle")
    waiting_ledger_path = _canonical_file(waiting_ledger_path, "WAITING_APPROVAL ledger")
    output_path = _normalized_absolute(output_path, "outer promotion bundle")
    _canonical_output(output_path, "outer promotion bundle", may_exist=False)
    bundle = _derive_outer_bundle(waiting_path, waiting_ledger_path, context)
    transaction = Path(bundle["transaction_root"])
    if output_path.parent != transaction:
        _fail("OUTPUT_LOCATION_INVALID", "outer promotion bundle must be directly inside its transaction")
    # A second complete derivation is the final zero-output prewrite gate.
    if _derive_outer_bundle(waiting_path, waiting_ledger_path, context) != bundle:
        _fail("PREPARE_INPUT_DRIFT", "prepare inputs changed before output publication")
    payload = _canonical_json(bundle) + b"\n"
    created = _write_bytes_new_atomic(output_path, payload, mode=0o600)
    try:
        first_data, first_identity = _read_checked_state(
            output_path, "created outer promotion bundle", private=True,
        )
        if not (
            created.st_nlink == first_identity.st_nlink == 1
            and _same_identity(created, first_identity)
            and first_data == payload
        ):
            _fail("PREPARE_OUTPUT_IDENTITY_DRIFT", "published outer bundle identity changed")
        confirmed, confirmed_data = load_bundle(
            output_path, context, target_expectation="pre",
        )
        final_data, final_identity = _read_checked_state(
            output_path, "created outer promotion bundle", private=True,
        )
        if not (
            confirmed == bundle
            and confirmed_data == payload
            and final_data == payload
            and final_identity.st_nlink == 1
            and _same_identity(created, final_identity)
        ):
            _fail("PREPARE_POSTCHECK_FAILED", "published outer bundle failed exact post-check")
    except BaseException:
        # Remove only the exact inode and bytes this invocation just created.
        try:
            current_data, current = _read_checked_state(
                output_path, "created outer promotion bundle", private=True,
            )
            if current.st_nlink == 1 and _same_identity(created, current) and current_data == payload:
                output_path.unlink()
                _fsync_directory(output_path.parent)
        except BaseException:
            pass
        raise
    return {
        "ok": True,
        "operation": "prepare",
        "candidate_id": bundle["candidate_id"],
        "bundle_sha256": bundle["bundle_sha256"],
        "target_count": len(bundle["target_bindings"]),
        "target_bindings_digest": bundle["target_bindings_digest"],
        "output": str(output_path),
        "control_artifact_created": True,
        "portable_mutation_performed": False,
        "approval_created": False,
        "receipt_created": False,
    }


def inspect(bundle_path: Path, *, context: ProjectContext | None = None) -> dict[str, Any]:
    context = context or derive_context()
    bundle_path = _canonical_file(bundle_path, "promotion bundle")
    bundle, _data = load_bundle(bundle_path, context, target_expectation="pre")
    return {
        "ok": True,
        "operation": "inspect",
        "candidate_id": bundle["candidate_id"],
        "bundle_sha256": bundle["bundle_sha256"],
        "target_count": len(bundle["target_bindings"]),
        "target_bindings_digest": bundle["target_bindings_digest"],
        "portable_only": True,
        "mutation_performed": False,
        "authorization_is_identity_authentication": False,
        "platform_permission_independent": True,
    }


def apply(
    bundle_path: Path,
    authorization_path: Path,
    receipt_path: Path,
    *,
    context: ProjectContext | None = None,
) -> dict[str, Any]:
    context = context or derive_context()
    bundle_path = _canonical_file(bundle_path, "promotion bundle")
    authorization_path = _canonical_file(authorization_path, "authorization", private=True)
    receipt_path = _normalized_absolute(receipt_path, "receipt")
    with _global_lock(context) as assert_lock:
        receipt_exists = receipt_path.exists() or receipt_path.is_symlink()
        bundle, _bundle_data = load_bundle(
            bundle_path, context,
            target_expectation=None if receipt_exists else "pre",
        )
        _authorization, authorization_data = load_authorization(authorization_path, bundle)
        assert_lock()
        if receipt_exists:
            receipt, _receipt_data = load_receipt(receipt_path)
            _bind_receipt(receipt, receipt_path, bundle, authorization_path, authorization_data)
            if receipt["state"] == "PORTABLE_VERIFIED_AWAITING_A4":
                verify(receipt_path, context=context, acquire_lock=False)
                return {
                    "ok": True, "operation": "apply", "status": "ALREADY_APPLIED",
                    "candidate_id": bundle["candidate_id"], "mutation_performed": False,
                    "state": receipt["state"], "receipt": str(receipt_path),
                }
            _fail("RECOVERY_REQUIRED", "existing non-success receipt requires recover")
        receipt = _prepare(
            context, bundle_path, bundle, authorization_path, authorization_data,
            receipt_path,
        )
        completed = _apply_from_receipt(
            receipt_path, receipt,
            prewrite_check=_make_prewrite_check(
                context, bundle_path, bundle, authorization_path,
                authorization_data, receipt_path, receipt, assert_lock,
            ),
            assert_lock=assert_lock,
        )
        return {
            "ok": True,
            "operation": "apply",
            "status": "APPLIED",
            "candidate_id": bundle["candidate_id"],
            "mutation_performed": True,
            "state": completed["state"],
            "receipt": str(receipt_path),
            "authorization_is_identity_authentication": False,
            "platform_permission_independent": True,
        }


def recover(
    receipt_path: Path,
    authorization_path: Path,
    *,
    context: ProjectContext | None = None,
) -> dict[str, Any]:
    context = context or derive_context()
    receipt_path = _canonical_file(receipt_path, "receipt", private=True)
    authorization_path = _canonical_file(authorization_path, "authorization", private=True)
    with _global_lock(context) as assert_lock:
        receipt, _receipt_data = load_receipt(receipt_path)
        bundle_path = _canonical_file(Path(receipt["bundle_realpath"]), "promotion bundle")
        bundle, _bundle_data = load_bundle(bundle_path, context, target_expectation=None)
        _authorization, authorization_data = load_authorization(authorization_path, bundle)
        _bind_receipt(receipt, receipt_path, bundle, authorization_path, authorization_data)
        if receipt["state"] == "PORTABLE_VERIFIED_AWAITING_A4":
            verify(receipt_path, context=context, acquire_lock=False)
            status = "ALREADY_APPLIED"
        elif receipt["state"] in ACTIVE_STATES:
            receipt = _apply_from_receipt(
                receipt_path, receipt,
                prewrite_check=_make_prewrite_check(
                    context, bundle_path, bundle, authorization_path,
                    authorization_data, receipt_path, receipt, assert_lock,
                ),
                assert_lock=assert_lock,
            )
            status = "RECOVERED"
        elif receipt["state"] == "COMPENSATED":
            verify(receipt_path, context=context, acquire_lock=False)
            status = receipt["state"]
        else:
            status = receipt["state"]
        return {
            "ok": receipt["state"] != "COMPENSATION_BLOCKED",
            "operation": "recover",
            "status": status,
            "candidate_id": receipt["candidate_id"],
            "state": receipt["state"],
            "receipt": str(receipt_path),
            "authorization_is_identity_authentication": False,
            "platform_permission_independent": True,
        }


def verify(
    receipt_path: Path,
    *,
    context: ProjectContext | None = None,
    acquire_lock: bool = True,
) -> dict[str, Any]:
    context = context or derive_context()

    def perform() -> dict[str, Any]:
        receipt, _receipt_data = load_receipt(receipt_path)
        bundle_path = _canonical_file(Path(receipt["bundle_realpath"]), "promotion bundle")
        bundle, _bundle_data = load_bundle(bundle_path, context, target_expectation=None)
        authorization_path = _canonical_file(Path(receipt["authorization_realpath"]), "authorization", private=True)
        _authorization, authorization_data = load_authorization(authorization_path, bundle)
        _bind_receipt(receipt, receipt_path, bundle, authorization_path, authorization_data)
        if receipt["state"] == "PORTABLE_VERIFIED_AWAITING_A4":
            expected = "post"
        elif receipt["state"] == "COMPENSATED":
            expected = "pre"
        elif receipt["state"] == "COMPENSATION_BLOCKED":
            _fail("COMPENSATION_BLOCKED", "receipt records an unresolved third-party drift")
        else:
            _fail("RECOVERY_REQUIRED", "active receipt requires recover before verify")
        if not all(_target_matches(row, expected) for row in receipt["targets"]):
            _fail("RECEIPT_TARGET_DRIFT", "receipt target state no longer matches")
        if expected == "post" and any(
            _is_noop_binding(row)
            and (Path(row["temp_realpath"]).exists() or Path(row["temp_realpath"]).is_symlink())
            for row in receipt["targets"]
        ):
            _fail("TERMINAL_NOOP_TEMP_REMAINS", "terminal receipt retains a bound no-op temp")
        return {
            "ok": True,
            "operation": "verify",
            "candidate_id": receipt["candidate_id"],
            "state": receipt["state"],
            "target_count": len(receipt["targets"]),
            "portable_only": True,
            "live_mutated": False,
            "memory_mutated": False,
            "current_mutated": False,
            "cleanup_mutated": False,
            "arbitrary_argv_executed": False,
            "authorization_is_identity_authentication": False,
            "platform_permission_independent": True,
        }

    receipt_path = _canonical_file(receipt_path, "receipt", private=True)
    if not acquire_lock:
        return perform()
    with _global_lock(context):
        return perform()


def _load_finalization_authorization(
    path: Path,
    *,
    context: ProjectContext,
    receipt: dict[str, Any],
    receipt_data: bytes,
    bundle: dict[str, Any],
    original_authorization_data: bytes,
) -> tuple[dict[str, Any], bytes]:
    data = _read_checked(path, "no-op finalization authorization", private=True)
    value = _require_fields(
        _strict_json(data, "no-op finalization authorization"),
        FINALIZATION_AUTHORIZATION_FIELDS,
        "no-op finalization authorization",
    )
    expected_noops = [
        {
            "temp_realpath": row["temp_realpath"],
            "temp_sha256": row["post_sha256"],
            "target_realpath": row["portable_realpath"],
            "target_post_sha256": row["post_sha256"],
        }
        for row in receipt["targets"] if _is_noop_binding(row)
    ]
    for index, row in enumerate(value.get("exact_noop_temps", [])):
        _require_fields(row, FINALIZATION_TEMP_FIELDS, f"finalization temp {index}")
    waiting = _strict_json(
        _read_checked(Path(bundle["artifacts"]["waiting"]["realpath"]), "historical waiting bundle"),
        "historical waiting bundle",
    )
    historical_promoter = _require_fields(
        waiting.get("external_promoter"), {"realpath", "sha256"}, "historical promoter binding",
    )
    finalizer_hash = _sha_bytes(_read_checked(context.executor, "finalizer executor"))
    exact = (
        value["schema_version"] == FINALIZATION_AUTHORIZATION_SCHEMA
        and value["approved"] is True
        and value["action_class"] == "A3"
        and value["candidate_id"] == receipt["candidate_id"] == bundle["candidate_id"]
        and value["original_bundle_sha256"] == bundle["bundle_sha256"]
        and value["original_authorization_sha256"] == _sha_bytes(original_authorization_data)
        and value["terminal_receipt_sha256"] == _sha_bytes(receipt_data)
        and {
            "realpath": value["historical_executor_realpath"],
            "sha256": value["historical_executor_sha256"],
        } == historical_promoter
        and value["historical_executor_sha256"] == receipt["executor_sha256"] == bundle["executor_sha256"]
        and value["finalizer_executor_sha256"] == finalizer_hash
        and value["exact_noop_temps"] == expected_noops
        and value["portable_only"] is True
        and value["live"] is False
        and value["memory"] is False
        and value["current"] is False
        and value["cleanup"] is False
        and value["exact_transaction_finalization"] is True
        and value["platform_permission_granted_by_approval"] is False
    )
    if not exact or not expected_noops:
        _fail("FINALIZATION_AUTHORIZATION_INVALID", "finalization authorization binding is invalid")
    transaction = Path(bundle["transaction_root"])
    output = _parse_bound_path(value["finalization_receipt_realpath"], "finalization receipt")
    if not _within(path, transaction) or not _within(output, transaction):
        _fail("FINALIZATION_AUTHORIZATION_INVALID", "finalization controls must stay in the original transaction")
    return value, data


def _validate_finalization_receipt(
    path: Path,
    value: dict[str, Any],
    *,
    authorization_data: bytes,
    terminal_receipt_data: bytes,
    executor_sha256: str,
    expected_paths: list[str],
) -> None:
    _require_fields(value, FINALIZATION_RECEIPT_FIELDS, "no-op finalization receipt")
    body = {key: item for key, item in value.items() if key != "receipt_body_sha256"}
    if not (
        value["schema_version"] == FINALIZATION_RECEIPT_SCHEMA
        and value["state"] == "FINALIZED"
        and value["authorization_sha256"] == _sha_bytes(authorization_data)
        and value["terminal_receipt_sha256"] == _sha_bytes(terminal_receipt_data)
        and value["finalizer_executor_sha256"] == executor_sha256
        and value["finalized_temp_realpaths"] == expected_paths
        and value["portable_mutated"] is False
        and value["live_mutated"] is False
        and value["memory_mutated"] is False
        and value["current_mutated"] is False
        and value["cleanup_mutated"] is False
        and value["arbitrary_argv_executed"] is False
        and isinstance(value["created_at"], str)
        and value["receipt_body_sha256"] == _sha_bytes(_canonical_json(body))
    ):
        _fail("FINALIZATION_RECEIPT_INVALID", "no-op finalization receipt is invalid")
    _canonical_file(path, "no-op finalization receipt", private=True)


def finalize_terminal_noop_temps(
    receipt_path: Path,
    original_authorization_path: Path,
    finalization_authorization_path: Path,
    *,
    context: ProjectContext | None = None,
) -> dict[str, Any]:
    """Finalize exact no-op temps from one historical terminal transaction."""
    context = context or derive_context()
    receipt_path = _canonical_file(receipt_path, "terminal promotion receipt", private=True)
    original_authorization_path = _canonical_file(
        original_authorization_path, "original promotion authorization", private=True,
    )
    finalization_authorization_path = _canonical_file(
        finalization_authorization_path, "no-op finalization authorization", private=True,
    )
    finalization_hint = _require_fields(
        _strict_json(
            _read_checked(
                finalization_authorization_path,
                "no-op finalization authorization",
                private=True,
            ),
            "no-op finalization authorization",
        ),
        FINALIZATION_AUTHORIZATION_FIELDS,
        "no-op finalization authorization",
    )

    def full_preflight() -> tuple[dict[str, Any], dict[str, Any], bytes, dict[str, Any], bytes, dict[str, Any], bytes]:
        receipt, receipt_data = load_receipt(receipt_path)
        if receipt["state"] != "PORTABLE_VERIFIED_AWAITING_A4" or receipt["failure"] is not None:
            _fail("FINALIZATION_RECEIPT_NOT_TERMINAL", "source promotion receipt is not terminal success")
        bundle_path = _canonical_file(Path(receipt["bundle_realpath"]), "historical promotion bundle")
        bundle, _bundle_data = load_bundle(
            bundle_path, context, target_expectation=None,
            historical_executor_realpath=finalization_hint["historical_executor_realpath"],
            historical_executor_sha256=receipt["executor_sha256"],
        )
        _original_authorization, original_authorization_data = load_authorization(
            original_authorization_path, bundle,
        )
        if receipt["authorization_realpath"] != str(original_authorization_path):
            _fail("FINALIZATION_ORIGINAL_AUTH_MISMATCH", "receipt does not bind the supplied original authorization")
        _bind_receipt(
            receipt, receipt_path, bundle,
            original_authorization_path, original_authorization_data,
        )
        if not all(row["phase"] == "APPLIED" and _target_matches(row, "post") for row in receipt["targets"]):
            _fail("FINALIZATION_TARGET_DRIFT", "terminal target post-state drifted")
        finalization, finalization_data = _load_finalization_authorization(
            finalization_authorization_path,
            context=context,
            receipt=receipt,
            receipt_data=receipt_data,
            bundle=bundle,
            original_authorization_data=original_authorization_data,
        )
        return receipt, bundle, receipt_data, finalization, finalization_data, _original_authorization, original_authorization_data

    with _global_lock(context) as assert_lock:
        receipt, bundle, receipt_data, finalization, finalization_data, _original, _original_data = full_preflight()
        output = Path(finalization["finalization_receipt_realpath"])
        expected_paths = [row["temp_realpath"] for row in receipt["targets"] if _is_noop_binding(row)]
        if output.exists() or output.is_symlink():
            existing = _strict_json(_read_checked(output, "no-op finalization receipt", private=True), "no-op finalization receipt")
            _validate_finalization_receipt(
                output, existing,
                authorization_data=finalization_data,
                terminal_receipt_data=receipt_data,
                executor_sha256=finalization["finalizer_executor_sha256"],
                expected_paths=expected_paths,
            )
            if any(Path(path).exists() or Path(path).is_symlink() for path in expected_paths):
                _fail("FINALIZATION_POSTCHECK_FAILED", "finalization receipt exists but a bound temp remains")
            return {
                "ok": True, "operation": "finalize-terminal-noop-temps",
                "status": "ALREADY_FINALIZED", "candidate_id": receipt["candidate_id"],
                "finalized_temp_count": len(expected_paths), "mutation_performed": False,
                "receipt": str(output),
            }

        # All-target preflight before first unlink.  Missing entries are valid
        # only for crash recovery/idempotency; present entries must be exact.
        for row in receipt["targets"]:
            if _is_noop_binding(row):
                temp = Path(row["temp_realpath"])
                if temp.exists() or temp.is_symlink():
                    _validated_candidate_temp(row)
                    if not _target_matches(row, "post"):
                        _fail("FINALIZATION_TARGET_DRIFT", "no-op target post-state drifted")
        removed = 0
        for expected_path in expected_paths:
            assert_lock()
            fresh_receipt, fresh_bundle, fresh_receipt_data, fresh_auth, fresh_auth_data, _old, _old_data = full_preflight()
            if (
                fresh_bundle != bundle or fresh_receipt != receipt
                or fresh_receipt_data != receipt_data or fresh_auth != finalization
                or fresh_auth_data != finalization_data
            ):
                _fail("FINALIZATION_CONTROL_DRIFT", "finalization controls drifted before unlink")
            row = next(item for item in fresh_receipt["targets"] if item["temp_realpath"] == expected_path)
            removed += int(_consume_bound_noop_temp(row, allow_absent=True))
        assert_lock()
        fresh_receipt, fresh_bundle, fresh_receipt_data, fresh_auth, fresh_auth_data, _old, _old_data = full_preflight()
        if (
            fresh_bundle != bundle or fresh_receipt != receipt
            or fresh_receipt_data != receipt_data or fresh_auth != finalization
            or fresh_auth_data != finalization_data
            or any(Path(path).exists() or Path(path).is_symlink() for path in expected_paths)
        ):
            _fail("FINALIZATION_POSTCHECK_FAILED", "finalization post-state is incomplete")
        result_receipt = {
            "schema_version": FINALIZATION_RECEIPT_SCHEMA,
            "candidate_id": receipt["candidate_id"],
            "state": "FINALIZED",
            "authorization_sha256": _sha_bytes(finalization_data),
            "terminal_receipt_sha256": _sha_bytes(receipt_data),
            "finalizer_executor_sha256": finalization["finalizer_executor_sha256"],
            "finalized_temp_realpaths": expected_paths,
            "portable_mutated": False,
            "live_mutated": False,
            "memory_mutated": False,
            "current_mutated": False,
            "cleanup_mutated": False,
            "arbitrary_argv_executed": False,
            "created_at": _utc_now(),
            "receipt_body_sha256": "",
        }
        _write_json_new_atomic(output, result_receipt)
        return {
            "ok": True, "operation": "finalize-terminal-noop-temps",
            "status": "FINALIZED", "candidate_id": receipt["candidate_id"],
            "finalized_temp_count": len(expected_paths),
            "removed_temp_count": removed, "mutation_performed": removed > 0,
            "receipt": str(output),
        }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare_parser = commands.add_parser(
        "prepare", help="derive the unique post-WAITING Rule Governor bundle",
    )
    prepare_parser.add_argument("--waiting", type=Path, required=True)
    prepare_parser.add_argument("--waiting-ledger", type=Path, required=True)
    prepare_parser.add_argument("--output", type=Path, required=True)
    inspect_parser = commands.add_parser("inspect", help="strict read-only bundle inspection")
    inspect_parser.add_argument("--bundle", type=Path, required=True)
    apply_parser = commands.add_parser("apply", help="apply an exact Portable-only A3 promotion")
    apply_parser.add_argument("--bundle", type=Path, required=True)
    apply_parser.add_argument("--authorization", type=Path, required=True)
    apply_parser.add_argument("--receipt", type=Path, required=True)
    recover_parser = commands.add_parser("recover", help="recover a PREPARED/APPLYING transaction")
    recover_parser.add_argument("--receipt", type=Path, required=True)
    recover_parser.add_argument("--authorization", type=Path, required=True)
    verify_parser = commands.add_parser("verify", help="verify receipt and fixed post-state invariants")
    verify_parser.add_argument("--receipt", type=Path, required=True)
    finalize_parser = commands.add_parser(
        "finalize-terminal-noop-temps",
        help="finalize exact receipt-bound no-op temps from one terminal transaction",
    )
    finalize_parser.add_argument("--receipt", type=Path, required=True)
    finalize_parser.add_argument("--original-authorization", type=Path, required=True)
    finalize_parser.add_argument("--finalization-authorization", type=Path, required=True)
    for name in ("create-inspect", "create-apply", "create-verify"):
        create_parser = commands.add_parser(name, help="independent Root create-only transaction")
        for flag in ("project-root", "bundle", "bundle-sha256"):
            create_parser.add_argument("--" + flag, required=True)
        for flag in ("authorization", "authorization-sha256", "receipt"):
            create_parser.add_argument("--" + flag, required=name != "create-inspect")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command in ("create-inspect", "create-apply", "create-verify"):
        import agent_asset_create_promotion
        forwarded = [args.command, "--project-root", args.project_root,
                     "--bundle", args.bundle, "--bundle-sha256", args.bundle_sha256]
        for flag in ("authorization", "authorization_sha256", "receipt"):
            value = getattr(args, flag)
            if value is not None:
                forwarded.extend(["--" + flag.replace("_", "-"), value])
        return agent_asset_create_promotion.main(forwarded)
    try:
        if args.command == "prepare":
            result = prepare(args.waiting, args.waiting_ledger, args.output)
        elif args.command == "inspect":
            result = inspect(args.bundle)
        elif args.command == "apply":
            result = apply(args.bundle, args.authorization, args.receipt)
        elif args.command == "recover":
            result = recover(args.receipt, args.authorization)
        elif args.command == "finalize-terminal-noop-temps":
            result = finalize_terminal_noop_temps(
                args.receipt,
                args.original_authorization,
                args.finalization_authorization,
            )
        else:
            result = verify(args.receipt)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0 if result.get("ok") else 2
    except KeyboardInterrupt:
        print(json.dumps({"ok": False, "error_code": "INTERRUPTED"}), file=sys.stderr)
        return 130
    except PromotionError as exc:
        print(json.dumps({"ok": False, "error_code": exc.code, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    except OSError:
        print(json.dumps({"ok": False, "error_code": "FILESYSTEM_ERROR"}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
