from pathlib import Path
import concurrent.futures,subprocess,sys,json,hashlib,time
b=Path(__file__).resolve().parent;t=b/'tests'
commands=[]
for name in ['test_postbuild_resume.py','test_postbuild_resume_native.py','test_postbuild_caller_dependency_repair.py','test_postbuild_release_source_applicability_repair.py']:
 commands.append((name,[sys.executable,'-B',str(t/name)]))
legacy="import sys,unittest;sys.path.insert(0,"+repr(str(t))+");import test_postbuild_resume_expiry_success as m;names=[n for n,v in m.ExpirySuccessTests.__dict__.items() if n.startswith('test_') and callable(v) and not n.startswith('test_idle')];r=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(m.ExpirySuccessTests(n) for n in names));raise SystemExit(not r.wasSuccessful())"
commands += [('LEGACY18',[sys.executable,'-B','-c',legacy]),('IDLE4',[sys.executable,'-B','-m','unittest','discover','-s',str(t),'-p','test_postbuild_resume_expiry_success.py','-k','test_idle','-v'])]
def run(item):
 name,argv=item;before=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=300)
 paths={}
 for side,raw in [('stdout',p.stdout),('stderr',p.stderr)]:
  target=b/(name+'.'+side);target.write_bytes(raw);paths[side+'_path']=str(target);paths[side+'_sha256']=hashlib.sha256(raw).hexdigest()
 result={'name':name,'argv':argv,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-before,**paths};print(json.dumps(result),flush=True);return result
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:results=list(executor.map(run,commands))
(b/'BOUNDED-TEST-RECEIPT.json').write_text(json.dumps({'commands':results,'all_passed':all(r['exit_code']==0 for r in results),'transport':'synthetic metadata/profile; actual SDK/CLI/atomic persistence; V8 actual method unit; real production fixed6 independently pending'},indent=2)+'\n')
raise SystemExit(any(r['exit_code']!=0 for r in results))
