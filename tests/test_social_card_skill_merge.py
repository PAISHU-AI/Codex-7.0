"""Focused static contract checks for the PAISHU card-Skill fusion."""

import json
import os
import unittest
from pathlib import Path


ROOT = Path(os.environ["PAISHU_PROJECT_ROOT"]) if os.environ.get("PAISHU_PROJECT_ROOT") else Path(__file__).resolve().parents[1]
SKILLS = ROOT / "portable-runtime/.codex/skills"
ORIGINAL_SOCIAL = SKILLS / "paishu-social-card-skill"
SOCIAL = Path(os.environ["PAISHU_SOCIAL_SKILL_ROOT"]) if os.environ.get("PAISHU_SOCIAL_SKILL_ROOT") else SKILLS / "paishu-social-card-skill"
LEGACY = SKILLS / "share-card-engine"
TIERS = ROOT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json"


class SocialCardMergeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.social = (SOCIAL / "SKILL.md").read_text(encoding="utf-8")
        cls.content = (SOCIAL / "references/single-card-content-system.md").read_text(
            encoding="utf-8"
        )
        cls.legacy = (LEGACY / "SKILL.md").read_text(encoding="utf-8") if LEGACY.exists() else ""
        cls.policy = (LEGACY / "agents/openai.yaml").read_text(encoding="utf-8") if LEGACY.exists() else ""
        cls.social_policy = (ORIGINAL_SOCIAL / "agents/openai.yaml").read_text(encoding="utf-8")
        cls.tiers = json.loads(TIERS.read_text(encoding="utf-8"))["tiers"]

    def test_single_semantic_owner(self):
        self.assertIn("sole intent-routed owner", self.social)
        self.assertIn("paishu-social-card-skill", self.tiers["intent-routed"])
        self.assertNotIn("share-card-engine", self.tiers["intent-routed"])

    def test_legacy_phase_boundary(self):
        if LEGACY.exists():
            self.assertIn("share-card-engine", self.tiers["explicit-only"])
            self.assertIn("allow_implicit_invocation: false", self.policy)
        else:
            self.assertNotIn("share-card-engine", self.tiers["explicit-only"])
            self.assertNotIn("share-card-engine", self.tiers["intent-routed"])

    def test_four_output_modes(self):
        for mode in (
            "QUICK_SINGLE_CARD",
            "SOCIAL_CAROUSEL",
            "WECHAT_COVER_PAIR",
            "LIVE_PHOTO_CARD",
        ):
            with self.subTest(mode=mode):
                self.assertIn(mode, self.social)

    def test_shape_precedes_platform_keyword(self):
        self.assertIn("by the final deliverable requested", self.social)
        self.assertIn("does not force a carousel", self.social)

    def test_quick_card_can_be_text_only(self):
        self.assertIn("text-only `QUICK_SINGLE_CARD`", self.social)
        self.assertIn("does not need a decorative image", self.social)

    def test_supported_methods_are_in_current_owner(self):
        for phrase in (
            "Decode the actual request",
            "Select one truthful structure",
            "Adapt copy to channel and audience",
            "Learn from a reference without copying it",
            "Compare candidates without invented reach scores",
            "Compress while preserving meaning",
            "Quality gate and bounded recovery",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.content)
        self.assertNotIn("preserved, explicit-only method source", self.social)

    def test_single_card_claim_safety(self):
        self.assertIn("Never invent", self.content)
        self.assertIn("original judgment", self.content)
        self.assertIn("waiting_input", self.content)

    def test_svg_is_not_default_executor(self):
        self.assertIn("former default SVG renderer", self.content)
        self.assertIn("registered GPT-Image vertical", self.content)

    def test_visual_system_and_templates_remain(self):
        self.assertIn("Editorial Magazine × E-ink and Swiss International", self.content)
        self.assertTrue((ORIGINAL_SOCIAL / "assets/template-editorial-card.html").is_file())
        self.assertTrue((ORIGINAL_SOCIAL / "assets/template-swiss-card.html").is_file())

    def test_live_photo_and_cover_pair_remain(self):
        self.assertIn("material-first Live Photo puzzle layouts", self.social)
        self.assertIn("Separately composed 21:9 and 1:1 covers", self.social)
        self.assertTrue((ORIGINAL_SOCIAL / "references/live-photo-production.md").is_file())

    def test_license_is_retained_for_review(self):
        self.assertIn("GNU AFFERO GENERAL PUBLIC LICENSE", (ORIGINAL_SOCIAL / "LICENSE").read_text(encoding="utf-8"))
        self.assertIn("distribution remain separate authority boundaries", self.content)

    def test_frozen_positive_and_negative_cases(self):
        cases = json.loads((SOCIAL / "evals/share-card-retirement-cases.json").read_text(encoding="utf-8"))["cases"]
        ids = {case["id"] for case in cases}
        self.assertEqual(len(ids), len(cases))
        self.assertTrue({"P1", "P2", "P4", "N1", "N3", "N6", "N8"} <= ids)

    def test_social_default_does_not_expand_carriers(self):
        self.assertIn("select the requested primary mode", self.social_policy)
        self.assertIn("Do not add another carrier without a request", self.social_policy)

    def test_web_image_rights_precede_final_use(self):
        self.assertIn("Before an image enters a final composition, verify its source", self.social)
        self.assertIn("A credit line does not create permission", self.social)
        self.assertNotIn("grab first, disclose after", self.social)

    def test_mandatory_visual_qa_is_distinct_from_optional_node_pass(self):
        self.assertIn("four-band density check on each 3:4 card", self.social)
        self.assertIn("heavier Node validator remains opt-in", self.social)


if __name__ == "__main__":
    unittest.main()
