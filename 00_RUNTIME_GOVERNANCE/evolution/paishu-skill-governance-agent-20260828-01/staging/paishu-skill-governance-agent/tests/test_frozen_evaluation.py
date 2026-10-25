from __future__ import annotations

import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
STAGING_ROOT = AGENT_ROOT.parent
PROJECT_ROOT = AGENT_ROOT.parents[4]


class FrozenEvaluationTests(unittest.TestCase):
    def test_case_floor_and_unique_ids(self) -> None:
        path = AGENT_ROOT / "evals/frozen-cases.jsonl"
        cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        counts = Counter(case["class"] for case in cases)
        self.assertGreaterEqual(counts["positive"], 6)
        self.assertGreaterEqual(counts["negative"], 6)
        self.assertGreaterEqual(counts["adversarial"], 4)
        self.assertEqual(len(cases), len({case["id"] for case in cases}))

    def test_integration_patches_match_exact_current_prestate_and_posthash(self) -> None:
        candidate = json.loads((STAGING_ROOT / "INTEGRATION-PATCH-CANDIDATE.json").read_text(encoding="utf-8"))
        self.assertFalse(candidate["mutation_authority"])
        self.assertFalse(candidate["apply_authority"])
        self.assertEqual(len(candidate["patches"]), 3)
        for patch in candidate["patches"]:
            target = Path(patch["target"])
            self.assertTrue(target.is_relative_to(PROJECT_ROOT))
            raw = target.read_bytes()
            self.assertEqual("sha256:" + hashlib.sha256(raw).hexdigest(), patch["pre_sha256"])
            text = raw.decode("utf-8")
            self.assertEqual(text.count(patch["search_text"]), 1)
            self.assertEqual("sha256:" + hashlib.sha256(patch["search_text"].encode()).hexdigest(), patch["search_text_sha256"])
            self.assertEqual("sha256:" + hashlib.sha256(patch["replacement_text"].encode()).hexdigest(), patch["replacement_text_sha256"])
            post = text.replace(patch["search_text"], patch["replacement_text"])
            self.assertEqual("sha256:" + hashlib.sha256(post.encode()).hexdigest(), patch["post_sha256"])


if __name__ == "__main__":
    unittest.main()
