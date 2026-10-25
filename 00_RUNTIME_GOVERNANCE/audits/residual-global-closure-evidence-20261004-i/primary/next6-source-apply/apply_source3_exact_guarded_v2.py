"""Root-authorized workspace Source3 CAS. No Home writer; no backups or rollback."""
import argparse,collections,hashlib,json,os,secrets,stat,sys
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/next6-source-apply';R=O.parent.parent/'root-observations';PLAN=O/'SOURCE3-EXACT-CAS-PLAN.json';PS='9a13785bb4f1e69b0bca2e44182cd0a20a35f1242da065f2a2e5a2e744abb327'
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
def watches(plan):
 for row in plan['watch_HomeLive186_only']:
  observed=state(Path(row['path']));pre=row['prestate'];assert (observed is None if pre['sha256']=='absent' else observed==pre)
 assert sha(Path(plan['queue_path']))==plan['queue_pre_sha256']
 assert all(sha(Path(p))==s for p,s in plan['Current6_readonly_posthashes'].items())
 for r in plan['preserve_source112']:
  s=state(Path(r['path']));assert s['sha256']==r['sha256'] and s['mode']==r['mode']
def publish(r,p,data,published):
 assert digest(data)==r['post_sha256'];fd=parentfd(p);tmp='.'+p.name+'.source3-'+secrets.token_hex(12)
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
 ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();published=[];created=[];plan=None
 try:
  assert sha(PLAN)==PS;plan=json.loads(PLAN.read_bytes());guard(a.authorization);assert a.authorization.is_absolute() and a.authorization.parent==R;assert sha(a.authorization)==a.authorization_sha256 and state(a.authorization)['mode']==0o600;auth=json.loads(a.authorization.read_bytes());assert auth['schema']=='paishu/root-source3-exact-cas-authorization-v1' and auth['approved'] is True and auth['plan_sha256']==PS and auth['caller_sha256']==sha(Path(__file__));rows=plan['targets'];assert len(rows)==3 and auth['target_paths']==sorted(str(P/r['target']) for r in rows) and auth['create_parent_paths']==sorted(r['path'] for r in plan['new_parent_directories']) and auth['Home_Live_Current_Memory_Queue_mutation_authority'] is False;watches(plan)
  payloads=[]
  for r in rows:
   p=P/r['target'];assert p.is_relative_to(P/'portable-runtime/.codex/skills') or p==P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';guard(p);s=state(p);assert (None if s is None else s['sha256'])==r['pre_sha256'];assert s is None or s['mode']==int(r['expected_mode'],8)
   cp=P/r['payload'];assert cp.is_relative_to(O.parent/'license-next6-evidence/primary-repair-v2') and sha(cp)==r['post_sha256'];data=cp.read_bytes();assert digest(data)==r['post_sha256'];payloads.append((r,p,data))
  for r in plan['new_parent_directories']:
   p=Path(r['path']);guard(p);assert p.is_relative_to(P/'portable-runtime/.codex/skills') and not p.exists();s=p.parent.lstat();assert stat.S_IMODE(s.st_mode)==r['parent_mode'] and (s.st_dev,s.st_ino)==(r['parent_dev'],r['parent_ino'])
  review=P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';old=json.loads(review.read_bytes());new=json.loads(next(bs for r,p,bs in payloads if p==review));names={'structured-text-pipeline','vercel-deploy'};assert {k:v for k,v in old.items() if k!='records'}=={k:v for k,v in new.items() if k!='records'} and [r for r in old['records'] if r['name']not in names]==[r for r in new['records'] if r['name']not in names]
  if not a.apply:print(json.dumps({'preflight':'PASS','Source_targets':3,'new_Source_parents':len(plan['new_parent_directories']),'Home_Live_Current_Memory_Queue_writes':0}));return
  receipt=O/'SOURCE3-GUARDED-ACTUAL-CAS-RECEIPT.json';assert not receipt.exists() and not (O/'SOURCE3-GUARDED-PARTIAL-FAILURE.json').exists()
  for r in plan['new_parent_directories']:
   p=Path(r['path']);fd=parentfd(p)
   try:
    verifyparent(p,fd);os.mkdir(p.name,0o755,dir_fd=fd);created.append(str(p));child=os.open(p.name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
    try:os.fchmod(child,0o755);assert stat.S_IMODE(os.fstat(child).st_mode)==0o755
    finally:os.close(child)
   finally:os.close(fd)
  for r,p,data in payloads:publish(r,p,data,published)
  watches(plan);post=[{'path':str(p),**state(p)} for _,p,_ in payloads];assert all(x['sha256']==r['post_sha256'] and x['mode']==int(r['expected_mode'],8) for (r,p,_),x in zip(payloads,post));count=collections.Counter(r['redistribution_status'] for r in json.loads(review.read_bytes())['records']);actual=[count['manual-review-required'],count['license-recorded-review-before-sharing'],count['reviewed-license-and-attribution']];assert actual==[206,65,67]
  v={'status':'Source3_actual_applied','plan_sha256':PS,'caller_sha256':sha(Path(__file__)),'authorization_sha256':sha(a.authorization),'targets':post,'published':published,'new_directories':created,'actual_counts':actual,'original112_SHA_modes_preserved':True,'other336_rows_topfields_preserved':True,'HomeLive186_prestate_unchanged':True,'QI0_sha256':sha(Path(plan['queue_path'])),'Home_Live_Current_Memory_Queue_writes':0,'old573_a9fa_c6_Live8534_now_historical_stale':True};receipt.write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'status':v['status'],'receipt_sha256':sha(receipt),'SourceReview_sha256':sha(review)}))
 except BaseException as e:
  observed=[]
  for p in published:
   try:observed.append({'path':p,'state':state(Path(p))})
   except BaseException as probe:observed.append({'path':p,'observation_denied':type(probe).__name__})
  failed={'status':'partial_source_failure' if published or created else 'preflight_failed_zero_asset_writes','error_type':type(e).__name__,'error':str(e),'published':published,'new_directories':created,'observed_published_targets':observed,'Home_Live_Current_Memory_Queue_writes':0,'rollback_or_backup':False};failure=O/'SOURCE3-GUARDED-PARTIAL-FAILURE.json';assert not failure.exists();failure.write_text(json.dumps(failed,indent=2)+'\n');print(json.dumps(failed),file=sys.stderr);raise
if __name__=='__main__':main()
