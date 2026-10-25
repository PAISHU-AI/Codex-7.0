#!/usr/bin/env python3
"""Focused regression coverage for A4 atomic publish and compensation."""

from __future__ import annotations

import importlib.util
import stat
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("a4_exact_executor.py")
SPEC = importlib.util.spec_from_file_location("a4_exact_executor", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class A4ExactExecutorTests(unittest.TestCase):
    def target_plan(self, source: Path, target: Path, pre: str, mode: int | None):
        return MODULE.TargetPlan(
            "test",
            source,
            target,
            MODULE.sha256_file(source),
            stat.S_IMODE(source.stat().st_mode),
            pre,
            mode,
        )

    def test_existing_target_is_atomically_replaced_then_compensated(self) -> None:
        with tempfile.TemporaryDirectory(prefix="a4-executor-test.") as raw:
            root = Path(raw)
            source, target = root / "portable.txt", root / "live.txt"
            source.write_text("portable bytes\n", encoding="utf-8")
            target.write_text("live bytes\n", encoding="utf-8")
            source.chmod(0o600)
            target.chmod(0o644)
            before = target.read_bytes()
            plan = self.target_plan(source, target, MODULE.sha256_file(target), 0o644)

            MODULE.atomic_publish(plan, source.read_bytes())

            self.assertEqual(target.read_bytes(), source.read_bytes())
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)
            MODULE.compensate([(plan, before)])
            self.assertEqual(target.read_bytes(), before)
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o644)

    def test_create_only_target_is_removed_only_during_its_own_compensation(self) -> None:
        with tempfile.TemporaryDirectory(prefix="a4-executor-test.") as raw:
            root = Path(raw)
            source, target = root / "portable.txt", root / "live.txt"
            source.write_text("portable bytes\n", encoding="utf-8")
            source.chmod(0o600)
            plan = self.target_plan(source, target, "missing", None)

            MODULE.atomic_publish(plan, source.read_bytes())

            self.assertTrue(target.exists())
            MODULE.compensate([(plan, None)])
            self.assertFalse(target.exists())

    def test_claim_can_follow_unrelated_approved_slice_progress(self) -> None:
        queue = {
            "revision": 116,
            "events": [
                {"event": "TASK_APPROVED", "task_id": "other-slice"},
                {"event": "TASK_CLAIMED", "task_id": "exact-slice"},
            ],
        }
        MODULE.validate_claim_after_preclaim(
            queue,
            {"queue_revision": 114},
            "exact-slice",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
