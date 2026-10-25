#!/usr/bin/env python3
"""One-time, fixed-allowlist S2B single-slice atomic executor."""
from __future__ import annotations
import argparse,hashlib,json,os,stat
from pathlib import Path

PROJECT_ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
CONTROL_ROOT=PROJECT_ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-executor-candidate'
BINDINGS_PATH=PROJECT_ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-plan/target-bindings.json'
S2B_PLAN_PATH=PROJECT_ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2b-plan/plan.json'
SOURCE_BASE=PROJECT_ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01'
BINDINGS_FILE_SHA='007a3d08067e909318e4a59be9f96c81301534c75e3f91342c3a5fc0a51ce393'
TARGET_DIGEST='sha256:90131a360e103b8eafb9240356fcc914590c44c2106a98b707d8fc86c330f409'
S2B_PLAN_DIGEST='sha256:01b2bbcf2c2e5fb7e2803addae9edc78190e0d18ad5854bff12316ee35665bb1'
PLAN_SCHEMA='paishu-s2b-executor/plan-v1';AUTH_SCHEMA='paishu-s2b-executor/authorization-v1';RECEIPT_SCHEMA='paishu-s2b-executor/receipt-v1'
ALLOWED_COMMANDS={'inspect','prepare','apply','recover','verify'}
class Error(RuntimeError):pass
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):return sha(p.read_bytes())
def strict(path):
 def hook(pairs):
  d={}
  for k,v in pairs:
   if k in d:raise Error('duplicate field')
   d[k]=v
  return d
 return json.loads(path.read_text(),object_pairs_hook=hook)
def control(path,must_exist=True):
 p=Path(os.path.abspath(path));root=CONTROL_ROOT.resolve(strict=True)
 try:p.relative_to(root)
 except ValueError:raise Error('control path escape')
 if must_exist:
  if p.is_symlink() or not p.is_file() or p.resolve(strict=True)!=p:raise Error('control identity')
 return p
def open_regular(path,mode=os.O_RDONLY):
 p=Path(path);before=os.lstat(p)
 if stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode) or before.st_nlink!=1:raise Error('unsafe file identity')
 fd=os.open(p,mode|os.O_NOFOLLOW);after=os.fstat(fd)
 if (before.st_dev,before.st_ino)!=(after.st_dev,after.st_ino) or after.st_nlink!=1:os.close(fd);raise Error('file race')
 data=b''
 if not(mode&os.O_WRONLY):
  chunks=[]
  while True:
   c=os.read(fd,1024*1024)
   if not c:break
   chunks.append(c)
  data=b''.join(chunks)
 return fd,data,after
def executor_sha():return sha(Path(__file__).read_bytes())
def bindings():
 if fsha(BINDINGS_PATH)!=BINDINGS_FILE_SHA:raise Error('bindings drift')
 d=strict(BINDINGS_PATH)
 if d.get('schema_version')!='paishu-skill-health/s2b-target-bindings-v1':raise Error('bindings schema')
 rows=d.get('targets');
 if not isinstance(rows,list) or len(rows)!=4:raise Error('bindings target set')
 if 'sha256:'+sha(canon(rows))!=TARGET_DIGEST:raise Error('bindings digest')
 if strict(S2B_PLAN_PATH).get('plan_digest')!=S2B_PLAN_DIGEST:raise Error('S2B plan drift')
 return rows
def row_for(slice_id):
 rows=[x for x in bindings() if x.get('slice')==slice_id]
 if len(rows)!=1:raise Error('slice not allowlisted')
 row=rows[0];expected={'slice','path','pre_sha256','post_sha256','candidate_source'}
 if set(row)!=expected:raise Error('binding fields')
 return row
def resolved(row):
 target=(PROJECT_ROOT/row['path']).resolve(strict=True);source=(SOURCE_BASE/row['candidate_source']).resolve(strict=True)
 return source,target
def make_plan(slice_id):
 row=row_for(slice_id);source,target=resolved(row);sfd,sdata,_=open_regular(source);os.close(sfd);tfd,tdata,tstat=open_regular(target);os.close(tfd)
 if 'sha256:'+sha(tdata)!=row['pre_sha256'] or 'sha256:'+sha(sdata)!=row['post_sha256']:raise Error('pre/source drift')
 core={'schema_version':PLAN_SCHEMA,'slice':slice_id,'bindings_file_sha256':'sha256:'+BINDINGS_FILE_SHA,'target_binding_digest':TARGET_DIGEST,'s2b_plan_digest':S2B_PLAN_DIGEST,'executor_sha256':'sha256:'+executor_sha(),'source':str(source),'target':str(target),'pre_sha256':row['pre_sha256'],'post_sha256':row['post_sha256'],'target_mode':stat.S_IMODE(tstat.st_mode),'mutation_authority':False,'approval_required':True}
 core['plan_id']='s2b-'+sha(canon(core))[:16];core['plan_digest']='sha256:'+sha(canon(core));return core
