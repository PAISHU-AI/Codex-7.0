import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class EngineeringDeliverySystemTests(unittest.TestCase):
    def test_candidate_validator_passes(self):
        proc = subprocess.run(
            [sys.executable, "scripts/validate_engineering_delivery_system.py", "validate-candidate"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["ok"])

    def test_support_only_contract(self):
        skill = (ROOT / "SKILL.md").read_text()
        self.assertIn('activation: "explicit-only"', skill)
        self.assertIn('role: "support-only"', skill)
        self.assertIn("may not", skill.lower())
        self.assertIn("final owner", skill.lower())

    def test_registry_hard_boundaries(self):
        registry = json.loads((ROOT / "contracts/engineering-delivery-registry.source.json").read_text())
        boundaries = set(registry["hard_boundaries"])
        self.assertIn("CEO_SCOPE_V1", boundaries)
        self.assertIn("CLEANER_SCOPE_V1", boundaries)
        self.assertIn("GOVERNANCE_MASTER_SCOPE_V1", boundaries)
        self.assertIn("GPT_IMAGE_2_VISUAL_ENGINE", boundaries)
        self.assertIn("PROVIDER_ADAPTERS", boundaries)
        self.assertFalse(registry["mutation_authority"])

    def test_handoff_example_has_no_mutation_authority(self):
        example = json.loads((ROOT / "examples/engineering-delivery-handoff.valid.json").read_text())
        self.assertEqual(example["schema_version"], "paihang-engineering-delivery-handoff/v1")
        self.assertFalse(example["mutation_authority"])
        self.assertNotEqual(example["final_owner"], "paihang-engineering-delivery-system")
        forbidden = " ".join(example["forbidden_actions"]).lower()
        self.assertIn("deployment", forbidden)
        self.assertIn("provider", forbidden)
        self.assertIn("git", forbidden)
        self.assertIn("permission", forbidden)


if __name__ == "__main__":
    unittest.main()
