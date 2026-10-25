#!/usr/bin/env python3
"""Regression tests for the read-only PAISHU runtime health dashboard."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "paishu_runtime_health.py"
SPEC = importlib.util.spec_from_file_location("paishu_runtime_health", SCRIPT)
assert SPEC and SPEC.loader
HEALTH = importlib.util.module_from_spec(SPEC)
sys.modules["paishu_runtime_health"] = HEALTH
SPEC.loader.exec_module(HEALTH)


def write(path: Path, text: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class RuntimeHealthTests(unittest.TestCase):
    def test_report_is_read_only_and_reports_parity_surfaces(self) -> None:
        with tempfile.TemporaryDirectory() as root_dir, tempfile.TemporaryDirectory() as home_dir:
            root = Path(root_dir)
            home = Path(home_dir)
            write(root / "00_RUNTIME_GOVERNANCE/state/runtime-version.json", json.dumps({
                "runtime_version": "6.0",
                "runtime_authority_domain": "canonical-portable",
                "portable_runtime_authority": "portable-runtime",
                "active_prompt_files": {"runtime": "runtime.md", "full": "full.md"},
            }))
            write(root / "portable-runtime/.codex/skills/demo/SKILL.md", "# Demo")
            write(home / ".codex/skills/demo/SKILL.md", "# Demo")
            write(root / "portable-runtime/.codex/memories/memory.md", "one")
            write(home / ".codex/memories/memory.md", "one")
            write(root / "portable-runtime/.codex/agents/paishu-ceo-agent.toml", "name='paishu-ceo-agent'")
            write(home / ".codex/agents/paishu-ceo-agent.toml", "name='paishu-ceo-agent'")
            write(root / "portable-runtime/.agents/skills/agent-demo/SKILL.md", "# Agent Demo")
            write(home / ".agents/skills/agent-demo/SKILL.md", "# Agent Demo")
            write(root / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip", "payload")
            digest = HEALTH.sha256_file(root / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip")
            write(root / "输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt", f"{digest}  PAISHU-Codex-Current.zip\n")
            write(root / "00_RUNTIME_GOVERNANCE/queues/queue-demo.json", json.dumps({"state": "CLOSED", "queue_id": "queue-demo"}))

            report = HEALTH.build_report(root, home)

        self.assertEqual(report["schema"], "paishu-runtime-health/v1")
        self.assertIs(report["mutation_authority"], False)
        self.assertEqual(report["runtime_version"], "6.0")
        self.assertEqual({item["name"] for item in report["parity"]}, {"codex_skills", "codex_memories", "custom_agents", "agent_skills"})
        self.assertTrue(all(item["status"] == "PASS" for item in report["parity"]))
        self.assertEqual(report["current_package"]["checksum_status"], "PASS")
        self.assertTrue(report["current_package"]["location"].endswith("输出/资产包工作区/Current"))
        self.assertEqual(report["current_package"]["release_gate_status"], "NOT_RUN_BY_HEALTH")
        self.assertEqual(report["overall_status"], "PASS")

    def test_cli_prints_markdown_without_run_checks_flag(self) -> None:
        completed = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--format", "markdown"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("# PAISHU Runtime Health", completed.stdout)
        self.assertIn("## Not Run By Design", completed.stdout)
        help_text = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--help"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        self.assertNotIn("--run-release-checks", help_text)

    def test_source_does_not_expose_mutation_or_subprocess_primitives(self) -> None:
        source = SCRIPT.read_text(encoding="utf-8")
        forbidden = [
            ".write_text(",
            ".write_bytes(",
            ".unlink(",
            ".rename(",
            ".replace(",
            "rmtree(",
            "subprocess.",
            "os.remove",
            "os.rename",
            "shutil.",
        ]
        for needle in forbidden:
            self.assertNotIn(needle, source)


if __name__ == "__main__":
    unittest.main()
