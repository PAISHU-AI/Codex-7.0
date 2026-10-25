"""Exact Root-approved Source4 CAS, no backup/rollback or Home writer."""
import argparse,hashlib,json,os,secrets,stat,sys,collections
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/source-aggregate-candidate'
R=O.parent.parent.parent/'root-observations'
PLAN=O/'SOURCE4-EXACT-PLAN.json';PS='98b78ebcdff07ea2701287cc27fd17549382cce1c7061fb4fc81bc2480e4d03a'
E=P/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py';ES='46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
K=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261005-residual-bulk-source4-successor-k.json'
J=P/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-global-closure-finding-repair-successor-j.json'
def digest(b):return hashlib.sha256(b).hexdigest()
def guard(p):
 assert p.is_absolute() and str(p)==os.path.normpath(str(p))
 for x in reversed((p,)+tuple(p.parents)):
  try:s=x.lstat()
  except FileNotFoundError:continue
  assert not stat.S_ISLNK(s.st_mode),str(x)
  if x!=p:assert stat.S_ISDIR(s.st_mode),str(x)
 assert p.resolve(strict=False)==p,str(p)
def parentfd(p):
 guard(p);fd=os.open('/',os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  for part in p.parent.parts[1:]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd);os.close(fd);fd=child
  verifyparent(p,fd);return fd
 except BaseException:os.close(fd);raise
def verifyparent(p,fd):
 guard(p);s=p.parent.lstat();f=os.fstat(fd);assert stat.S_ISDIR(s.st_mode) and (s.st_dev,s.st_ino)==(f.st_dev,f.st_ino)
def state_at(p,fd):
 verifyparent(p,fd)
 try:f=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
 except FileNotFoundError:return None
 try:
  before=os.fstat(f);assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
  chunks=[]
  while True:
   b=os.read(f,1024*1024)
   if not b:break
   chunks.append(b)
  after=os.fstat(f);leaf=os.stat(p.name,dir_fd=fd,follow_symlinks=False);assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns) and (after.st_dev,after.st_ino)==(leaf.st_dev,leaf.st_ino)
  return {'sha256':digest(b''.join(chunks)),'mode':stat.S_IMODE(after.st_mode),'size':after.st_size,'dev':after.st_dev,'ino':after.st_ino,'mtime_ns':after.st_mtime_ns}
 finally:os.close(f)
def state(p):
 guard(p)
 if not p.parent.exists():return None
 fd=parentfd(p)
 try:return state_at(p,fd)
 finally:os.close(fd)
def sha(p):
 s=state(p);assert s is not None;return s['sha256']
