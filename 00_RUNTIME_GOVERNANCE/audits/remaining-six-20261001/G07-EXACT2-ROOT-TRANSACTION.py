"""Review-only default. Exact Source snapshot + Live mirror require Root and platform authority."""
import argparse,hashlib,json,os,stat
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
B=P/'00_RUNTIME_GOVERNANCE/audits/remaining-six-20261001'
TARGETS=(P/'portable-runtime/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json',Path('/Users/hinchamtsang/.codex/skills/yonghu-preferences/references/skill-inventory-snapshot.json'))
PRE='1add55ea7a3a0b44d17cc53e989f7e1055ae2db075efd8aae4146348206a3758'
POST='4f5e09fd3e5cae0c7afcddb9ebd0c6cb2855d21084545daab0d83e1000bfdfec'
APPROVAL=B/'root-observations/ROOT-G07-SOURCE-LIVE-EXACT2-APPROVAL.json'
APPROVAL_SHA='38291564cc2806c695fba135ed849b3757b84c482387436c7e6b1a2fb5ab636f'
def read_regular(path):
 if any(x.is_symlink() for x in [path,*path.parents]):raise ValueError('symlink forbidden')
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
  with os.fdopen(fd,'rb',closefd=False) as f:body=f.read()
  c=os.fstat(fd);d=path.stat();assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns) and (c.st_dev,c.st_ino)==(d.st_dev,d.st_ino)
  return body,stat.S_IMODE(a.st_mode)
 finally:os.close(fd)
def digest(body):return hashlib.sha256(body).hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--execute-after-root-and-platform',action='store_true');ap.add_argument('--expected-caller-sha256');a=ap.parse_args()
 raw,mode=read_regular(APPROVAL);assert digest(raw)==APPROVAL_SHA and mode==0o600
 candidate,candidate_mode=read_regular(B/'G07-SNAPSHOT-CANDIDATE.json');assert digest(candidate)==POST
 before=[]
 for target in TARGETS:
  body,mode=read_regular(target);assert digest(body)==PRE and mode==0o644;before.append(body)
 old=json.loads(before[0]);new=json.loads(candidate);assert len(old['skills'])==len(new['skills'])==338 and old['skills'][333]['name']=='yonghu-preferences'
 expected=json.loads(before[0]);expected['updatedAt']=new['updatedAt'];expected['skills'][333]['hash']='5c11479ef285f77c5f2e8ccbbcd54f032d7e6aac5205636df85b819375f31c5d';assert expected==new
 assert new['updatedAt']>old['updatedAt'] and before[0]==before[1]
 if not a.execute_after_root_and_platform:
  print(json.dumps({'review_only':True,'targets':[str(x) for x in TARGETS],'pre_sha256':PRE,'post_sha256':POST,'Current_writes':False,'Source_writes':False,'Live_writes':False,'Current_will_be_stale_after_apply':True}));return
 assert a.expected_caller_sha256 and digest(read_regular(Path(__file__))[0])==a.expected_caller_sha256
 applied=[]
 for target in TARGETS:
  body,mode=read_regular(target);assert digest(body)==PRE and mode==0o644
  fd=os.open(target,os.O_WRONLY|os.O_NOFOLLOW)
  try:
   info=os.fstat(fd);assert stat.S_ISREG(info.st_mode) and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o644
   os.ftruncate(fd,0)
   with os.fdopen(fd,'wb',closefd=False) as f:f.write(candidate);f.flush();os.fsync(fd)
  finally:os.close(fd)
  post,post_mode=read_regular(target);assert digest(post)==POST and post_mode==0o644;applied.append({'path':str(target),'pre_sha256':PRE,'post_sha256':POST,'mode':'0644'})
 receipt={'status':'PASS','applied_targets':applied,'Root_approval_sha256':APPROVAL_SHA,'Current_stale_until_new_transaction':True,'Source_other_writes':False,'Current_Queue_HostMemory_writes':False,'old192_not_relabelled':True}
 (B/'G07-ROOT-EXACT2-ACTUAL-RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
if __name__=='__main__':main()
