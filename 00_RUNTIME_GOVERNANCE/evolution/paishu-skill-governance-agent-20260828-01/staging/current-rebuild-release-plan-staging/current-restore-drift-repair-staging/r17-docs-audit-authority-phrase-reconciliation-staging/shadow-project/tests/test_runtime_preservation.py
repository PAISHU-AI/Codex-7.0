#!/usr/bin/env python3
"""Regression tests for exact Live-only runtime preservation."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
AUDIT_PATH = PROJECT / "scripts/audit_portable_runtime.py"


def load_audit_module():
    spec = importlib.util.spec_from_file_location("audit_portable_runtime", AUDIT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("audit module unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RuntimePreservationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.audit = load_audit_module()

    def test_contract_lists_only_exact_live_only_agent_files(self) -> None:
        contract = self.audit.load_runtime_preservation_contract()
        self.assertTrue(contract["ok"], contract)
        self.assertEqual(
            contract["preserved_live_only_files"],
            [
                "paishu-ceo-agent/task_queue.py",
                "paishu-ceo-agent/test_queue_e2e.py",
            ],
        )

    def test_filter_accepts_only_configured_regular_file_target_only_diffs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            live_root = Path(directory)
            original_live_root = self.audit.LIVE_CUSTOM_AGENTS
            self.audit.LIVE_CUSTOM_AGENTS = live_root
            try:
                allowed = live_root / "paishu-ceo-agent/task_queue.py"
                allowed.parent.mkdir(parents=True)
                allowed.write_text("preserve\n", encoding="utf-8")
                diffs = [
                    f"Only in {allowed.parent}: task_queue.py",
                    f"Only in {allowed.parent}: unexpected.py",
                    f"Files {allowed.parent / 'scripts/task_queue.py'} and portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py differ",
                ]
                blocking, accepted, errors = self.audit.filter_preserved_custom_agent_diffs(
                    diffs,
                    {
                        "preserved_live_only_files": [
                            "paishu-ceo-agent/task_queue.py",
                            "paishu-ceo-agent/test_queue_e2e.py",
                        ]
                    },
                )
            finally:
                self.audit.LIVE_CUSTOM_AGENTS = original_live_root

        self.assertEqual(accepted, [diffs[0]])
        self.assertEqual(blocking, diffs[1:])
        self.assertEqual(errors, [])

    def test_filter_rejects_preserved_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            live_root = Path(directory)
            original_live_root = self.audit.LIVE_CUSTOM_AGENTS
            self.audit.LIVE_CUSTOM_AGENTS = live_root
            try:
                allowed = live_root / "paishu-ceo-agent/task_queue.py"
                allowed.parent.mkdir(parents=True)
                allowed.symlink_to(Path("/tmp"))
                diff = f"Only in {allowed.parent}: task_queue.py"
                blocking, accepted, errors = self.audit.filter_preserved_custom_agent_diffs(
                    [diff],
                    {"preserved_live_only_files": ["paishu-ceo-agent/task_queue.py"]},
                )
            finally:
                self.audit.LIVE_CUSTOM_AGENTS = original_live_root

        self.assertEqual(accepted, [])
        self.assertEqual(blocking, [diff])
        self.assertEqual(errors, ["preserved_live_only_file_not_regular:paishu-ceo-agent/task_queue.py"])


if __name__ == "__main__":
    unittest.main()
