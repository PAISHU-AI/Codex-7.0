from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts/validate_structured_output_plan.py"
SPEC = importlib.util.spec_from_file_location("validate_structured_output_plan", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def valid_plan() -> dict:
    return {
        "schema_version": "paihang-structured-output-plan/v1",
        "mode": "SCHEMA",
        "consumer": "local test",
        "constraint": {"kind": "json-schema", "revision": "v1", "sha256": "sha256:constraint"},
        "fixtures": [
            {"id": "ok", "kind": "positive", "sha256": "sha256:ok"},
            {"id": "bad", "kind": "negative", "sha256": "sha256:bad"},
            {"id": "deep", "kind": "adversarial", "sha256": "sha256:deep"},
        ],
        "adapter": {"name": "none", "availability": "missing", "provider": "none"},
        "commands": [{"command": "python3 local_test.py", "effects": [], "executed": False}],
        "evaluation": {"metrics": ["schema_valid_rate", "semantic_valid_rate"], "retry_limit": 0, "stop_condition": "invalid output"},
        "authorization": {"downloads": False, "auth": False, "data_leaves_device": False, "spend": False, "remote_mutation": False},
        "observed_result": "UNEXECUTED",
    }


class ValidateStructuredOutputTests(unittest.TestCase):
    def test_valid_plan(self):
        self.assertTrue(MODULE.validate(valid_plan())["ok"])

    def test_requires_adversarial_fixture(self):
        plan = valid_plan(); plan["fixtures"] = plan["fixtures"][:2]
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_requires_semantic_metric(self):
        plan = valid_plan(); plan["evaluation"]["metrics"] = ["schema_valid_rate"]
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_rejects_unknown_effect(self):
        plan = valid_plan(); plan["commands"][0]["effects"] = ["NETWORK"]
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_rejects_executed_claim(self):
        plan = valid_plan(); plan["commands"][0]["executed"] = True
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_rejects_bad_mode(self):
        plan = valid_plan(); plan["mode"] = "BROAD_GENERATION"
        with self.assertRaises(ValueError): MODULE.validate(plan)


if __name__ == "__main__":
    unittest.main()

