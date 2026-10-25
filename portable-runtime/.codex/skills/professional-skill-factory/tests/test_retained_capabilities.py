from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCANNER = ROOT / "scripts/audit_next_read.py"
STATE_TOOL = ROOT / "scripts/pipeline_state.py"


class RetainedCapabilityTests(unittest.TestCase):
    def run_tool(self, script: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, "-B", str(script), *args], capture_output=True, text=True, timeout=30)

    def test_navigation_auditor_accepts_chain_and_rejects_dead_link(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "fixture"
            root.mkdir()
            skill = root / "SKILL.md"
            skill.write_text("# Fixture\n\n## 📍 Next-Read Recommendations\n\n🧭 `fixture > done` · 契约回执：已完成\n\n- → 回主控 [SKILL.md](SKILL.md)\n", encoding="utf-8")
            passed = self.run_tool(SCANNER, str(root))
            self.assertEqual(passed.returncode, 0, passed.stdout + passed.stderr)
            skill.write_text(skill.read_text().replace("(SKILL.md)", "(missing.md)"), encoding="utf-8")
            failed = self.run_tool(SCANNER, str(root))
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("Dead links", failed.stdout)

    def test_multi_skill_state_detects_source_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "source.txt"
            source.write_text("first version", encoding="utf-8")
            output = base / "build"
            init = self.run_tool(STATE_TOOL, "init", "--source", str(source), "--source-id", "source-1", "--source-kind", "book", "--output-root", str(output), "--workflow-sha256", "a" * 64, "--rules-digest", "b" * 64)
            self.assertEqual(init.returncode, 0, init.stdout + init.stderr)
            state = output / "PIPELINE_STATE.json"
            check = self.run_tool(STATE_TOOL, "verify", "--state", str(state), "--source", str(source))
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
            self.assertTrue(json.loads(check.stdout)["resumable"])
            source.write_text("changed source", encoding="utf-8")
            drift = self.run_tool(STATE_TOOL, "verify", "--state", str(state), "--source", str(source))
            self.assertNotEqual(drift.returncode, 0)
            self.assertFalse(json.loads(drift.stdout)["resumable"])


if __name__ == "__main__":
    unittest.main()
