import importlib.util
import json
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "build_phase3_governance_queue.py"
SPEC = importlib.util.spec_from_file_location("phase3", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class Phase3QueueTests(unittest.TestCase):
    def test_contract_totals(self):
        self.assertEqual(25, sum(row[2] for row in MODULE.PORTFOLIOS))
        self.assertEqual({"50", "60", "70", "80", "90"}, set(MODULE.AREA_WEIGHT))

    def test_title_normalization_collapses_variants(self):
        self.assertEqual(MODULE.normalized_title("完整方法论"), MODULE.normalized_title("方法论"))


if __name__ == "__main__": unittest.main()
