#!/usr/bin/env python3
"""Fixed exact10 L2-last Live executor. No caller-selected source or target."""
import argparse,ctypes,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');TX=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s3-live-plan/successor-l2-last/executor-staging/r3';PLAN=TX.parent.parent/'plan.json';BIND=TX.parent.parent/'target-bindings.json';LOCK=TX/'transaction.lock'
LIVE_SKILLS=Path('/Users/hinchamtsang/.codex/skills');LIVE_SKILL_ROOT=LIVE_SKILLS/'skill-runtime-health-workbench';TEST_CONFIG=None;FAULTS={};LIVE_MUTATION_COUNT=0;CONTROL_MUTATION_COUNT=0
PLAN_SHA='cba8c72624425f118ae11023cffe908b1c9eae90c010861e0aecb968fb9b9ccc';BIND_SHA='4d1dcf5d3e56f0689dbc587a06ccd88ae9b5823a121846e89c173cea95258b46';PLAN_DIGEST='sha256:b78de981456f3773d23914c3227e95b7a0f34eb76a594202571946beac781906';TARGET_DIGEST='sha256:a21e9945adbe62e2a537e159fed6c4a39c5c33f51a3fb37b3cf0c1a70c80f757'
R5=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-executor-candidate/r5/candidate/s2b_executor_r5.py';R5SHA='36050fd2b253845051805fa1fd57c4d092dc93266d0503680008e705df12402d'
def h(b):return hashlib.sha256(b).hexdigest()
if h(R5.read_bytes())!=R5SHA:raise RuntimeError('R5 drift')
s=importlib.util.spec_from_file_location('r5',R5);r5=importlib.util.module_from_spec(s);s.loader.exec_module(r5);r5.CONTROL_ROOT=TX;r5.LOCK_PATH=LOCK
AUTH_SCHEMA='paishu-skill-health/s3-live-exact10-r3-authorization-v1';RECEIPT_SCHEMA='paishu-skill-health/s3-live-exact10-r3-receipt-v1';POST_STATES={'L2_PUBLISHED','APPLIED','SETTLEMENT_REQUIRED','POST_PUBLISH_DRIFT'};PRE_STATES={'STAGE_PLANNED','PREPARING','PREPARED','L1_PARTIAL','L1_DONE','L3_APPLIED','PRE_L2_COMMIT','COMPENSATED','COMPENSATION_BLOCKED'};RECEIPT_FIELDS={'schema_version','id','state','auth','executor','plan','bindings','done','preimages','tree_stage','stage_dev','stage_ino','live_mutation_count','net_state','mutation_performed','seal'}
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
def validate_receipt_structure(v,rows):
 existing=[i for i,x in enumerate(rows) if x['slice'] in ('L1-CEO5','L3-INDEX')];done=v['done']
 if not isinstance(done,list) or done!=existing[:len(done)] or len(done)>6:raise E('receipt done structure')
 if set(v['preimages'])!={str(i) for i in existing}:raise E('receipt preimage keys')
 for i in existing:
  path=Path(v['preimages'][str(i)])
  if path!=TX/f"{v['id']}-{i}.preimage":raise E('receipt preimage path')
  data,st=r5.read_file(path,0o600,TX)
  if 'sha256:'+h(data)!=rows[i]['pre_sha256'] or st.st_nlink!=1:raise E('receipt preimage drift')
 stage_expected=LIVE_SKILLS/('.skill-runtime-health-workbench.stage-'+v['id'])
 if Path(v['tree_stage'])!=stage_expected or not isinstance(v['id'],str) or len(v['id'])!=32:raise E('receipt stage structure')
 if v['state']=='STAGE_PLANNED':
  if v['stage_dev'] is not None or v['stage_ino'] is not None:raise E('planned stage identity')
 elif not isinstance(v['stage_dev'],int) or not isinstance(v['stage_ino'],int):raise E('receipt stage identity fields')
 rules={'STAGE_PLANNED':0,'PREPARING':0,'PREPARED':0,'L1_DONE':5,'L3_APPLIED':6,'PRE_L2_COMMIT':6,'L2_PUBLISHED':6,'APPLIED':6,'SETTLEMENT_REQUIRED':6,'POST_PUBLISH_DRIFT':6}
 if v['state']=='L1_PARTIAL':
  if not 1<=len(done)<=4:raise E('receipt partial state')
 elif v['state'] in rules and len(done)!=rules[v['state']]:raise E('receipt state consistency')
 if not isinstance(v['live_mutation_count'],int) or v['live_mutation_count']<0 or bool(v['mutation_performed'])!=(v['live_mutation_count']>0):raise E('receipt mutation consistency')
 allowed_net={'prestate','stage_residue','partial','exact_post','restored_with_stage_residue','unknown_partial'}
 if v['net_state'] not in allowed_net:raise E('receipt net state')
 if v['state']=='STAGE_PLANNED' and (v['live_mutation_count']!=0 or v['net_state']!='prestate'):raise E('planned mutation truth')
 if v['state'] in {'PREPARING','PREPARED'} and (v['live_mutation_count']<1 or v['net_state']!='stage_residue'):raise E('preparing mutation truth')
 if v['state'] in POST_STATES and v['net_state'] not in {'exact_post','unknown_partial'}:raise E('post mutation truth')
 if v['state']=='COMPENSATED' and v['net_state']!='restored_with_stage_residue':raise E('compensated truth')
 if v['state']=='COMPENSATION_BLOCKED' and v['net_state']!='unknown_partial':raise E('blocked truth')
 if v['executor']!=executor_sha() or v['plan']!=PLAN_DIGEST or v['bindings']!=TARGET_DIGEST:raise E('receipt binding')
