import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
RUN = BASE / "run"


def load_module():
    path = BASE / "scripts" / "verify_review.py"
    spec = importlib.util.spec_from_file_location("verify_review", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


review = load_module()


class ReviewVerifierTest(unittest.TestCase):
    def test_current_source_and_artifacts_resume(self):
        result = review.verify_state(RUN / "PIPELINE_STATE.md", BASE / "fixture" / "mini-source.md", RUN)
        self.assertTrue(result["resumable"], result)

    def test_mutated_source_invalidates_at_intake(self):
        result = review.verify_state(RUN / "PIPELINE_STATE.md", BASE / "fixture" / "mini-source-mutated.md", RUN)
        self.assertFalse(result["resumable"])
        self.assertEqual(result["issues"][0]["earliest_stage"], "intake")

    def test_artifact_hash_drift_blocks_resume(self):
        original = (RUN / "PIPELINE_STATE.md").read_text(encoding="utf-8")
        mutated = re.sub(r"(^\s+sha256:\s*)[0-9a-f]{64}$", r"\g<1>" + "0" * 64, original, count=1, flags=re.M)
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "PIPELINE_STATE.md"
            state.write_text(mutated, encoding="utf-8")
            result = review.verify_state(state, BASE / "fixture" / "mini-source.md", RUN)
            self.assertFalse(result["resumable"])
            self.assertEqual(result["issues"][0]["kind"], "artifact_hash_drift")

    def test_eval_matrix_has_all_case_kinds_and_no_negative_failure(self):
        result = review.verify_evals(RUN / "eval-results.json")
        self.assertTrue(result["valid"], result)
        self.assertEqual(result["total"], 16)
        self.assertEqual(result["negative_and_decoy_failures"], [])


if __name__ == "__main__":
    unittest.main()