def publish(r,p,data,published):
 assert digest(data)==r['post_sha256'];fd=parentfd(p);tmp='.'+p.name+'.source4-'+secrets.token_hex(12)
 try:
  f=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,int(r['expected_mode'],8),dir_fd=fd)
  with os.fdopen(f,'wb') as handle:
   handle.write(data);handle.flush();os.fchmod(handle.fileno(),int(r['expected_mode'],8));os.fsync(handle.fileno())
  verifyparent(p,fd);before=state_at(p,fd);assert (None if before is None else before['sha256'])==r['pre_sha256'];assert before is None or before['mode']==int(r['expected_mode'],8)
  if r['pre_sha256'] is None:os.link(tmp,p.name,src_dir_fd=fd,dst_dir_fd=fd,follow_symlinks=False)
  else:os.replace(tmp,p.name,src_dir_fd=fd,dst_dir_fd=fd)
  published.append(str(p))
  try:os.unlink(tmp,dir_fd=fd)
  except FileNotFoundError:pass
  after=state_at(p,fd);assert after['sha256']==r['post_sha256'] and after['mode']==int(r['expected_mode'],8)
  os.fsync(fd)
 finally:
  try:os.unlink(tmp,dir_fd=fd)
  except FileNotFoundError:pass
  os.close(fd)
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'require -I -B -S'
 ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();published=[];rows=[];posts={}
 try:
  assert sha(PLAN)==PS and sha(E)==ES;plan=json.loads(PLAN.read_bytes());guard(a.authorization);assert a.authorization.parent==R and sha(a.authorization)==a.authorization_sha256 and state(a.authorization)['mode']==0o600;auth=json.loads(a.authorization.read_bytes());assert auth['schema']=='paishu/root-source4-exact-a1-approval-v1' and auth['action_class']=='A1' and auth['approved'] is True and auth['Source_only'] is True and auth['Snapshot_Live_Current_HostMemory_authorized_by_this_receipt'] is False and auth['plan_sha256']==PS and auth['targets']==plan['targets'];rows=plan['targets'];assert len(rows)==4
  q=json.loads(K.read_bytes());old=json.loads(J.read_bytes());assert q['revision']==0 and q['queue_id']=='queue-b4338a1fc282c8e06cd840f1' and old['revision']==201 and old['state']=='CANCELLED';qsha=sha(K);jsha=sha(J);assert not any(r.get('lease')or r.get('approval')or r.get('result')or r.get('attempts',0)for r in q['tasks'].values())
  posts=old['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt']['current_post_hashes'];assert len(posts)==6 and all(sha(Path(p))==s for p,s in posts.items());review=P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';assert sha(review)==plan['SourceReview_sha256'];assert all(sha(Path(r['path']))==r['sha256'] for r in plan['legal_protected'])
  payloads=[]
  for row in rows:
   p=Path(row['target_path']);assert p.is_relative_to(P/'portable-runtime/.codex/skills');guard(p);before=state(p);mode=row.get('expected_mode',row.get('mode'));assert (None if before is None else before['sha256'])==row['pre_sha256'];assert before is None or before['mode']==int(mode,8)
   cp=Path(row['candidate_path']);assert cp.parent==O and sha(cp)==row['post_sha256'];data=cp.read_bytes();assert digest(data)==row['post_sha256'];r=dict(row,expected_mode=mode);payloads.append((r,p,data))
  def watches():
   assert sha(K)==qsha and sha(J)==jsha and sha(E)==ES and sha(review)==plan['SourceReview_sha256'];assert all(sha(Path(p))==s for p,s in posts.items());assert all(sha(Path(r['path']))==r['sha256'] for r in plan['legal_protected'])
  if not a.apply:print(json.dumps({'preflight':'PASS','Source_targets':4,'K_revision':0,'K_sha256':qsha,'J_revision':201,'J_sha256':jsha,'no_writes':True}));return
  receipt=O/'SOURCE4-ACTUAL-CAS-RECEIPT-v2.json';assert not receipt.exists() and not (O/'SOURCE4-PARTIAL-FAILURE-v2.json').exists()
  for r,p,data in payloads:publish(r,p,data,published)
  watches();post=[{'path':str(p),**state(p)}for _,p,_ in payloads];assert all(x['sha256']==r['post_sha256'] and x['mode']==int(r['expected_mode'],8)for(r,_,_),x in zip(payloads,post));counts=dict(collections.Counter(r['redistribution_status'] for r in json.loads(review.read_bytes())['records']));assert counts=={'manual-review-required':206,'license-recorded-review-before-sharing':65,'reviewed-license-and-attribution':67}
  v={'ok':True,'scope':'Source4 limited attribution/commercial identity only','plan_sha256':PS,'caller_sha256':sha(Path(__file__)),'authorization_sha256':sha(a.authorization),'targets':post,'published':published,'new_directories':[],'3LICENSE_SourceReview_unchanged':True,'counts':counts,'K0_J201_Current6_unchanged':True,'K_sha256':qsha,'J_sha256':jsha,'Home_Live_Current_Queue_HostMemory_writes':0,'no_rights_upgrade_or_commercial_grant':True,'old_profile_snapshot_Live_context_stale_after_Source_change':True};receipt.write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v))
 except BaseException as e:
  observed=[]
  for p in published:
   try:observed.append({'path':p,'state':state(Path(p))})
   except BaseException as probe:observed.append({'path':p,'probe_error':type(probe).__name__})
  v={'ok':False,'status':'partial_Source_failure'if published else'preflight_failure_zero_Source_writes','error_type':type(e).__name__,'error':str(e),'published':published,'observed':observed,'rollback_or_backup':False,'Home_Live_Current_Queue_HostMemory_writes':0};f=O/'SOURCE4-PARTIAL-FAILURE-v2.json';assert not f.exists();f.write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v),file=sys.stderr);raise
if __name__=='__main__':main()