def receipt(path,rows=None):
 v,_,_=r5.strict_json(path,0o600,TX);q=v.pop('seal',None)
 if set(v)|{'seal'}!=RECEIPT_FIELDS or v.get('schema_version')!=RECEIPT_SCHEMA or v.get('state') not in PRE_STATES|POST_STATES or q!='sha256:'+h(canon(v)):raise E('receipt tamper')
 v['seal']=q
 if rows is not None:validate_receipt_structure(v,rows)
 return v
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
  pfs=os.fstat(pfd)
  if (pst.st_dev,pst.st_ino,stat.S_IMODE(pst.st_mode),pst.st_nlink)!=(pfs.st_dev,pfs.st_ino,stat.S_IMODE(pfs.st_mode),pfs.st_nlink):raise E('parent identity swap')
  hook('after_parent_open')
  named=os.lstat(parent)
  if (named.st_dev,named.st_ino,stat.S_IMODE(named.st_mode),named.st_nlink)!=(pfs.st_dev,pfs.st_ino,stat.S_IMODE(pfs.st_mode),pfs.st_nlink):raise E('parent name swap')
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
def dir_identity(path):
 st=os.lstat(path)
 if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode):raise E('directory identity')
 fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  fs=os.fstat(fd)
  if (st.st_dev,st.st_ino,stat.S_IMODE(st.st_mode),st.st_nlink)!=(fs.st_dev,fs.st_ino,stat.S_IMODE(fs.st_mode),fs.st_nlink):raise E('directory swap')
  return fs.st_dev,fs.st_ino
 finally:os.close(fd)
def assert_stage(rec):
 stage=Path(rec['tree_stage']);dev,ino=dir_identity(stage)
 if (dev,ino)!=(rec['stage_dev'],rec['stage_ino']) or stage!=LIVE_SKILLS/('.skill-runtime-health-workbench.stage-'+rec['id']):raise E('stage identity drift')
 return stage
def write_new_at(parent,leaf,data,mode,rec):
 assert_stage(rec);pst=os.lstat(parent);pfd=os.open(parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  pfs=os.fstat(pfd)
  if (pst.st_dev,pst.st_ino,stat.S_IMODE(pst.st_mode),pst.st_nlink)!=(pfs.st_dev,pfs.st_ino,stat.S_IMODE(pfs.st_mode),pfs.st_nlink):raise E('nested parent swap')
  hook('before_stage_file_open')
  named=os.lstat(parent)
  if (named.st_dev,named.st_ino)!=(pfs.st_dev,pfs.st_ino):raise E('nested parent name swap')
  fd=os.open(leaf,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode,dir_fd=pfd)
  try:r5.write_all(fd,data);os.fchmod(fd,mode);os.fsync(fd)
  finally:os.close(fd)
  os.fsync(pfd)
 finally:os.close(pfd)
def ensure_stage_parent(stage,rel_parent,rec):
 cur=stage
 for part in rel_parent.parts:
  assert_stage(rec)
  nxt=cur/part
  if not nxt.exists():mkdir_bound(cur,part,0o700)
  st=os.lstat(nxt)
  if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode):raise E('unsafe stage dir')
  cur=nxt
 return cur
