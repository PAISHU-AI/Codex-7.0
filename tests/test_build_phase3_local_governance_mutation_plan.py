import importlib.util, unittest
from pathlib import Path
SCRIPT=Path(__file__).parents[1]/"scripts"/"build_phase3_local_governance_mutation_plan.py"; SPEC=importlib.util.spec_from_file_location("p3m",SCRIPT); MODULE=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MODULE)
class Tests(unittest.TestCase):
    def test_dates(self): self.assertEqual("2026-09-23",MODULE.REVIEWED_AT); self.assertEqual("2027-03-23",MODULE.REVIEW_DUE_AT)
    def test_known_supersessions(self): self.assertEqual(2,len(MODULE.SUPERSEDED_BY))
if __name__=="__main__": unittest.main()
