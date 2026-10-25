#!/usr/bin/env python3
"""One-time fixed-allowlist S2B executor R5; never accepts free target/source/argv."""
from __future__ import annotations
import argparse,datetime as dt,fcntl,hashlib,json,os,stat
from contextlib import contextmanager
from pathlib import Path

PROJECT_ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
CONTROL_ROOT=PROJECT_ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-executor-candidate/r5'
SOURCE_BASE=PROJECT_ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01'
BINDINGS_PATH=PROJECT_ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-plan/target-bindings.json'
S2B_PLAN_PATH=PROJECT_ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-plan/plan.json'
LOCK_PATH=CONTROL_ROOT/'transaction.lock'
BINDINGS_FILE_SHA='007a3d08067e909318e4a59be9f96c81301534c75e3f91342c3a5fc0a51ce393'
TARGET_DIGEST='sha256:90131a360e103b8eafb9240356fcc914590c44c2106a98b707d8fc86c330f409'
S2B_PLAN_DIGEST='sha256:01b2bbcf2c2e5fb7e2803addae9edc78190e0d18ad5854bff12316ee35665bb1'
PLAN_SCHEMA='paishu-s2b-executor/r5-plan-v1';AUTH_SCHEMA='paishu-s2b-executor/r5-authorization-v1';RECEIPT_SCHEMA='paishu-s2b-executor/r5-receipt-v1'
RECEIPT_FIELDS={'schema_version','state','plan_file_sha256','plan_digest','authorization_sha256','executor_sha256','slice','source','target','pre_sha256','post_sha256','target_mode','preimage','preimage_sha256','temp_path','created_at','updated_at','failure','mutation_performed','receipt_body_sha256'}
class Error(RuntimeError):pass
class Blocked(Error):pass
_LOCK_CONTEXT=None
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def now():return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def executor_sha():return sha(Path(__file__).read_bytes())
def identity(st):return [st.st_dev,st.st_ino,stat.S_IMODE(st.st_mode),st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink]
def _strict_pairs(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise Error('duplicate field')
  d[k]=v
 return d
def _declared(path,within=None):
 p=Path(os.path.abspath(path))
 if str(p)!=os.path.abspath(str(path)):raise Error('noncanonical path')
 cur=Path(p.anchor)
 for part in p.parts[1:]:
  cur=cur/part
  try:st=os.lstat(cur)
  except FileNotFoundError:break
  if stat.S_ISLNK(st.st_mode):raise Error('symlink component')
 if within:
  try:p.relative_to(Path(within).resolve(strict=True))
  except ValueError:raise Error('path escape')
 return p
def read_file(path,required_mode=None,within=None):
 p=_declared(path,within);before=os.lstat(p)
 if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or (required_mode is not None and stat.S_IMODE(before.st_mode)!=required_mode):raise Error('unsafe file identity')
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);after=os.fstat(fd)
 try:
  if (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns) or after.st_nlink!=1:raise Error('open identity drift')
  chunks=[]
  while True:
   chunk=os.read(fd,1024*1024)
   if not chunk:break
   chunks.append(chunk)
  final=os.fstat(fd);leaf=os.lstat(p)
  left=(after.st_dev,after.st_ino,stat.S_IMODE(after.st_mode),after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_nlink);right=(final.st_dev,final.st_ino,stat.S_IMODE(final.st_mode),final.st_size,final.st_mtime_ns,final.st_ctime_ns,final.st_nlink);named=(leaf.st_dev,leaf.st_ino,stat.S_IMODE(leaf.st_mode),leaf.st_size,leaf.st_mtime_ns,leaf.st_ctime_ns,leaf.st_nlink)
  if left!=right or named!=right:raise Error('read identity drift')
  return b''.join(chunks),final
 finally:os.close(fd)
def strict_json(path,mode=None,within=None):
 data,st=read_file(path,mode,within)
 try:value=json.loads(data,object_pairs_hook=_strict_pairs,parse_constant=lambda _:(_ for _ in()).throw(Error('nonfinite')))
 except (UnicodeError,json.JSONDecodeError) as exc:raise Error('invalid json') from exc
 if not isinstance(value,dict):raise Error('json object required')
 return value,data,st
