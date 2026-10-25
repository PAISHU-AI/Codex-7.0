#!/usr/bin/env python3
"""Regression tests for current G15 Portable-to-Live preflight inventory."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("g15_current_live_mirror_preflight.py")
SPEC = importlib.util.spec_from_file_location("g15_current_preflight", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class G15CurrentLiveMirrorPreflightTests(unittest.TestCase):
    def test_only_governed_regular_source_differences_become_targets(self) -> None:
        with tempfile.TemporaryDirectory(prefix="g15-current-preflight.") as raw:
            root = Path(raw).resolve()
            source, target = root / "portable", root / "live"
            source.mkdir()
            target.mkdir()
            governed = source / "owner" / "contract.md"
            governed.parent.mkdir()
            governed.write_text("portable\n", encoding="utf-8")
            (target / "owner").mkdir()
            (target / "owner" / "contract.md").write_text("live\n", encoding="utf-8")
            cache = source / "owner" / "__pycache__" / "contract.cpython-314.pyc"
            cache.parent.mkdir()
            cache.write_bytes(b"derived")
            (source / "owner" / "legacy.pyo").write_bytes(b"derived")
            managed = source / ".system" / "managed.txt"
            managed.parent.mkdir()
            managed.write_text("managed\n", encoding="utf-8")

            rows = MODULE.inventory_group(source, target, "codex_skills")

            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["relative_path"], "owner/contract.md")
            self.assertEqual(rows[0]["target_pre_sha256"], MODULE.sha256_file(target / "owner" / "contract.md"))

    def test_live_only_governed_file_is_reported_for_a_separate_disposition(self) -> None:
        with tempfile.TemporaryDirectory(prefix="g15-current-preflight.") as raw:
            root = Path(raw).resolve()
            source, target = root / "portable", root / "live"
            source.mkdir()
            target.mkdir()
            (target / "owner").mkdir()
            (target / "owner" / "live-only.md").write_text("live only\n", encoding="utf-8")

            self.assertEqual(
                MODULE.live_only_files(source, target, "agents"),
                ["owner/live-only.md"],
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
