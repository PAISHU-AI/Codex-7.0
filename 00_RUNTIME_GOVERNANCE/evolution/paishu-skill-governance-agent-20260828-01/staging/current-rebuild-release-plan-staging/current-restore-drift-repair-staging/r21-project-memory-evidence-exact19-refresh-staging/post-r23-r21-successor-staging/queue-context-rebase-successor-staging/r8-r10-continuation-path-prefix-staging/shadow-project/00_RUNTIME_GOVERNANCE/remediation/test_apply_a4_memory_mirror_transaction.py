#!/usr/bin/env python3
"""Focused safety tests for the A4 transaction result boundary."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("apply_a4_memory_mirror_transaction.py")
SPEC = importlib.util.spec_from_file_location("a4_transaction", SOURCE)
assert SPEC and SPEC.loader
TRANSACTION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TRANSACTION)


class A4TransactionTests(unittest.TestCase):
    def test_results_never_persist_fixture_prose(self) -> None:
        plan = {"plan_sha256": "sha256:" + "a" * 64}
        value = TRANSACTION.task_result("REMEDIATE-SLICE-test", 7, plan, succeeded=True)
        encoded = json.dumps(value, sort_keys=True)
        self.assertNotIn("FIXTURE-PROSE-MUST-NOT-PERSIST", encoded)
        self.assertTrue(value["runtime_mutation"])
        self.assertFalse(value["raw_session_content_included"])

    def test_result_writer_is_private_and_exclusive(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "result.json"
            digest = TRANSACTION.write_exclusive({"ok": True}, output.resolve())
            self.assertEqual(len(digest), 64)
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(TRANSACTION.TransactionError):
                TRANSACTION.write_exclusive({"ok": True}, output.resolve())


if __name__ == "__main__":
    unittest.main()
