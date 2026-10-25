#!/usr/bin/env python3
"""Focused no-prose tests for the A3 memory-promotion authorization builder."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("create_a3_memory_promotion_authorization.py")
SPEC = importlib.util.spec_from_file_location("a3_auth", SOURCE)
assert SPEC and SPEC.loader
AUTH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUTH)


class A3AuthorizationTests(unittest.TestCase):
    def test_builds_private_no_prose_gate_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory = root / "portable" / "memories"
            memory.mkdir(parents=True)
            target = memory / "candidate.md"
            queue_path, plan_path = root / "queue.json", root / "plan.json"
            queue = {
                "queue_id": "queue-test", "revision": 9, "target_mode": "REMEDIATE",
                "catalog_sha256": "a" * 64, "plan_digest": "b" * 64,
                "target_bindings_digest": "c" * 64, "phase_slice_bindings_digest": "d" * 64,
                "tasks": {"REMEDIATE-APPROVAL-GATE": {"status": "WAITING_APPROVAL", "definition": {"kind": "approval-gate"}}},
            }
            plan = {"schema": AUTH.PLAN_SCHEMA, "targets": [{
                "action_class": "A3", "operation": "PROMOTE_LIVE_CANDIDATE_TO_PORTABLE",
                "target": {"root": "portable", "realpath": str(target), "pre_hash": "missing", "pre_mode": "missing"},
            }]}
            queue_path.write_text(json.dumps(queue), encoding="utf-8")
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            bundle, approval = AUTH.build_documents(queue_path.resolve(), plan_path.resolve(), "REMEDIATE-APPROVAL-GATE", 9)
            self.assertEqual(bundle["plan"]["targets"][0]["pre_sha256"], "missing")
            self.assertTrue(bundle["plan"]["scope"]["portable_only"])
            self.assertFalse(any(value for key, value in bundle["plan"]["scope"].items() if key != "portable_only"))
            encoded = json.dumps({"bundle": bundle, "approval": approval}, sort_keys=True)
            self.assertNotIn("MEMORY-PROSE-MUST-NOT-APPEAR", encoded)
            out = root / "bundle.json"
            digest = AUTH.write_exclusive(bundle, out.resolve())
            self.assertEqual(len(digest), 64)
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)

    def test_missing_target_drift_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "portable" / "memories" / "candidate.md"
            target.parent.mkdir(parents=True)
            target.write_text("fixture", encoding="utf-8")
            with self.assertRaises(AUTH.AuthorizationError):
                AUTH._target_prehash(target, "missing", "missing")

    def test_absent_immediate_parent_is_bound_but_not_created(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "portable" / "new-parent" / "candidate.md"
            target.parent.parent.mkdir(parents=True)
            self.assertEqual(
                AUTH._target_prehash(target, "missing", "missing"),
                str(target.parent),
            )


if __name__ == "__main__":
    unittest.main()
