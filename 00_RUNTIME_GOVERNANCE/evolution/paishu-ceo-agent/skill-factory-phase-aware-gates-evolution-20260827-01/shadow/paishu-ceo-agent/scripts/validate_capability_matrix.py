#!/usr/bin/env python3
"""Emit the redacted G11/G12 capability-surface inspection receipt."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


RECEIPT_SCHEMA = "paishu-ceo-agent/capability-matrix-inspection-receipt-v1"
TASK_ID = "STATUS-CAPABILITY-SURFACES"
DOMAINS = ["G11", "G12"]
DEFAULT_PROJECT_ROOT = Path(__file__).resolve().parents[5]


class CapabilityMatrixError(RuntimeError):
    def __init__(self, error_class: str, error_code: str) -> None:
        super().__init__(error_code)
        self.error_class = error_class
        self.error_code = error_code


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path, *, error_code: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CapabilityMatrixError("dependency", error_code) from exc
    if not isinstance(value, dict):
        raise CapabilityMatrixError("validation", error_code)
    return value


def validate(project_root: Path) -> list[str]:
    if not project_root.is_absolute() or project_root.is_symlink():
        raise CapabilityMatrixError("input", "CAPABILITY_MATRIX_PROJECT_ROOT_INVALID")
    try:
        project_root = project_root.resolve(strict=True)
    except OSError as exc:
        raise CapabilityMatrixError("dependency", "CAPABILITY_MATRIX_PROJECT_ROOT_UNAVAILABLE") from exc

    agent_root = project_root / "portable-runtime/.codex/agents/paishu-ceo-agent"
    catalog_path = agent_root / "contracts/executable-task-catalog.json"
    registry_path = agent_root / "contracts/internal-capability-registry.json"
    if not agent_root.is_dir() or agent_root.is_symlink():
        raise CapabilityMatrixError("dependency", "CAPABILITY_MATRIX_AGENT_ROOT_UNAVAILABLE")
    catalog = load_json(catalog_path, error_code="CAPABILITY_MATRIX_CATALOG_UNREADABLE")
    registry = load_json(registry_path, error_code="CAPABILITY_MATRIX_REGISTRY_UNREADABLE")
    tasks = catalog.get("tasks")
    if not isinstance(tasks, list):
        raise CapabilityMatrixError("validation", "CAPABILITY_MATRIX_TASKS_INVALID")
    task_map = {
        task.get("id"): task
        for task in tasks
        if isinstance(task, dict) and isinstance(task.get("id"), str)
    }
    status = task_map.get(TASK_ID)
    if not isinstance(status, dict):
        raise CapabilityMatrixError("validation", "CAPABILITY_MATRIX_STATUS_TASK_MISSING")
    expected_status = {
        "kind": "agent-inspection",
        "owner": "runtime-owner",
        "action_class": "A1",
        "depends_on": ["QUEUE-INIT"],
        "domains": DOMAINS,
        "handler": None,
    }
    if any(status.get(key) != value for key, value in expected_status.items()):
        raise CapabilityMatrixError("validation", "CAPABILITY_MATRIX_STATUS_TASK_DRIFT")
    protocol = status.get("inspection_protocol")
    expected_protocol = {
        "entrypoint": "scripts/validate_capability_matrix.py",
        "stdout_schema": RECEIPT_SCHEMA,
        "success_exit_code": 0,
        "controlled_failure_exit_code": 1,
        "empty_stdout_exit_code": 3,
        "empty_stdout_error_code": "CAPABILITY_MATRIX_EMPTY_OUTPUT",
    }
    if protocol != expected_protocol:
        raise CapabilityMatrixError("validation", "CAPABILITY_MATRIX_PROTOCOL_DRIFT")
    if registry.get("agent") != "paishu-ceo-agent":
        raise CapabilityMatrixError("validation", "CAPABILITY_MATRIX_REGISTRY_DRIFT")
    return [
        f"catalog-sha256:{sha256_file(catalog_path)}",
        f"capability-registry-sha256:{sha256_file(registry_path)}",
        "scope:G11-G12",
    ]


def receipt(*, ok: bool, evidence_refs: list[str], error_class: str | None = None, error_code: str | None = None) -> dict[str, Any]:
    return {
        "schema_version": RECEIPT_SCHEMA,
        "ok": ok,
        "task_id": TASK_ID,
        "inspection_kind": "agent-inspection",
        "domains": DOMAINS,
        "status": "passed" if ok else "controlled_failure",
        "redacted_summary": (
            "G11/G12 capability-surface contract passed with redacted local evidence."
            if ok else "G11/G12 capability-surface contract produced a controlled redacted failure."
        ),
        "evidence_refs": evidence_refs,
        "error_class": error_class,
        "error_code": error_code,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }


def validate_stdout_contract(return_code: int, stdout: bytes) -> dict[str, Any]:
    """Parse a validator result without accepting empty or non-schema stdout."""
    if not stdout.strip():
        raise CapabilityMatrixError("protocol", "CAPABILITY_MATRIX_EMPTY_OUTPUT")
    try:
        value = json.loads(stdout.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CapabilityMatrixError("protocol", "CAPABILITY_MATRIX_STDOUT_INVALID") from exc
    if not isinstance(value, dict) or value.get("schema_version") != RECEIPT_SCHEMA:
        raise CapabilityMatrixError("protocol", "CAPABILITY_MATRIX_STDOUT_SCHEMA_INVALID")
    expected_exit = 0 if value.get("ok") is True else 1
    if return_code != expected_exit:
        raise CapabilityMatrixError("protocol", "CAPABILITY_MATRIX_EXIT_CODE_DRIFT")
    return value


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=DEFAULT_PROJECT_ROOT)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        packet = receipt(ok=True, evidence_refs=validate(args.project_root))
        code = 0
    except CapabilityMatrixError as exc:
        packet = receipt(
            ok=False,
            evidence_refs=[],
            error_class=exc.error_class,
            error_code=exc.error_code,
        )
        code = 1
    try:
        sys.stdout.write(json.dumps(packet, sort_keys=True) + "\n")
        sys.stdout.flush()
    except (BrokenPipeError, OSError):
        print("CAPABILITY_MATRIX_EMPTY_OUTPUT", file=sys.stderr)
        return 3
    return code


if __name__ == "__main__":
    raise SystemExit(main())