def write_all(fd,data):
 view=memoryview(data);offset=0
 while offset<len(view):
  written=os.write(fd,view[offset:])
  if not isinstance(written,int) or written<=0:raise Error('short write stalled')
  offset+=written
def fsync_parent(path):
 fd=os.open(path.parent,os.O_RDONLY|os.O_NOFOLLOW)
 try:os.fsync(fd)
 finally:os.close(fd)
def write_new(path,data,mode):
 p=_declared(path);fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 try:write_all(fd,data);os.fchmod(fd,mode);os.fsync(fd)
 finally:os.close(fd)
 fsync_parent(p)
def assert_lock_identity():
 global _LOCK_CONTEXT
 if _LOCK_CONTEXT is None:raise Blocked('lock not held')
 fd,identity=_LOCK_CONTEXT;named=os.lstat(LOCK_PATH);opened=os.fstat(fd);current=(named.st_dev,named.st_ino,stat.S_IMODE(named.st_mode),named.st_nlink);actual=(opened.st_dev,opened.st_ino,stat.S_IMODE(opened.st_mode),opened.st_nlink)
 if current!=identity or actual!=identity:raise Blocked('lock identity drift')
 return identity
def atomic_control(path,value,expected=None):
 assert_lock_identity();p=_declared(path,CONTROL_ROOT)
 if p.exists():
  if expected is None:raise Error('blind control overwrite')
  old,st=read_file(p,0o600,CONTROL_ROOT)
  if sha(old)!=expected['sha256'] or identity(st)!=expected['identity']:raise Blocked('control compare-and-swap drift')
 elif expected is not None:raise Blocked('control disappeared')
 payload=json.dumps(value,sort_keys=True,indent=2).encode()+b'\n';temp=p.with_name('.'+p.name+'.control-'+sha(canon(value))[:12]+'.tmp');write_new(temp,payload,0o600);temp_st=os.lstat(temp);assert_lock_identity()
 if expected is None:
  _before_control_create_publish(p,temp);assert_lock_identity()
  try:os.link(temp,p,follow_symlinks=False)
  except FileExistsError:
   _remove_own_temp(temp,temp_st);raise Blocked('control create race')
  fsync_parent(p);_remove_own_temp(temp,temp_st);fresh,fresh_st=read_file(p,0o600,CONTROL_ROOT)
  if fresh!=payload or fresh_st.st_nlink!=1:raise Blocked('control create verification')
  assert_lock_identity();return
 _before_control_replace(p,temp)
 if expected is not None:
  fresh,fresh_st=read_file(p,0o600,CONTROL_ROOT)
  if sha(fresh)!=expected['sha256'] or identity(fresh_st)!=expected['identity']:raise Blocked('control compare-and-swap drift')
 assert_lock_identity();os.replace(temp,p);data_fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);os.fsync(data_fd);os.close(data_fd);fsync_parent(p);assert_lock_identity()
def _before_control_replace(path,temp):pass
def _before_control_create_publish(path,temp):pass
def _remove_own_temp(path,expected):
 st=os.lstat(path)
 if (st.st_dev,st.st_ino,stat.S_IMODE(st.st_mode),st.st_size)!=(expected.st_dev,expected.st_ino,stat.S_IMODE(expected.st_mode),expected.st_size) or st.st_nlink not in (1,2):raise Blocked('temp identity drift')
 os.unlink(path);fsync_parent(path)