def validate_plan(p,allow_post=False):
 required={'schema_version','slice','bindings_file_sha256','target_binding_digest','s2b_plan_digest','executor_sha256','source','target','pre_sha256','post_sha256','target_mode','mutation_authority','approval_required','plan_id','plan_digest'}
 if set(p)!=required or p.get('schema_version')!=PLAN_SCHEMA:raise Error('plan fields')
 d=p['plan_digest'];q=dict(p);q.pop('plan_digest')
 if d!='sha256:'+sha(canon(q)) or p['executor_sha256']!='sha256:'+executor_sha():raise Error('plan digest')
 if allow_post:
  row=row_for(p['slice']);source,target=resolved(row);fd,data,_=open_regular(source);os.close(fd)
  if p['source']!=str(source) or p['target']!=str(target) or p['pre_sha256']!=row['pre_sha256'] or p['post_sha256']!=row['post_sha256'] or 'sha256:'+sha(data)!=row['post_sha256']:raise Error('plan drift')
 else:
  expected=make_plan(p['slice'])
  if p!=expected:raise Error('plan drift')
 return p
def write_new(path,data,mode):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 try:os.write(fd,data);os.fchmod(fd,mode);os.fsync(fd)
 finally:os.close(fd)
def replace_receipt(path,value):
 temp=path.with_name('.'+path.name+'.control.tmp')
 write_new(temp,json.dumps(value,indent=2,sort_keys=True).encode()+b'\n',0o600);os.replace(temp,path);fd=os.open(path.parent,os.O_RDONLY);os.fsync(fd);os.close(fd)
def authorization(path,plan):
 p=control(path);st=os.lstat(p)
 if stat.S_IMODE(st.st_mode)!=0o600 or st.st_nlink!=1:raise Error('authorization mode')
 a=strict(p);required={'schema_version','approved','approval_is_identity_authentication','platform_permission_verified','plan_sha256','plan_digest','executor_sha256','slice','source','target','pre_sha256','post_sha256'}
 if set(a)!=required or a.get('schema_version')!=AUTH_SCHEMA or a.get('approved') is not True or a.get('approval_is_identity_authentication') is not False or a.get('platform_permission_verified') is not True:raise Error('authorization fields')
 if a!={**a,'schema_version':AUTH_SCHEMA}:raise Error('authorization schema')
 checks={'plan_sha256':'sha256:'+fsha(Path(plan['_plan_path'])),'plan_digest':plan['plan_digest'],'executor_sha256':plan['executor_sha256'],'slice':plan['slice'],'source':plan['source'],'target':plan['target'],'pre_sha256':plan['pre_sha256'],'post_sha256':plan['post_sha256']}
 if any(a[k]!=v for k,v in checks.items()):raise Error('authorization binding')
 return a
