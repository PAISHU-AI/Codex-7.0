import sys,importlib.util,unittest
from pathlib import Path
D=Path(__file__).parent
P=next(p for p in D.parents if (p/'scripts/rights_source_selection.py').is_file())
sys.path.insert(0,str(P/'scripts'))
s=importlib.util.spec_from_file_location('skill_ownership_declarations',D/'skill_ownership_declarations.py')
m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
s=importlib.util.spec_from_file_location('candidate_ownership_tests',D/'test_skill_ownership_declarations.py')
t=importlib.util.module_from_spec(s);sys.modules[s.name]=t;s.loader.exec_module(t)
r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(t))
raise SystemExit(0 if r.wasSuccessful() else 1)