@contextmanager
def locked():
 global _LOCK_CONTEXT
 p=_declared(LOCK_PATH,CONTROL_ROOT);st=os.lstat(p)
 if not stat.S_ISREG(st.st_mode) or st.st_nlink!=1 or stat.S_IMODE(st.st_mode)!=0o600:raise Error('lock identity')
 fd=os.open(p,os.O_RDWR|os.O_NOFOLLOW)
 try:
  if (os.fstat(fd).st_dev,os.fstat(fd).st_ino)!=(st.st_dev,st.st_ino):raise Error('lock race')
  try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError as exc:raise Blocked('concurrent transaction') from exc
  identity=(st.st_dev,st.st_ino,stat.S_IMODE(st.st_mode),st.st_nlink);_LOCK_CONTEXT=(fd,identity);assert_lock_identity();yield assert_lock_identity
 finally:
  _LOCK_CONTEXT=None
  try:fcntl.flock(fd,fcntl.LOCK_UN)
  finally:os.close(fd)
def load_bindings():
 value,data,_=strict_json(BINDINGS_PATH)
 if sha(data)!=BINDINGS_FILE_SHA or value.get('schema_version')!='paishu-skill-health/s2b-target-bindings-v1':raise Error('bindings drift')
 rows=value.get('targets')
 if not isinstance(rows,list) or len(rows)!=4 or 'sha256:'+sha(canon(rows))!=TARGET_DIGEST:raise Error('target set drift')
 plan,_,_=strict_json(S2B_PLAN_PATH)
 if plan.get('plan_digest')!=S2B_PLAN_DIGEST:raise Error('S2B plan drift')
 return rows
def row_for(slice_id):
 rows=[r for r in load_bindings() if r.get('slice')==slice_id]
 if len(rows)!=1 or set(rows[0])!={'slice','path','pre_sha256','post_sha256','candidate_source'}:raise Error('nonallowlisted slice')
 return rows[0]
def paths(row):
 target=_declared(PROJECT_ROOT/row['path']);source=_declared(SOURCE_BASE/row['candidate_source']);return source,target
def make_plan(slice_id):
 row=row_for(slice_id);source,target=paths(row);sdata,_=read_file(source);tdata,tst=read_file(target)
 if 'sha256:'+sha(sdata)!=row['post_sha256'] or 'sha256:'+sha(tdata)!=row['pre_sha256']:raise Error('source/target drift')
 core={'schema_version':PLAN_SCHEMA,'slice':slice_id,'bindings_file_sha256':'sha256:'+BINDINGS_FILE_SHA,'target_binding_digest':TARGET_DIGEST,'s2b_plan_digest':S2B_PLAN_DIGEST,'executor_sha256':'sha256:'+executor_sha(),'source':str(source),'target':str(target),'pre_sha256':row['pre_sha256'],'post_sha256':row['post_sha256'],'target_mode':stat.S_IMODE(tst.st_mode),'mutation_authority':False,'approval_required':True}
 core['plan_id']='s2b-r5-'+sha(canon(core))[:16];core['plan_digest']='sha256:'+sha(canon(core));return core
def validate_plan_file(path,allow_post=False):
 p=_declared(path,CONTROL_ROOT);value,data,_=strict_json(p,0o600,CONTROL_ROOT);required={'schema_version','slice','bindings_file_sha256','target_binding_digest','s2b_plan_digest','executor_sha256','source','target','pre_sha256','post_sha256','target_mode','mutation_authority','approval_required','plan_id','plan_digest'}
 if set(value)!=required or value.get('schema_version')!=PLAN_SCHEMA:raise Error('plan fields')
 digest=value['plan_digest'];copy=dict(value);copy.pop('plan_digest')
 if digest!='sha256:'+sha(canon(copy)) or value['executor_sha256']!='sha256:'+executor_sha():raise Error('plan seal')
 row=row_for(value['slice']);source,target=paths(row);sdata,_=read_file(source);tdata,_=read_file(target);current='sha256:'+sha(tdata)
 if value['source']!=str(source) or value['target']!=str(target) or value['pre_sha256']!=row['pre_sha256'] or value['post_sha256']!=row['post_sha256'] or 'sha256:'+sha(sdata)!=row['post_sha256'] or (current!=row['pre_sha256'] and not(allow_post and current==row['post_sha256'])):raise Error('plan drift')
 return value,'sha256:'+sha(data)
