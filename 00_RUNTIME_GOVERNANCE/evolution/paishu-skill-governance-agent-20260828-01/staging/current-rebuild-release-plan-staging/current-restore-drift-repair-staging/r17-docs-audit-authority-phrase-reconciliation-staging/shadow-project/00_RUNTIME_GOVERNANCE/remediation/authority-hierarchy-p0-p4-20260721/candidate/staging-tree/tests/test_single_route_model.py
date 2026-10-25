#!/usr/bin/env python3
"""Regression checks for the single active PAISHU source route."""

from __future__ import annotations

import json
import os
import subprocess
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
AUDIT = PROJECT / "scripts" / "audit_portable_runtime.py"
ROUTE_VERIFY = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs"
ACTIVE_ARTIFACT_ROOTS = (
    PROJECT / "portable-runtime/.codex/skills",
    PROJECT / "docs",
    PROJECT / "00_RUNTIME_GOVERNANCE",
    PROJECT / "skill_system/codex-v5",
    PROJECT / "scripts",
)
ACTIVE_ARTIFACT_FILES = (
    PROJECT / "README.md",
    PROJECT / "AGENTS.md",
    PROJECT / ".ai_project.md",
)
BANNED_ROUTE_TERMS = (
    "Development Route",
    "Office / Creative Route",
    "two-route",
    "双路由",
    "old_route",
)


class SingleRouteModelTests(unittest.TestCase):
    def test_runtime_audit_exposes_one_active_route_and_two_non_route_groups(self) -> None:
        result = subprocess.run(
            ["python3", str(AUDIT)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertIn(result.returncode, (0, 1), result.stderr)
        routing = json.loads(result.stdout)["routing"]

        self.assertEqual(routing["active_route"], "PAISHU Source Route")
        self.assertEqual(routing["active_route_count"], 1)
        self.assertTrue(routing["active_route_ok"])
        expected = sum(
            1
            for skill in (PROJECT / "portable-runtime/.codex/skills").iterdir()
            if skill.is_dir() and (skill / "SKILL.md").is_file()
        )
        self.assertEqual(routing["routed_skill_count"], expected)
        self.assertEqual(routing["unassigned_skills"], [])
        self.assertEqual(routing["duplicate_compatibility_mappings"], [])
        self.assertEqual(routing["unknown_compatibility_mappings"], [])
        self.assertTrue(routing["compatibility_index_complete"])
        self.assertEqual(routing["legacy_compatibility_groups"], ["Engineering", "Content / Creative"])
        self.assertTrue(routing["legacy_compatibility_groups_ok"])
        self.assertTrue(routing["legacy_groups_are_not_routes"])
        self.assertNotIn("route_headings", routing)
        self.assertNotIn("router_two_route_mentions", routing)

    def test_runtime_audit_reports_the_managed_system_boundary(self) -> None:
        result = subprocess.run(
            ["python3", str(AUDIT)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertIn(result.returncode, (0, 1), result.stderr)
        boundary = json.loads(result.stdout)["managed_system_boundary"]
        system_root = PROJECT / "portable-runtime/.codex/skills/.system"
        expected = sorted(
            str(path.relative_to(PROJECT / "portable-runtime/.codex/skills"))
            for path in system_root.rglob("SKILL.md")
            if path.is_file()
        ) if system_root.exists() else []
        self.assertEqual(boundary["portable_system_entries"], expected)
        self.assertEqual(boundary["ok"], not expected)

    def test_portable_index_declares_only_the_active_route(self) -> None:
        index = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md"
        text = index.read_text(encoding="utf-8")
        self.assertIn("PAISHU Source Route", text)
        self.assertNotIn("NewRoute", text)

        result = subprocess.run(
            ["node", str(ROUTE_VERIFY)],
            check=True,
            capture_output=True,
            text=True,
            env={**os.environ, "CODEX_HOME": str(PROJECT / "portable-runtime/.codex")},
        )
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertGreaterEqual(payload["customAgentNameCount"], 1)
        self.assertIn("skill-creator", payload["platformManagedSkillRefs"])
        self.assertEqual(payload["missingRouterTargets"], [])
        self.assertEqual(payload["unresolvedUserSkillRefs"], [])

    def test_active_artifacts_do_not_reintroduce_legacy_route_terms(self) -> None:
        offenders: list[str] = []
        for root in ACTIVE_ARTIFACT_ROOTS:
            for path in root.rglob("*"):
                if not path.is_file() or path.suffix not in {".md", ".html", ".json", ".py", ".sh"}:
                    continue
                if "remediation" in path.parts:
                    continue
                content = path.read_text(encoding="utf-8", errors="ignore")
                if any(term in content for term in BANNED_ROUTE_TERMS):
                    offenders.append(str(path.relative_to(PROJECT)))

        for path in ACTIVE_ARTIFACT_FILES:
            content = path.read_text(encoding="utf-8", errors="ignore")
            if any(term in content for term in BANNED_ROUTE_TERMS):
                offenders.append(str(path.relative_to(PROJECT)))

        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
