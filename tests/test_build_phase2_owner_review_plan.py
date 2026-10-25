import importlib.util
import json
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "build_phase2_owner_review_plan.py"
SPEC = importlib.util.spec_from_file_location("owner_review", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class OwnerReviewPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        queue_path = Path(__file__).parents[1] / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase2-high-value-candidates/queue.json"
        cls.queue = json.loads(queue_path.read_text(encoding="utf-8"))

    def test_exact_decision_partition_and_access_lanes(self):
        plan = MODULE.build(self.queue, "2026-09-23T00:00:00+08:00")
        self.assertEqual(30, len(plan["recommendations"]))
        self.assertEqual(
            {"accept_active": 13, "deprecate": 4, "keep_review": 7, "request_source": 6},
            plan["recommendation_counts"],
        )
        self.assertEqual(9, len(plan["activation_by_access"]["internal"]))
        self.assertEqual(4, len(plan["activation_by_access"]["confidential"]))
        self.assertFalse(plan["mutation_authority"])
        self.assertFalse(plan["vector_changed"])

    def test_plan_digest_is_deterministic(self):
        first = MODULE.build(self.queue, "2026-09-23T00:00:00+08:00")
        second = MODULE.build(self.queue, "2026-09-23T01:00:00+08:00")
        self.assertEqual(first["plan_digest"], second["plan_digest"])


if __name__ == "__main__":
    unittest.main()
