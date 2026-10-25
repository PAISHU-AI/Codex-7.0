#!/usr/bin/env python3
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parents[10];R8=ROOT/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging';BASE=R8/'r8-r1-predecessor-exact14-shadow-rebase-staging/shadow-project';S=[R8/'r8-r6-approval-bundle-forward-rebuild-staging/shadow-project/00_RUNTIME_GOVERNANCE/audits/resume-closure-v2-20260823-060000/G15-EXACT14-A3-BUNDLE.json',R8/'r8-r6-approval-bundle-forward-rebuild-staging/shadow-project/00_RUNTIME_GOVERNANCE/audits/resume-closure-v2-20260823-060000/G15-EXACT14-A3-BUNDLE-R113.json',R8/'r8-r10-continuation-path-prefix-staging/candidate/queue-20260823-finding-generator-fresh-audit-successor.json'];T=[BASE/'00_RUNTIME_GOVERNANCE/audits/resume-closure-v2-20260823-060000/G15-EXACT14-A3-BUNDLE.json',BASE/'00_RUNTIME_GOVERNANCE/audits/resume-closure-v2-20260823-060000/G15-EXACT14-A3-BUNDLE-R113.json',BASE/'00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json'];POST=['100e93e01303489eedb332c989a44f1a089a4c77fe422eb87971474f2628a4e8']*2+['613b941ad2692fff8ae772cf382b95ff850625a4c182c67c22d8d1e8d3aeda5e'];PRE='5fce2539bdb1b1302579ca8b3b36fc1ca578483241045cb2d193c1888810c2ac'
def sha(b):return hashlib.sha256(b).hexdigest()
def fsdir(p):fd=os.open(p,os.O_RDONLY);os.fsync(fd);os.close(fd)
def publish(target,data):
 tmp=target.parent/('.r8r15-'+target.name+'.tmp');assert not tmp.exists();fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:
  v=memoryview(data)
  while v:n=os.write(fd,v);assert n>0;v=v[n:]
  os.fsync(fd)
 finally:os.close(fd)
 os.replace(tmp,target);os.chmod(target,0o600);fsdir(target.parent)
def main():
 data=[p.read_bytes() for p in S];assert [sha(x) for x in data]==POST;assert all(stat.S_IMODE(p.stat().st_mode)==0o600 and p.stat().st_nlink==1 and not p.is_symlink() for p in S);assert not(T[0].exists() or T[0].is_symlink() or T[1].exists() or T[1].is_symlink());pre=T[2].read_bytes();assert sha(pre)==PRE and stat.S_IMODE(T[2].stat().st_mode)==0o600;assert all(t.parent.is_dir() and not t.parent.is_symlink() for t in T)
 touched=[];terminal=False
 try:
  publish(T[0],data[0]);touched.append(0);assert sha(T[0].read_bytes())==POST[0]
  publish(T[1],data[1]);touched.append(1);assert sha(T[1].read_bytes())==POST[1]
  publish(T[2],data[2]);touched.append(2);s=T[2].lstat();assert sha(T[2].read_bytes())==POST[2] and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1 and not T[2].is_symlink();terminal=True
 except Exception:
  if not terminal:
   if 2 in touched:
    if sha(T[2].read_bytes())!=POST[2]:raise RuntimeError('COMPENSATION_BLOCKED')
    publish(T[2],pre)
   for i in reversed([x for x in touched if x<2]):
    if sha(T[i].read_bytes())!=POST[i]:raise RuntimeError('COMPENSATION_BLOCKED')
    T[i].unlink();fsdir(T[i].parent)
  raise
 out={'state':'COMMITTED','terminal':True,'mutation_count':3,'targets':[{'sha256':sha(t.read_bytes()),'mode':stat.S_IMODE(t.stat().st_mode),'nlink':t.stat().st_nlink,'symlink':t.is_symlink()} for t in T],'temp_count':sum(1 for t in T if (t.parent/('.r8r15-'+t.name+'.tmp')).exists()),'rollback_used':False};assert [x['sha256'] for x in out['targets']]==POST and out['temp_count']==0;print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
