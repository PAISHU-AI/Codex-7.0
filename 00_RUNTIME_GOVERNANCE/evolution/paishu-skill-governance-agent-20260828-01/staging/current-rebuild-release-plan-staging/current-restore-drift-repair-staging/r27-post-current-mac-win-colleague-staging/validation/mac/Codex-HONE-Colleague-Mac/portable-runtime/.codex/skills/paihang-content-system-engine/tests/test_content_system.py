from __future__ import annotations

import copy
import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_content_system", ROOT / "scripts" / "validate_content_system.py"
)
assert SPEC and SPEC.loader
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class ContentSystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = ENGINE.load_registry(ROOT)
        cls.integration = ENGINE.load_integration(ROOT)
        cls.visual = load(ROOT / "examples" / "visual-brief.valid.json")
        cls.handoff = load(ROOT / "examples" / "content-to-image-handoff.valid.json")
        cls.image_registry = ENGINE.load_image_registry()

    def test_candidate_validates(self):
        result = ENGINE.validate_candidate(ROOT)
        self.assertTrue(result["ok"])
        self.assertEqual("A3", result["stage"])
        self.assertFalse(result["mutation_authority"])
        self.assertEqual(12, result["content_vertical_owners"])
        self.assertEqual(12, result["image_vertical_owners"])
        self.assertEqual(26, result["routing_positive_cases"])
        self.assertEqual(8, result["routing_negative_cases"])
        self.assertEqual(4, result["handoff_examples"])

    def test_source_and_generated_registry_match(self):
        self.assertTrue(ENGINE.validate_source_generated_match(ROOT)["ok"])

    def test_registry_preserves_support_only_boundary(self):
        contract = self.registry["selection_contract"]
        self.assertTrue(contract["engine_is_support_only"])
        self.assertFalse(contract["implicit_global_router"])
        self.assertFalse(contract["runtime_skill_dispatch"])
        self.assertFalse(contract["direct_image_engine_invocation"])
        self.assertTrue(contract["gpt_image_2_system_unchanged"])

    def test_engine_policy_is_explicit_only(self):
        result = ENGINE.validate_explicit_policy(ROOT)
        self.assertTrue(result["ok"])
        self.assertFalse(result["allow_implicit_invocation"])

    def test_ecommerce_keeps_six_blades_without_seventh_orchestrator(self):
        group = next(g for g in self.registry["ecosystem_groups"] if g["group_id"] == "ecommerce-six-blades")
        self.assertEqual(6, len(group["owners"]))
        self.assertTrue(group["no_seventh_orchestrator_skill"])

    def test_integration_contract_keeps_gpt_image_2_external(self):
        contracts = self.integration["interface_contracts"]
        self.assertEqual("paihang-content-to-image-handoff/v1", contracts["content_to_image_handoff"])
        self.assertEqual("paihang-image-job/v1", contracts["image_job"])
        self.assertEqual("paihang-image-result/v1", contracts["image_result"])
        self.assertIn(
            "visual-engine-sends-only-generation-instruction-to-gpt-image-2",
            self.integration["closed_loop"],
        )
        self.assertIn(
            "content-system-may-not-call-gpt-image-2-visual-engine-directly",
            self.integration["negative_controls"],
        )
        self.assertIn(
            "content-system-may-not-feed-reasoning-or-briefs-to-gpt-image-2",
            self.integration["negative_controls"],
        )

    def test_visual_brief_validates_and_exact_text_requires_glyph_qa(self):
        self.assertTrue(ENGINE.validate_visual_brief(self.visual)["ok"])
        invalid = copy.deepcopy(self.visual)
        invalid["qa_requirements"]["glyph_qa_required"] = False
        with self.assertRaisesRegex(ENGINE.ValidationError, "glyph QA"):
            ENGINE.validate_visual_brief(invalid)

    def test_visual_brief_rejects_unknown_content_owner(self):
        invalid = copy.deepcopy(self.visual)
        invalid["content_owner"]["owner_skill"] = "unknown-content-owner"
        with self.assertRaisesRegex(ENGINE.ValidationError, "unknown content owner"):
            ENGINE.validate_visual_brief(invalid)

    def test_handoff_targets_registered_gpt_image_2_vertical(self):
        result = ENGINE.validate_handoff(self.handoff, self.image_registry)
        self.assertTrue(result["ok"])
        self.assertEqual("gpt-image-2-poster-studio", result["image_owner"])
        self.assertEqual("image-ad", result["demand_class"])

    def test_handoff_rejects_direct_engine_or_external_model_boundary_drift(self):
        for field in (
            "content_system_direct_image_invocation",
            "gpt_image_2_engine_internal_change",
            "external_still_image_model_allowed",
            "code_rendered_fallback_allowed",
            "model_receives_content_system_reasoning",
        ):
            invalid = copy.deepcopy(self.handoff)
            invalid["boundary"][field] = True
            with self.subTest(field=field):
                with self.assertRaisesRegex(ENGINE.ValidationError, "boundary"):
                    ENGINE.validate_handoff(invalid, self.image_registry)

        invalid = copy.deepcopy(self.handoff)
        invalid["boundary"]["model_receives_only_vertical_generation_instruction"] = False
        with self.assertRaisesRegex(ENGINE.ValidationError, "boundary"):
            ENGINE.validate_handoff(invalid, self.image_registry)

    def test_handoff_rejects_unregistered_image_owner(self):
        invalid = copy.deepcopy(self.handoff)
        invalid["selected_image_vertical"]["owner_skill"] = "gpt-image-2-unknown"
        with self.assertRaisesRegex(ENGINE.ValidationError, "not in GPT-Image-2 registry"):
            ENGINE.validate_handoff(invalid, self.image_registry)

    def test_handoff_rejects_unowned_demand_class(self):
        invalid = copy.deepcopy(self.handoff)
        invalid["selected_image_vertical"]["demand_class"] = "frontend-web-reference"
        with self.assertRaisesRegex(ENGINE.ValidationError, "not owned"):
            ENGINE.validate_handoff(invalid, self.image_registry)

    def test_all_frozen_routing_cases_pass(self):
        result = ENGINE.validate_routing_cases(ROOT, self.registry)
        self.assertTrue(result["ok"])
        self.assertEqual(26, result["positive_cases"])
        self.assertEqual(8, result["negative_cases"])

    def test_handoff_example_directory_passes(self):
        result = ENGINE.validate_handoff_examples(ROOT, self.image_registry)
        self.assertTrue(result["ok"])
        self.assertEqual(4, result["handoff_examples"])

    def test_readiness_report_can_be_built(self):
        result = ENGINE.build_readiness_report(ROOT)
        self.assertTrue(result["ok"])
        self.assertEqual("A2.1", result["stage"])
        self.assertFalse(result["authority"]["portable_mutation"])


if __name__ == "__main__":
    unittest.main()
