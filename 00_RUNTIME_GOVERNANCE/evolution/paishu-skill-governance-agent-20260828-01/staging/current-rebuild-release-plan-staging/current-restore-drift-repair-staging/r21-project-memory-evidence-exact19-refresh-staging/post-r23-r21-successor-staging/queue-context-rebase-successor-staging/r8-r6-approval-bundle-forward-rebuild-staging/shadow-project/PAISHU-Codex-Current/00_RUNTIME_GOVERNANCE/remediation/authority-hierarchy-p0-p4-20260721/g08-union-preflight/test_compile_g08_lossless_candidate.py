#!/usr/bin/env python3
"""Regression tests for the isolated, no-authority G08 candidate compiler."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
PREFLIGHT = HERE / "g08_union_preflight.py"
COMPILER = HERE / "compile_g08_lossless_candidate.py"
UNION = HERE.parents[3] / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py"


class G08LosslessCandidateTests(unittest.TestCase):
    def test_compiles_live_only_and_preserves_both_conflict_sequences(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            live, portable, output = root / "live", root / "portable", root / "out"
            for directory in (live, portable, output):
                directory.mkdir()
            live_memory = "before\nlive-only\nafter\n"
            portable_memory = "before\nportable-only\nafter\n"
            (live / "MEMORY.md").write_text(live_memory, encoding="utf-8")
            (portable / "MEMORY.md").write_text(portable_memory, encoding="utf-8")
            (live / "rollout_summaries").mkdir()
            (live / "rollout_summaries/live.md").write_text("live rollout\n", encoding="utf-8")
            preflight = subprocess.run([
                sys.executable, "-B", str(PREFLIGHT), "--union-script", str(UNION),
                "--live-root", str(live.resolve()), "--portable-root", str(portable.resolve()),
                "--audit-output", str((output / "audit.json").resolve()),
                "--plan-output", str((output / "plan.json").resolve()),
            ], capture_output=True, text=True, check=False)
            self.assertEqual(preflight.returncode, 0, preflight.stderr)
            candidate = output / "candidate"
            compile_result = subprocess.run([
                sys.executable, "-B", str(COMPILER), "--union-script", str(UNION),
                "--live-root", str(live.resolve()), "--portable-root", str(portable.resolve()),
                "--audit", str((output / "audit.json").resolve()), "--plan", str((output / "plan.json").resolve()),
                "--candidate-root", str(candidate.resolve()), "--manifest", str((output / "manifest.json").resolve()),
            ], capture_output=True, text=True, check=False)
            self.assertEqual(compile_result.returncode, 0, compile_result.stderr)
            merged = (candidate / "portable-memory/MEMORY.md").read_text(encoding="utf-8")
            self.assertIn("live-only", merged)
            self.assertIn("portable-only", merged)
            self.assertTrue((candidate / "portable-memory/rollout_summaries/live.md").is_file())
            manifest_text = (output / "manifest.json").read_text(encoding="utf-8")
            self.assertNotIn("live-only", manifest_text)
            manifest = json.loads(manifest_text)
            self.assertFalse(manifest["runtime_mutation_performed"])
            self.assertFalse(manifest["live_or_portable_runtime_written"])
            conflict = next(row for row in manifest["entries"] if row["relative_path"] == "MEMORY.md")
            self.assertTrue(conflict["proof"]["live_source_subsequence_preserved"])
            self.assertTrue(conflict["proof"]["portable_source_subsequence_preserved"])


if __name__ == "__main__":
    unittest.main()