def tree_ok(root,rows,rec=None,published=False):
 if rec is not None:
  if published:
   dev,ino=dir_identity(root)
   if Path(root)!=LIVE_SKILL_ROOT or (dev,ino)!=(rec['stage_dev'],rec['stage_ino']):raise E('published root identity drift')
  else:assert_stage(rec)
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
 try:
  for i in reversed(done):
   x=rows[i];check_state(x,expected(x,True));pre=Path(rec['preimages'][str(i)]);d,_=r5.read_file(pre,0o600,TX);tmp=Path(x['target']).with_name('.'+Path(x['target']).name+'.restore-'+rec['id']);r5.write_new(tmp,d,int(x['pre_mode'],8));os.replace(tmp,x['target']);LIVE_MUTATION_COUNT+=1;rec['live_mutation_count']+=1;rec['mutation_performed']=True;r5.sync_target(Path(x['target']));hook('after_compensation_replace_'+str(i));got=fstate(x['target'])
   if got.get('sha256')!=x['pre_sha256'] or got.get('mode')!=int(x['pre_mode'],8):raise E('compensation postverify')
 except Exception:
  rec['state']='COMPENSATION_BLOCKED';rec['net_state']='unknown_partial';rec['mutation_performed']=rec['live_mutation_count']>0
  try:publish(rpath,rec)
  except Exception:pass
  raise E('compensation blocked')
 rec['state']='COMPENSATED';rec['net_state']='restored_with_stage_residue';rec['mutation_performed']=rec['live_mutation_count']>0
 try:hook('before_compensation_receipt');publish(rpath,rec)
 except Exception:
  rec['state']='COMPENSATION_BLOCKED';rec['net_state']='unknown_partial';rec['mutation_performed']=rec['live_mutation_count']>0
  try:publish(rpath,rec)
  except Exception:pass
  raise E('compensation receipt blocked')
 raise E('precommit compensated')
def apply(ap,rp):
 global LIVE_MUTATION_COUNT
 p,rows=load()
 with r5.locked():
  ah=auth(ap,rows);validate_sources(rows)
  if Path(rp).exists():return recover(ap,rp,False)
  for x in rows:check_state(x,expected(x,False))
  rec={'schema_version':RECEIPT_SCHEMA,'id':os.urandom(16).hex(),'state':'STAGE_PLANNED','auth':ah,'executor':executor_sha(),'plan':PLAN_DIGEST,'bindings':TARGET_DIGEST,'done':[],'preimages':{},'tree_stage':None,'stage_dev':None,'stage_ino':None,'live_mutation_count':0,'net_state':'prestate','mutation_performed':False,'seal':''}
  existing=[i for i,x in enumerate(rows) if x['slice'] in ('L1-CEO5','L3-INDEX')]
  for i in existing:
   x=rows[i];d,_=r5.read_file(x['target']);pre=TX/f"{rec['id']}-{i}.preimage";r5.write_new(pre,d,0o600);rec['preimages'][str(i)]=str(pre)
  rec['tree_stage']=str(LIVE_SKILLS/('.skill-runtime-health-workbench.stage-'+rec['id']));publish(rp,rec);hook('before_stage_mkdir')
  stage=mkdir_bound(LIVE_SKILLS,'.skill-runtime-health-workbench.stage-'+rec['id'],0o700);LIVE_MUTATION_COUNT+=1;rec['live_mutation_count']+=1;rec['net_state']='stage_residue';rec['mutation_performed']=True;rec['tree_stage']=str(stage);rec['stage_dev'],rec['stage_ino']=dir_identity(stage);rec['state']='PREPARING';publish(rp,rec);hook('after_stage_mkdir')
  for x in [z for z in rows if z['slice']=='L2-SKILL4']:
   rel=Path(x['target']).relative_to(LIVE_SKILL_ROOT);parent=ensure_stage_parent(stage,rel.parent,rec);d,_=r5.read_file(source(x));write_new_at(parent,rel.name,d,0o644,rec);hook('after_tree_'+rel.as_posix())
  tree_ok(stage,[z for z in rows if z['slice']=='L2-SKILL4'],rec);hook('before_stage_ready_receipt');rec['state']='PREPARED';publish(rp,rec);done=[]
  try:
   for i in existing:
    x=rows[i];validate_sources(rows)
    for j,y in enumerate(rows):check_state(y,expected(y,j in done))
    d,_=r5.read_file(source(x));tmp=Path(x['target']).with_name('.'+Path(x['target']).name+'.exact10-'+rec['id']);r5.write_new(tmp,d,0o644);hook('before_write_'+str(i));r5.assert_lock_identity();check_state(x,expected(x,False));os.replace(tmp,x['target']);LIVE_MUTATION_COUNT+=1;rec['live_mutation_count']+=1;rec['net_state']='partial';rec['mutation_performed']=True;r5.sync_target(Path(x['target']));done.append(i);rec['done']=done;rec['state']='L1_DONE' if len(done)==5 else ('L3_APPLIED' if len(done)==6 else 'L1_PARTIAL');publish(rp,rec);hook('after_write_'+str(i))
   rec['state']='PRE_L2_COMMIT';publish(rp,rec);validate_sources(rows)
   for j,y in enumerate(rows):check_state(y,expected(y,j in done))
   tree_ok(stage,[z for z in rows if z['slice']=='L2-SKILL4'],rec);hook('before_l2_publish');r5.assert_lock_identity();tree_ok(stage,[z for z in rows if z['slice']=='L2-SKILL4'],rec);check_state([z for z in rows if z['slice']=='L2-SKILL4'][0],{'state':'absent'});noreplace(stage,LIVE_SKILL_ROOT);LIVE_MUTATION_COUNT+=1;rec['live_mutation_count']+=1;rec['net_state']='exact_post';rec['state']='L2_PUBLISHED';rec['mutation_performed']=True;hook('after_l2_publish')
   try:publish(rp,rec);hook('after_l2_receipt');tree_ok(LIVE_SKILL_ROOT,[z for z in rows if z['slice']=='L2-SKILL4'],rec,True);rec['state']='APPLIED';publish(rp,rec)
   except Exception:
    rec['state']='SETTLEMENT_REQUIRED';rec['net_state']='exact_post';rec['mutation_performed']=True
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
  ah=auth(ap,rows);rec=receipt(rp,rows);validate_sources(rows)
  if rec['auth']!=ah:raise E('receipt authorization drift')
  published=LIVE_SKILL_ROOT.exists() or LIVE_SKILL_ROOT.is_symlink() or rec['state'] in POST_STATES
  try:
   for x in rows:check_state(x,expected(x,True))
   tree_ok(LIVE_SKILL_ROOT,[z for z in rows if z['slice']=='L2-SKILL4'],rec,True)
  except Exception:
   if published:rec['state']='POST_PUBLISH_DRIFT';rec['net_state']='unknown_partial';rec['mutation_performed']=rec['live_mutation_count']>0;publish(rp,rec)
   raise
  if published and rec['state'] in ('PRE_L2_COMMIT','L2_PUBLISHED','SETTLEMENT_REQUIRED'):rec['state']='APPLIED';rec['net_state']='exact_post';publish(rp,rec)
  if rec['state']!='APPLIED':raise E('not applied')
  return {'ok':True,'state':'APPLIED'}
 if lock:
  with r5.locked():return go()
 return go()
