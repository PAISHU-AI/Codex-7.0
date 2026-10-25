"""Exact Source-only promotion; default readonly review, no Live/Current operation."""
import argparse, hashlib, json, os, stat, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=HERE/'SOURCE29-LIVE29-CURRENT6-PROMOTION-PLAN.json'
ADD=HERE/'SOURCE29-LIFECYCLE-ADDENDUM.json'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(PLAN)=='8c30d26ab1306c49570ac6b3c94e7ef187f5a805d2ff47ed18e71c3be597d997'
assert H(ADD)=='1c35143a5006810a842ce680c9b47d326445ab3d984bedb7f745b86e107ce8c1'
v=json.loads(PLAN.read_text()); a=json.loads(ADD.read_text())
p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');p.add_argument('--root-approval');p.add_argument('--root-approval-sha256');p.add_argument('--expected-caller-sha256');args=p.parse_args()
def ancestors(path):
 for parent in [path,*path.parents]:
  assert not parent.is_symlink(),str(parent)
def inventory(root):
 rows=[]
 for f in sorted(root.rglob('*')):
  ancestors(f)
  if f.is_file():rows.append({'relative_path':str(f.relative_to(root)),'sha256':H(f),'mode':stat.S_IMODE(f.stat().st_mode)})
 return rows
def preflight():
 for root in a['Source29_membership']:assert inventory(Path(root['root']))==root['existing_files']
 for row in v['Source29']:
  src=Path(row['candidate_path']);target=Path(row['target_path']);ancestors(src);ancestors(target)
  assert src.is_file() and H(src)==row['candidate_sha256'] and stat.S_IMODE(src.stat().st_mode)==row['mode']
  if row['source_pre_sha256']=='missing':assert not target.exists()
  else:assert target.is_file() and H(target)==row['source_pre_sha256'] and stat.S_IMODE(target.stat().st_mode)==row['mode']
preflight()
print(json.dumps({'event':'preflight','ok':True,'targets':29,'writes':0}),flush=True)
if not args.apply:raise SystemExit(0)
assert args.expected_caller_sha256==H(Path(__file__))
ap=Path(args.root_approval);ancestors(ap)
assert ap.is_file() and stat.S_IMODE(ap.stat().st_mode)==0o600 and H(ap)==args.root_approval_sha256
approval=json.loads(ap.read_text())
assert approval['approved'] is True and approval['plan_sha256']==H(PLAN) and approval['addendum_sha256']==H(ADD)
assert approval['caller_sha256']==H(Path(__file__))
assert sorted(approval['target_paths'])==sorted(r['target_path'] for r in v['Source29'])
preflight()
for row in v['Source29']:
 target=Path(row['target_path']);data=Path(row['candidate_path']).read_bytes();ancestors(target)
 assert hashlib.sha256(data).hexdigest()==row['candidate_sha256']
 if row['source_pre_sha256']==row['candidate_sha256']:
  print(json.dumps({'event':'verified_noop','target':str(target),'sha256':H(target)}),flush=True);continue
 if row['source_pre_sha256']=='missing':
  fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,row['mode'])
  os.fchmod(fd,row['mode'])
  with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 else:
  assert H(target)==row['source_pre_sha256']
  fd,tmp=tempfile.mkstemp(prefix='.source29-',dir=target.parent)
  try:
   with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
   os.chmod(tmp,row['mode']);ancestors(target);assert H(target)==row['source_pre_sha256']
   os.replace(tmp,target)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
 print(json.dumps({'event':'applied','target':str(target),'sha256':H(target),'mode':stat.S_IMODE(target.stat().st_mode)}),flush=True)
 assert H(target)==row['candidate_sha256'] and stat.S_IMODE(target.stat().st_mode)==row['mode']
for root in a['Source29_membership']:
 observed=inventory(Path(root['root']));assert [r['relative_path'] for r in observed]==root['post_expected_files']
print(json.dumps({'event':'finished','Source29_verified':True,'Live_Current_HostMemory_writes':0}),flush=True)
