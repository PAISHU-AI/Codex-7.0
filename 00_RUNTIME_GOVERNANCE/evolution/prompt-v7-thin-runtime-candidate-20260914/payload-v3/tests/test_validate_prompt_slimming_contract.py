import importlib.util
import os
import unittest
from pathlib import Path

PAYLOAD = Path(__file__).resolve().parents[1]
PROJECT = Path(os.environ["PAISHU_PROJECT_ROOT"]).resolve()
SPEC = importlib.util.spec_from_file_location("prompt_validator", PAYLOAD / "scripts/validate_prompt_slimming_contract.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class PromptSlimmingTests(unittest.TestCase):
    def test_v7_candidate(self):
        result = MOD.validate(PROJECT, PAYLOAD)
        self.assertTrue(result["ok"], result)
        self.assertFalse(result["mutation_authority"])
        self.assertFalse(result["direct_dispatch"])
        self.assertTrue(result["runtime_manifest_validation"]["ok"])

    def test_runtime_budget_negative(self):
        result = MOD.validate(PROJECT, PAYLOAD)
        self.assertLessEqual(result["prompt_checks"][0]["bytes"], result["prompt_checks"][0]["limit"])


if __name__ == "__main__":
    unittest.main()
