"""Execute existing plus appended tests against staged source in isolated fixtures."""
from pathlib import Path
import sys,importlib.util,unittest,json,hashlib
wave=Path(__file__).resolve().parent
root=next(p for p in wave.parents if (p/'scripts/current_package_contract.py').is_file())
candidate=wave/'candidate'
sys.path[:0]=[str(candidate/'scripts'),str(root/'scripts')]
spec=importlib.util.spec_from_file_location('candidate_current_tests',candidate/'tests/test_current_package_contract.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
# The unchanged baseline includes a read-only check of the real three surfaces.
m.PROJECT=root
with (wave/'TEST-OUTPUT.txt').open('w') as output:
 result=unittest.TextTestRunner(verbosity=2,stream=output).run(unittest.defaultTestLoader.loadTestsFromModule(m))
receipt={'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'success':result.wasSuccessful(),'real_builder_executed':False,'candidate_hashes':{p.relative_to(candidate).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in candidate.rglob('*.py')}}
(wave/'TEST-RESULT.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2));sys.exit(not result.wasSuccessful())
