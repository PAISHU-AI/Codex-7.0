#!/usr/bin/env python3
"""Focused tests for no-prose Portable A3 promotion mechanics."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("execute_portable_memory_promotions.py")
SPEC = importlib.util.spec_from_file_location("promotion", SOURCE)
assert SPEC and SPEC.loader
PROMOTION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROMOTION)


class PortablePromotionTests(unittest.TestCase):
    def test_preflight_result_has_no_memory_prose(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            live, portable = root / "live", root / "portable"
            live.mkdir(); portable.mkdir()
            source = live / "candidate.md"; source.write_bytes(b"FIXTURE-PROSE-MUST-NOT-PERSIST")
            target = portable / "candidate.md"
            plan = {
                "schema": PROMOTION.PLAN_SCHEMA,
                "targets": [{
                    "source": {"realpath": str(source), "pre_hash": PROMOTION.sha256_file(source), "pre_mode": "0644"},
                    "target": {"realpath": str(target), "pre_hash": "missing", "pre_mode": "missing"},
                }],
            }
            plan_path = root / "plan.json"; plan_path.write_text(json.dumps(plan), encoding="utf-8")
            result = PROMOTION.preflight_result(plan_path.resolve())
            encoded = json.dumps(result, sort_keys=True)
            self.assertNotIn("FIXTURE-PROSE-MUST-NOT-PERSIST", encoded)
            self.assertFalse(result["runtime_mutation"])

    def test_existing_target_fails_before_apply(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "portable" / "candidate.md"
            target.parent.mkdir(parents=True); target.write_bytes(b"already-exists")
            with self.assertRaises(PROMOTION.PromotionError):
                PROMOTION._verify_path({"realpath": str(target), "pre_hash": "missing", "pre_mode": "missing"}, source=False)


if __name__ == "__main__":
    unittest.main()
