from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SCRIPTS = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/scripts"


class SkillContextToolsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.codex_home = Path(self.temp.name) / ".codex"
        (self.codex_home / "skills").mkdir(parents=True)
        self.add_skill("browser-testing", "browser-testing", "Browser QA, browser testing, 浏览器验证")
        self.add_skill("rust-helper", "rust-helper", "Rust code formatting and MSRV checks")
        self.add_skill("web-deck", "web-deck", "网页演示可在浏览器中查看")

    def add_skill(self, folder: str, name: str, description: str) -> Path:
        root = self.codex_home / "skills" / folder
        root.mkdir(parents=True)
        file = root / "SKILL.md"
        file.write_text(f"---\nname: {name}\ndescription: {description}\n---\n\n# Skill\n", encoding="utf-8")
        return file

    def run_tool(self, script: str, *args: str, codex_home: str | None = None) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["CODEX_HOME"] = str(self.codex_home) if codex_home is None else codex_home
        return subprocess.run(
            ["node", str(SCRIPTS / script), *args],
            cwd=PROJECT,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_candidates_are_bounded_disk_evidence_not_skill_selection(self) -> None:
        result = self.run_tool("select-skill-context.mjs", "--query", "browser QA", "--limit", "2", "--compact")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual([row["name"] for row in payload["candidates"]], ["browser-testing"])
        self.assertEqual(payload["status"], "disk_candidates_only")
        self.assertFalse(payload["semantic_selection_verified"])
        self.assertFalse(payload["host_discovery_verified"])
        self.assertFalse(payload["mutation_authority"])
        chinese = self.run_tool("select-skill-context.mjs", "--query", "浏览器验证", "--compact")
        self.assertEqual([row["name"] for row in json.loads(chinese.stdout)["candidates"]], ["browser-testing"])

    def test_exact_name_and_registered_source_alias_resolve_only_on_disk(self) -> None:
        registry = self.codex_home / "skills/yonghu-preferences/references/paishu-source-capability-registry.json"
        registry.parent.mkdir(parents=True)
        registry.write_text(json.dumps({"records": [{"source_alias": "source:browser", "canonical_skill_name": "browser-testing"}]}), encoding="utf-8")
        for name in ("browser-testing", "source:browser"):
            result = self.run_tool("resolve-skill.mjs", "--name", name)
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["canonical_name"], "browser-testing")
            self.assertEqual(payload["status"], "resolved_on_disk")
            self.assertFalse(payload["host_discovery_verified"])

    def test_missing_name_and_invalid_runtime_root_do_not_fall_back_to_workspace(self) -> None:
        missing = self.run_tool("resolve-skill.mjs", "--name", "does-not-exist")
        self.assertEqual(json.loads(missing.stdout)["status"], "missing_on_disk")
        for root in ("", "relative/path"):
            invalid = self.run_tool("resolve-skill.mjs", "--name", "browser-testing", codex_home=root)
            self.assertEqual(invalid.returncode, 2)
            self.assertIn("CODEX_HOME", invalid.stderr)

    def test_symlink_and_duplicate_declared_names_fail_safe(self) -> None:
        link = self.codex_home / "skills/browser-link"
        link.symlink_to(self.codex_home / "skills/browser-testing", target_is_directory=True)
        result = self.run_tool("select-skill-context.mjs", "--query", "browser", "--compact")
        self.assertEqual(len(json.loads(result.stdout)["candidates"]), 1)
        self.add_skill("browser-duplicate", "browser-testing", "Other browser work")
        duplicate = self.run_tool("resolve-skill.mjs", "--name", "browser-testing")
        self.assertEqual(duplicate.returncode, 2)
        self.assertIn("ambiguous", duplicate.stderr)

    def test_compact_output_bounds_large_description_without_changing_score(self) -> None:
        self.add_skill("browser-long", "browser-long", "Browser QA " + "details " * 100)
        compact = json.loads(self.run_tool("select-skill-context.mjs", "--query", "browser QA", "--compact").stdout)
        full = json.loads(self.run_tool("select-skill-context.mjs", "--query", "browser QA").stdout)
        compact_long = next(row for row in compact["candidates"] if row["name"] == "browser-long")
        full_long = next(row for row in full["candidates"] if row["name"] == "browser-long")
        self.assertTrue(compact_long["description_truncated"])
        self.assertLessEqual(len(compact_long["description"]), 240)
        self.assertEqual(compact_long["score"], full_long["score"])
        self.assertGreater(len(full_long["description"]), 240)


if __name__ == "__main__":
    unittest.main()
