#!/usr/bin/env python3
"""Fixed exact10 L2-last Live executor. No caller-selected source or target."""
import argparse,ctypes,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');TX=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s3-live-plan/successor-l2-last/executor-staging';PLAN=TX.parent/'plan.json';BIND=TX.parent/'target-bindings.json';LOCK=TX/'transaction.lock'
LIVE_SKILLS=Path('/Users/hinchamtsang/.codex/skills');LIVE_SKILL_ROOT=LIVE_SKILLS/'skill-runtime-health-workbench';TEST_CONFIG=None;FAULTS={};LIVE_MUTATION_COUNT=0;CONTROL_MUTATION_COUNT=0
PLAN_SHA='cba8c72624425f118ae11023cffe908b1c9eae90c010861e0aecb968fb9b9ccc';BIND_SHA='4d1dcf5d3e56f0689dbc587a06ccd88ae9b5823a121846e89c173cea95258b46';PLAN_DIGEST='sha256:b78de981456f3773d23914c3227e95b7a0f34eb76a594202571946beac781906';TARGET_DIGEST='sha256:a21e9945adbe62e2a537e159fed6c4a39c5c33f51a3fb37b3cf0c1a70c80f757'
R5=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-executor-candidate/r5/candidate/s2b_executor_r5.py';R5SHA='36050fd2b253845051805fa1fd57c4d092dc93266d0503680008e705df12402d'
def h(b):return hashlib.sha256(b).hexdigest()
if h(R5.read_bytes())!=R5SHA:raise RuntimeError('R5 drift')
s=importlib.util.spec_from_file_location('r5',R5);r5=importlib.util.module_from_spec(s);s.loader.exec_module(r5);r5.CONTROL_ROOT=TX;r5.LOCK_PATH=LOCK
AUTH_SCHEMA='paishu-skill-health/s3-live-exact10-authorization-v1';RECEIPT_SCHEMA='paishu-skill-health/s3-live-exact10-receipt-v1';POST_STATES={'L2_PUBLISHED','APPLIED','SETTLEMENT_REQUIRED','POST_PUBLISH_DRIFT'};RECEIPT_FIELDS={'schema_version','id','state','auth','executor','plan','bindings','done','preimages','tree_stage','mutation_performed','seal'}
class E(RuntimeError):pass
def configure_for_test(c):
 global TEST_CONFIG,ROOT,TX,PLAN,BIND,LOCK,LIVE_SKILLS,LIVE_SKILL_ROOT,PLAN_SHA,BIND_SHA,PLAN_DIGEST,TARGET_DIGEST,FAULTS,LIVE_MUTATION_COUNT,CONTROL_MUTATION_COUNT
 if __name__=='__main__':raise E('TEST_CONFIG forbidden in CLI')
 TEST_CONFIG=c;ROOT=Path(c['root']);TX=Path(c['tx']);PLAN=Path(c['plan']);BIND=Path(c['bindings']);LOCK=Path(c['lock']);LIVE_SKILLS=Path(c['live_skills']);LIVE_SKILL_ROOT=Path(c['live_skill_root']);PLAN_SHA=c['plan_sha'];BIND_SHA=c['bind_sha'];PLAN_DIGEST=c['plan_digest'];TARGET_DIGEST=c['target_digest'];FAULTS=c.get('faults',{});LIVE_MUTATION_COUNT=0;CONTROL_MUTATION_COUNT=0;r5.CONTROL_ROOT=TX;r5.LOCK_PATH=LOCK
def hook(name):
 f=FAULTS.get(name)
 if f:f()
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def executor_sha():return 'sha256:'+h(Path(__file__).read_bytes())
def load():
 p,pb,_=r5.strict_json(PLAN);b,bb,_=r5.strict_json(BIND)
 if h(pb)!=PLAN_SHA or h(bb)!=BIND_SHA:raise E('plan/binding drift')
 rows=b['targets']
 if p['plan_digest']!=PLAN_DIGEST or p['target_binding_digest']!=TARGET_DIGEST or len(rows)!=10:raise E('binding contract')
 return p,rows
