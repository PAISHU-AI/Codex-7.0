#!/usr/bin/env python3
"""Regression tests for exact G15 Live-mirror preflight inventory."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("generate_g08_g15_binding_result.py")
SPEC = importlib.util.spec_from_file_location("g15_preflight", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class G15LiveMirrorPreflightTests(unittest.TestCase):
    def test_derived_python_caches_are_not_live_mirror_targets(self) -> None:
        with tempfile.TemporaryDirectory(prefix="g15-live-mirror-test.") as raw:
            root = Path(raw).resolve()
            source, target = root / "source", root / "target"
            source.mkdir()
            target.mkdir()
            normal = source / "paishu-ceo-agent" / "scripts" / "task_queue.py"
            normal.parent.mkdir(parents=True)
            normal.write_text("# canonical\n", encoding="utf-8")
            cache = normal.parent / "__pycache__" / "task_queue.cpython-312.pyc"
            cache.parent.mkdir()
            cache.write_bytes(b"cache")
            (normal.parent / "legacy.pyo").write_bytes(b"cache")

            rows = MODULE.inventory_mirror(source, target, "agents")

            self.assertEqual(
                [row["relative_path"] for row in rows],
                ["paishu-ceo-agent/scripts/task_queue.py"],
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
