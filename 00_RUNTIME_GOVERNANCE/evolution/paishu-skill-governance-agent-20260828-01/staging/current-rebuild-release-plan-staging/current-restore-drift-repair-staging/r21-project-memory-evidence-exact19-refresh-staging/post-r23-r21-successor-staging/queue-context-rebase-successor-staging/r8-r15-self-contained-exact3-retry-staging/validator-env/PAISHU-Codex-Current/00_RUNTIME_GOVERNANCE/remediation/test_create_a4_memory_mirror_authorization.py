#!/usr/bin/env python3
"""Focused redacted tests for Durable A4 authorization packet creation."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("create_a4_memory_mirror_authorization.py")
SPEC = importlib.util.spec_from_file_location("a4_auth", SOURCE)
assert SPEC and SPEC.loader
AUTH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUTH)


class A4AuthorizationTests(unittest.TestCase):
    def test_durable_targets_require_exact_thirty(self) -> None:
        plan = {
            "schema_version": AUTH.PLAN_SCHEMA, "strategy": "mirror-portable-to-live",
            "mutation_contract": {"action_class": "A4"},
            "roots": {"live": "/tmp/live", "portable": "/tmp/portable"},
            "entries": [],
        }
        with self.assertRaises(AUTH.AuthorizationError):
            AUTH._durable_targets(plan)

    def test_private_writer_never_includes_fixture_prose(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "authorization.json"
            value = {
                "schema_version": AUTH.AUTHORIZATION_SCHEMA, "approved": True,
                "action_class": "A4", "plan_id": "memory-union-test",
                "plan_sha256": "sha256:" + "a" * 64,
                "target_realpaths": ["/tmp/live/target.md"],
            }
            digest = AUTH.write_exclusive(value, output.resolve())
            self.assertEqual(len(digest), 64)
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            self.assertNotIn("FIXTURE-PROSE-MUST-NOT-PERSIST", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
