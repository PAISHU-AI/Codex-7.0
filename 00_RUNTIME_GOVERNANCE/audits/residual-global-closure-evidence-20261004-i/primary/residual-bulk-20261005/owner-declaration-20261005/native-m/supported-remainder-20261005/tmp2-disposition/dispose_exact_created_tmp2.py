"""Exact task-created temporary lifecycle; no Cleaner execution or recursive deletion."""
import argparse,hashlib,json,os,stat
from pathlib import Path
D=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser();a.add_argument('--authorization',type=Path,required=True);a.add_argument('--authorization-sha256',required=True);a.add_argument('--apply',action='store_true');v=a.parse_args()
 au=v.authorization;assert au.is_absolute() and not au.is_symlink() and stat.S_IMODE(au.lstat().st_mode)==0o600 and sha(au)==v.authorization_sha256
 p=D/'PLAN.json';plan=json.loads(p.read_text());auth=json.loads(au.read_text());rows=plan['targets_in_commit_order']
 assert auth['action_class']=='A2' and auth['root_decision']=='approved' and auth['operation']=='dispose-exact-created-diagnostic-temp-v1'
 assert auth['plan_sha256']==sha(p) and auth['caller_sha256']==sha(Path(__file__)) and auth['target_paths']==[r['path'] for r in rows]
 assert [r['path'] for r in rows]==['/private/tmp/paishu-owner-ui-qa.cjs','/private/tmp/paishu-ownership-verified-preview.html'] and not plan['origin_receipt_pending']
 receipt=D/('ACTUAL-DISPOSITION-RECEIPT.json' if v.apply else 'DRY-RUN-RECEIPT.json');assert not receipt.exists()
 fds=[];bindings=[];done=[];error=None
 try:
  fd=os.open('/',os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);fds.append(fd)
  for part in ['private','tmp']:
   fd=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd);fds.append(fd)
  for name,x in zip(['/','/private','/private/tmp'],fds):bindings.append((name,os.fstat(x)))
  def anchors():
   for name,s in bindings:
    n=os.lstat(name);assert stat.S_ISDIR(n.st_mode) and (n.st_dev,n.st_ino)==(s.st_dev,s.st_ino)
  def check(row):
   anchors();name=Path(row['path']).name;s=os.stat(name,dir_fd=fd,follow_symlinks=False)
   def verify(s):
    assert stat.S_ISREG(s.st_mode)
    actual=dict(dev=s.st_dev,ino=s.st_ino,uid=s.st_uid,gid=s.st_gid,mode=stat.S_IMODE(s.st_mode),size=s.st_size,mtime_ns=s.st_mtime_ns,nlink=s.st_nlink)
    assert all(actual[k]==row[k] for k in actual) and s.st_nlink==1
   verify(s);f=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
   try:
    verify(os.fstat(f));h=hashlib.sha256()
    while True:
     b=os.read(f,65536)
     if not b:break
     h.update(b)
    verify(os.fstat(f));assert h.hexdigest()==row['sha256']
   finally:os.close(f)
   verify(os.stat(name,dir_fd=fd,follow_symlinks=False))
  for row in plan['retained_audit_logs']:assert sha(Path(row['path']))==row['sha256']
  for row in rows:check(row)
  if v.apply:
   for row in rows:
    check(row);os.unlink(Path(row['path']).name,dir_fd=fd);done.append(row['path'])
  for row in plan['retained_audit_logs']:assert sha(Path(row['path']))==row['sha256']
 except Exception as e:error=dict(type=type(e).__name__,detail=str(e)[:512])
 finally:
  for f in reversed(fds):os.close(f)
  result=dict(apply=v.apply,plan_sha256=sha(p),authorization_sha256=v.authorization_sha256,deleted_exact_prefix=done,failure=error,targets_absent=[not os.path.lexists(r['path']) for r in rows],rollback=False,recursive_delete=False,Source_Live_Current_Queue_HostMemory_write=False)
  receipt.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(receipt=str(receipt),sha256=sha(receipt),deleted=len(done),failure=error)))
 if error:raise SystemExit(1)
if __name__=='__main__':main()
