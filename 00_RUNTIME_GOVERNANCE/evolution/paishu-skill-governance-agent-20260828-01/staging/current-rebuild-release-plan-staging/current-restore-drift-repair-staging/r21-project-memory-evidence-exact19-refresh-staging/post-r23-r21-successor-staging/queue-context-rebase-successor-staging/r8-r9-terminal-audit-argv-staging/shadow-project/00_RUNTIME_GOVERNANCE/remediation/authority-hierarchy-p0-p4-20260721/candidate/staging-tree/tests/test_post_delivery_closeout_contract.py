#!/usr/bin/env python3
"""Regression tests for proposal-only post-delivery closeout."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MEMORY_SCRIPT = ROOT / "scripts/post_delivery_memory_update.py"
CLEAN_SCRIPT = ROOT / "scripts/clean_after_delivery.py"
CLOSEOUT_SCRIPT = ROOT / "scripts/post_delivery_closeout.sh"
SPEC = importlib.util.spec_from_file_location("post_delivery_memory_update", MEMORY_SCRIPT)
assert SPEC and SPEC.loader
MEMORY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MEMORY)


class PostDeliveryCloseoutContractTests(unittest.TestCase):
    def test_memory_note_is_proposal_only_and_exclusive(self) -> None:
        args = Namespace(
            title="test",
            summary="summary",
            deliverable=["artifact"],
            validation=["tests pass"],
            memory="durable note",
        )
        note = MEMORY.build_note(args, "20260721-000000-000000")
        self.assertIn("Mutation Authority: `false`", note)
        self.assertIn("Portable Promotion: pending", note)
        self.assertIn("Live Mirror: pending", note)
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            root = Path(directory) / "memory_staging/post-delivery"
            path = MEMORY.write_note(root, "proposal.md", note)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                MEMORY.write_note(root, "proposal.md", note)

    def test_cleanup_and_closeout_have_no_mutation_switch(self) -> None:
        clean = CLEAN_SCRIPT.read_text(encoding="utf-8")
        closeout = CLOSEOUT_SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn(".unlink(", clean)
        self.assertNotIn("rmtree(", clean)
        self.assertNotIn("--apply", clean)
        self.assertNotIn("--sync-live-memory", closeout)
        self.assertNotIn("--sync-portable-memory", closeout)
        self.assertNotIn("--apply-clean", closeout)
        self.assertIn("cleanup_owner=paishu-cleaner-agent", clean)


if __name__ == "__main__":
    unittest.main()
