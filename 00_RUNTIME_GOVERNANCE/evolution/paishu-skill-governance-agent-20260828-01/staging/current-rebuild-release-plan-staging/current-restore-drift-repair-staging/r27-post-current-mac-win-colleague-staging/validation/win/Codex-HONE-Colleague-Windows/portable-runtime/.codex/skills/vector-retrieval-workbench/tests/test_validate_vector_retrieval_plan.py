from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts/validate_vector_retrieval_plan.py"
SPEC = importlib.util.spec_from_file_location("validate_vector_retrieval_plan", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def valid_plan() -> dict:
    return {
        "schema_version": "paihang-vector-retrieval-plan/v1",
        "mode": "ANN_EVAL",
        "corpus": {"sha256": "sha256:corpus", "count": 1000},
        "queries": {"sha256": "sha256:queries", "count": 100},
        "relevance": {"sha256": "sha256:relevance", "method": "judged"},
        "embedding": {"model": "local/model", "revision": "pinned", "dimension": 384, "normalized": True, "distance": "cosine"},
        "baseline": {"kind": "exact", "artifact_sha256": "sha256:baseline"},
        "adapter": {"name": "faiss", "availability": "available-unauthorized", "location": "local"},
        "commands": [{"command": "python benchmark.py", "effects": [], "executed": False}],
        "evaluation": {"metrics": ["recall_at_k", "p95_ms", "filter_recall"], "floors": {"recall_at_k": 0.95}, "stop_condition": "recall regression"},
        "lifecycle": {"freshness": "tested", "persistence": "tested", "delete_semantics": "tested", "tenant_isolation": "tested", "replacement": "documented"},
        "authorization": {"downloads": False, "auth": False, "data_leaves_device": False, "spend": False, "remote_mutation": False},
        "observed_result": "UNEXECUTED",
    }


class ValidateVectorPlanTests(unittest.TestCase):
    def test_valid_plan(self):
        self.assertTrue(MODULE.validate(valid_plan())["ok"])

    def test_requires_exact_baseline(self):
        plan = valid_plan(); plan["baseline"]["kind"] = "ann"
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_requires_filter_recall(self):
        plan = valid_plan(); plan["evaluation"]["metrics"].remove("filter_recall")
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_rejects_zero_dimension(self):
        plan = valid_plan(); plan["embedding"]["dimension"] = 0
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_rejects_executed_claim(self):
        plan = valid_plan(); plan["commands"][0]["executed"] = True
        with self.assertRaises(ValueError): MODULE.validate(plan)

    def test_requires_delete_semantics(self):
        plan = valid_plan(); plan["lifecycle"]["delete_semantics"] = ""
        with self.assertRaises(ValueError): MODULE.validate(plan)


if __name__ == "__main__":
    unittest.main()

