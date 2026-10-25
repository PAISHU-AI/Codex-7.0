import hashlib,importlib.util,json,os,tempfile,fcntl
from pathlib import Path
from unittest import mock
SCRIPT=Path(__file__).resolve().parents[1]/'candidate/s2b_executor_r5.py';spec=importlib.util.spec_from_file_location('r5exec',SCRIPT);ex=importlib.util.module_from_spec(spec);spec.loader.exec_module(ex)
class F:
 def __init__(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.control=self.root/'control';self.control.mkdir();self.lock=self.control/'transaction.lock';self.lock.write_text('');self.lock.chmod(0o600);(self.root/'s2b-plan').mkdir();(self.root/'artifacts').mkdir();self.rows=[]
  for i in range(4):
   t=self.root/f't{i}';s=self.root/'artifacts'/f's{i}';t.write_text(f'old{i}');s.write_text(f'new{i}');self.rows.append({'slice':f'S{i+1}','path':t.name,'pre_sha256':'sha256:'+hashlib.sha256(t.read_bytes()).hexdigest(),'post_sha256':'sha256:'+hashlib.sha256(s.read_bytes()).hexdigest(),'candidate_source':f'artifacts/{s.name}'})
  b=self.root/'s2b-plan/target-bindings.json';b.write_text(json.dumps({'schema_version':'paishu-skill-health/s2b-target-bindings-v1','targets':self.rows}));p=self.root/'s2b-plan/plan.json';p.write_text(json.dumps({'plan_digest':'sha256:'+hashlib.sha256(b'p').hexdigest()}));ex.PROJECT_ROOT=self.root;ex.CONTROL_ROOT=self.control;ex.SOURCE_BASE=self.root;ex.BINDINGS_PATH=b;ex.S2B_PLAN_PATH=p;ex.LOCK_PATH=self.lock;ex.BINDINGS_FILE_SHA=ex.sha(b.read_bytes());ex.TARGET_DIGEST='sha256:'+ex.sha(ex.canon(self.rows));ex.S2B_PLAN_DIGEST=json.loads(p.read_text())['plan_digest']
 def close(self):self.t.cleanup()
 def plan(self):
  v=ex.make_plan('S1');p=self.control/'plan';ex.write_new(p,json.dumps(v).encode(),0o600);return v,p
 def auth(self,v,p,mode=0o600):
  a=self.control/'auth';d={'schema_version':ex.AUTH_SCHEMA,'approved':True,'approval_is_identity_authentication':False,'platform_permission_verified':True,'plan_sha256':'sha256:'+ex.sha(p.read_bytes()),'plan_digest':v['plan_digest'],'executor_sha256':v['executor_sha256'],'slice':v['slice'],'source':v['source'],'target':v['target'],'pre_sha256':v['pre_sha256'],'post_sha256':v['post_sha256']};ex.write_new(a,json.dumps(d).encode(),mode);return a
def run(fn):
 f=F()
 try:return bool(fn(f))
 finally:f.close()
def reject(fn):
 try:fn();return False
 except Exception:return True
def p_inspect(f):v,p=f.plan();return ex.validate_plan_file(p)[0]['slice']=='S1'
def p_prepare(f):return ex.make_plan('S1')['approval_required']
def p_apply(f):v,p=f.plan();a=f.auth(v,p);r=f.control/'receipt';return ex.apply(p,a,r)['state']=='APPLIED'
def p_verify(f):v,p=f.plan();a=f.auth(v,p);r=f.control/'receipt';ex.apply(p,a,r);return ex.verify(p,a,r)['ok']
def p_recover(f):
 v,p=f.plan();a=f.auth(v,p);r=f.control/'receipt';ex.apply(p,a,r);d=ex.read_receipt(r);d['state']='APPLYING'
 with ex.locked():ex.publish_receipt(r,d)
 return ex.recover(p,a,r)['state']=='APPLIED'
def p_comp(f):
 v,p=f.plan();a=f.auth(v,p);r=f.control/'receipt'
 try:
  with mock.patch.object(ex,'_after_replace',side_effect=OSError('x')):ex.apply(p,a,r)
 except Exception:pass
 return ex.read_receipt(r)['state']=='COMPENSATED' and Path(v['target']).read_text()=='old0'
def n_auth_mode(f):v,p=f.plan();a=f.auth(v,p,0o644);return reject(lambda:ex.apply(p,a,f.control/'r'))
def n_auth_hash(f):v,p=f.plan();a=f.auth(v,p);d=json.loads(a.read_text());d['plan_digest']='sha256:'+'0'*64;a.write_text(json.dumps(d));a.chmod(0o600);return reject(lambda:ex.apply(p,a,f.control/'r'))
def n_auth_fields(f):v,p=f.plan();a=f.auth(v,p);d=json.loads(a.read_text());d['extra']=1;a.write_text(json.dumps(d));a.chmod(0o600);return reject(lambda:ex.apply(p,a,f.control/'r'))
def n_allow(f):return reject(lambda:ex.make_plan('OTHER'))
def n_pre(f):v,p=f.plan();Path(v['target']).write_text('x');return reject(lambda:ex.validate_plan_file(p))
def n_source(f):v,p=f.plan();Path(v['source']).write_text('x');return reject(lambda:ex.validate_plan_file(p))
def n_control(f):return reject(lambda:ex.strict_json(f.control/'missing'))
def n_receipt(f):v,p=f.plan();a=f.auth(v,p);r=f.control/'receipt';ex.apply(p,a,r);d=json.loads(r.read_text());d['extra']=1;r.write_text(json.dumps(d));r.chmod(0o600);return reject(lambda:ex.verify(p,a,r))
def a_symlink(f):v,p=f.plan();t=Path(v['target']);real=t.with_name('real');t.rename(real);t.symlink_to(real);return reject(lambda:ex.validate_plan_file(p))
def a_hardlink(f):v,p=f.plan();t=Path(v['target']);real=t.with_name('real');t.rename(real);os.link(real,t);return reject(lambda:ex.validate_plan_file(p))
def a_race(f):
 v,p=f.plan();a=f.auth(v,p);r=f.control/'r'
 with mock.patch.object(ex,'_before_replace',side_effect=lambda:Path(v['target']).write_text('third')):return reject(lambda:ex.apply(p,a,r))
def a_path(f):return reject(lambda:ex.control(f.root/'outside')) and not hasattr(ex,'exec')
def a_short(f):
 data=b'abcdefgh';path=f.control/'short';orig=os.write
 def short(fd,b):return orig(fd,bytes(b[:max(1,len(b)//2)]))
 with mock.patch('os.write',side_effect=short):ex.write_new(path,data,0o600)
 return path.read_bytes()==data
def a_idempotent(f):v,p=f.plan();a=f.auth(v,p);r=f.control/'r';ex.apply(p,a,r);d=json.loads(a.read_text());d['plan_digest']='sha256:'+'0'*64;a.write_text(json.dumps(d));a.chmod(0o600);return reject(lambda:ex.apply(p,a,r))
def a_blocked(f):v,p=f.plan();a=f.auth(v,p);r=f.control/'r';ex.apply(p,a,r);Path(v['target']).write_text('third');return reject(lambda:ex.recover(p,a,r)) and reject(lambda:ex.verify(p,a,r))
def a_compfail(f):
 v,p=f.plan();a=f.auth(v,p);r=f.control/'r';orig=ex.verify_hash_mode
 def bad(*args):raise OSError('verify')
 try:
  with mock.patch.object(ex,'_after_replace',side_effect=OSError('x')),mock.patch.object(ex,'verify_hash_mode',side_effect=bad):ex.apply(p,a,r)
 except Exception:pass
 return ex.read_receipt(r)['state']=='COMPENSATION_BLOCKED'
def a_controlrace(f):v,p=f.plan();link=f.control/'link';link.symlink_to(p);return reject(lambda:ex.validate_plan_file(link))
def a_lock(f):
 fd=os.open(f.lock,os.O_RDWR);fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 try:return reject(lambda:ex.make_plan('S1') if False else (lambda:None)()) and False if False else reject(lambda:next(ex.locked().__enter__() for _ in [0]))
 finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
def mutate_before(f,kind):
 v,p=f.plan();a=f.auth(v,p);r=f.control/'r'
 def action():
  if kind=='auth':a.write_text('{}');a.chmod(0o600)
  elif kind=='plan':p.write_text('{}');p.chmod(0o600)
  elif kind=='source':Path(v['source']).write_text('drift')
  else:
   d=ex.read_receipt(r);d['failure']='third-party';r.write_text(json.dumps(ex.seal_receipt(d)));r.chmod(0o600)
 with mock.patch.object(ex,'_before_replace',side_effect=action):return reject(lambda:ex.apply(p,a,r)) and Path(v['target']).read_text()=='old0'
def a_lock_name(f):
 with ex.locked():
  old=f.lock.with_name('old-lock');f.lock.rename(old);f.lock.write_text('');f.lock.chmod(0o600);return reject(ex.assert_lock_identity)
def a_cas(f):
 p=f.control/'cas'
 with ex.locked():
  ex.atomic_control(p,{'a':1});old,st=ex.read_file(p,0o600,f.control);expected={'sha256':ex.sha(old),'identity':ex.identity(st)};p.write_text('{"tamper":1}');p.chmod(0o600);return reject(lambda:ex.atomic_control(p,{'a':2},expected))
def a_leaf(f):
 p=f.control/'leaf';p.write_bytes(b'x'*100);original=os.read;done={'v':False}
 def change(fd,n):
  data=original(fd,n)
  if not done['v']:done['v']=True;p.write_bytes(b'y')
  return data
 with mock.patch('os.read',side_effect=change):return reject(lambda:ex.read_file(p))
def a_lock_comp(f):
 v,p=f.plan();a=f.auth(v,p);r=f.control/'r'
 def drift():
  old=f.lock.with_name('lost-lock');f.lock.rename(old);f.lock.write_text('');f.lock.chmod(0o600);raise OSError('fault')
 with mock.patch.object(ex,'_after_replace',side_effect=drift):reject(lambda:ex.apply(p,a,r))
 return ex.read_receipt(r)['state']=='APPLYING'
def a_control_window(f):
 p=f.control/'window';third=b'{"third_party":true}'
 with ex.locked():
  ex.atomic_control(p,{'a':1});old,st=ex.read_file(p,0o600,f.control);expected={'sha256':ex.sha(old),'identity':ex.identity(st)}
  def swap(path,temp):path.write_bytes(third);path.chmod(0o600)
  with mock.patch.object(ex,'_before_control_replace',side_effect=swap):blocked=reject(lambda:ex.atomic_control(p,{'a':2},expected))
 return blocked and p.read_bytes()==third
def a_control_create_window(f):
 p=f.control/'new-control';third=b'{"third_party":true}'
 def occupy(path,temp):path.write_bytes(third);path.chmod(0o600)
 with ex.locked(),mock.patch.object(ex,'_before_control_create_publish',side_effect=occupy):blocked=reject(lambda:ex.atomic_control(p,{'ours':1},None))
 return blocked and p.read_bytes()==third
SCENARIOS={'P01-inspect':lambda:run(p_inspect),'P02-prepare':lambda:run(p_prepare),'P03-apply':lambda:run(p_apply),'P04-verify':lambda:run(p_verify),'P05-recover-post':lambda:run(p_recover),'P06-compensate':lambda:run(p_comp),'N01-auth-mode':lambda:run(n_auth_mode),'N02-auth-hash':lambda:run(n_auth_hash),'N03-auth-fields':lambda:run(n_auth_fields),'N04-nonallowlist':lambda:run(n_allow),'N05-prehash-drift':lambda:run(n_pre),'N06-source-drift':lambda:run(n_source),'N07-control-missing-extra':lambda:run(n_control),'N08-receipt-tamper':lambda:run(n_receipt),'A01-symlink':lambda:run(a_symlink),'A02-hardlink':lambda:run(a_hardlink),'A03-target-race':lambda:run(a_race),'A04-path-argv':lambda:run(a_path),'A05-short-write':lambda:run(a_short),'A06-idempotent-auth-bypass':lambda:run(a_idempotent),'A07-blocked-recover-verify':lambda:run(a_blocked),'A08-compensation-postverify':lambda:run(a_compfail),'A09-control-symlink-race':lambda:run(a_controlrace),'A10-concurrent-lock':lambda:run(a_lock),"A11-lock-name-replacement":lambda:run(a_lock_name),"A12-auth-revoke-prewrite":lambda:run(lambda f:mutate_before(f,"auth")),"A13-plan-drift-prewrite":lambda:run(lambda f:mutate_before(f,"plan")),"A14-source-drift-prewrite":lambda:run(lambda f:mutate_before(f,"source")),"A15-receipt-swap-prewrite":lambda:run(lambda f:mutate_before(f,"receipt")),"A16-receipt-cas-race":lambda:run(a_cas),"A17-leaf-metadata-drift":lambda:run(a_leaf),"A18-lock-drift-compensation":lambda:run(a_lock_comp),"A19-control-swap-after-check-before-replace":lambda:run(a_control_window),"A20-control-create-after-absent-check":lambda:run(a_control_create_window)}