def validate_auth(path,plan,plan_file_sha):
 value,data,_=strict_json(_declared(path,CONTROL_ROOT),0o600,CONTROL_ROOT);required={'schema_version','approved','approval_is_identity_authentication','platform_permission_verified','plan_sha256','plan_digest','executor_sha256','slice','source','target','pre_sha256','post_sha256'}
 if set(value)!=required or value.get('schema_version')!=AUTH_SCHEMA or value.get('approved') is not True or value.get('approval_is_identity_authentication') is not False or value.get('platform_permission_verified') is not True:raise Error('authorization fields')
 for key,expected in {'plan_sha256':plan_file_sha,'plan_digest':plan['plan_digest'],'executor_sha256':plan['executor_sha256'],'slice':plan['slice'],'source':plan['source'],'target':plan['target'],'pre_sha256':plan['pre_sha256'],'post_sha256':plan['post_sha256']}.items():
  if value.get(key)!=expected:raise Error('authorization binding')
 return value,'sha256:'+sha(data)
def seal_receipt(body):
 copy=dict(body);copy.pop('receipt_body_sha256',None);body['receipt_body_sha256']='sha256:'+sha(canon(copy));return body
def read_receipt(path):
 value,_,_=strict_json(_declared(path,CONTROL_ROOT),0o600,CONTROL_ROOT)
 if set(value)!=RECEIPT_FIELDS or value.get('schema_version')!=RECEIPT_SCHEMA:raise Error('receipt fields')
 expected=value['receipt_body_sha256'];copy=dict(value);copy.pop('receipt_body_sha256')
 if expected!='sha256:'+sha(canon(copy)):raise Error('receipt seal')
 return value
def publish_receipt(path,body):
 p=_declared(path,CONTROL_ROOT);expected=None
 if p.exists():
  read_receipt(p)
  old,st=read_file(p,0o600,CONTROL_ROOT);expected={'sha256':sha(old),'identity':identity(st)}
 atomic_control(p,seal_receipt(body),expected)
def sync_target(path):
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW);os.fsync(fd);os.close(fd);fsync_parent(path)
def verify_hash_mode(path,expected,mode):
 data,st=read_file(path)
 if 'sha256:'+sha(data)!=expected or stat.S_IMODE(st.st_mode)!=mode:raise Error('post verification')
def _before_replace():pass
def _after_replace():pass
def compensate(plan,receipt,receipt_path):
 target=Path(plan['target']);preimage=Path(receipt['preimage'])
 try:
  assert_lock_identity();current_receipt=read_receipt(receipt_path);receipt_binding(current_receipt,plan,receipt['plan_file_sha256'],receipt['authorization_sha256'])
  current,_=read_file(target);pre,_=read_file(preimage,0o600,CONTROL_ROOT)
  if 'sha256:'+sha(current)!=plan['post_sha256'] or 'sha256:'+sha(pre)!=plan['pre_sha256']:raise Blocked('third-party drift')
  restore=target.with_name('.'+target.name+'.r5-restore-'+plan['plan_id']+'.tmp');write_new(restore,pre,plan['target_mode']);assert_lock_identity();os.replace(restore,target);sync_target(target);assert_lock_identity();verify_hash_mode(target,plan['pre_sha256'],plan['target_mode']);receipt.update(state='COMPENSATED',updated_at=now(),failure=None,mutation_performed=False);publish_receipt(receipt_path,receipt);return receipt
 except Exception as exc:
  receipt.update(state='COMPENSATION_BLOCKED',updated_at=now(),failure=type(exc).__name__);publish_receipt(receipt_path,receipt);raise Blocked('compensation blocked') from exc
def receipt_binding(receipt,plan,plan_sha,auth_sha):
 checks={'plan_file_sha256':plan_sha,'plan_digest':plan['plan_digest'],'authorization_sha256':auth_sha,'executor_sha256':plan['executor_sha256'],'slice':plan['slice'],'source':plan['source'],'target':plan['target'],'pre_sha256':plan['pre_sha256'],'post_sha256':plan['post_sha256'],'target_mode':plan['target_mode']}
 if any(receipt.get(k)!=v for k,v in checks.items()):raise Error('receipt binding')
