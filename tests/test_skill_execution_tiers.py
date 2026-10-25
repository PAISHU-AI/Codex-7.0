from __future__ import annotations

import json
import re
import subprocess
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]


class SkillExecutionTierTests(unittest.TestCase):
    def test_tier_audit_passes(self) -> None:
        result = subprocess.run(["python3", "scripts/audit_skill_execution_tiers.py"], cwd=PROJECT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])

    def test_source_only_assets_are_not_active(self) -> None:
        data = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8"))
        tiers = data["tiers"]
        active = set(tiers["foundation"]) | set(tiers["intent-routed"]) | set(tiers["explicit-only"])
        self.assertFalse(active & set(tiers["source-only"]))

    def test_policy_false_skills_are_explicit_only(self) -> None:
        data = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8"))
        explicit = set(data["tiers"]["explicit-only"])
        intent_routed = set(data["tiers"]["intent-routed"])
        expected = set()
        for skill_md in (PROJECT / "portable-runtime/.codex/skills").glob("*/SKILL.md"):
            config = skill_md.parent / "agents/openai.yaml"
            if not config.is_file() or not re.search(
                r"^\s*allow_implicit_invocation:\s*false\s*(?:#.*)?$",
                config.read_text(encoding="utf-8"),
                re.MULTILINE,
            ):
                continue
            match = re.search(r"^name:\s*[\"']?([^\n\"']+)", skill_md.read_text(encoding="utf-8-sig"), re.MULTILINE)
            self.assertIsNotNone(match)
            expected.add(match.group(1).strip())
        self.assertEqual(explicit, expected)
        self.assertFalse(intent_routed & expected)

    def test_explicit_only_default_prompts_name_the_skill(self) -> None:
        data = json.loads((PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8"))
        config_by_name = {}
        for skill_md in (PROJECT / "portable-runtime/.codex/skills").glob("*/SKILL.md"):
            match = re.search(r"^name:\s*[\"']?([^\n\"']+)", skill_md.read_text(encoding="utf-8-sig"), re.MULTILINE)
            if match:
                config_by_name[match.group(1).strip()] = skill_md.parent / "agents/openai.yaml"
        for name in data["tiers"]["explicit-only"]:
            config = config_by_name[name]
            self.assertTrue(config.is_file(), name)
            self.assertIn(f"${name}", config.read_text(encoding="utf-8"))

    def test_retired_legacy_aliases_are_not_active(self) -> None:
        tiers = json.loads(
            (PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8")
        )["tiers"]
        retired_aliases = set(tiers.get("retired-aliases", []))

        self.assertIn("paishu-social-card-skill-main", retired_aliases)
        self.assertIn("nihai-tcm-consultant", retired_aliases)
        self.assertNotIn("nihai-tcm-consultant", tiers["explicit-only"])
        self.assertNotIn("nihai-tcm-consultant", tiers["intent-routed"])
        self.assertFalse((PROJECT / "portable-runtime/.codex/skills/nihai-tcm-consultant").exists())
        self.assertNotIn("paishu-social-card-skill-main", tiers["explicit-only"])
        self.assertNotIn("paishu-social-card-skill-main", tiers["intent-routed"])
        self.assertFalse((PROJECT / "portable-runtime/.codex/skills/paishu-social-card-skill-main").exists())

    def test_retired_ceo_competing_skills_are_absent(self) -> None:
        for name in ("codex-asset-pack-operator", "codex-asset-pack-manager"):
            self.assertFalse((PROJECT / "portable-runtime/.codex/skills" / name).exists(), name)

    def test_multimodal_architecture_skill_keeps_controlled_dual_trigger(self) -> None:
        name = "multimodal-architecture-analyst"
        skill_dir = PROJECT / "portable-runtime/.codex/skills" / name
        skill_text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        config_text = (skill_dir / "agents/openai.yaml").read_text(encoding="utf-8")
        cases_text = (skill_dir / "references/evaluation-cases.md").read_text(encoding="utf-8")
        protocol_text = (skill_dir / "references/evidence-and-output-protocol.md").read_text(encoding="utf-8")
        router_text = (
            PROJECT
            / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/skill-router-style.md"
        ).read_text(encoding="utf-8")
        host_text = (
            PROJECT
            / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md"
        ).read_text(encoding="utf-8")
        tiers = json.loads(
            (PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8")
        )["tiers"]

        self.assertIn(name, tiers["intent-routed"])
        self.assertNotIn(name, tiers["explicit-only"])
        self.assertRegex(config_text, r"(?m)^\s*allow_implicit_invocation:\s*true\s*$")
        self.assertIn(f"${name}", config_text)
        self.assertIn("Explicit override", skill_text)
        self.assertIn("Passive intent route", skill_text)
        self.assertIn("centrality test", skill_text)
        self.assertIn("forces participation, not", skill_text)
        self.assertIn("delivery_role: PRIMARY | SUPPORT", skill_text)
        self.assertIn("exactly one user-facing final-delivery", skill_text)
        self.assertIn("E7 — Passive CHECK routing", cases_text)
        self.assertIn("E8 — Passive DIAGNOSE routing", cases_text)
        self.assertIn("E9 — Generic prompt-polish negative control", cases_text)
        self.assertIn("E10 — Media-production negative control", cases_text)
        self.assertIn("E12 — Multimodal PRIMARY with writing support", cases_text)
        self.assertIn("E13 — Prompt PRIMARY with multimodal support", cases_text)
        self.assertIn("E14 — Explicit participation without primary ownership", cases_text)
        self.assertIn("E16 — Passive SUPPORT routing", cases_text)
        self.assertIn("E18 — Evidence conflict survives integration", cases_text)
        for field in (
            "scope:",
            "claims_checked:",
            "evidence_labels:",
            "allowed_wording:",
            "forbidden_wording:",
            "replacement_text:",
            "unresolved_unknowns:",
            "integration_constraints:",
        ):
            self.assertIn(field, protocol_text)
        self.assertIn(name, router_text)
        self.assertIn("material architecture", router_text)
        self.assertIn("forces participation, not primary", router_text)
        self.assertIn("exactly one user-facing final-delivery", router_text)
        self.assertIn("exactly one user-facing final-delivery", host_text)

    def test_paishu_support_engines_remain_explicit_only(self) -> None:
        tiers = json.loads(
            (PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8")
        )["tiers"]
        names = (
            "paishu-commerce-growth-system",
            "paishu-engineering-delivery-system",
            "paishu-knowledge-research-system",
            "paishu-risk-compliance-system",
        )
        for name in names:
            with self.subTest(name=name):
                self.assertIn(name, tiers["explicit-only"])
                self.assertNotIn(name, tiers["intent-routed"])
                root = PROJECT / "portable-runtime/.codex/skills" / name
                skill = (root / "SKILL.md").read_text(encoding="utf-8")
                policy = (root / "agents/openai.yaml").read_text(encoding="utf-8")
                self.assertIn('activation: "explicit-only"', skill)
                self.assertRegex(policy, r"(?m)^\s*allow_implicit_invocation:\s*false\s*$")
                self.assertIn(f"${name}", policy)
        self.assertIn("skill-governance", set(tiers["intent-routed"]) | set(tiers["explicit-only"]))
