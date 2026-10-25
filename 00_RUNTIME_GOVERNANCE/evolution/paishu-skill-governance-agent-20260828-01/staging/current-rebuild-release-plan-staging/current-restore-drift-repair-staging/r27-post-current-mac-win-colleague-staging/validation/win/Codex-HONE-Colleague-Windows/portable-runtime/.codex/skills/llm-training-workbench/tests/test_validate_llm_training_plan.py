from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts/validate_llm_training_plan.py"
SPEC = importlib.util.spec_from_file_location("validate_llm_training_plan", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def valid_plan() -> dict:
    return {
        "schema_version": "paihang-llm-training-plan/v1",
        "profile": "POST_TRAIN",
        "goal": "bounded adapter evaluation",
        "model": {"id": "local/model", "revision": "sha256:model"},
        "tokenizer": {"id": "local/tokenizer", "revision": "sha256:tokenizer"},
        "dataset": {"id": "local/data", "revision": "sha256:data", "license": "verified", "split_hashes": {"train": "sha256:train", "dev": "sha256:dev", "test": "sha256:test"}},
        "compute": {"topology": "one-gpu-planned", "precision": "bf16", "budget_limit": "0 until approved"},
        "adapters": ["PEFT"],
        "commands": [{"command": "python train.py", "effects": ["GPU"], "executed": False}],
        "checkpoint": {"format": "adapter", "resume_test": "required", "retention": "bounded"},
        "evaluation": {"baseline": "frozen", "held_out": "frozen", "metrics": ["accuracy"], "protected_metrics": ["regression"], "stop_condition": "no gain"},
        "authorization": {"downloads": False, "gpu": False, "auth": False, "spend": False, "remote_mutation": False},
        "observed_result": "UNEXECUTED",
    }


class ValidateTrainingPlanTests(unittest.TestCase):
    def test_valid_plan(self):
        self.assertTrue(MODULE.validate(valid_plan())["ok"])

    def test_rejects_unknown_profile(self):
        plan = valid_plan(); plan["profile"] = "AUTO"
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_rejects_missing_split(self):
        plan = valid_plan(); del plan["dataset"]["split_hashes"]["test"]
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_rejects_unlabeled_effect(self):
        plan = valid_plan(); plan["commands"][0]["effects"] = ["NETWORK"]
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_rejects_executed_command_claim(self):
        plan = valid_plan(); plan["commands"][0]["executed"] = True
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_rejects_missing_protected_metric(self):
        plan = valid_plan(); plan["evaluation"]["protected_metrics"] = []
        with self.assertRaises(ValueError): MODULE.validate(plan)


if __name__ == "__main__":
    unittest.main()

