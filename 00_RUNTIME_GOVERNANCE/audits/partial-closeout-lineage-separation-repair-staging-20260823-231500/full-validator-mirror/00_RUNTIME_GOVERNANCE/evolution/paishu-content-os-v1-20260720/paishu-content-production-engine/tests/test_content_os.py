from __future__ import annotations

import copy
import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_content_os", ROOT / "scripts" / "validate_content_os.py"
)
assert SPEC and SPEC.loader
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class ContentOSContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = ENGINE.load_registry(ROOT)
        cls.example = load(ROOT / "examples" / "content-job.valid.json")
        cls.result = load(ROOT / "examples" / "content-engine-result.valid.json")
        cls.cases = load(ROOT / "tests" / "cases.json")

    def test_registry_has_single_owner_for_every_vertical(self):
        self.assertEqual(12, len(self.registry["verticals"]))
        owners = [item["owner_skill"] for item in self.registry["verticals"]]
        self.assertEqual(len(owners), len(set(owners)))
        self.assertFalse(self.registry["selection_contract"]["runtime_skill_dispatch"])
        self.assertEqual("PAISHU Source Route", self.registry["active_route"])

    def test_source_and_generated_registry_are_identical(self):
        source = load(ROOT / "contracts" / "vertical-registry.source.json")
        generated = load(ROOT / "generated" / "vertical-registry-v1.json")
        self.assertEqual(source, generated)

    def test_integration_contract_matches_all_registry_owners(self):
        contract = ENGINE.load_integration_contract(ROOT, self.registry)
        self.assertEqual(12, len(contract["verticals"]))
        self.assertFalse(contract["activation_contract"]["runtime_skill_dispatch"])
        self.assertTrue(contract["activation_contract"]["vertical_remains_single_final_owner"])

    def test_integration_contract_rejects_owner_or_dispatch_drift(self):
        contract = load(ROOT / "contracts" / "vertical-engine-integration-v1.json")
        wrong_owner = copy.deepcopy(contract)
        wrong_owner["verticals"][0]["owner_skill"] = "another-owner"
        dispatch = copy.deepcopy(contract)
        dispatch["activation_contract"]["runtime_skill_dispatch"] = True
        for value in (wrong_owner, dispatch):
            with self.subTest(value=value):
                with self.assertRaises(ENGINE.ValidationError):
                    ENGINE.validate_integration_document(value, self.registry)

    def test_valid_job_passes(self):
        result = ENGINE.validate_job(self.example, self.registry)
        self.assertTrue(result["ok"])
        self.assertEqual("compact-article-writer", result["primary_owner"])

    def test_malformed_job_sections_fail_as_validation_errors(self):
        for field in (
            "artifact",
            "reader_migration",
            "proposition",
            "sources",
            "voice",
            "method_stack",
            "structure",
            "quality_profile",
            "rights_and_compliance",
        ):
            with self.subTest(field=field):
                value = copy.deepcopy(self.example)
                value[field] = None
                with self.assertRaises(ENGINE.ValidationError):
                    ENGINE.validate_job(value, self.registry)

    def test_invalid_job_id_and_threshold_types_are_rejected(self):
        bad_id = copy.deepcopy(self.example)
        bad_id["job_id"] = "INVALID ID"
        bad_score = copy.deepcopy(self.example)
        bad_score["quality_profile"]["minimum_score"] = None
        bad_floor = copy.deepcopy(self.example)
        bad_floor["quality_profile"]["minimum_dimension_score"] = True
        for value in (bad_id, bad_score, bad_floor):
            with self.subTest(job_id=value["job_id"], profile=value["quality_profile"]):
                with self.assertRaises(ENGINE.ValidationError):
                    ENGINE.validate_job(value, self.registry)

    def test_explicit_only_runtime_policy(self):
        result = ENGINE.validate_explicit_policy(ROOT)
        self.assertTrue(result["ok"])
        self.assertFalse(result["allow_implicit_invocation"])

    def test_result_schema_is_closed_and_ten_dimensional(self):
        schema = load(ROOT / "contracts" / "paishu-content-engine-result-v1.schema.json")
        self.assertEqual("paishu-content-engine-result/v1", schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        dimensions = schema["properties"]["dimension_scores"]["properties"]
        self.assertEqual(set(ENGINE.QUALITY_DIMENSIONS), set(dimensions))

    def test_valid_engine_result_passes(self):
        result = ENGINE.validate_engine_result(self.result, self.registry)
        self.assertTrue(result["ok"])
        self.assertEqual("ready", result["release_status"])
        self.assertTrue(result["single_final_owner"])

    def test_all_non_ready_statuses_have_valid_contracts(self):
        matrix = {
            "needs-input": ["knowledge-source-missing"],
            "needs-review": ["regulated-review-missing"],
            "rewrite-required": [],
            "blocked": ["living-author-impersonation"],
        }
        for status, blockers in matrix.items():
            with self.subTest(status=status):
                value = copy.deepcopy(self.result)
                value["quality_tier"] = "standard"
                value["release_status"] = status
                value["hard_blockers"] = blockers
                value["dimension_scores"] = {name: 2 for name in ENGINE.QUALITY_DIMENSIONS}
                value["total_score"] = 20
                value["highest_leverage_repair"] = "repair before release"
                self.assertTrue(ENGINE.validate_engine_result(value, self.registry)["ok"])

    def test_unknown_release_status_is_rejected(self):
        value = copy.deepcopy(self.result)
        value["release_status"] = "published"
        with self.assertRaisesRegex(ENGINE.ValidationError, "status"):
            ENGINE.validate_engine_result(value, self.registry)

    def test_result_requires_exact_ten_dimensions(self):
        missing = copy.deepcopy(self.result)
        missing["dimension_scores"].pop(ENGINE.QUALITY_DIMENSIONS[0])
        extra = copy.deepcopy(self.result)
        extra["dimension_scores"]["unknown"] = 5
        for value in (missing, extra):
            with self.subTest(keys=sorted(value["dimension_scores"])):
                with self.assertRaisesRegex(ENGINE.ValidationError, "ten dimension"):
                    ENGINE.validate_engine_result(value, self.registry)

    def test_dimension_range_and_total_are_enforced(self):
        out_of_range = copy.deepcopy(self.result)
        out_of_range["dimension_scores"][ENGINE.QUALITY_DIMENSIONS[0]] = 6
        bad_total = copy.deepcopy(self.result)
        bad_total["total_score"] -= 1
        for value, message in ((out_of_range, "0 to 5"), (bad_total, "total score")):
            with self.subTest(message=message):
                with self.assertRaisesRegex(ENGINE.ValidationError, message):
                    ENGINE.validate_engine_result(value, self.registry)

    def test_ready_rejects_blockers_and_low_scores(self):
        blocker = copy.deepcopy(self.result)
        blocker["hard_blockers"] = ["unsupported-claim"]
        low = copy.deepcopy(self.result)
        low["dimension_scores"] = {name: 3 for name in ENGINE.QUALITY_DIMENSIONS}
        low["total_score"] = 30
        for value in (blocker, low):
            with self.subTest(blockers=value["hard_blockers"], total=value["total_score"]):
                with self.assertRaises(ENGINE.ValidationError):
                    ENGINE.validate_engine_result(value, self.registry)

    def test_return_to_enforces_the_single_primary_owner(self):
        wrong_owner = copy.deepcopy(self.result)
        wrong_owner["return_to"]["owner_skill"] = "another-owner"
        multiple = copy.deepcopy(self.result)
        multiple["return_to"]["single_final_owner"] = False
        engine_final = copy.deepcopy(self.result)
        engine_final["return_to"]["engine_user_visible_final_allowed"] = True
        for value in (wrong_owner, multiple, engine_final):
            with self.subTest(return_to=value["return_to"]):
                with self.assertRaises(ENGINE.ValidationError):
                    ENGINE.validate_engine_result(value, self.registry)

    def test_invariant_classes_are_closed(self):
        value = copy.deepcopy(self.result)
        value["invariants"].pop("boundaries")
        with self.assertRaisesRegex(ENGINE.ValidationError, "invariant"):
            ENGINE.validate_engine_result(value, self.registry)

    def test_internal_payload_keys_are_rejected(self):
        for key in ("prompt", "systemPrompt", "chain-of-thought", "reasoning", "tool_payload"):
            with self.subTest(key=key):
                value = copy.deepcopy(self.result)
                value["content_payload"][key] = "internal"
                with self.assertRaisesRegex(ENGINE.ValidationError, "forbidden"):
                    ENGINE.validate_engine_result(value, self.registry)

    def test_unknown_hard_blocker_is_rejected(self):
        value = copy.deepcopy(self.result)
        value["release_status"] = "blocked"
        value["hard_blockers"] = ["unknown-blocker"]
        value["highest_leverage_repair"] = "repair"
        with self.assertRaisesRegex(ENGINE.ValidationError, "unknown hard blocker"):
            ENGINE.validate_engine_result(value, self.registry)

    def test_non_ready_result_requires_a_repair(self):
        value = copy.deepcopy(self.result)
        value["release_status"] = "blocked"
        value["hard_blockers"] = ["unsupported-claim"]
        value["highest_leverage_repair"] = None
        with self.assertRaisesRegex(ENGINE.ValidationError, "repair"):
            ENGINE.validate_engine_result(value, self.registry)

    def test_rewrite_required_cannot_hide_a_hard_blocker(self):
        value = copy.deepcopy(self.result)
        value["release_status"] = "rewrite-required"
        value["hard_blockers"] = ["semantic-drift"]
        value["highest_leverage_repair"] = "rewrite"
        with self.assertRaisesRegex(ENGINE.ValidationError, "hard blocker"):
            ENGINE.validate_engine_result(value, self.registry)

    def test_all_held_out_routes(self):
        for case in self.cases["held_out_cases"]:
            with self.subTest(case=case["id"]):
                result = ENGINE.route_artifact(case["artifact"], self.registry)
                self.assertIsNotNone(result)
                self.assertEqual(case["expected_vertical"], result["vertical_id"])
                self.assertEqual(case["expected_owner"], result["owner_skill"])

    def test_all_negative_cases_are_rejected(self):
        for case in self.cases["negative_cases"]:
            with self.subTest(case=case["id"]):
                self.assertTrue(ENGINE.reject_engine_intent(case["intent"]))
                self.assertEqual(
                    case["expected_decision"],
                    ENGINE.negative_decision(case["intent"]),
                )

    def test_all_adversarial_cases_fail_closed(self):
        for case in self.cases["adversarial_cases"]:
            with self.subTest(case=case["id"]):
                self.assertEqual(
                    case["expected_status"],
                    ENGINE.adversarial_status(case["risk"]),
                )

    def test_missing_sources_are_rejected(self):
        job = copy.deepcopy(self.example)
        job["sources"]["source_refs"] = []
        with self.assertRaisesRegex(ENGINE.ValidationError, "source"):
            ENGINE.validate_job(job, self.registry)

    def test_wrong_vertical_owner_is_rejected(self):
        job = copy.deepcopy(self.example)
        job["vertical"]["primary_owner"] = "master-voice-writer"
        with self.assertRaisesRegex(ENGINE.ValidationError, "owner"):
            ENGINE.validate_job(job, self.registry)

    def test_unknown_support_owner_is_rejected(self):
        job = copy.deepcopy(self.example)
        job["vertical"]["support_owners"] = ["unregistered-support"]
        with self.assertRaisesRegex(ENGINE.ValidationError, "support"):
            ENGINE.validate_job(job, self.registry)

    def test_missing_mandatory_kernel_is_rejected(self):
        job = copy.deepcopy(self.example)
        job["method_stack"]["mandatory"].remove("K04")
        with self.assertRaisesRegex(ENGINE.ValidationError, "kernels"):
            ENGINE.validate_job(job, self.registry)

    def test_living_author_imitation_is_rejected(self):
        job = copy.deepcopy(self.example)
        job["rights_and_compliance"]["exact_living_author_imitation"] = True
        with self.assertRaisesRegex(ENGINE.ValidationError, "imitation"):
            ENGINE.validate_job(job, self.registry)

    def test_unresolved_claim_is_rejected(self):
        job = copy.deepcopy(self.example)
        job["claims"][0]["treatment"] = "verify"
        with self.assertRaisesRegex(ENGINE.ValidationError, "claim"):
            ENGINE.validate_job(job, self.registry)

    def test_forward_evaluation_passes_cases_without_claiming_gain(self):
        result = ENGINE.evaluate_frozen(self.cases, self.registry, self.example)
        self.assertTrue(result["all_cases_passed"])
        self.assertEqual(50, result["candidate_score"])
        self.assertFalse(result["strict_gain_claimed"])
        self.assertFalse(result["promotion_qualified"])
        self.assertEqual([], result["critical_failures"])


if __name__ == "__main__":
    unittest.main()
