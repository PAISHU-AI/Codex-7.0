import importlib.util, os, unittest
from pathlib import Path
PAYLOAD_ROOT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get("PAISHU_PROJECT_ROOT",PAYLOAD_ROOT)).resolve()
SPEC=importlib.util.spec_from_file_location("runtime_manifest_validator",PAYLOAD_ROOT/"scripts/validate_runtime_manifest.py")
MOD=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(MOD)
class RuntimeManifestTests(unittest.TestCase):
    def test_manifest(self):
        candidate=os.environ.get("PAISHU_V7_CANDIDATE_ROOT")
        result=MOD.validate(ROOT,Path(candidate) if candidate else None)
        self.assertTrue(result["ok"],result)
        self.assertEqual(result["dead_reference_count"],0)
        self.assertEqual(result["duplicate_owner_count"],0)
        self.assertFalse(result["mutation_authority"])
if __name__=="__main__": unittest.main()
