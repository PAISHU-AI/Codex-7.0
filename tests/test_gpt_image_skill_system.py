from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from types import ModuleType


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SKILLS_ROOT = PROJECT_ROOT / "portable-runtime/.codex/skills"
SKILLS_ROOT = Path(os.environ.get("PAISHU_IMAGE_SKILLS_ROOT", DEFAULT_SKILLS_ROOT)).resolve()
ENGINE = "gpt-image-visual-engine"
EXPECTED_VERTICALS = {
    "gpt-image-brand-identity-studio",
    "gpt-image-character-consistency-studio",
    "gpt-image-collage-editor",
    "gpt-image-ecommerce-visual-studio",
    "gpt-image-frontend-mobile",
    "gpt-image-frontend-web",
    "gpt-image-in-image-localization-editor",
    "gpt-image-knowledge-visualizer",
    "gpt-image-poster-studio",
    "gpt-image-ppt-expert",
    "gpt-image-sequential-story-studio",
    "gpt-image-typography-studio",
    "gpt-image-visual-asset-studio",
}
RETIRED_SKILLS = {
    "brandkit",
    "font-design-prompt-generator",
    "gpt-image-content-factory",
    "imagegen-frontend-mobile",
    "imagegen-frontend-web",
    "paishu-social-card-skill-main",
    "poster-prompt-designer",
    "taizhang-collage-prompter",
}