def fstate(path):
 p=Path(path)
 if not p.exists() and not p.is_symlink():return {'state':'absent'}
 data,st=r5.read_file(p);return {'state':'present','sha256':'sha256:'+h(data),'mode':stat.S_IMODE(st.st_mode),'inode':st.st_ino,'nlink':st.st_nlink}
def source(row):
 rel=Path(row['source'])
 if rel.is_absolute() or '..' in rel.parts:raise E('source path escape')
 p=ROOT/rel
 try:p.resolve(strict=True).relative_to(ROOT.resolve(strict=True))
 except ValueError:raise E('source path escape')
 return p
def validate_sources(rows):
 for x in rows:
  d,st=r5.read_file(source(x));
  if 'sha256:'+h(d)!=x['source_sha256'] or stat.S_IMODE(st.st_mode)!=int(x['post_mode'],8):raise E('source drift')
def expected(row,done):
 return {'state':'present','sha256':row['post_sha256'],'mode':int(row['post_mode'],8)} if done else ({'state':'absent'} if row.get('pre_state')=='absent' else {'state':'present','sha256':row['pre_sha256'],'mode':int(row['pre_mode'],8),'inode':row['pre_inode']})
def check_state(row,want):
 got=fstate(row['target'])
 for k,v in want.items():
  if got.get(k)!=v:raise E('target drift')
def seal(v):
 z=dict(v);z.pop('seal',None);v['seal']='sha256:'+h(canon(z));return v
def receipt(path):
 v,_,_=r5.strict_json(path,0o600,TX);q=v.pop('seal',None)
 if set(v)|{'seal'}!=RECEIPT_FIELDS or v.get('schema_version')!=RECEIPT_SCHEMA or v.get('state') not in {'PREPARED','L1_PARTIAL','L1_DONE','L3_APPLIED','PRE_L2_COMMIT','L2_PUBLISHED','APPLIED','SETTLEMENT_REQUIRED','POST_PUBLISH_DRIFT','COMPENSATED'} or q!='sha256:'+h(canon(v)):raise E('receipt tamper')
 v['seal']=q;return v
def publish(path,v):
 global CONTROL_MUTATION_COUNT
 old=None
 if Path(path).exists():
  b,st=r5.read_file(path,0o600,TX);old={'sha256':h(b),'identity':r5.identity(st)}
 hook('before_receipt_publish');r5.atomic_control(path,seal(v),old);CONTROL_MUTATION_COUNT+=1;hook('after_receipt_publish')
def auth(path,rows):
 v,data,_=r5.strict_json(path,0o600,TX);req={'schema_version','approved','approval_is_identity_authentication','platform_permission_verified','executor_sha256','plan_sha256','plan_digest','bindings_sha256','target_digest','targets'}
 if set(v)!=req or v['schema_version']!=AUTH_SCHEMA or v['approved'] is not True or v['platform_permission_verified'] is not True or v['approval_is_identity_authentication'] is not False:raise E('auth')
 if v['executor_sha256']!=executor_sha() or v['plan_sha256']!='sha256:'+PLAN_SHA or v['plan_digest']!=PLAN_DIGEST or v['bindings_sha256']!='sha256:'+BIND_SHA or v['target_digest']!=TARGET_DIGEST or v['targets']!=[x['target'] for x in rows]:raise E('auth binding')
 return 'sha256:'+h(data)
