"""Candidate-only validator for catalog-drift settled mutation receipts.

This module has no write surface.  It is staged outside Canonical Portable and
may only be integrated by a later independently approved evolution promotion.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any


MANIFEST_TASK_ID = "REMEDIATE-REFRESH-MANIFESTS"
MANIFEST_HANDLER = "generate-runtime-governance-manifests"
G15_FINDING_ID = "G15-CURRENT-PACKAGE-FRESHNESS"
CURRENT_PACKAGE_TARGETS = (
    "输出/资产包工作区/Current/PAISHU-Codex-Current.zip",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh.SHA256.txt",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt",
)
VERIFICATION_LABELS = {
    "zip-sha256",
    "zip-sidecar-sha256",
    "installer-sha256",
    "installer-sidecar-sha256",
    "prompt-sha256",
    "prompt-sidecar-sha256",
}
SHA256 = re.compile(r"[0-9a-f]{64}")


class SettledMutationError(ValueError):
    """Raised when a catalog-drift receipt is not narrowly settled."""


def settled_historical_engine_sha256(queue: dict[str, Any]) -> str:
    """Return the single engine frozen by persisted A3/A4 approvals.

    A later integration must pass this digest through a dedicated read-only
    validation parameter; it must not replace the active engine identity for a
    mutable Queue entrypoint.
    """
    engines: set[str] = set()
    tasks = queue.get("tasks")
    if not isinstance(tasks, dict):
        raise SettledMutationError("catalog-drift Queue tasks are invalid")
    for record in tasks.values():
        if not isinstance(record, dict):
            raise SettledMutationError("catalog-drift task record is invalid")
        definition = record.get("definition") or {}
        approval = record.get("approval")
        if (
            isinstance(approval, dict)
            and definition.get("action_class") in {"A3", "A4"}
        ):
            digest = approval.get("engine_sha256")
            if not isinstance(digest, str) or not SHA256.fullmatch(digest):
                raise SettledMutationError("catalog-drift approval engine identity is invalid")
            engines.add(digest)
    if len(engines) != 1:
        raise SettledMutationError("catalog-drift approvals do not bind one historical engine")
    return next(iter(engines))


def _canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _valid_common_result(result: Any, task_id: str) -> bool:
    if not isinstance(result, dict):
        return False
    required = {
        "schema_version", "task_id", "outcome", "redacted_summary",
        "evidence_refs", "sensitive_data_included",
        "raw_session_content_included", "runtime_mutation",
    }
    if not required.issubset(result) or set(result) - required - {"verification_evidence"}:
        return False
    return (
        result.get("schema_version") == "paishu-ceo-agent/task-result-v1"
        and result.get("task_id") == task_id
        and result.get("outcome") == "SUCCEEDED"
        and isinstance(result.get("redacted_summary"), str)
        and bool(result["redacted_summary"])
        and isinstance(result.get("evidence_refs"), list)
        and all(isinstance(item, str) for item in result["evidence_refs"])
        and result.get("sensitive_data_included") is False
        and result.get("raw_session_content_included") is False
        and result.get("runtime_mutation") is True
    )


def _settled_record(record: Any) -> bool:
    return (
        isinstance(record, dict)
        and record.get("status") == "SUCCEEDED"
        and record.get("lease") is None
    )


def _valid_manifest_refresh(task_id: str, record: dict[str, Any]) -> bool:
    definition = record.get("definition")
    result = record.get("result")
    return (
        task_id == MANIFEST_TASK_ID
        and _settled_record(record)
        and isinstance(definition, dict)
        and definition.get("id") == task_id
        and definition.get("handler") == MANIFEST_HANDLER
        and definition.get("kind") == "command"
        and _valid_common_result(result, task_id)
        and "verification_evidence" not in result
    )


def _expected_targets(queue: dict[str, Any]) -> list[str]:
    root = Path(queue.get("project_root", ""))
    if not root.is_absolute():
        return []
    return [str((root / relative).resolve()) for relative in CURRENT_PACKAGE_TARGETS]


def _valid_verification_evidence(value: Any) -> bool:
    if not isinstance(value, list) or len(value) != len(VERIFICATION_LABELS):
        return False
    parsed: dict[str, str] = {}
    for item in value:
        if not isinstance(item, str) or ":" not in item:
            return False
        label, digest = item.split(":", 1)
        if label in parsed or label not in VERIFICATION_LABELS or not SHA256.fullmatch(digest):
            return False
        parsed[label] = digest
    return set(parsed) == VERIFICATION_LABELS


def _valid_current_slice(queue: dict[str, Any], task_id: str, record: dict[str, Any]) -> bool:
    definition = record.get("definition")
    if not isinstance(definition, dict):
        return False
    binding = definition.get("phase_slice_binding")
    result = record.get("result")
    expected = _expected_targets(queue)
    targets = binding.get("target_realpaths") if isinstance(binding, dict) else None
    return (
        task_id.startswith("REMEDIATE-SLICE-")
        and _settled_record(record)
        and definition.get("id") == task_id
        and definition.get("kind") == "finding-remediation-slice"
        and definition.get("action_class") == "A4"
        and isinstance(binding, dict)
        and binding.get("phase") == "A4"
        and binding.get("user_action_class") == "A2"
        and binding.get("parent_finding_id") == G15_FINDING_ID
        and isinstance(targets, list)
        and len(targets) == len(expected)
        and len(set(targets)) == len(targets)
        and set(targets) == set(expected)
        and _valid_common_result(result, task_id)
        and _valid_verification_evidence(result.get("verification_evidence"))
    )


def catalog_drift_receipt_hashes(queue: dict[str, Any]) -> list[dict[str, str]]:
    """Return receipt hashes while allowing only two settled mutation classes."""
    tasks = queue.get("tasks")
    if not isinstance(tasks, dict):
        raise SettledMutationError("catalog-drift Queue tasks are invalid")
    rows: list[dict[str, str]] = []
    for task_id in sorted(tasks):
        record = tasks[task_id]
        result = record.get("result") if isinstance(record, dict) else None
        if result is None:
            continue
        if not isinstance(result, dict):
            raise SettledMutationError("catalog-drift task result is invalid")
        if result.get("runtime_mutation") is not False:
            allowed = (
                _valid_manifest_refresh(task_id, record)
                or _valid_current_slice(queue, task_id, record)
            )
            if not allowed:
                raise SettledMutationError(
                    "catalog-drift successor termination forbids unsettled runtime mutation"
                )
        rows.append({
            "task_id": task_id,
            "result_sha256": hashlib.sha256(_canonical_json(result)).hexdigest(),
        })
    return rows