def load_module(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REGISTRY_MODULE = load_module("paishu_image_registry", PROJECT_ROOT / "scripts/generate_gpt_image_registry.py")
GOVERNANCE_SCRIPT = Path(
    os.environ.get(
        "PAISHU_IMAGE_GOVERNANCE_SCRIPT",
        SKILLS_ROOT / "yonghu-preferences/scripts/image_generation_governance.py",
    )
).resolve()
GOVERNANCE_MODULE = load_module("paishu_image_governance", GOVERNANCE_SCRIPT)


def registry_path() -> Path:
    return SKILLS_ROOT / ENGINE / "registry/image-generation-registry.json"


def load_registry() -> dict:
    return json.loads(registry_path().read_text(encoding="utf-8"))


def occurrence(index: int, demand_class: str, run_id: str) -> dict:
    evidence = hashlib.sha256(f"redacted-completion-{index}-{demand_class}".encode()).hexdigest()
    return {
        "schema_version": "paishu-image-generation/task-occurrence-v1",
        "task_id": f"task-{index:04d}",
        "run_id": run_id,
        "observed_at": f"2026-07-18T16:{index:02d}:00Z",
        "semantic_demand_class": demand_class,
        "completion_status": "completed",
        "support_status": "supported",
        "evidence_hash": f"sha256:{evidence}",
        "raw_prompt_included": False,
        "image_data_included": False,
        "sensitive_data_included": False,
    }


class RegistryTests(unittest.TestCase):
    def test_registry_is_deterministic_and_complete(self) -> None:
        first = REGISTRY_MODULE.registry_bytes(REGISTRY_MODULE.build_registry(SKILLS_ROOT))
        second = REGISTRY_MODULE.registry_bytes(REGISTRY_MODULE.build_registry(SKILLS_ROOT))
        self.assertEqual(first, second)
        self.assertEqual(first, registry_path().read_bytes())
        registry = json.loads(first)
        self.assertEqual(registry["vertical_count"], 13)
        self.assertEqual({item["skill_name"] for item in registry["verticals"]}, EXPECTED_VERTICALS)
        self.assertEqual(
            [item["skill_name"] for item in registry["verticals"]],
            sorted(item["skill_name"] for item in registry["verticals"]),
        )

    def test_future_vertical_is_discovered_without_engine_edit(self) -> None:
        source_manifest = json.loads(
            (SKILLS_ROOT / "gpt-image-poster-studio/references/image-generation-manifest.json").read_text(
                encoding="utf-8"
            )
        )
        with tempfile.TemporaryDirectory() as temporary:
            skills = Path(temporary) / "skills"
            first_dir = skills / source_manifest["skill_name"] / "references"
            first_dir.mkdir(parents=True)
            (first_dir / "image-generation-manifest.json").write_text(
                json.dumps(source_manifest), encoding="utf-8"
            )

            future = copy.deepcopy(source_manifest)
            future["skill_name"] = "gpt-image-future-test-studio"
            future["owner"] = future["skill_name"]
            future["demand_classes"] = ["future-test-image-demand"]
            future["qa_profile"]["profile_id"] = "future-test-v1"
            future_dir = skills / future["skill_name"] / "references"
            future_dir.mkdir(parents=True)
            (future_dir / "image-generation-manifest.json").write_text(
                json.dumps(future), encoding="utf-8"
            )
            registry = REGISTRY_MODULE.build_registry(skills)
            self.assertEqual(registry["vertical_count"], 2)
            self.assertIn(future["skill_name"], {item["skill_name"] for item in registry["verticals"]})

    def test_frozen_routing_fixtures(self) -> None:
        registry = load_registry()
        owner_by_demand = {}
        operations_by_owner = {}
        for vertical in registry["verticals"]:
            operations_by_owner[vertical["owner"]] = set(vertical["operations"])
            for demand_class in vertical["demand_classes"]:
                self.assertNotIn(demand_class, owner_by_demand)
                owner_by_demand[demand_class] = vertical["owner"]

        cases = json.loads(
            (PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evals/gpt-image-skill-system/cases.json").read_text(
                encoding="utf-8"
            )
        )
        for case in cases:
            with self.subTest(case=case["id"]):
                if case["expected_owner"] is None:
                    self.assertNotIn(case["demand_class"], owner_by_demand)
                else:
                    self.assertEqual(owner_by_demand.get(case["demand_class"]), case["expected_owner"])
                    if "expected_operation" in case:
                        self.assertIn(case["expected_operation"], operations_by_owner[case["expected_owner"]])

    def test_visual_asset_card_category_and_negative_fixtures(self) -> None:
        registry = load_registry()
        owner_by_demand = {
            demand: vertical["owner"]
            for vertical in registry["verticals"]
            for demand in vertical["demand_classes"]
        }
        operations_by_owner = {
            vertical["owner"]: set(vertical["operations"])
            for vertical in registry["verticals"]
        }
        cases = json.loads(
            (PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/evals/gpt-image-skill-system/visual-asset-card-cases.json").read_text(encoding="utf-8")
        )
        self.assertEqual(len(cases), 12)
        self.assertEqual(len({case["id"] for case in cases}), 12)
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(owner_by_demand.get(case["demand_class"]), case["expected_owner"])
                if case["expected_owner"] is not None:
                    self.assertIn(case["expected_operation"], operations_by_owner[case["expected_owner"]])

        wrapper_policy = (SKILLS_ROOT / "visual-asset-card/agents/openai.yaml").read_text(encoding="utf-8")
        vertical_policy = (SKILLS_ROOT / "gpt-image-visual-asset-studio/agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: true", wrapper_policy)
        self.assertIn("allow_implicit_invocation: false", vertical_policy)
        self.assertEqual(owner_by_demand["reference-bound-visual-asset-card"], "gpt-image-visual-asset-studio")

    def test_engine_and_vertical_execution_boundaries(self) -> None:
        engine_manifest = json.loads(
            (SKILLS_ROOT / ENGINE / "references/engine-manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(engine_manifest["model_execution_path"], "system-built-in-gpt-image-surface")
        self.assertEqual(engine_manifest["softwareAgent"], {"name": "ChatGPT", "version": "gpt-image"})
        self.assertTrue(engine_manifest["direct_builtin_invocation_owner"])
        self.assertEqual(engine_manifest["model_payload_source"], "generation_instruction_only")
        self.assertIn("reasoning_or_analysis", engine_manifest["model_payload_excludes"])
        self.assertIn("creative_brief", engine_manifest["model_payload_excludes"])
        self.assertFalse(engine_manifest["domain_strategy_owner"])
        self.assertFalse(engine_manifest["global_router"])
        self.assertFalse(engine_manifest["external_execution_allowed"])
        self.assertFalse(engine_manifest["fallback_allowed"])

        for skill_name in EXPECTED_VERTICALS:
            manifest = json.loads(
                (SKILLS_ROOT / skill_name / "references/image-generation-manifest.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(manifest["owner"], skill_name)
            self.assertEqual(manifest["model_policy"]["execution_path"], "system-built-in-gpt-image-surface")
            self.assertEqual(
                manifest["model_policy"]["softwareAgent"],
                {"name": "ChatGPT", "version": "gpt-image"},
            )
            self.assertFalse(manifest["model_policy"]["direct_builtin_invocation_allowed"])
            self.assertFalse(manifest["model_policy"]["external_execution_allowed"])
            self.assertFalse(manifest["model_policy"]["fallback_allowed"])
            self.assertEqual(manifest["engine_dependency"], {"skill_name": ENGINE, "required": True})
            self.assertEqual(
                manifest["contracts"], {"job": "paishu-image-job/v1", "result": "paishu-image-result/v1"}
            )
            self.assertTrue(manifest["qa_profile"]["exact_glyph_qa"])

    def test_image_job_contract_enforces_prompt_only_payload(self) -> None:
        schema = json.loads(
            (SKILLS_ROOT / ENGINE / "contracts/paishu-image-job.schema.json").read_text(encoding="utf-8")
        )
        self.assertIn("model_prompt_boundary", schema["required"])
        boundary = schema["properties"]["model_prompt_boundary"]
        self.assertIn("model_receives_only_generation_instruction", boundary["required"])
        excluded = boundary["properties"]["excluded_from_model_payload"]["items"]["enum"]
        self.assertIn("reasoning_or_analysis", excluded)
        self.assertIn("creative_brief", excluded)

    def test_fpv_overlay_has_one_registered_owner(self) -> None:
        owners = [
            item["owner"]
            for item in load_registry()["verticals"]
            if "fpv-camera-path-overlay" in item["demand_classes"]
        ]
        self.assertEqual(owners, ["gpt-image-knowledge-visualizer"])

    def test_retired_portable_folders_are_absent(self) -> None:
        for retired in RETIRED_SKILLS:
            self.assertFalse((SKILLS_ROOT / retired).exists(), retired)


class RepetitionGovernanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary.name) / "repetition.sqlite3"
        GOVERNANCE_MODULE.initialize_database(self.database)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_counts_one_to_three_do_not_trigger_and_four_triggers_once(self) -> None:
        for index in range(1, 4):
            result = GOVERNANCE_MODULE.record_occurrence(
                self.database, occurrence(index, "poster-key-visual", "run-0001"), registry_path()
            )
            self.assertTrue(result["recorded"])
            self.assertIsNone(result["foreground_task"])

        fourth = GOVERNANCE_MODULE.record_occurrence(
            self.database, occurrence(4, "poster-key-visual", "run-0002"), registry_path()
        )
        packet = fourth["foreground_task"]
        self.assertIsNotNone(packet)
        self.assertEqual(packet["route_contract"], "CEO_SCOPE_V1")
        self.assertEqual(packet["mode"], "SKILL_FACTORY")
        self.assertEqual(packet["asset_decision"], "extend-existing")
        self.assertEqual(packet["existing_owner"], "gpt-image-poster-studio")
        self.assertEqual(packet["scope"]["occurrence_count"], 4)
        self.assertGreaterEqual(packet["scope"]["independent_runs"], 2)
        for field in (
            "auto_promotion",
            "portable_promotion_authorized",
            "live_sync_authorized",
            "deletion_authorized",
            "current_rebuild_authorized",
            "raw_prompt_included",
            "image_data_included",
            "sensitive_data_included",
        ):
            self.assertFalse(packet[field])

        duplicate = GOVERNANCE_MODULE.record_occurrence(
            self.database, occurrence(4, "poster-key-visual", "run-0002"), registry_path()
        )
        self.assertFalse(duplicate["recorded"])
        fifth = GOVERNANCE_MODULE.record_occurrence(
            self.database, occurrence(5, "poster-key-visual", "run-0003"), registry_path()
        )
        self.assertIsNone(fifth["foreground_task"])
        status = GOVERNANCE_MODULE.query_status(self.database)
        self.assertEqual(len(status["triggers"]), 1)

    def test_same_run_occurrences_do_not_qualify(self) -> None:
        for index in range(1, 5):
            result = GOVERNANCE_MODULE.record_occurrence(
                self.database, occurrence(index, "poster-key-visual", "run-0001"), registry_path()
            )
        self.assertIsNone(result["foreground_task"])
        status = GOVERNANCE_MODULE.query_status(self.database)
        self.assertEqual(status["demand_classes"][0]["occurrence_count"], 4)
        self.assertEqual(status["demand_classes"][0]["independent_runs"], 1)
        self.assertEqual(status["triggers"], [])

        fifth = GOVERNANCE_MODULE.record_occurrence(
            self.database, occurrence(5, "poster-key-visual", "run-0002"), registry_path()
        )
        self.assertIsNotNone(fifth["foreground_task"])
        self.assertEqual(fifth["foreground_task"]["scope"]["occurrence_count"], 5)
        sixth = GOVERNANCE_MODULE.record_occurrence(
            self.database, occurrence(6, "poster-key-visual", "run-0003"), registry_path()
        )
        self.assertIsNone(sixth["foreground_task"])
        status = GOVERNANCE_MODULE.query_status(self.database)
        self.assertEqual(len(status["triggers"]), 1)

    def test_unknown_owner_yields_new_skill_without_promotion(self) -> None:
        for index in range(1, 5):
            run_id = "run-0001" if index < 4 else "run-0002"
            result = GOVERNANCE_MODULE.record_occurrence(
                self.database, occurrence(index, "future-unowned-image-class", run_id), registry_path()
            )
        packet = result["foreground_task"]
        self.assertEqual(packet["asset_decision"], "new-skill")
        self.assertIsNone(packet["existing_owner"])
        self.assertFalse(packet["auto_promotion"])

    def test_payload_with_raw_prompt_field_is_rejected(self) -> None:
        payload = occurrence(1, "poster-key-visual", "run-0001")
        payload["raw_prompt"] = "must never be accepted"
        with self.assertRaises(GOVERNANCE_MODULE.GovernanceError):
            GOVERNANCE_MODULE.validate_occurrence(payload)


if __name__ == "__main__":
    unittest.main()
