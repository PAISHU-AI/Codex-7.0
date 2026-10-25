from __future__ import annotations

import importlib.util
import hashlib
import json
import os
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/task_queue.py"
CATALOG = AGENT / "contracts/executable-task-catalog.json"
SPEC = importlib.util.spec_from_file_location("task_queue_e2e", SCRIPT)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)
EXACT14_SPEC = importlib.util.spec_from_file_location(
    "exact14_manifest_e2e", AGENT / "scripts/exact_manifest_transaction.py",
)
EXACT14 = importlib.util.module_from_spec(EXACT14_SPEC)
assert EXACT14_SPEC and EXACT14_SPEC.loader
EXACT14_SPEC.loader.exec_module(EXACT14)
VALIDATOR_SCRIPT = AGENT / "scripts/validate_ceo_run.py"
VALIDATOR_SPEC = importlib.util.spec_from_file_location(
    "validate_ceo_run_e2e", VALIDATOR_SCRIPT,
)
VALIDATOR = importlib.util.module_from_spec(VALIDATOR_SPEC)
assert VALIDATOR_SPEC and VALIDATOR_SPEC.loader
VALIDATOR_SPEC.loader.exec_module(VALIDATOR)


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def packet(task_id: str, *, finding: bool = False) -> dict:
    result = {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": "Synthetic E2E evidence packet.",
        "evidence_refs": [f"EV-{task_id}"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": finding,
    }
    if finding:
        result["verification_evidence"] = [f"EV-VERIFY-{task_id}"]
    return result


