"""Only exact six task-created stage files after accepted prepublication review."""
import os,stat,json,hashlib,argparse
from pathlib import Path
R=Path(__file__).resolve().parent
S=Path('/private/tmp/paishu-current-mit-holder-review-20261003')
NAMES={'PAISHU-Codex-Current.zip','PAISHU-Codex-Current.SHA256.txt','PAISHU-Codex-Current.install.sh','PAISHU-Codex-Current.install.sh.SHA256.txt','PAISHU-Codex-Current.system-prompt-runtime.txt','PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--acceptance',required=True);p.add_argument('--acceptance-sha256',required=True);p.add_argument('--execute-exact',action='store_true');a=p.parse_args()
ap=Path(a.acceptance).resolve();assert ap.parent==R and ap.name=='CURRENT-STAGE-CANDIDATE-PRIMARY-ACCEPTANCE.json' and not ap.is_symlink() and sha(ap)==a.acceptance_sha256
v=json.loads(ap.read_text());assert v['candidate_accepted'] is True and v['Current6_unchanged'] is True
rows={Path(x['path']).name:x for x in v['stage_files']};assert set(rows)==NAMES and all(Path(x['path']).parent==S for x in rows.values())
root=S.lstat();assert stat.S_ISDIR(root.st_mode) and root.st_uid==os.getuid() and S.resolve()==S and set(os.listdir(S))==NAMES
fd=os.open(S,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
try:
 assert (os.fstat(fd).st_dev,os.fstat(fd).st_ino)==(root.st_dev,root.st_ino)
 checked={}
 for name,row in rows.items():
  f=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
  try:
   st=os.fstat(f);assert stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_uid==os.getuid()
   assert st.st_size==row['bytes'] and stat.S_IMODE(st.st_mode)==row['mode']
   assert (st.st_dev,st.st_ino,st.st_uid,st.st_nlink,st.st_mtime_ns)==(row['dev'],row['inode'],row['uid'],row['nlink'],row['mtime_ns'])
   h=hashlib.file_digest(os.fdopen(os.dup(f),'rb'),'sha256').hexdigest();assert h==row['sha256']
   checked[name]=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
  finally:os.close(f)
 if not a.execute_exact:print(json.dumps({'review_only':True,'stage':str(S),'files':sorted(NAMES)}));raise SystemExit(0)
 out=R/'CURRENT-STAGE-EXACT-DISPOSITION.jsonl'
 with out.open('x') as log:
  for name in sorted(NAMES):
   st=os.stat(name,dir_fd=fd,follow_symlinks=False);assert checked[name]==(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
   assert (S.lstat().st_dev,S.lstat().st_ino)==(root.st_dev,root.st_ino)
   os.unlink(name,dir_fd=fd);log.write(json.dumps({'event':'exact_unlink','name':name,'sha256':rows[name]['sha256']})+'\n');log.flush()
  assert os.listdir(fd)==[]
  assert (S.lstat().st_dev,S.lstat().st_ino)==(root.st_dev,root.st_ino)
  os.rmdir(S);log.write(json.dumps({'event':'empty_rmdir','root':str(S),'absent':not S.exists()})+'\n')
 print(json.dumps({'disposed_exact6':True,'stage_absent':not S.exists(),'Source_Current_HostMemory_writes':0}))
finally:os.close(fd)
