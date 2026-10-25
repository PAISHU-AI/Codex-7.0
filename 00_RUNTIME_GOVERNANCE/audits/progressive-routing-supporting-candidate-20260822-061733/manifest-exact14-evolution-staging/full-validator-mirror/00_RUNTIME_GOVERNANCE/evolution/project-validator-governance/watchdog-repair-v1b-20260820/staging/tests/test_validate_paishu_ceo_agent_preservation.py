"""Regression tests for CEO Agent Live-only preservation validation."""

from __future__ import annotations

import importlib.util
import hashlib
import json
import subprocess
import tempfile
import unittest
from unittest import mock
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_paishu_ceo_agent.py"
SPEC = importlib.util.spec_from_file_location("validate_paishu_ceo_agent", SCRIPT)
VALIDATOR = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(VALIDATOR)


class ValidatePaishuCeoAgentPreservationTests(unittest.TestCase):
    def test_resource_tree_accepts_exact_preserved_live_only_files(self) -> None:
        with tempfile.TemporaryDirectory(prefix="paishu-ceo-preserve-") as name:
            root = Path(name)
            portable = root / "portable"
            live = root / "live"
            contract = root / "runtime-preservation-contract.json"
            portable.mkdir()
            live.mkdir()
            (portable / "AGENT_RUNTIME.md").write_text("same\n", encoding="utf-8")
            (live / "AGENT_RUNTIME.md").write_text("same\n", encoding="utf-8")
            task_source = root / "task_queue.py.source"
            test_source = root / "test_queue_e2e.py.source"
            task_source.write_text("preserve-task\n", encoding="utf-8")
            test_source.write_text("preserve-test\n", encoding="utf-8")
            (live / "task_queue.py").write_text("preserve-task\n", encoding="utf-8")
            (live / "test_queue_e2e.py").write_text("preserve-test\n", encoding="utf-8")
            contract.write_text(
                json.dumps(
                    {
                        "schema_version": "paishu-runtime-preservation-contract-v2",
                        "authority": "portable-runtime",
                        "surface": "custom_agents",
                        "delete_authority": False,
                        "conflicts_allowed": False,
                        "symlink_allowed": False,
                        "preserved_live_only_files": [
                            {
                                "relative_path": "paishu-ceo-agent/task_queue.py",
                                "source_path": str(task_source),
                                "expected_sha256": hashlib.sha256(
                                    task_source.read_bytes()
                                ).hexdigest(),
                                "max_bytes": 2048,
                                "target_canonical_path": "paishu-ceo-agent/scripts/task_queue.py",
                            },
                            {
                                "relative_path": "paishu-ceo-agent/test_queue_e2e.py",
                                "source_path": str(test_source),
                                "expected_sha256": hashlib.sha256(
                                    test_source.read_bytes()
                                ).hexdigest(),
                                "max_bytes": 2048,
                                "target_canonical_path": "paishu-ceo-agent/tests/test_queue_e2e.py",
                            },
                        ],
                    }
                ),
                encoding="utf-8",
            )

            original_resources = VALIDATOR.AGENT_RESOURCES
            original_contract = VALIDATOR.RUNTIME_PRESERVATION_CONTRACT
            try:
                VALIDATOR.AGENT_RESOURCES = portable
                VALIDATOR.RUNTIME_PRESERVATION_CONTRACT = contract
                errors: list[str] = []
                self.assertTrue(VALIDATOR.resource_tree_parity(live, errors))
                self.assertEqual(errors, [])

                (live / "task_queue.py").write_text("drift\n", encoding="utf-8")
                self.assertFalse(VALIDATOR.resource_tree_parity(live, errors := []))
                self.assertIn("hash mismatch", "\n".join(errors))
                (live / "task_queue.py").write_text("preserve-task\n", encoding="utf-8")

                (live / "unexpected.py").write_text("nope\n", encoding="utf-8")
                self.assertFalse(VALIDATOR.resource_tree_parity(live, errors := []))
                self.assertIn("unexpected.py", errors[0])
            finally:
                VALIDATOR.AGENT_RESOURCES = original_resources
                VALIDATOR.RUNTIME_PRESERVATION_CONTRACT = original_contract


class WatchdogClassificationTests(unittest.TestCase):
    def run_with(self, outcome):
        original = VALIDATOR.AGENT_RESOURCES
        try:
            VALIDATOR.AGENT_RESOURCES = Path(__file__).resolve().parents[1]
            def fake_run(*_args, **_kwargs):
                if isinstance(outcome, BaseException):
                    raise outcome
                return outcome
            with mock.patch.object(VALIDATOR.subprocess, "run", side_effect=fake_run):
                return VALIDATOR.run_tests()
        finally:
            VALIDATOR.AGENT_RESOURCES = original

    def test_success_and_nonzero_preserve_existing_semantics(self):
        success = subprocess.CompletedProcess([], 0, "Ran 201 tests\nOK\n", "")
        self.assertEqual(self.run_with(success), (201, None))
        failed = subprocess.CompletedProcess([], 1, "Ran 7 tests\n", "bad")
        count, error = self.run_with(failed)
        self.assertEqual(count, 7)
        self.assertIn("bad", error)

    def test_timeout_preserves_partial_count_without_false_success(self):
        error = subprocess.TimeoutExpired([], 120, output="Ran 714 tests\n", stderr="")
        count, detail = self.run_with(error)
        self.assertEqual(count, 714)
        self.assertIn("UNIT_TEST_TIMEOUT", detail)
        self.assertIn("partial_count=714", detail)
        self.assertIsNotNone(detail)

    def test_timeout_without_count_is_distinct_failure(self):
        error = subprocess.TimeoutExpired([], 120, output="", stderr="")
        count, detail = self.run_with(error)
        self.assertEqual(count, 0)
        self.assertIn("UNIT_TEST_TIMEOUT", detail)
        self.assertIn("partial_count=0", detail)


if __name__ == "__main__":
    unittest.main()
