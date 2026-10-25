from __future__ import annotations

import ast
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "candidate/skill-runtime-health-workbench"
SCRIPT = CANDIDATE / "scripts/diagnose.py"
SPEC = importlib.util.spec_from_file_location("fresh_diagnose", SCRIPT)
assert SPEC and SPEC.loader
DIAGNOSE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DIAGNOSE)


def make_skill(root: Path, name: str = "demo-skill") -> Path:
    target = root / name
    target.mkdir(parents=True)
    (target / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Exact demo.\n---\n", encoding="utf-8")
    return target


class FreshCandidateTests(unittest.TestCase):
    def test_official_frontmatter_and_explicit_only(self) -> None:
        lines = (CANDIDATE / "SKILL.md").read_text(encoding="utf-8").splitlines()
        keys = [line.split(":", 1)[0] for line in lines[1:lines.index("---", 1)] if ":" in line]
        self.assertEqual(keys, ["name", "description"])
        self.assertIn("allow_implicit_invocation: false", (CANDIDATE / "agents/openai.yaml").read_text())

    def test_parent_and_leaf_symlinks_fail_before_content_read(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            real_parent = root / "real"
            real = make_skill(real_parent)
            (real / "SKILL.md").write_text("never-read-secret-value", encoding="utf-8")
            parent_link = root / "parent-link"
            parent_link.symlink_to(real_parent, target_is_directory=True)
            result = DIAGNOSE.run("health", [str(parent_link / real.name)], None)
            self.assertIn("SYMLINK_COMPONENT", {row["code"] for row in result["findings"]})
            self.assertNotIn("never-read-secret-value", json.dumps(result))
            leaf_link = root / "leaf-link"
            leaf_link.symlink_to(real, target_is_directory=True)
            result = DIAGNOSE.run("health", [str(leaf_link)], None)
            self.assertIn("SYMLINK_TARGET", {row["code"] for row in result["findings"]})

    def test_typed_next_actions_follow_findings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            governed = make_skill(root / "portable-runtime/.codex/skills")
            result = DIAGNOSE.run("status", [str(governed)], None)
            self.assertEqual(result["next_action"]["type"], "route_to_governance_owner")
            self.assertEqual(result["next_action"]["status"], "blocked")
            local = make_skill(root, "local-skill")
            result = DIAGNOSE.run("activity", [str(local)], None)
            self.assertEqual(result["next_action"]["type"], "provide_redacted_evidence")

    def test_ast_is_read_only_and_has_no_network_or_daemon_surface(self) -> None:
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
        imports = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
        imports |= {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
        self.assertTrue(imports.isdisjoint({"socket", "urllib", "requests", "http", "ftplib", "subprocess", "shutil"}))
        source = SCRIPT.read_text(encoding="utf-8")
        for token in ("os.remove", "os.unlink", "os.replace", "os.rename", "os.system", "Popen(", "subprocess.run", "while True", "launchd", "cron"):
            self.assertNotIn(token, source)

    def test_schema_fallback_shape(self) -> None:
        schema = json.loads((CANDIDATE / "references/output-schema.json").read_text(encoding="utf-8"))
        action = schema["properties"]["next_action"]
        self.assertEqual(action["type"], "object")
        self.assertFalse(action["additionalProperties"])
        self.assertFalse(action["properties"]["mutation_authority"]["const"])


if __name__ == "__main__":
    unittest.main()
