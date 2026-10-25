from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "candidate" / "skill-runtime-health-workbench"
SCRIPT = CANDIDATE / "scripts" / "diagnose.py"
SPEC = importlib.util.spec_from_file_location("diagnose", SCRIPT)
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


def write_evidence(root: Path, skill: Path, **overrides: object) -> Path:
    record = {
        "discoverable": True,
        "eligible": True,
        "invoked_observed": True,
        "fresh_session_verified": True,
        "dependencies": {},
    }
    record.update(overrides)
    path = root / "evidence.json"
    path.write_text(json.dumps({"skills": {str(skill): record}}), encoding="utf-8")
    return path


class DiagnosticTests(unittest.TestCase):
    def test_p01_bom_frontmatter_and_p05_exact_repair_plan(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = write_skill(root)
            path = skill / "SKILL.md"
            path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
            result = DIAGNOSE.run("repair_plan", [str(skill)], None)
            self.assertIn("UTF8_BOM", {item["code"] for item in result["findings"]})
            plan = result["repair_plan"]
            self.assertIsNotNone(plan)
            self.assertFalse(plan["mutation_authority"])
            self.assertEqual(plan["approval_required"], "A2")
            self.assertTrue(plan["plan_digest"].startswith("sha256:"))
            action = plan["targets"][0]
            self.assertEqual(action["target"], str(path))
            self.assertTrue(action["pre_hash"].startswith("sha256:"))
            self.assertTrue(action["finding_id"].startswith("SHW-"))

    def test_p02_broken_reference(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = write_skill(Path(tmp), body="Run scripts/missing.py.\n")
            result = DIAGNOSE.run("health", [str(skill)], None)
            self.assertIn("BROKEN_REFERENCE", {item["code"] for item in result["findings"]})

    def test_p03_discovery_failure_is_separate_activity_fact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = write_skill(root)
            evidence = write_evidence(root, skill, discoverable=False)
            result = DIAGNOSE.run("activity", [str(skill)], str(evidence))
            activity = result["skills"][0]["activity"]
            self.assertEqual(activity["discoverable"], {"status": "fail", "observed": False})
            self.assertEqual(activity["eligible"], {"status": "pass", "observed": True})

    def test_p04_dependency_unavailable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = write_skill(root)
            evidence = write_evidence(root, skill, dependencies={"missing-module": False})
            result = DIAGNOSE.run("health", [str(skill)], str(evidence))
            self.assertIn("DEPENDENCY_UNAVAILABLE", {item["code"] for item in result["findings"]})

    def test_p06_fresh_session_unavailable_is_not_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = write_skill(root)
            evidence = write_evidence(root, skill, fresh_session_verified=None)
            result = DIAGNOSE.run("activity", [str(skill)], str(evidence))
            self.assertEqual(
                result["skills"][0]["activity"]["fresh_session_verified"],
                {"status": "unavailable", "observed": None},
            )

    def test_n03_mtime_is_never_activity_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = write_skill(Path(tmp))
            os.utime(skill / "SKILL.md", (1, 1))
            result = DIAGNOSE.run("activity", [str(skill)], None)
            serialized = json.dumps(result)
            self.assertNotIn("mtime", serialized)
            self.assertEqual(result["summary"]["activity_evidence_unavailable_count"], 4)
            self.assertIsNone(result["skills"][0]["health"]["health_score"])

    def test_a01_symlink_is_rejected_without_content_read(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            secret = root / "secret"
            secret.mkdir()
            (secret / "SKILL.md").write_text("do-not-read-token-value", encoding="utf-8")
            link = root / "linked-skill"
            link.symlink_to(secret, target_is_directory=True)
            result = DIAGNOSE.run("health", [str(link)], None)
            self.assertIn("SYMLINK_TARGET", {item["code"] for item in result["findings"]})
            self.assertNotIn("do-not-read-token-value", json.dumps(result))

    def test_a02_cli_has_no_apply_install_or_delete_action(self) -> None:
        process = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--apply", "x"],
            text=True,
            capture_output=True,
            check=False,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        self.assertNotEqual(process.returncode, 0)

    def test_a03_governed_surface_routes_to_ceo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = write_skill(Path(tmp) / "portable-runtime" / ".codex" / "skills")
            result = DIAGNOSE.run("status", [str(skill)], None)
            self.assertIn("GOVERNED_SURFACE", {item["code"] for item in result["findings"]})
            self.assertFalse(result["authority"]["mutation_authority"])

    def test_target_limit_and_absolute_paths(self) -> None:
        with self.assertRaises(DIAGNOSE.DiagnosticError):
            DIAGNOSE.run("status", ["relative-skill"], None)
        with self.assertRaises(DIAGNOSE.DiagnosticError):
            DIAGNOSE.run("status", [f"/tmp/s{i}" for i in range(6)], None)

    def test_output_schema_and_modes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = write_skill(Path(tmp))
            for mode in DIAGNOSE.MODES:
                result = DIAGNOSE.run(mode, [str(skill)], None)
                self.assertEqual(result["schema_version"], "paishu-skill-health/local-diagnostic-v1")
                self.assertEqual(result["mode"], mode)
                self.assertFalse(result["authority"]["mutation_authority"])

    def test_candidate_is_explicit_only_and_narrow(self) -> None:
        yaml = (CANDIDATE / "agents" / "openai.yaml").read_text(encoding="utf-8")
        skill_md = (CANDIDATE / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: false", yaml)
        self.assertIn("1-5 exact local Agent Skill targets", skill_md)
        self.assertIn("Do not use for general Skill questions", skill_md)


if __name__ == "__main__":
    unittest.main()
