import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "build_phase2_vector_authorization_plan.py"
SPEC = importlib.util.spec_from_file_location("vector_plan", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class VectorPlanTests(unittest.TestCase):
    def test_digest_is_deterministic(self):
        value = {"b": 2, "a": [1]}
        self.assertEqual(MODULE.digest(value), MODULE.digest(value))

    def test_collection_is_frozen(self):
        self.assertEqual("paishu-global-v4-siliconflow-qwen3-text06b", MODULE.COLLECTION)


if __name__ == "__main__":
    unittest.main()
