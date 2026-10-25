from pathlib import Path
import tempfile,json,sys,importlib.util,unittest,hashlib
wave=Path(__file__).resolve().parent
real=next(p for p in wave.parents if (p/'scripts/restore_on_new_mac.sh').is_file())
candidate=wave/'candidate'
spec=importlib.util.spec_from_file_location('observe_restore_tests',candidate/'tests/test_restore_readiness.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with tempfile.TemporaryDirectory(prefix='paishu-restore-observe-tests-') as d:
 fixture=Path(d).resolve()/'project'
 m.create_minimal_restore_fixture(fixture,real,scripts_root=candidate/'scripts',contract_source=wave.parent/'current-profile-wave/candidate/scripts/current_package_contract.py')
 m.PROJECT=fixture;m.RESTORE=fixture/'scripts/restore_on_new_mac.sh';m.PRESERVATION_CONTRACT=fixture/'00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json'
 with (wave/'TEST-OUTPUT.txt').open('w') as output:r=unittest.TextTestRunner(verbosity=2,stream=output).run(unittest.defaultTestLoader.loadTestsFromModule(m))
 result={'tests_run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'success':r.wasSuccessful(),'real_home_accessed':False,'real_apply_executed':False,'fixture_apply_executed':True,'candidate_hashes':{p.relative_to(candidate).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in candidate.rglob('*') if p.is_file()}}
 (wave/'TEST-RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));sys.exit(not r.wasSuccessful())
