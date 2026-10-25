from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT_ROOT / "scripts/validate_capability_matrix.py"
SPEC = importlib.util.spec_from_file_location("capability_matrix_validator", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class CapabilityMatrixValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "project"
        target = self.root / "portable-runtime/.codex/agents/paishu-ceo-agent"
        target.parent.mkdir(parents=True)
        shutil.copytree(AGENT_ROOT, target)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_success_packet_is_schema_bound_and_redacted(self) -> None:
        refs = MODULE.validate(self.root.resolve())
        packet = MODULE.receipt(ok=True, evidence_refs=refs)
        self.assertEqual(packet["schema_version"], MODULE.RECEIPT_SCHEMA)
        self.assertTrue(packet["ok"])
        self.assertEqual(packet["domains"], ["G11", "G12"])
        self.assertFalse(packet["sensitive_data_included"])
        self.assertFalse(packet["raw_session_content_included"])
        self.assertFalse(packet["runtime_mutation"])
        self.assertTrue(all(str(self.root) not in ref for ref in refs))

    def test_controlled_failure_is_parseable_and_uses_stable_code(self) -> None:
        catalog_path = self.root / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        task = next(item for item in catalog["tasks"] if item["id"] == MODULE.TASK_ID)
        task["domains"] = ["G11"]
        catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
        with self.assertRaisesRegex(MODULE.CapabilityMatrixError, "CAPABILITY_MATRIX_STATUS_TASK_DRIFT"):
            MODULE.validate(self.root.resolve())
        packet = MODULE.receipt(
            ok=False,
            evidence_refs=[],
            error_class="validation",
            error_code="CAPABILITY_MATRIX_STATUS_TASK_DRIFT",
        )
        self.assertEqual(packet["status"], "controlled_failure")
        self.assertEqual(packet["error_code"], "CAPABILITY_MATRIX_STATUS_TASK_DRIFT")

    def test_empty_stdout_is_rejected_with_stable_protocol_error(self) -> None:
        with self.assertRaisesRegex(MODULE.CapabilityMatrixError, "CAPABILITY_MATRIX_EMPTY_OUTPUT"):
            MODULE.validate_stdout_contract(0, b"")

    def test_stdout_contract_accepts_success_and_controlled_failure(self) -> None:
        success = MODULE.receipt(ok=True, evidence_refs=["scope:G11-G12"])
        failure = MODULE.receipt(
            ok=False,
            evidence_refs=[],
            error_class="validation",
            error_code="CAPABILITY_MATRIX_STATUS_TASK_DRIFT",
        )
        self.assertTrue(MODULE.validate_stdout_contract(0, json.dumps(success).encode())["ok"])
        self.assertFalse(MODULE.validate_stdout_contract(1, json.dumps(failure).encode())["ok"])

    def test_cli_exit_code_and_stdout_contract_cover_success_and_task_drift(self) -> None:
        command = [
            sys.executable,
            "-B",
            str(self.root / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_capability_matrix.py"),
            "--project-root",
            str(self.root),
        ]
        success = subprocess.run(command, capture_output=True, check=False)
        self.assertEqual(success.returncode, 0)
        self.assertTrue(MODULE.validate_stdout_contract(success.returncode, success.stdout)["ok"])

        catalog_path = self.root / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        task = next(item for item in catalog["tasks"] if item["id"] == MODULE.TASK_ID)
        task["domains"] = ["G11"]
        catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
        failure = subprocess.run(command, capture_output=True, check=False)
        self.assertEqual(failure.returncode, 1)
        packet = MODULE.validate_stdout_contract(failure.returncode, failure.stdout)
        self.assertEqual(packet["error_code"], "CAPABILITY_MATRIX_STATUS_TASK_DRIFT")


if __name__ == "__main__":
    unittest.main()
