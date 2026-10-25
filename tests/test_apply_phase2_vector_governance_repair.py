import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "apply_phase2_vector_governance_repair.py"
SPEC = importlib.util.spec_from_file_location("repair", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class GovernanceRepairTests(unittest.TestCase):
    def test_rewrite_preserves_core(self):
        replacements = {
            "- old one": "- new one",
            "- old two": "- new two",
            "- old three": "- new three",
        }
        text = "## Applicable scope\n\n- old one\n\n## Core knowledge\n\nBody\n\n## Evidence and source mapping\n\n- old two\n- old three\n"
        value = MODULE.rewrite(text, replacements)
        self.assertIn("Body", value)
        self.assertNotIn("old one", value)

    def test_approved_plan_is_frozen(self):
        self.assertEqual("6056ede1ec9ec862a46f319fc55e0ece7f0029e9529b1dc89adf87529373902e", MODULE.APPROVED_PLAN_DIGEST)


if __name__ == "__main__":
    unittest.main()
