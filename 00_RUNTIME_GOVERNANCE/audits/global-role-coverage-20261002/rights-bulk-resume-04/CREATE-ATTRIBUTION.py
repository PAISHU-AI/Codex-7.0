"""Exclusive source-only create. Default review never writes runtime assets."""
import argparse,hashlib,json,os,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=HERE/'SOURCE-LIFECYCLE-EXACT-PLAN.json'
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(PLAN.read_bytes())=='44903c7aa4892746bd6faee3eb81170a80a1a0655cf9f70032df54d57d7d3953'
x=json.loads(PLAN.read_text());dst=Path(x['canonical_create']['path']);candidate=Path(x['candidate']['path']);data=candidate.read_bytes()
assert H(data)==x['candidate']['sha256']
def chain(p):
 for f in reversed([p,*p.parents]):
  if f.exists():
   st=f.lstat();assert not stat.S_ISLNK(st.st_mode) and stat.S_ISDIR(st.st_mode)
assert not dst.exists() and not dst.is_symlink();chain(dst.parent)
skill=Path(x['bound_SKILL']['path']);assert H(skill.read_bytes())==x['bound_SKILL']['sha256']
p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');p.add_argument('--root-approval');p.add_argument('--root-approval-sha256');p.add_argument('--expected-caller-sha256');a=p.parse_args()
if not a.apply:
 print(json.dumps({'review_pass':True,'target':str(dst),'post_sha256':H(data),'writes':0}));raise SystemExit(0)
assert a.expected_caller_sha256==H(Path(__file__).read_bytes())
ap=Path(a.root_approval);assert not ap.is_symlink() and stat.S_IMODE(ap.stat().st_mode)==0o600 and H(ap.read_bytes())==a.root_approval_sha256
auth=json.loads(ap.read_text());assert auth['approved'] is True and auth['plan_sha256']==H(PLAN.read_bytes()) and auth['caller_sha256']==a.expected_caller_sha256
assert auth['canonical_doc_target']==str(dst) and auth['canonical_doc_post_sha256']==H(data)
assert H(skill.read_bytes())==x['bound_SKILL']['sha256'];assert not dst.exists() and not dst.is_symlink();chain(dst.parent)
parentfd=os.open(dst.parent.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
try:
 # Approved absent references parent; races fail before any file creation.
 os.mkdir(dst.parent.name,0o755,dir_fd=parentfd)
 ref_fd=os.open(dst.parent.name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parentfd)
 try:
  fd=os.open(dst.name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644,dir_fd=ref_fd)
  try:
   offset=0
   while offset<len(data):offset+=os.write(fd,data[offset:])
   os.fchmod(fd,0o644);os.fsync(fd)
  finally:os.close(fd)
  os.fsync(ref_fd)
 finally:os.close(ref_fd)
finally:os.close(parentfd)
assert H(dst.read_bytes())==H(data) and H(skill.read_bytes())==x['bound_SKILL']['sha256']
print(json.dumps({'created':str(dst),'post_sha256':H(data),'mode':'0644','Source_file_writes':1,'Live_Current_Queue_HostMemory_writes':0}))
