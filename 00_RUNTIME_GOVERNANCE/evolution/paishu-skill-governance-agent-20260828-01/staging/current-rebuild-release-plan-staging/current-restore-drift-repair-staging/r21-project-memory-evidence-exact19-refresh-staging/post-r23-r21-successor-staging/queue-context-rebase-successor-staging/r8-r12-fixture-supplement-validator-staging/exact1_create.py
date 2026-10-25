#!/usr/bin/env python3
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parents[10]
SRC=(ROOT/'00_RUNTIME_GOVERNANCE/queues/queue-20260823-020000-progressive-routing-full-closure-fresh-successor.json').resolve()
TGT=(ROOT/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r8-r1-predecessor-exact14-shadow-rebase-staging/shadow-project/00_RUNTIME_GOVERNANCE/queues/queue-20260823-020000-progressive-routing-full-closure-fresh-successor.json').resolve(strict=False)
EXPECTED='634ba05704e66818d7cbb713b99a414289ca707ed94fd157b03a0ce49f73b057'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 data=SRC.read_bytes();s=SRC.lstat();p=TGT.parent
 assert sha(data)==EXPECTED and stat.S_ISREG(s.st_mode) and not SRC.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o600 and len(data)==91471
 assert p.is_dir() and not p.is_symlink() and not (TGT.exists() or TGT.is_symlink())
 tmp=p/'.r8r12-exact1.tmp';assert not tmp.exists();fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:
  view=memoryview(data)
  while view:
   n=os.write(fd,view);assert n>0;view=view[n:]
  os.fsync(fd)
 finally:os.close(fd)
 os.replace(tmp,TGT);os.chmod(TGT,0o600);dfd=os.open(p,os.O_RDONLY)
 try:os.fsync(dfd)
 finally:os.close(dfd)
 t=TGT.lstat();out={'state':'CREATED','sha256':sha(TGT.read_bytes()),'mode':stat.S_IMODE(t.st_mode),'size':t.st_size,'nlink':t.st_nlink,'regular':stat.S_ISREG(t.st_mode),'symlink':TGT.is_symlink(),'temp_absent':not tmp.exists(),'mutation_count':1};assert out=={'state':'CREATED','sha256':EXPECTED,'mode':384,'size':91471,'nlink':1,'regular':True,'symlink':False,'temp_absent':True,'mutation_count':1};print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
