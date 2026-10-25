#!/usr/bin/env python3
"""Focused tests for the exact memory-remediation plan; fixture prose must not leak."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).parent


def load(name: str):
    path = ROOT / name
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REVIEW = load("generic_memory_source_review.py")
PLAN = load("prepare_memory_remediation_plan.py")


class PrepareMemoryRemediationPlanTests(unittest.TestCase):
    def write(self, root: Path, relative: str, content: bytes) -> None:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    def test_exact_metadata_plan_has_no_fixture_prose(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            portable, live = base / "portable", base / "live"
            portable.mkdir()
            live.mkdir()
            self.write(portable, "portable.md", b"PORTABLE-PROSE-MUST-NOT-PERSIST")
            self.write(live, "live.md", b"LIVE-PROSE-MUST-NOT-PERSIST")
            self.write(portable, "conflict.md", b"portable-conflict")
            self.write(live, "conflict.md", b"live-conflict")
            self.write(portable, "skills/protected.md", b"protected-prose")
            review = REVIEW.review(str(portable.resolve()), str(live.resolve()))
            review_path = base / "review.json"
            REVIEW.write_exclusive(review, str(review_path.resolve()))
            document = PLAN.build_plan(str(portable.resolve()), str(live.resolve()), review_path.resolve())
            encoded = json.dumps(document, ensure_ascii=True, sort_keys=True)
            for forbidden in ("PORTABLE-PROSE-MUST-NOT-PERSIST", "LIVE-PROSE-MUST-NOT-PERSIST", "protected-prose"):
                self.assertNotIn(forbidden, encoded)
            self.assertEqual(document["summary"]["target_count"], 4)
            self.assertEqual(document["summary"]["protected_target_count"], 1)
            output = base / "plan.json"
            digest = PLAN.write_exclusive(document, output.resolve())
            self.assertEqual(len(digest), 64)
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            binding = PLAN.build_target_bindings_result(output.resolve())
            self.assertEqual(binding["task_id"], "REMEDIATE-TARGET-BINDINGS")
            self.assertEqual(len(binding["finding_bindings"][0]["target_realpaths"]), 4)
            binding_encoded = json.dumps(binding, ensure_ascii=True, sort_keys=True)
            self.assertNotIn("PORTABLE-PROSE-MUST-NOT-PERSIST", binding_encoded)
            allowlist = PLAN.build_a4_mirror_allowlist(output.resolve(), review_path.resolve())
            self.assertEqual(allowlist["schema_version"], PLAN.ALLOWLIST_SCHEMA)
            self.assertEqual(len(allowlist["entries"]), 3)
            allowlist_encoded = json.dumps(allowlist, ensure_ascii=True, sort_keys=True)
            self.assertNotIn("PORTABLE-PROSE-MUST-NOT-PERSIST", allowlist_encoded)

    def test_stale_review_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            portable, live = base / "portable", base / "live"
            portable.mkdir()
            live.mkdir()
            self.write(portable, "portable.md", b"first")
            review = REVIEW.review(str(portable.resolve()), str(live.resolve()))
            review_path = base / "review.json"
            REVIEW.write_exclusive(review, str(review_path.resolve()))
            self.write(portable, "portable.md", b"changed")
            with self.assertRaises(PLAN.PlanError):
                PLAN.build_plan(str(portable.resolve()), str(live.resolve()), review_path.resolve())


if __name__ == "__main__":
    unittest.main()
