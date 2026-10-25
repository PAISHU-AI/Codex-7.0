import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class EvaluationTests(unittest.TestCase):
    def test_frozen_case_floor_and_ids(self):
        cases = json.loads((ROOT / "evals/cases.json").read_text(encoding="utf-8"))
        self.assertEqual([len(cases[key]) for key in ("positive", "negative", "adversarial")], [6, 8, 6])
        identifiers = sum((cases[key] for key in ("positive", "negative", "adversarial")), [])
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_actual_evaluation_has_evidence(self):
        evaluator = load("dual_surface_evaluator", ROOT / "evaluate.py")
        result = evaluator.evaluate()
        self.assertEqual(result["passed"], 20)
        self.assertEqual(result["failed"], 0)
        self.assertTrue(all(row["executed"] and row["evidence"] for row in result["results"]))

    def test_candidate_and_real_source_are_unchanged(self):
        validator = load("dual_surface_validator_unit", ROOT / "validate_candidate.py")
        self.assertTrue(validator.validate()["ok"])

if __name__ == "__main__":
    unittest.main()
