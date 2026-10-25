from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import importlib.util
import json
import os
import plistlib
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = Path(os.environ.get("PAISHU_QUEUE_ENGINE_UNDER_TEST", AGENT / "scripts/task_queue.py")).resolve()
DURABLE_ENGINE_SHA256 = "sha256:" + hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
CATALOG = AGENT / "contracts/executable-task-catalog.json"
REGISTRY = AGENT / "contracts/internal-capability-registry.json"
SPEC = importlib.util.spec_from_file_location("task_queue", SCRIPT)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def result(task_id: str, outcome: str = "SUCCEEDED", *, mutation: bool = False, verification: bool = False) -> dict:
    value = {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": outcome,
        "redacted_summary": "Synthetic redacted result.",
        "evidence_refs": ["EV-SYNTHETIC"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": mutation,
    }
    if verification:
        value["verification_evidence"] = ["EV-VERIFY"]
    return value


