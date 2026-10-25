from pathlib import Path
import importlib.util,sys,unittest,tempfile,shlex
root=Path.cwd();out=root/'00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/source-wave1'
mode=sys.argv[1]
spec=importlib.util.spec_from_file_location('restore_existing_tests',root/'tests/test_restore_readiness.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'restore.sh';s=(out/mode/'scripts/restore_on_new_mac.sh').read_text();first='PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"';assert s.count(first)==1;s=s.replace(first,'PROJECT_ROOT='+shlex.quote(str(root)),1);p.write_text(s);m.RESTORE=p
 suite=unittest.defaultTestLoader.loadTestsFromModule(m);result=unittest.TextTestRunner(verbosity=2).run(suite)
 sys.exit(not result.wasSuccessful())
