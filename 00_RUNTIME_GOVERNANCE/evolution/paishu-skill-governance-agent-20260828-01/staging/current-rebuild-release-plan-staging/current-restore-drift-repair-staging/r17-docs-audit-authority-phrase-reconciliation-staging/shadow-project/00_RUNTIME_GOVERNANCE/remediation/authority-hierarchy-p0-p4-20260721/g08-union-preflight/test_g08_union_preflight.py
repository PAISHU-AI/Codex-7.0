#!/usr/bin/env python3
"""Regression coverage for the isolated G08 no-authority preflight."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "g08_union_preflight.py"
UNION = HERE.parents[3] / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py"


class G08UnionPreflightTests(unittest.TestCase):
    def run_preflight(self, live: Path, portable: Path, output: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run([
            sys.executable, "-B", str(SCRIPT),
            "--union-script", str(UNION),
            "--live-root", str(live),
            "--portable-root", str(portable),
            "--audit-output", str(output / "audit.json"),
            "--plan-output", str(output / "plan.json"),
        ], capture_output=True, text=True, check=False)

    def test_emits_metadata_only_plan_and_fails_closed_on_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            live, portable, output = root / "live", root / "portable", root / "out"
            for directory in (live, portable, output):
                directory.mkdir()
            (live / "MEMORY.md").write_text("live-only-line\n", encoding="utf-8")
            (portable / "MEMORY.md").write_text("portable-only-line\n", encoding="utf-8")
            (live / "rollout_summaries").mkdir()
            (live / "rollout_summaries/run.md").write_text("live rollout\n", encoding="utf-8")
            (portable / "portable.md").write_text("portable record\n", encoding="utf-8")
            result = self.run_preflight(live.resolve(), portable.resolve(), output.resolve())
            self.assertEqual(result.returncode, 0, result.stderr)
            audit = json.loads((output / "audit.json").read_text(encoding="utf-8"))
            plan = json.loads((output / "plan.json").read_text(encoding="utf-8"))
            self.assertEqual(audit["classification_counts"]["same_path_conflict"], 1)
            self.assertEqual(audit["classification_counts"]["live_only"], 1)
            self.assertEqual(audit["classification_counts"]["portable_only"], 1)
            self.assertEqual(plan["status"], "manual_check")
            self.assertFalse(audit["memory_mutation_performed"])
            self.assertNotIn("live-only-line", (output / "audit.json").read_text(encoding="utf-8"))
            self.assertEqual((output / "audit.json").stat().st_mode & 0o777, 0o600)
            self.assertEqual((output / "plan.json").stat().st_mode & 0o777, 0o600)

    def test_secret_like_input_is_rejected_without_persisting_value(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            live, portable, output = root / "live", root / "portable", root / "out"
            for directory in (live, portable, output):
                directory.mkdir()
            secret = "api_key=abcdefghijklmnop1234567890"
            (live / "MEMORY.md").write_text(secret, encoding="utf-8")
            result = self.run_preflight(live.resolve(), portable.resolve(), output.resolve())
            self.assertEqual(result.returncode, 0, result.stderr)
            audit = (output / "audit.json").read_text(encoding="utf-8")
            plan = json.loads((output / "plan.json").read_text(encoding="utf-8"))
            self.assertNotIn(secret, audit)
            self.assertEqual(plan["status"], "manual_check")

    def test_symlink_root_is_rejected_before_outputs_exist(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            live, portable, output = root / "live", root / "portable", root / "out"
            for directory in (live, portable, output):
                directory.mkdir()
            (live / "MEMORY.md").write_text("safe\n", encoding="utf-8")
            symlink = root / "live-link"
            symlink.symlink_to(live, target_is_directory=True)
            result = self.run_preflight(symlink.absolute(), portable.absolute(), output.absolute())
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((output / "audit.json").exists())
            self.assertFalse((output / "plan.json").exists())


if __name__ == "__main__":
    unittest.main()