def noreplace(src,dst):
 libc=ctypes.CDLL(None,use_errno=True)
 if sys.platform!='darwin' or not hasattr(libc,'renamex_np'):raise E('no-clobber unavailable')
 if libc.renamex_np(os.fsencode(src),os.fsencode(dst),0x4)!=0:raise OSError(ctypes.get_errno(),'no-clobber')
 dfd=os.open(dst,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:os.fsync(dfd)
 finally:os.close(dfd)
 pfd=os.open(Path(dst).parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:os.fsync(pfd)
 finally:os.close(pfd)
def mkdir_bound(parent,name,mode):
 parent=Path(parent);pst=os.lstat(parent)
 if not stat.S_ISDIR(pst.st_mode) or stat.S_ISLNK(pst.st_mode):raise E('unsafe parent')
 pfd=os.open(parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  os.mkdir(name,mode,dir_fd=pfd);st=os.stat(name,dir_fd=pfd,follow_symlinks=False)
  if not stat.S_ISDIR(st.st_mode) or stat.S_IMODE(st.st_mode)!=mode:raise E('mkdir identity')
  cfd=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=pfd)
  try:
   fs=os.fstat(cfd)
   if (fs.st_dev,fs.st_ino)!=(st.st_dev,st.st_ino):raise E('mkdir race')
   os.fsync(cfd);os.fsync(pfd)
  finally:os.close(cfd)
 finally:os.close(pfd)
 return parent/name
def ensure_stage_parent(stage,rel_parent):
 cur=stage
 for part in rel_parent.parts:
  nxt=cur/part
  if not nxt.exists():mkdir_bound(cur,part,0o700)
  st=os.lstat(nxt)
  if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode):raise E('unsafe stage dir')
  cur=nxt
 return cur
def tree_ok(root,rows):
 root=Path(root);rst=os.lstat(root)
 if not stat.S_ISDIR(rst.st_mode) or stat.S_ISLNK(rst.st_mode):raise E('tree root identity')
 expected={Path(x['target']).relative_to(LIVE_SKILL_ROOT).as_posix():x for x in rows}
 actual=set()
 for p in root.rglob('*'):
  st=os.lstat(p)
  if stat.S_ISLNK(st.st_mode) or (not stat.S_ISDIR(st.st_mode) and not stat.S_ISREG(st.st_mode)):raise E('tree special')
  if stat.S_ISREG(st.st_mode):actual.add(p.relative_to(root).as_posix())
 if actual!=set(expected):raise E('tree inventory')
 for rel,x in expected.items():check_state({**x,'target':str(root/rel)},{'state':'present','sha256':x['post_sha256'],'mode':int(x['post_mode'],8)})
def compensate(rows,done,rec,rpath):
 global LIVE_MUTATION_COUNT
 for i in reversed(done):
  x=rows[i];check_state(x,expected(x,True));pre=Path(rec['preimages'][str(i)]);d,_=r5.read_file(pre,0o600,TX);tmp=Path(x['target']).with_name('.'+Path(x['target']).name+'.restore-'+rec['id']);r5.write_new(tmp,d,int(x['pre_mode'],8));os.replace(tmp,x['target']);LIVE_MUTATION_COUNT+=1;r5.sync_target(Path(x['target']))
 rec['state']='COMPENSATED';publish(rpath,rec);raise E('precommit compensated')
def apply(ap,rp):
 global LIVE_MUTATION_COUNT
 p,rows=load()
 with r5.locked():
  ah=auth(ap,rows);validate_sources(rows)
  if Path(rp).exists():return verify(ap,rp,False)
  for x in rows:check_state(x,expected(x,False))
  rec={'schema_version':RECEIPT_SCHEMA,'id':h(os.urandom(16))[:16],'state':'PREPARED','auth':ah,'executor':executor_sha(),'plan':PLAN_DIGEST,'bindings':TARGET_DIGEST,'done':[],'preimages':{},'tree_stage':None,'mutation_performed':False,'seal':''}
  existing=[i for i,x in enumerate(rows) if x['slice'] in ('L1-CEO5','L3-INDEX')]
  for i in existing:
   x=rows[i];d,_=r5.read_file(x['target']);pre=TX/f"{rec['id']}-{i}.preimage";r5.write_new(pre,d,0o600);rec['preimages'][str(i)]=str(pre)
  stage=mkdir_bound(LIVE_SKILLS,'.skill-runtime-health-workbench.stage-'+rec['id'],0o700);rec['tree_stage']=str(stage);hook('after_stage_root')
  for x in [z for z in rows if z['slice']=='L2-SKILL4']:
   rel=Path(x['target']).relative_to(LIVE_SKILL_ROOT);dst=stage/rel;ensure_stage_parent(stage,rel.parent);d,_=r5.read_file(source(x));r5.write_new(dst,d,0o644);hook('after_tree_'+rel.as_posix())
  tree_ok(stage,[z for z in rows if z['slice']=='L2-SKILL4'])
  publish(rp,rec);done=[]
  try:
   for i in existing:
    x=rows[i];validate_sources(rows)
    for j,y in enumerate(rows):check_state(y,expected(y,j in done))
    d,_=r5.read_file(source(x));tmp=Path(x['target']).with_name('.'+Path(x['target']).name+'.exact10-'+rec['id']);r5.write_new(tmp,d,0o644);hook('before_write_'+str(i));r5.assert_lock_identity();check_state(x,expected(x,False));os.replace(tmp,x['target']);LIVE_MUTATION_COUNT+=1;r5.sync_target(Path(x['target']));done.append(i);rec['done']=done;rec['state']='L1_DONE' if len(done)==5 else ('L3_APPLIED' if len(done)==6 else 'L1_PARTIAL');publish(rp,rec);hook('after_write_'+str(i))
   rec['state']='PRE_L2_COMMIT';publish(rp,rec);validate_sources(rows)
   for j,y in enumerate(rows):check_state(y,expected(y,j in done))
   tree_ok(stage,[z for z in rows if z['slice']=='L2-SKILL4']);hook('before_l2_publish');r5.assert_lock_identity();tree_ok(stage,[z for z in rows if z['slice']=='L2-SKILL4']);check_state([z for z in rows if z['slice']=='L2-SKILL4'][0],{'state':'absent'});noreplace(stage,LIVE_SKILL_ROOT);LIVE_MUTATION_COUNT+=1;rec['state']='L2_PUBLISHED';rec['mutation_performed']=True;hook('after_l2_publish')
   try:publish(rp,rec);hook('after_l2_receipt');tree_ok(LIVE_SKILL_ROOT,[z for z in rows if z['slice']=='L2-SKILL4']);rec['state']='APPLIED';publish(rp,rec)
   except Exception:
    rec['state']='SETTLEMENT_REQUIRED'
    try:publish(rp,rec)
    except Exception:pass
    raise
   return rec
  except Exception:
   if rec['state'] not in POST_STATES:compensate(rows,done,rec,rp)
   raise
def verify(ap,rp,lock=True):
 p,rows=load()
 def go():
  auth(ap,rows);rec=receipt(rp);validate_sources(rows)
  published=LIVE_SKILL_ROOT.exists() and not LIVE_SKILL_ROOT.is_symlink()
  try:
   for x in rows:check_state(x,expected(x,True))
   tree_ok(LIVE_SKILL_ROOT,[z for z in rows if z['slice']=='L2-SKILL4'])
  except Exception:
   if published:rec['state']='POST_PUBLISH_DRIFT';publish(rp,rec)
   raise
  if published and rec['state'] in ('PRE_L2_COMMIT','L2_PUBLISHED','SETTLEMENT_REQUIRED'):rec['state']='APPLIED';publish(rp,rec)
  if rec['state']!='APPLIED':raise E('not applied')
  return {'ok':True,'state':'APPLIED'}
 if lock:
  with r5.locked():return go()
 return go()
def main():
 if TEST_CONFIG is not None:raise E('TEST_CONFIG forbidden in CLI')
 q=argparse.ArgumentParser();sp=q.add_subparsers(dest='c',required=True)
 for n in ('apply','recover','verify'):
  x=sp.add_parser(n);x.add_argument('--authorization',required=True);x.add_argument('--receipt',required=True)
 x=sp.add_parser('inspect');a=q.parse_args()
 if a.c=='inspect':load();out={'ok':True,'mutation_performed':False}
 elif a.c=='apply':out=apply(Path(a.authorization),Path(a.receipt))
 else:out=verify(Path(a.authorization),Path(a.receipt))
 print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
