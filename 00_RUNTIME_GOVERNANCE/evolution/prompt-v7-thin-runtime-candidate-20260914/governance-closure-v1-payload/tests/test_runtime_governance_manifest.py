#!/usr/bin/env python3
"""Regression checks for generated single-route runtime governance manifests."""

from __future__ import annotations

import json
import os
import unittest
from pathlib import Path


PROJECT = Path(os.environ.get("PAISHU_PROJECT_ROOT", Path(__file__).resolve().parents[1])).resolve()
RUNTIME_MANIFEST = PROJECT / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
INSTALLED_MANIFEST = PROJECT / "00_RUNTIME_GOVERNANCE/manifests/installed-skills-manifest.md"
PORTABLE_SKILLS = PROJECT / "portable-runtime/.codex/skills"
LIVE_SKILLS = Path.home() / ".codex/skills"


def skill_count(root: Path) -> int:
    return sum(1 for path in root.glob("*/SKILL.md") if ".system" not in path.parts)


class RuntimeGovernanceManifestTests(unittest.TestCase):
    def test_generator_emits_three_distinct_version_fields(self) -> None:
        source = (Path(__file__).resolve().parents[1] / "scripts/generate_runtime_governance_manifests.py").read_text(encoding="utf-8")
        self.assertIn('"runtime_version": runtime_contract["runtime_version"]', source)
        self.assertIn('"compatibility_version": runtime_contract["compatibility_version"]', source)
        self.assertIn('"display_version": runtime_contract["display_version"]', source)

    def test_generated_manifests_report_one_active_route(self) -> None:
        runtime = json.loads(RUNTIME_MANIFEST.read_text(encoding="utf-8"))
        contract = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text(encoding="utf-8"))
        installed = INSTALLED_MANIFEST.read_text(encoding="utf-8")

        self.assertEqual(runtime["active_route"], "PAISHU Source Route")
        self.assertEqual(runtime["active_route_count"], 1)
        if runtime.get("runtime_version") == contract["runtime_version"]:
            self.assertEqual(runtime["compatibility_version"], contract["compatibility_version"])
            self.assertEqual(runtime["display_version"], contract["display_version"])
        self.assertEqual(
            runtime["active_prompt_files"],
            contract["active_prompt_files"],
        )
        self.assertEqual(runtime["compatibility_groups"], ["Engineering", "Content / Creative"])
        self.assertEqual(runtime["counts"]["portable_codex_skills"], skill_count(PORTABLE_SKILLS))
        self.assertEqual(runtime["counts"]["live_codex_skills"], skill_count(LIVE_SKILLS))
        self.assertNotIn("route_counts", runtime)
        self.assertIn("Compatibility Group", installed)
        self.assertNotIn("Development Route", installed)
        self.assertNotIn("Office / Creative Route", installed)


if __name__ == "__main__":
    unittest.main()
