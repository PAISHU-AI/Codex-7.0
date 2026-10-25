import argparse,hashlib,json,os,stat,uuid
from pathlib import Path
S=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json')
T=Path('/Users/hinchamtsang/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json')
POST='1b33aed86a50782019f5a55544ff59caca7b5370fa6b45c9350275009e7a7769';PRE='4f5e09fd3e5cae0c7afcddb9ebd0c6cb2855d21084545daab0d83e1000bfdfec'
H=lambda b:hashlib.sha256(b).hexdigest()
for p in [S,T]:
 for q in [p,*p.parents]:assert not q.is_symlink()
 assert p.resolve()==p and stat.S_IMODE(p.stat().st_mode)==0o644
data=S.read_bytes();assert H(data)==POST and H(T.read_bytes())==PRE
p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');p.add_argument('--approval');p.add_argument('--approval-sha256');p.add_argument('--expected-caller-sha256');a=p.parse_args()
if not a.apply:print(json.dumps({'review_pass':True,'writes':0,'Source_post':POST,'Live_pre':PRE}));raise SystemExit(0)
assert H(Path(__file__).read_bytes())==a.expected_caller_sha256
ap=Path(a.approval);assert not ap.is_symlink() and stat.S_IMODE(ap.stat().st_mode)==0o600 and H(ap.read_bytes())==a.approval_sha256
v=json.loads(ap.read_text());assert v['approved'] is True and v['snapshot_mirror_caller_sha256']==a.expected_caller_sha256 and v['Live_snapshot_target']==str(T) and v['Source_snapshot_post_sha256']==POST and v['Live_snapshot_pre_sha256']==PRE
df=os.open(T.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);name='.snapshot-'+uuid.uuid4().hex+'.tmp'
try:
 old=os.open(T.name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=df)
 try:
  st=os.fstat(old);b=b''
  while chunk:=os.read(old,65536):b+=chunk
  assert H(b)==PRE and stat.S_IMODE(st.st_mode)==0o644
 finally:os.close(old)
 fd=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644,dir_fd=df)
 try:
  offset=0
  while offset<len(data):offset+=os.write(fd,data[offset:])
  os.fchmod(fd,0o644);os.fsync(fd)
 finally:os.close(fd)
 current=os.stat(T.name,dir_fd=df,follow_symlinks=False)
 assert (current.st_dev,current.st_ino,current.st_size,current.st_mtime_ns)==(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns) and H(S.read_bytes())==POST
 os.replace(name,T.name,src_dir_fd=df,dst_dir_fd=df);os.fsync(df)
finally:
 try:os.unlink(name,dir_fd=df)
 except FileNotFoundError:pass
 os.close(df)
assert H(T.read_bytes())==POST and stat.S_IMODE(T.stat().st_mode)==0o644
print(json.dumps({'Live_snapshot_writes':1,'post_sha256':POST,'Source_Current_Queue_HostMemory_writes':0}))
