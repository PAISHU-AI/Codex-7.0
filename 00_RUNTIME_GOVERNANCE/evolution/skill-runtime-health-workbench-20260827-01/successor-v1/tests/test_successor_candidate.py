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
SPEC = importlib.util.spec_from_file_location("successor_diagnose", SCRIPT)
assert SPEC and SPEC.loader
DIAGNOSE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DIAGNOSE)


def write_skill(root: Path, name: str = "demo-skill", body: str = "# Demo\n") -> Path:
    skill = root / name
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: Exact local demo.\n---\n\n{body}",
        encoding="utf-8",
    )
    return skill


def full_evidence(root: Path, skill: Path) -> Path:
    path = root / "evidence.json"
    path.write_text(json.dumps({"skills": {str(skill): {
        "discoverable": True,
        "eligible": True,
        "invoked_observed": True,
        "fresh_session_verified": True,
        "dependencies": {},
    }}}), encoding="utf-8")
    return path


class SuccessorCandidateTests(unittest.TestCase):
    def test_frontmatter_has_only_official_keys(self) -> None:
        lines = (CANDIDATE / "SKILL.md").read_text(encoding="utf-8").splitlines()
        end = lines.index("---", 1)
        keys = [line.split(":", 1)[0] for line in lines[1:end] if ":" in line]
        self.assertEqual(keys, ["name", "description"])

    def test_trigger_and_generated_tier_are_explicit_only(self) -> None:
        yaml = (CANDIDATE / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: false", yaml)
        tier = json.loads((ROOT / "shadow-freeze-2/project/00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8"))
        self.assertIn("skill-runtime-health-workbench", tier["tiers"]["explicit-only"])
        self.assertNotIn("skill-runtime-health-workbench", tier["tiers"]["intent-routed"])

    def test_parent_symlink_is_rejected_without_secret_read(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            real_parent = root / "real"
            secret_skill = write_skill(real_parent, body="do-not-read-secret-token\n")
            linked_parent = root / "linked-parent"
            linked_parent.symlink_to(real_parent, target_is_directory=True)
            result = DIAGNOSE.run("health", [str(linked_parent / secret_skill.name)], None)
            self.assertIn("SYMLINK_COMPONENT", {row["code"] for row in result["findings"]})
            self.assertNotIn("do-not-read-secret-token", json.dumps(result))

    def test_leaf_symlink_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            real = write_skill(root, "real-skill")
            link = root / "linked-skill"
            link.symlink_to(real, target_is_directory=True)
            result = DIAGNOSE.run("health", [str(link)], None)
            self.assertIn("SYMLINK_COMPONENT", {row["code"] for row in result["findings"]})

    def test_governed_finding_has_typed_blocked_next_action(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = write_skill(Path(tmp).resolve() / "portable-runtime/.codex/skills")
            result = DIAGNOSE.run("status", [str(skill)], None)
            action = result["next_action"]
            self.assertEqual(action["type"], "route_to_governance_owner")
            self.assertEqual(action["status"], "blocked")
            self.assertFalse(action["mutation_authority"])
            self.assertEqual(action["finding_ids"], [result["findings"][0]["finding_id"]])

    def test_nonrepairable_finding_never_requests_approval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            skill = write_skill(root)
            evidence = root / "evidence.json"
            evidence.write_text(json.dumps({"skills": {str(skill): {
                "discoverable": True, "eligible": True, "invoked_observed": True,
                "fresh_session_verified": True, "dependencies": {"missing-module": False},
            }}}), encoding="utf-8")
            result = DIAGNOSE.run("repair_plan", [str(skill)], str(evidence))
            self.assertIsNone(result["repair_plan"])
            self.assertEqual(result["next_action"]["type"], "manual_review")

    def test_repairable_finding_binds_ready_approval_action(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = write_skill(Path(tmp).resolve())
            skill_file = skill / "SKILL.md"
            skill_file.write_bytes(b"\xef\xbb\xbf" + skill_file.read_bytes())
            result = DIAGNOSE.run("repair_plan", [str(skill)], None)
            self.assertIsNotNone(result["repair_plan"])
            self.assertEqual(result["next_action"]["type"], "request_exact_approval")
            self.assertEqual(result["next_action"]["status"], "ready")

    def test_missing_evidence_is_typed_manual_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = write_skill(Path(tmp).resolve())
            result = DIAGNOSE.run("activity", [str(skill)], None)
            self.assertEqual(result["next_action"]["type"], "provide_redacted_evidence")
            self.assertEqual(result["next_action"]["status"], "manual_check")

    def test_complete_evidence_can_close(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            skill = write_skill(root)
            result = DIAGNOSE.run("health", [str(skill)], str(full_evidence(root, skill)))
            self.assertEqual(result["next_action"]["type"], "close_check")
            self.assertEqual(result["next_action"]["status"], "complete")

    def test_output_schema_declares_closed_typed_action(self) -> None:
        schema = json.loads((CANDIDATE / "references/output-schema.json").read_text(encoding="utf-8"))
        action = schema["properties"]["next_action"]
        self.assertEqual(action["type"], "object")
        self.assertFalse(action["additionalProperties"])
        self.assertEqual(action["properties"]["mutation_authority"]["const"], False)

    def test_diagnose_ast_has_no_network_or_mutation_process_surface(self) -> None:
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
        imports = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
        imports |= {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
        self.assertTrue({"socket", "urllib", "requests", "http", "ftplib", "subprocess"}.isdisjoint(imports))
        source = SCRIPT.read_text(encoding="utf-8")
        for token in ("os.remove", "os.unlink", "shutil.rmtree", "os.system", "Popen(", "subprocess.run"):
            self.assertNotIn(token, source)


if __name__ == "__main__":
    unittest.main()
