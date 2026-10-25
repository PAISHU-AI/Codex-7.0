import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "audit_phase2_vector_publish.py"
SPEC = importlib.util.spec_from_file_location("phase2_audit", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class Phase2VectorAuditTests(unittest.TestCase):
    def test_collection_is_frozen(self):
        self.assertEqual("paishu-global-v4-siliconflow-qwen3-text06b", MODULE.COLLECTION)


if __name__ == "__main__":
    unittest.main()
