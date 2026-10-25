import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "build_phase2_vector_publish_manifest.py"
SPEC = importlib.util.spec_from_file_location("publish_manifest", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class PublishManifestTests(unittest.TestCase):
    def test_frozen_contract(self):
        self.assertEqual("7f85a4d9c84bd1dc1aa453754e01645219b00760f5c82e1150e437716ff3106a", MODULE.APPROVED_PLAN_DIGEST)
        self.assertEqual("paishu-global-v4-siliconflow-qwen3-text06b", MODULE.COLLECTION)


if __name__ == "__main__":
    unittest.main()
