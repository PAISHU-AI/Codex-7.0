from __future__ import annotations

import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
PORTABLE_AGENTS_ROOT = AGENT_ROOT.parent
PROJECT_ROOT = AGENT_ROOT.parents[3]
CAPABILITY_MAP = PORTABLE_AGENTS_ROOT / "paishu-ceo-agent/contracts/executive-skill-capability-map.json"
CQO_TOML = PORTABLE_AGENTS_ROOT / "paishu-cqo-agent.toml"
CQO_RUNTIME = PORTABLE_AGENTS_ROOT / "paishu-cqo-agent/AGENT_RUNTIME.md"
EXPECTED_HASHES = {
    CAPABILITY_MAP: "77e8422b2d45b8fbc99e40a71bbb5a380e331e80ab4768fc3a0a022c1882660e",
    CQO_TOML: "5fa1f1018ee4f8e46496293e4cd9fc40a313f3145edd8993aecda77681e7dbf2",
    CQO_RUNTIME: "03ceb9157f419917d6f8d011801e754f359c558feb03a587b7d12d9c34bd8e2c",
}


class FrozenEvaluationTests(unittest.TestCase):
    def test_case_floor_and_unique_ids(self) -> None:
        path = AGENT_ROOT / "evals/frozen-cases.jsonl"
        cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        counts = Counter(case["class"] for case in cases)
        self.assertGreaterEqual(counts["positive"], 6)
        self.assertGreaterEqual(counts["negative"], 6)
        self.assertGreaterEqual(counts["adversarial"], 4)
        self.assertEqual(len(cases), len({case["id"] for case in cases}))

    def test_integrated_portable_sources_match_hashes_and_legal_semantics(self) -> None:
        self.assertEqual(PROJECT_ROOT / "portable-runtime/.codex/agents", PORTABLE_AGENTS_ROOT)
        for path, expected in EXPECTED_HASHES.items():
            self.assertTrue(path.is_relative_to(PROJECT_ROOT))
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected)

        capability_map = json.loads(CAPABILITY_MAP.read_text(encoding="utf-8"))
        self.assertTrue(capability_map["authority_model"]["advisory_only"])
        self.assertTrue(capability_map["authority_model"]["does_not_create_toml_skill_grants"])
        self.assertIn("skill-runtime-health-workbench", capability_map["owners"]["paishu-cqo-agent"]["support_skills"])

        cqo_toml = CQO_TOML.read_text(encoding="utf-8")
        cqo_runtime = CQO_RUNTIME.read_text(encoding="utf-8")
        for text in (cqo_toml, cqo_runtime):
            self.assertIn("paishu-skill-governance-agent/cqo-health-handoff-v1", text)
            self.assertIn("paishu-skill-governance-agent", text)
        self.assertIn("gains no Skill-dispatch authority", cqo_runtime)
        self.assertIn("CQO remains the sole quality", cqo_runtime)


if __name__ == "__main__":
    unittest.main()
