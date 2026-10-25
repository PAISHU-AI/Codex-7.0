"""Exact external prepublication stage; no Queue claim or Current publish."""
import argparse,runpy,subprocess,json,hashlib,time
from pathlib import Path
R=Path(__file__).resolve().parent
STAGE=Path('/private/tmp/paishu-current-mit-holder-review-20261003')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--expected-revision',type=int,required=True);p.add_argument('--approval',required=True);p.add_argument('--approval-sha256',required=True);p.add_argument('--expected-caller-sha256');p.add_argument('--stage-only',action='store_true');a=p.parse_args();a.execute_after_platform_permission=False
n=runpy.run_path(str(R/'CURRENT-BUILD-REVIEWED-CALLER.py'));d,q,argv=n['prepare'](a);argv+=['--stage-only-output',str(STAGE)]
assert not STAGE.exists() and not STAGE.is_symlink() and STAGE.parent.resolve()==STAGE.parent
if not a.stage_only:print(json.dumps({'review_only':True,'argv':argv,'stage':str(STAGE),'Current_claimed':False,'Current_published':False}));raise SystemExit(0)
assert a.expected_caller_sha256==sha(Path(__file__))
t=time.monotonic();result=subprocess.run(argv,cwd=d['PROJECT'],stdin=subprocess.DEVNULL,capture_output=True,timeout=600)
r={'argv':argv,'exit_code':result.returncode,'elapsed_seconds':time.monotonic()-t,'native_claimed':False,'Current_published':False,'stage_path':str(STAGE),'caller_sha256':sha(Path(__file__))}
for name in ('stdout','stderr'):
 data=getattr(result,name);f=R/('CURRENT-STAGE-ACTUAL.'+name+'.txt')
 with f.open('xb') as out:out.write(data)
 r[name+'_sha256']=hashlib.sha256(data).hexdigest();r[name+'_bytes']=len(data)
with (R/'CURRENT-STAGE-ACTUAL-RECEIPT.json').open('x') as out:json.dump(r,out,indent=2)
print(json.dumps(r));raise SystemExit(result.returncode)
