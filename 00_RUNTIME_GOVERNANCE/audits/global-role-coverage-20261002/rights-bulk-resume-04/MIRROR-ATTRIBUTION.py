"""Exact Source-to-Live one-file mirror; requires independent A2/platform gate."""
import argparse,hashlib,json,os,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE/'SOURCE-LIFECYCLE-EXACT-PLAN.json';H=lambda b:hashlib.sha256(b).hexdigest()
assert H(P.read_bytes())=='44903c7aa4892746bd6faee3eb81170a80a1a0655cf9f70032df54d57d7d3953'
x=json.loads(P.read_text());source=Path(x['canonical_create']['path']);target=Path(x['separate_Live_A2']['path']);expected=x['candidate']['sha256']
for p in reversed([target.parent,*target.parent.parents]):
 if p.exists():assert not p.is_symlink() and p.is_dir()
assert not target.exists() and not target.is_symlink()
ready=source.is_file() and not source.is_symlink() and H(source.read_bytes())==expected
p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');p.add_argument('--approval');p.add_argument('--approval-sha256');p.add_argument('--expected-caller-sha256');a=p.parse_args()
if not a.apply:print(json.dumps({'writes':0,'Source_ready':ready,'Live_target_absent':True}));raise SystemExit(0)
assert ready and H(Path(__file__).read_bytes())==a.expected_caller_sha256
ap=Path(a.approval);assert not ap.is_symlink() and stat.S_IMODE(ap.stat().st_mode)==0o600 and H(ap.read_bytes())==a.approval_sha256
auth=json.loads(ap.read_text());assert auth['approved'] is True and auth['mirror_caller_sha256']==a.expected_caller_sha256 and auth['Live_doc_target']==str(target) and auth['Source_post_sha256']==expected
data=source.read_bytes();assert H(data)==expected
fd=os.open(target.parent.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
try:
 os.mkdir(target.parent.name,0o755,dir_fd=fd);rd=os.open(target.parent.name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
 try:
  wf=os.open(target.name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644,dir_fd=rd)
  try:
   offset=0
   while offset<len(data):offset+=os.write(wf,data[offset:])
   os.fchmod(wf,0o644);os.fsync(wf)
  finally:os.close(wf)
  os.fsync(rd)
 finally:os.close(rd)
finally:os.close(fd)
assert H(target.read_bytes())==H(source.read_bytes())==expected
print(json.dumps({'Live_file_writes':1,'Source_Current_Queue_HostMemory_writes':0,'post_sha256':expected}))
