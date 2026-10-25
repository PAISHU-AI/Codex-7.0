import importlib.util
import json
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


OWNER = load("phase4_owner", PROJECT / "scripts/build_phase4_owner_review_plan.py")
MUTATION = load("phase4_mutation", PROJECT / "scripts/build_phase4_local_governance_mutation_plan.py")


class Phase4OwnerAndMutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = PROJECT / "knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase4-governance"
        cls.queue = json.loads((base / "queue.json").read_text(encoding="utf-8"))
        cls.owner = json.loads((base / "owner-review-plan.json").read_text(encoding="utf-8"))
        cls.mutation = json.loads((base / "local-governance-mutation-plan.json").read_text(encoding="utf-8"))

    def test_owner_decisions_cover_queue_once(self):
        self.assertEqual(24, self.owner["document_count"])
        self.assertEqual(
            {"accept_active": 12, "deprecate": 2, "keep_review": 4, "request_source": 6},
            self.owner["recommendation_counts"],
        )
        self.assertEqual({"confidential": 3, "internal": 9}, self.owner["accepted_access_counts"])

    def test_mutation_plan_preserves_core_and_expected_counts(self):
        self.assertEqual(14, self.mutation["mutated_count"])
        self.assertEqual(10, self.mutation["unchanged_count"])
        self.assertEqual({"active": 77, "review": 675, "deprecated": 11}, self.mutation["expected_local_after"])
        self.assertEqual(60, self.mutation["vector_enabled_expected"])
        payload = {
            "owner_plan_digest": self.mutation["owner_plan_digest"],
            "mutated": self.mutation["mutated"],
            "unchanged": self.mutation["unchanged"],
            "reviewed_at": self.mutation["reviewed_at"],
            "review_due_at": self.mutation["review_due_at"],
        }
        self.assertEqual(MUTATION.digest(payload), self.mutation["plan_digest"])

    def test_confidential_acceptances_are_not_vector_publishable(self):
        accepted = [
            row for row in self.owner["documents"]
            if row["recommendation"] == "accept_active" and row["access_tier"] == "confidential"
        ]
        self.assertEqual(3, len(accepted))
        self.assertTrue(all(row["vector_publishable"] is False for row in accepted))


if __name__ == "__main__":
    unittest.main()
