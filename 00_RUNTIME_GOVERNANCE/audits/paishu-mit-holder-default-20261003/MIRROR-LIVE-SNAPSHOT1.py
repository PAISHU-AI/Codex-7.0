"""Exact8 approved canonical-to-Live CAS. Default mode is read-only."""
import argparse, hashlib, json, os, stat, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[2]
PLAN=HERE/'LIVE-SNAPSHOT1-PLAN.json'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(PLAN)=='9e07baa84cb180ac09cbdf6755242cccbcfebf0c4d89c34ee444a6124bdf2ee8'
v=json.loads(PLAN.read_text()); rows=[{'target':r['Live'],'candidate':r['Source'],'pre_sha256':r['pre_sha256'],'post_sha256':r['post_sha256'],'mode':r['mode']} for r in v['rows']]
v['upstream_license_preservation']=[]
p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');p.add_argument('--root-approval');p.add_argument('--root-approval-sha256');p.add_argument('--expected-caller-sha256');a=p.parse_args()
def safe(f):
 for x in [f,*f.parents]:
  assert not x.is_symlink(),str(x)
def preflight():
 for r in rows:
  t=PROJECT/r['target'];c=PROJECT/r['candidate'];safe(t);safe(c)
  assert t.is_file() and c.is_file()
  assert H(t)==r['pre_sha256'] and H(c)==r['post_sha256']
  assert stat.S_IMODE(t.stat().st_mode)==r['mode']==stat.S_IMODE(c.stat().st_mode)
 for r in v['upstream_license_preservation']:
  f=PROJECT/r['path'];safe(f);assert H(f)==r['sha256']
preflight();print(json.dumps({'event':'review','targets':len(rows),'writes':0,'ok':True}),flush=True)
if not a.apply:raise SystemExit(0)
assert a.expected_caller_sha256==H(Path(__file__))
ap=Path(a.root_approval);safe(ap)
assert ap.is_file() and stat.S_IMODE(ap.stat().st_mode)==0o600 and H(ap)==a.root_approval_sha256
au=json.loads(ap.read_text())
assert au['approved'] is True and au['plan_sha256']==H(PLAN) and au['caller_sha256']==H(Path(__file__))
assert sorted(au['target_paths'])==sorted(str(PROJECT/r['target']) for r in rows)
preflight()
for r in rows:
 t=PROJECT/r['target'];data=(PROJECT/r['candidate']).read_bytes();safe(t)
 assert hashlib.sha256(data).hexdigest()==r['post_sha256'] and H(t)==r['pre_sha256']
 fd,tmp=tempfile.mkstemp(prefix='.mit-holder-live-',dir=t.parent)
 try:
  with os.fdopen(fd,'wb') as f:
   os.fchmod(f.fileno(),r['mode']);f.write(data);f.flush();os.fsync(f.fileno())
  safe(t);assert H(t)==r['pre_sha256'];os.replace(tmp,t)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 print(json.dumps({'event':'applied','target':str(t),'sha256':H(t),'mode':stat.S_IMODE(t.stat().st_mode)}),flush=True)
 assert H(t)==r['post_sha256'] and stat.S_IMODE(t.stat().st_mode)==r['mode']
for r in v['upstream_license_preservation']:assert H(PROJECT/r['path'])==r['sha256']
print(json.dumps({'event':'finished','targets':len(rows),'Source_Current_Queue_HostMemory_writes':0}),flush=True)
