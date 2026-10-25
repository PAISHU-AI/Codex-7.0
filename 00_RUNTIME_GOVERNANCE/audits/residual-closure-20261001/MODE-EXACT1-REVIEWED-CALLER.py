import argparse,json,hashlib,os,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=HERE/'MODE-EXACT1-TIGHTENING-PLAN.json'
PLAN_SHA='04d7fc7d0cf2f05826cef50dce4bc3d0ff993ec8ef2aa27b8351be739325e739'
p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');p.add_argument('--approval');p.add_argument('--approval-sha256');a=p.parse_args()
assert hashlib.sha256(PLAN.read_bytes()).hexdigest()==PLAN_SHA
x=json.loads(PLAN.read_text());t=Path(x['target'])
for parent in [*reversed(t.parents),t]:
 s=parent.lstat();assert not stat.S_ISLNK(s.st_mode) and stat.S_ISDIR(s.st_mode)
s=t.lstat();assert (s.st_dev,s.st_ino,s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode))==(x['target_dev'],x['target_ino'],x['target_uid'],x['target_gid'],int(x['target_pre_mode'],8))
cs=Path(x['Canonical_stat']['path']).lstat();assert not stat.S_ISLNK(cs.st_mode) and stat.S_IMODE(cs.st_mode)==int(x['target_post_mode'],8)
if not a.execute: print(json.dumps({'review_pass':True,'plan_sha256':PLAN_SHA,'target':str(t),'writes':0}));raise SystemExit(0)
ap=Path(a.approval);assert ap.is_file() and not ap.is_symlink() and stat.S_IMODE(ap.stat().st_mode)==0o600
assert hashlib.sha256(ap.read_bytes()).hexdigest()==a.approval_sha256
v=json.loads(ap.read_text());assert v['approved'] is True and v['action_class']=='A2' and v['plan_sha256']==PLAN_SHA and v['exact_targets']==[str(t)]
fd=os.open(t,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
try:
 s=os.fstat(fd);assert (s.st_dev,s.st_ino,s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode))==(x['target_dev'],x['target_ino'],x['target_uid'],x['target_gid'],0o755)
 os.fchmod(fd,0o700);after=os.fstat(fd);assert (after.st_dev,after.st_ino,stat.S_IMODE(after.st_mode))==(s.st_dev,s.st_ino,0o700)
finally:os.close(fd)
print(json.dumps({'actual_target':str(t),'pre_mode':'0755','post_mode':'0700','inode_unchanged':True,'dev_unchanged':True,'owner_unchanged':True,'Source_Current_Queue_HostMemory_writes':0,'content_read':False}))