def recover(ap,rp,lock=True):
 p,rows=load()
 def go():
  ah=auth(ap,rows);rec=receipt(rp,rows)
  if rec['auth']!=ah:raise E('receipt authorization drift')
  post_evidence=LIVE_SKILL_ROOT.exists() or LIVE_SKILL_ROOT.is_symlink() or rec['state'] in POST_STATES
  if post_evidence:return verify(ap,rp,False)
  existing=[x for x in rows if x['slice'] in ('L1-CEO5','L3-INDEX')]
  pre=[];post=[]
  for x in existing:
   g=fstate(x['target']);pre.append(g.get('sha256')==x['pre_sha256'] and g.get('mode')==int(x['pre_mode'],8));post.append(g.get('sha256')==x['post_sha256'] and g.get('mode')==int(x['post_mode'],8))
  stage=Path(rec['tree_stage']);stage_state='absent'
  if stage.exists() or stage.is_symlink():
   try:
    dev,ino=dir_identity(stage);stage_state='exact' if (dev,ino)==(rec['stage_dev'],rec['stage_ino']) else 'drift'
   except Exception:stage_state='drift'
  if rec['state']=='STAGE_PLANNED' and all(pre) and stage_state=='absent':return {'ok':True,'state':'STAGE_PLANNED','stage':'absent','mutation_performed':False}
  if rec['state'] in {'PREPARING','PREPARED'} and all(pre) and stage_state=='exact':return {'ok':True,'state':rec['state'],'stage':'exact','mutation_performed':True}
  if all(pre):
   rec['state']='COMPENSATED';rec['net_state']='restored_with_stage_residue' if stage_state=='exact' else 'prestate';rec['mutation_performed']=rec['live_mutation_count']>0;publish(rp,rec);return {'ok':True,'state':'COMPENSATED','stage':stage_state,'mutation_performed':rec['mutation_performed']}
  rec['state']='COMPENSATION_BLOCKED';rec['net_state']='unknown_partial';rec['mutation_performed']=rec['live_mutation_count']>0;publish(rp,rec);raise E('recover compensation blocked')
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
 elif a.c=='recover':out=recover(Path(a.authorization),Path(a.receipt))
 else:out=verify(Path(a.authorization),Path(a.receipt))
 print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
