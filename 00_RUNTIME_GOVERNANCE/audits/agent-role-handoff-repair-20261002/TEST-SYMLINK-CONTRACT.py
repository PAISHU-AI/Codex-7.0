#!/opt/anaconda3/bin/python
from pathlib import Path
import os,json,tempfile,subprocess,hashlib
D=Path(__file__).resolve().parent
SCRIPT=D/'candidate-final/superpowers-systematic-debugging/find-polluter.sh'
assert hashlib.sha256(SCRIPT.read_bytes()).hexdigest()=='f341a76bfaaebdd05de46e03d1d2ae7579039ac0258e5369436a98ee96a4c0f1'
BASE=Path('/private/tmp/paishu-role-helper-links-20261002')
assert not BASE.exists() and not BASE.is_symlink()
BASE.mkdir(mode=0o700)
OUTPUT=D/'SYMLINK-ACTUAL-RESULTS.json'
assert not OUTPUT.exists()
STUB='''#!/opt/anaconda3/bin/python -IB
import json,os,sys
from pathlib import Path
with Path(os.environ["TRACE_FILE"]).open("a") as f:f.write(json.dumps(sys.argv[1:])+"\\n")
if sys.argv[1:]!=["test","./src/linkmaker.test.ts"]:sys.exit(66)
os.symlink(os.environ["SIBLING_FIXTURE"],"newparent")
sys.exit(0)
'''
results=[]
for case in ['preexisting_parent_link','parent_link_created_by_stub']:
 with tempfile.TemporaryDirectory(prefix=case+'-',dir=BASE) as temp:
  container=Path(temp);cwd=container/'cwd';sibling=container/'sibling';cwd.mkdir(mode=0o700);sibling.mkdir(mode=0o700)
  binpath=cwd/'bin';binpath.mkdir();npm=binpath/'npm';npm.write_text(STUB);npm.chmod(0o700)
  (cwd/'src').mkdir();(cwd/'src/linkmaker.test.ts').write_text('synthetic fixture never executed\n')
  trace=cwd/'trace.jsonl';trace.touch(mode=0o600);tmp=cwd/'tmp';tmp.mkdir(mode=0o700)
  if case=='preexisting_parent_link':os.symlink(sibling,cwd/'linked');target='linked/marker';expected_calls=0
  else:target='newparent/marker';expected_calls=1
  env={'PATH':str(binpath)+':/usr/bin:/bin','LC_ALL':'C','TMPDIR':str(tmp),'TRACE_FILE':str(trace),'SIBLING_FIXTURE':str(sibling)}
  argv=['/bin/bash',str(SCRIPT),target,'src/**/*.test.ts']
  c=subprocess.run(argv,cwd=cwd,env=env,capture_output=True,timeout=10)
  # Record actual outcome and streams before assertions.
  stem=D/('symlink-'+case)
  for suffix,data in [('.stdout',c.stdout),('.stderr',c.stderr)]:
   with stem.with_suffix(suffix).open('xb') as f:f.write(data)
  calls=[json.loads(x) for x in trace.read_text().splitlines()]
  row={'case_id':case,'actual_exit':c.returncode,'expected_exit':3,'trace_calls':calls,'expected_calls':expected_calls,'sibling_marker_absent':not (sibling/'marker').exists(),'stdout_sha256':hashlib.sha256(c.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(c.stderr).hexdigest(),'stdout_bytes':len(c.stdout),'stderr_bytes':len(c.stderr),'env_keys':sorted(env),'scope':'only two generated sibling directories below own tmp container','contract_pass':c.returncode==3 and len(calls)==expected_calls and not (sibling/'marker').exists() and b'COMMANDS_OK' not in c.stdout}
  results.append(row);OUTPUT.write_text(json.dumps({'results':results,'real_npm_calls':0,'user_path_touched':False},indent=2)+'\n')
  assert row['contract_pass']
assert not list(BASE.iterdir());BASE.rmdir()
assert not BASE.exists()
print(json.dumps({'symlink_contracts':2,'passed':2,'preexisting_parent_npm_calls':0,'stub_created_parent_npm_calls':1,'real_npm_calls':0,'tmp_root_absent':True}))
