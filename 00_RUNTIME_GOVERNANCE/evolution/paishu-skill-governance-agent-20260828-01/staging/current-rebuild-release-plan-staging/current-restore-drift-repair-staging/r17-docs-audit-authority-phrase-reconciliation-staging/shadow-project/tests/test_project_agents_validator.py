#!/usr/bin/env python3
"""Regression checks for project-type-aware AGENTS validation."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
VALIDATOR = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs"


class ProjectAgentsValidatorTests(unittest.TestCase):
    def _run(self, root: Path) -> tuple[subprocess.CompletedProcess[str], dict[str, object]]:
        result = subprocess.run(
            ["node", str(VALIDATOR), "--cwd", str(root)],
            check=False,
            capture_output=True,
            text=True,
        )
        return result, json.loads(result.stdout)

    def test_current_workspace_uses_runtime_governance_schema(self) -> None:
        result, payload = self._run(PROJECT)

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["projectType"], "paishu-runtime-governance")
        self.assertEqual(payload["schema"], "paishu-runtime-governance-v1")
        self.assertFalse(payload["skipped"])
        self.assertTrue(all(payload["checks"].values()))

    def test_runtime_governance_schema_rejects_missing_authority_rule(self) -> None:
        with tempfile.TemporaryDirectory() as tempdir:
            root = Path(tempdir)
            (root / "00_RUNTIME_GOVERNANCE/state").mkdir(parents=True)
            (root / "portable-runtime").mkdir()
            (root / "skill_system/codex-v5").mkdir(parents=True)
            (root / "portable-runtime/MANIFEST.md").write_text("manifest\n", encoding="utf-8")
            (root / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").write_text(
                json.dumps(
                    {
                        "schema_version": 3,
                        "runtime_version": "6.0.1",
                        "compatibility_version": "6.0",
                        "portable_skill_authority": "portable-runtime/.codex/skills",
                        "active_prompt_files": {"runtime": "runtime.md", "full": "full.md"},
                    }
                ),
                encoding="utf-8",
            )
            (root / "skill_system/codex-v5/runtime.md").write_text(
                "## 1. 规则优先级\n主动治理钩子\n", encoding="utf-8"
            )
            (root / "skill_system/codex-v5/full.md").write_text("主动治理钩子\n", encoding="utf-8")
            (root / "AGENTS.md").write_text(
                "# Project AI Rules\n\n"
                "Read When: Always.\nOwner: Test.\nUpdate Trigger: Test.\nValidation: Test.\n\n"
                "## Workspace Purpose\nTest.\n\n## Required Reads\nTest.\n\n"
                "## Runtime Asset Rule\nportable-runtime/.codex/skills is the sole canonical skill authority.\n\n"
                "## Post-Delivery Automation\nTest.\n\n## Current-Only Lifecycle\nTest.\n",
                encoding="utf-8",
            )

            result, payload = self._run(root)

            self.assertEqual(result.returncode, 1)
            self.assertEqual(payload["projectType"], "paishu-runtime-governance")
            self.assertIn("singleActiveRoute", payload["missingRuntimeGovernanceChecks"])

    def test_regular_project_keeps_managed_project_schema(self) -> None:
        with tempfile.TemporaryDirectory() as tempdir:
            root = Path(tempdir)
            (root / ".ai_project.md").write_text("project\n", encoding="utf-8")
            sections = (
                "Rule Scope",
                "Context Entry Points",
                "User Requirements",
                "Working Rules",
                "Safety And Confirmation Gates",
                "Verification Gates",
                "Project Memory Sync",
                "Do Not Include / Do Not Do",
            )
            (root / "AGENTS.md").write_text(
                "# Project Rules\n\n" + "\n\n".join(f"## {section}\nLocal rule." for section in sections) + "\n",
                encoding="utf-8",
            )

            result, payload = self._run(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(payload["projectType"], "managed-project")
            self.assertEqual(payload["schema"], "managed-project-agents-v1")


if __name__ == "__main__":
    unittest.main()