def _after_replace():pass
def apply(plan_path,auth_path,receipt_path):
 pp=control(plan_path);rp=control(receipt_path,False)
 if rp.exists():return verify(pp,rp)
 plan=validate_plan(strict(pp));plan['_plan_path']=str(pp);authorization(auth_path,plan);plan.pop('_plan_path')
 source=Path(plan['source']);target=Path(plan['target']);sfd,sdata,_=open_regular(source);os.close(sfd);tfd,tdata,tstat=open_regular(target);os.close(tfd)
 if 'sha256:'+sha(tdata)!=plan['pre_sha256'] or 'sha256:'+sha(sdata)!=plan['post_sha256']:raise Error('apply drift')
 preimage=rp.with_suffix('.preimage');write_new(preimage,tdata,0o600)
 receipt={'schema_version':RECEIPT_SCHEMA,'state':'PREPARED','slice':plan['slice'],'plan_digest':plan['plan_digest'],'executor_sha256':plan['executor_sha256'],'target':str(target),'pre_sha256':plan['pre_sha256'],'post_sha256':plan['post_sha256'],'preimage':str(preimage),'preimage_sha256':'sha256:'+sha(tdata),'mutation_performed':False}
 replace_receipt(rp,receipt);receipt['state']='APPLYING';replace_receipt(rp,receipt)
 temp=target.with_name('.'+target.name+'.s2b.tmp');write_new(temp,sdata,plan['target_mode'])
 tfd,current,current_stat=open_regular(target);os.close(tfd)
 if 'sha256:'+sha(current)!=plan['pre_sha256'] or current_stat.st_ino!=tstat.st_ino:raise Error('target race')
 try:
  os.replace(temp,target);fd=os.open(target.parent,os.O_RDONLY);os.fsync(fd);os.close(fd);_after_replace()
  post_fd,post,_post_stat=open_regular(target);os.close(post_fd)
  if 'sha256:'+sha(post)!=plan['post_sha256']:raise Error('posthash')
  receipt.update(state='APPLIED',mutation_performed=True);replace_receipt(rp,receipt);return receipt
 except Exception:
  try:
   fd,now,_=open_regular(target);os.close(fd);pfd,pre,_=open_regular(preimage);os.close(pfd)
   if 'sha256:'+sha(now)==plan['post_sha256'] and 'sha256:'+sha(pre)==plan['pre_sha256']:
    restore=target.with_name('.'+target.name+'.s2b.restore.tmp');write_new(restore,pre,plan['target_mode']);os.replace(restore,target);receipt.update(state='COMPENSATED',mutation_performed=False);replace_receipt(rp,receipt)
   else:receipt.update(state='COMPENSATION_BLOCKED');replace_receipt(rp,receipt)
  finally:raise
def recover(plan_path,auth_path,receipt_path):
 pp=control(plan_path);p=validate_plan(strict(pp),allow_post=True);p['_plan_path']=str(pp);authorization(auth_path,p);p.pop('_plan_path');rp=control(receipt_path);r=strict(rp);target=Path(p['target']);fd,data,_=open_regular(target);os.close(fd);h='sha256:'+sha(data)
 if h==p['post_sha256']:r.update(state='APPLIED',mutation_performed=True)
 elif h==p['pre_sha256']:r.update(state='COMPENSATED',mutation_performed=False)
 else:r.update(state='COMPENSATION_BLOCKED')
 replace_receipt(rp,r);return r
def verify(plan_path,receipt_path):
 p=validate_plan(strict(control(plan_path)),allow_post=True);r=strict(control(receipt_path));fd,data,_=open_regular(Path(p['target']));os.close(fd);h='sha256:'+sha(data)
 if r.get('state')=='APPLIED' and h!=p['post_sha256']:raise Error('verify post')
 if r.get('state')=='COMPENSATED' and h!=p['pre_sha256']:raise Error('verify pre')
 if r.get('state') not in {'APPLIED','COMPENSATED','COMPENSATION_BLOCKED'}:raise Error('receipt state')
 return {'ok':True,'state':r['state'],'slice':p['slice'],'target_hash':h}
def main():
 p=argparse.ArgumentParser();s=p.add_subparsers(dest='cmd',required=True);x=s.add_parser('prepare');x.add_argument('--slice',required=True);x.add_argument('--output',type=Path,required=True);x=s.add_parser('inspect');x.add_argument('--plan',type=Path,required=True);x=s.add_parser('apply');x.add_argument('--plan',type=Path,required=True);x.add_argument('--authorization',type=Path,required=True);x.add_argument('--receipt',type=Path,required=True);x=s.add_parser('recover');x.add_argument('--plan',type=Path,required=True);x.add_argument('--authorization',type=Path,required=True);x.add_argument('--receipt',type=Path,required=True);x=s.add_parser('verify');x.add_argument('--plan',type=Path,required=True);x.add_argument('--receipt',type=Path,required=True);a=p.parse_args()
 try:
  if a.cmd=='prepare':plan=make_plan(a.slice);out=control(a.output,False);write_new(out,json.dumps(plan,indent=2,sort_keys=True).encode()+b'\n',0o600);result={'ok':True,'plan_digest':plan['plan_digest']}
  elif a.cmd=='inspect':result={'ok':True,'plan_digest':validate_plan(strict(control(a.plan)))['plan_digest'],'mutation_performed':False}
  elif a.cmd=='apply':result=apply(a.plan,a.authorization,a.receipt)
  elif a.cmd=='recover':result=recover(a.plan,a.authorization,a.receipt)
  else:result=verify(a.plan,a.receipt)
  print(json.dumps(result,sort_keys=True));return 0
 except Exception as e:print(json.dumps({'ok':False,'error':type(e).__name__},sort_keys=True));return 1
if __name__=='__main__':raise SystemExit(main())
