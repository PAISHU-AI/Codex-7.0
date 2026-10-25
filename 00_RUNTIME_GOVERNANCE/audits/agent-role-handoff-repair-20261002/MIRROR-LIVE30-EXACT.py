"""Exact thirty-file Canonical-to-Live mirror; default readonly review."""
import argparse,hashlib,json,os,stat,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;PLAN=HERE/'LIVE30-EXACT-MIRROR-PLAN.json'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(PLAN)=='513908c07572b1288de949e0b432b2fe150ad19af9af16e9dd9a760539db27bd'
x=json.loads(PLAN.read_text())
a=argparse.ArgumentParser();a.add_argument('--apply',action='store_true');a.add_argument('--root-approval');a.add_argument('--root-approval-sha256');a.add_argument('--expected-caller-sha256');args=a.parse_args()
def ancestors(p):
 for item in [p,*p.parents]:assert not item.is_symlink(),str(item)
def check():
 for r in x['targets']:
  src=Path(r['source']);dst=Path(r['target']);ancestors(src);ancestors(dst)
  assert src.is_file() and H(src)==r['source_sha256'] and stat.S_IMODE(src.stat().st_mode)==r['mode']
  if r['target_pre_sha256']=='missing':assert not dst.exists()
  else:assert dst.is_file() and H(dst)==r['target_pre_sha256'] and stat.S_IMODE(dst.stat().st_mode)==r['mode']
check();print(json.dumps({'event':'review','ok':True,'targets':30,'writes':0}),flush=True)
if not args.apply:raise SystemExit(0)
assert args.expected_caller_sha256==H(Path(__file__))
ap=Path(args.root_approval);ancestors(ap);assert ap.is_file() and stat.S_IMODE(ap.stat().st_mode)==0o600 and H(ap)==args.root_approval_sha256
v=json.loads(ap.read_text());assert v['approved'] is True and v['plan_sha256']==H(PLAN) and v['caller_sha256']==H(Path(__file__))
assert sorted(v['target_paths'])==sorted(r['target'] for r in x['targets'])
check()
for r in x['targets']:
 src=Path(r['source']);dst=Path(r['target']);data=src.read_bytes();ancestors(dst);assert hashlib.sha256(data).hexdigest()==r['source_sha256']
 if r['target_pre_sha256']==r['source_sha256']:
  print(json.dumps({'event':'verified_noop','target':str(dst),'sha256':H(dst)}),flush=True);continue
 if r['target_pre_sha256']=='missing':
  fd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,r['mode']);os.fchmod(fd,r['mode'])
  with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 else:
  assert H(dst)==r['target_pre_sha256'];fd,tmp=tempfile.mkstemp(prefix='.live30-',dir=dst.parent)
  try:
   with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
   os.chmod(tmp,r['mode']);ancestors(dst);assert H(dst)==r['target_pre_sha256'];os.replace(tmp,dst)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
 print(json.dumps({'event':'mirrored','target':str(dst),'sha256':H(dst),'mode':stat.S_IMODE(dst.stat().st_mode)}),flush=True)
 assert H(dst)==r['source_sha256'] and stat.S_IMODE(dst.stat().st_mode)==r['mode']
for r in x['targets']:assert H(Path(r['source']))==H(Path(r['target']))==r['source_sha256']
print(json.dumps({'event':'finished','Live30_parity':True,'Source_Current_HostMemory_writes':0}),flush=True)
