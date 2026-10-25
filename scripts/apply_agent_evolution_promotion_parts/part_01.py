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