def prewrite_check(plan_path,auth_path,receipt_path,plan,plan_sha,auth_sha,receipt,target_inode):
 assert_lock_identity();fresh,fresh_sha=validate_plan_file(plan_path);validate_auth(auth_path,fresh,fresh_sha)
 if fresh!=plan or fresh_sha!=plan_sha:raise Blocked('plan revoked')
 current_receipt=read_receipt(receipt_path);receipt_binding(current_receipt,plan,plan_sha,auth_sha)
 if current_receipt!=receipt or current_receipt.get('state')!='APPLYING':raise Blocked('receipt revoked')
 source,_=read_file(Path(plan['source']));target,tst=read_file(Path(plan['target']));temp,tempst=read_file(Path(receipt['temp_path']));pre,prest=read_file(Path(receipt['preimage']),0o600,CONTROL_ROOT)
 if 'sha256:'+sha(source)!=plan['post_sha256'] or 'sha256:'+sha(target)!=plan['pre_sha256'] or tst.st_ino!=target_inode or 'sha256:'+sha(temp)!=plan['post_sha256'] or stat.S_IMODE(tempst.st_mode)!=plan['target_mode'] or 'sha256:'+sha(pre)!=plan['pre_sha256'] or stat.S_IMODE(prest.st_mode)!=0o600:raise Blocked('prewrite drift')
 assert_lock_identity()
def apply(plan_path,auth_path,receipt_path):
 with locked():
  rp=_declared(receipt_path,CONTROL_ROOT);exists=rp.exists();plan,plan_sha=validate_plan_file(plan_path,allow_post=exists);_,auth_sha=validate_auth(auth_path,plan,plan_sha)
  if exists:
   receipt=read_receipt(rp);receipt_binding(receipt,plan,plan_sha,auth_sha);return verify(plan_path,auth_path,rp,_lock=False)
  source=Path(plan['source']);target=Path(plan['target']);sdata,_=read_file(source);tdata,tst=read_file(target)
  preimage=rp.with_suffix('.preimage');temp=target.with_name('.'+target.name+'.r5-'+plan['plan_id']+'.tmp');write_new(preimage,tdata,0o600);write_new(temp,sdata,plan['target_mode'])
  created=now();receipt={'schema_version':RECEIPT_SCHEMA,'state':'PREPARED','plan_file_sha256':plan_sha,'plan_digest':plan['plan_digest'],'authorization_sha256':auth_sha,'executor_sha256':plan['executor_sha256'],'slice':plan['slice'],'source':plan['source'],'target':plan['target'],'pre_sha256':plan['pre_sha256'],'post_sha256':plan['post_sha256'],'target_mode':plan['target_mode'],'preimage':str(preimage),'preimage_sha256':'sha256:'+sha(tdata),'temp_path':str(temp),'created_at':created,'updated_at':created,'failure':None,'mutation_performed':False,'receipt_body_sha256':''};publish_receipt(rp,receipt);receipt=read_receipt(rp);receipt.update(state='APPLYING',updated_at=now());publish_receipt(rp,receipt)
  assert_lock_identity();applying_receipt=read_receipt(rp);_before_replace();prewrite_check(plan_path,auth_path,rp,plan,plan_sha,auth_sha,applying_receipt,tst.st_ino);current,current_stat=read_file(target)
  if 'sha256:'+sha(current)!=plan['pre_sha256'] or current_stat.st_ino!=tst.st_ino:raise Blocked('target race')
  replaced=False
  try:
   assert_lock_identity();os.replace(temp,target);replaced=True;sync_target(target);assert_lock_identity();_after_replace();verify_hash_mode(target,plan['post_sha256'],plan['target_mode']);assert_lock_identity();receipt.update(state='APPLIED',updated_at=now(),mutation_performed=True);publish_receipt(rp,receipt);return receipt
  except Exception as exc:
   assert_lock_identity();receipt.update(failure=type(exc).__name__,updated_at=now())
   if replaced:return compensate(plan,receipt,rp)
   receipt.update(state='COMPENSATED',mutation_performed=False);publish_receipt(rp,receipt);raise
