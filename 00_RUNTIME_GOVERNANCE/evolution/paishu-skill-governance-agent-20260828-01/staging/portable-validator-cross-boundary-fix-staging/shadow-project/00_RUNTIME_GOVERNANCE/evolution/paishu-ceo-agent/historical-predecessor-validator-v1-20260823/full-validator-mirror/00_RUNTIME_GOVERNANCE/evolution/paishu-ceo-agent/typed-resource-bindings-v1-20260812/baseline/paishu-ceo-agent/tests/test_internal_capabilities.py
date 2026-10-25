from __future__ import annotations

import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT_ROOT / "scripts/validate_internal_capabilities.py"
SPEC = importlib.util.spec_from_file_location("internal_capabilities", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class InternalCapabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = json.loads(MODULE.REGISTRY.read_text(encoding="utf-8"))
        cls.catalog = json.loads(MODULE.CATALOG.read_text(encoding="utf-8"))

    def test_current_registry_and_catalog_pass(self) -> None:
        result = MODULE.validate_registry_data(self.registry, self.catalog)
        self.assertEqual(result["capability_count"], 5)
        self.assertEqual(result["source_count"], 5)

    def test_registry_has_one_public_entrypoint(self) -> None:
        self.assertEqual(
            self.registry["entry_policy"]["same_class_entrypoints"],
            ["paishu-ceo-agent"],
        )
        self.assertEqual(
            self.registry["entry_policy"]["external_skill_dispatch"],
            "forbidden",
        )
        self.assertEqual(
            self.registry["entry_policy"]["delegated_route_contracts"],
            ["CEO_SCOPE_V1", "GOVERNANCE_MASTER_SCOPE_V1"],
        )

    def test_governance_master_has_no_source_skill_dependency(self) -> None:
        capability = next(
            item
            for item in self.registry["capabilities"]
            if item["id"] == "ceo-governance-master"
        )
        self.assertEqual(capability["source_skills"], [])
        self.assertEqual(capability["modes"], ["GOVERNANCE_MASTER"])

    def test_runtime_skill_dependency_is_rejected(self) -> None:
        value = copy.deepcopy(self.registry)
        value["capabilities"][0]["source_skills"][0]["runtime_dependency"] = True
        with self.assertRaisesRegex(MODULE.CapabilityError, "runtime dependency"):
            MODULE.validate_registry_data(value, self.catalog)

    def test_absorbed_skill_catalog_owner_is_rejected(self) -> None:
        value = copy.deepcopy(self.catalog)
        task = next(task for task in value["tasks"] if task["id"] == "STATUS-PACKAGE-FRESHNESS")
        task["owner"] = "codex-asset-pack-operator"
        with self.assertRaisesRegex(MODULE.CapabilityError, "owner must"):
            MODULE.validate_registry_data(self.registry, value)

    def test_missing_internal_asset_is_rejected(self) -> None:
        value = copy.deepcopy(self.registry)
        value["capabilities"][0]["internal_scripts"].append("scripts/missing.py")
        with self.assertRaisesRegex(MODULE.CapabilityError, "missing"):
            MODULE.validate_registry_data(value, self.catalog)

    def test_task_cannot_bind_to_two_capabilities(self) -> None:
        value = copy.deepcopy(self.registry)
        value["capabilities"][1]["task_ids"].append("STATUS-PACKAGE-FRESHNESS")
        with self.assertRaisesRegex(MODULE.CapabilityError, "multiple"):
            MODULE.validate_registry_data(value, self.catalog)


if __name__ == "__main__":
    unittest.main()
