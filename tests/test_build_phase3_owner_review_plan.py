import importlib.util, unittest
from pathlib import Path
SCRIPT=Path(__file__).parents[1]/"scripts"/"build_phase3_owner_review_plan.py"; SPEC=importlib.util.spec_from_file_location("p3o",SCRIPT); MODULE=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MODULE)
class Tests(unittest.TestCase):
    def test_counts(self):
        values=[v[0] for v in MODULE.DECISIONS.values()]
        self.assertEqual(22,len(values)); self.assertEqual(9,values.count("accept_active")); self.assertEqual(5,values.count("deprecate"))
if __name__=="__main__": unittest.main()