def recover(plan_path,auth_path,receipt_path):
 with locked():
  plan,plan_sha=validate_plan_file(plan_path,allow_post=True);_,auth_sha=validate_auth(auth_path,plan,plan_sha);rp=_declared(receipt_path,CONTROL_ROOT);receipt=read_receipt(rp);receipt_binding(receipt,plan,plan_sha,auth_sha);data,_=read_file(Path(plan['target']));current='sha256:'+sha(data)
  if current==plan['post_sha256']:receipt.update(state='APPLIED',updated_at=now(),failure=None,mutation_performed=True);publish_receipt(rp,receipt);return receipt
  if current==plan['pre_sha256']:receipt.update(state='COMPENSATED',updated_at=now(),failure=None,mutation_performed=False);publish_receipt(rp,receipt);return receipt
  receipt.update(state='COMPENSATION_BLOCKED',updated_at=now(),failure='THIRD_PARTY_DRIFT');publish_receipt(rp,receipt);raise Blocked('recover blocked')
def verify(plan_path,auth_path,receipt_path,_lock=True):
 def run():
  plan,plan_sha=validate_plan_file(plan_path,allow_post=True);_,auth_sha=validate_auth(auth_path,plan,plan_sha);receipt=read_receipt(receipt_path);receipt_binding(receipt,plan,plan_sha,auth_sha);data,st=read_file(Path(plan['target']));current='sha256:'+sha(data)
  if receipt['state']=='APPLIED' and current==plan['post_sha256'] and stat.S_IMODE(st.st_mode)==plan['target_mode']:return {'ok':True,'state':'APPLIED','target_hash':current}
  if receipt['state']=='COMPENSATED' and current==plan['pre_sha256'] and stat.S_IMODE(st.st_mode)==plan['target_mode']:return {'ok':True,'state':'COMPENSATED','target_hash':current}
  raise Blocked('verify blocked')
 if _lock:
  with locked():return run()
 return run()
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest='command',required=True);q=s.add_parser('prepare');q.add_argument('--slice',required=True);q.add_argument('--output',type=Path,required=True);q=s.add_parser('inspect');q.add_argument('--plan',type=Path,required=True);q=s.add_parser('apply');q.add_argument('--plan',type=Path,required=True);q.add_argument('--authorization',type=Path,required=True);q.add_argument('--receipt',type=Path,required=True);q=s.add_parser('recover');q.add_argument('--plan',type=Path,required=True);q.add_argument('--authorization',type=Path,required=True);q.add_argument('--receipt',type=Path,required=True);q=s.add_parser('verify');q.add_argument('--plan',type=Path,required=True);q.add_argument('--authorization',type=Path,required=True);q.add_argument('--receipt',type=Path,required=True);a=p.parse_args()
 try:
  if a.command=='prepare':
   with locked():plan=make_plan(a.slice);write_new(_declared(a.output,CONTROL_ROOT),json.dumps(plan,sort_keys=True,indent=2).encode()+b'\n',0o600);result={'ok':True,'plan_digest':plan['plan_digest'],'mutation_performed':False}
  elif a.command=='inspect':
   with locked():plan,_=validate_plan_file(a.plan);result={'ok':True,'plan_digest':plan['plan_digest'],'mutation_performed':False}
  elif a.command=='apply':result=apply(a.plan,a.authorization,a.receipt)
  elif a.command=='recover':result=recover(a.plan,a.authorization,a.receipt)
  else:result=verify(a.plan,a.authorization,a.receipt)
  print(json.dumps(result,sort_keys=True));return 0
 except Blocked as exc:print(json.dumps({'ok':False,'state':'BLOCKED','error':str(exc)},sort_keys=True));return 2
 except Exception as exc:print(json.dumps({'ok':False,'error':type(exc).__name__},sort_keys=True));return 1
if __name__=='__main__':raise SystemExit(main())
