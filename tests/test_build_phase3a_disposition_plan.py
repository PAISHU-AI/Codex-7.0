import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "build_phase3a_disposition_plan.py"
SPEC = importlib.util.spec_from_file_location("phase3a", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class Phase3ADispositionTests(unittest.TestCase):
    def test_exact_deprecation_set(self):
        self.assertEqual(4, len(MODULE.DEPRECATION_RELATIONS))
        self.assertEqual(13, len(MODULE.REQUIREMENTS))


if __name__ == "__main__": unittest.main()
