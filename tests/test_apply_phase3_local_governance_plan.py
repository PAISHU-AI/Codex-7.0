import importlib.util, unittest
from pathlib import Path
SCRIPT=Path(__file__).parents[1]/"scripts"/"apply_phase3_local_governance_plan.py"; SPEC=importlib.util.spec_from_file_location("p3a",SCRIPT); MODULE=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MODULE)
class Tests(unittest.TestCase):
    def test_digest(self): self.assertEqual("5f01f252f03fc20491b78c7e51b0c74256f88fb7a13563bf1fe8ed73a42c0442",MODULE.APPROVED_PLAN_DIGEST)
if __name__=="__main__": unittest.main()
