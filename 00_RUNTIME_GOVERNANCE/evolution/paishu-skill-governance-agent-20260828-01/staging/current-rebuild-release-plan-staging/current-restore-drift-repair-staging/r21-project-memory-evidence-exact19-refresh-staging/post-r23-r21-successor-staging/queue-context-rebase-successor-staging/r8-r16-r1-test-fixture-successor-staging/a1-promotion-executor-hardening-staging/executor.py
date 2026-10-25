#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[11];AGENT=ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent';BINDINGS_PATH=HERE/'TARGET-BINDINGS.json';CONTRACT_PATH=HERE/'IMMUTABLE-CONTRACT.json'
R6=ROOT/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r6-sealed-catalog-exact2-reconstruction-candidate-staging/candidate';R16=ROOT/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r8-r16-r1-test-fixture-successor-staging/candidate/test_queue_e2e.py'
SOURCE_MAP={'scripts/task_queue.py':R6/'scripts/task_queue.py','scripts/exact_manifest_transaction.py':R6/'scripts/exact_manifest_transaction.py','contracts/schemas/queue-forward-binding-v1.schema.json':R6/'contracts/schemas/queue-forward-binding-v1.schema.json','contracts/schemas/exact14-manifest-plan-v2-forward.schema.json':R6/'contracts/schemas/exact14-manifest-plan-v2-forward.schema.json','contracts/schemas/exact14-manifest-authorization-v2-forward.schema.json':R6/'contracts/schemas/exact14-manifest-authorization-v2-forward.schema.json','tests/test_queue_e2e.py':R16,'tests/test_fresh_session_memory_settlement.py':R6/'tests/test_fresh_session_memory_settlement.py'}
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):return sha_bytes(p.read_bytes())
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def load(p):return json.loads(p.read_text())
def fsdir(p):fd=os.open(p,os.O_RDONLY);os.fsync(fd);os.close(fd)
def fault(name,selected):
 if selected==name:raise OSError('FAULT_'+name)
def preflight(bindings,sources,target_root):
 rows=[]
 for x in bindings:
  s=sources[x['target']];t=target_root/x['target'];ss=s.lstat()
  if s.is_symlink() or not stat.S_ISREG(ss.st_mode) or ss.st_nlink!=1 or stat.S_IMODE(ss.st_mode)!=x['mode'] or sha(s)!=x['post']:raise RuntimeError('SOURCE_DRIFT')
  exists=t.exists() or t.is_symlink();observed=sha(t) if exists and t.is_file() and not t.is_symlink() else 'absent'
  if observed!=x['pre']:raise RuntimeError('PRESTATE_DRIFT')
  if exists:
   ts=t.lstat()
   if t.is_symlink() or not stat.S_ISREG(ts.st_mode) or ts.st_nlink!=1 or stat.S_IMODE(ts.st_mode)!=x['mode']:raise RuntimeError('TARGET_RISK')
  if not t.parent.is_dir() or t.parent.is_symlink():raise RuntimeError('PARENT_RISK')
  rows.append({'order':x['order'],'observed':observed,'target':x['target']})
 return rows
def publish_replace(t,data,mode,prefix,fault_name=None):
 tmp=t.parent/(prefix+t.name);fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:
  v=memoryview(data)
  while v:n=os.write(fd,v);v=v[n:]
  fault('write',fault_name);os.fsync(fd);fault('file_fsync',fault_name)
 finally:os.close(fd)
 os.replace(tmp,t);fault('replace',fault_name);os.chmod(t,mode);fsdir(t.parent);fault('dir_fsync',fault_name)
def publish_create(t,data,mode,prefix,fault_name=None):
 tmp=t.parent/(prefix+t.name);fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:
  os.write(fd,data);fault('write',fault_name);os.fsync(fd);fault('file_fsync',fault_name)
 finally:os.close(fd)
 if t.exists() or t.is_symlink():raise RuntimeError('CREATE_RACE')
 os.link(tmp,t);os.chmod(t,mode);tmp.unlink();fsdir(t.parent);fault('dir_fsync',fault_name)
def receipt_body(state,terminal,count,durable,bindings,posts,error=None):return {'schema_version':'paishu-ceo-agent/r8-r16-r1-a1-receipt-v1','state':state,'terminal':terminal,'mutation_count':count,'durable':durable,'further_target_mutation_allowed':False,'bindings_digest':bindings,'poststates':posts,'error_class':error}
def publish_receipt(path,body,fault_name=None):
 body=dict(body);body['seal']=sha_bytes(canon(body));data=json.dumps(body,sort_keys=True,separators=(',',':')).encode()+b'\n';fault('receipt_write',fault_name);fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,data);os.fsync(fd);os.close(fd);fault('receipt_fsync',fault_name);fsdir(path.parent);observed=json.loads(path.read_text());fault('receipt_readback',fault_name)
 if observed!=body:raise RuntimeError('RECEIPT_READBACK')
 return body
def apply_transaction(bindings,sources,target_root,receipt_path,fault_name=None):
 preflight(bindings,sources,target_root);preimages={};touched=[];terminal=False
 try:
  for x in bindings:
   t=target_root/x['target'];data=sources[x['target']].read_bytes();fault('before_T'+str(x['order']),fault_name)
   if x['kind']=='replace':preimages[x['target']]=t.read_bytes();publish_replace(t,data,x['mode'],'.a1-',fault_name)
   else:publish_create(t,data,x['mode'],'.a1-',fault_name)
   touched.append(x);fault('verify_T'+str(x['order']),fault_name)
   st=t.lstat()
   if sha(t)!=x['post'] or stat.S_IMODE(st.st_mode)!=x['mode'] or st.st_nlink!=1 or t.is_symlink():raise RuntimeError('POSTVERIFY')
   if x.get('terminal'):terminal=True
 except Exception as exc:
  if terminal:return receipt_body('SETTLEMENT_REQUIRED',True,len(touched),False,load(BINDINGS_PATH)['bindings_digest'],[],type(exc).__name__)
  try:
   for x in reversed(touched):
    t=target_root/x['target']
    if sha(t)!=x['post']:raise RuntimeError('COMPENSATION_BLOCKED')
    if x['kind']=='create':t.unlink();fsdir(t.parent)
    else:publish_replace(t,preimages[x['target']],x['mode'],'.comp-')
   return receipt_body('COMPENSATED',False,len(touched),False,load(BINDINGS_PATH)['bindings_digest'],[],type(exc).__name__)
  except Exception:return receipt_body('COMPENSATION_BLOCKED',False,len(touched),False,load(BINDINGS_PATH)['bindings_digest'],[],'COMPENSATION_BLOCKED')
 posts=[{'order':x['order'],'sha256':sha(target_root/x['target']),'mode':x['mode']} for x in bindings];body=receipt_body('COMMITTED',True,7,True,load(BINDINGS_PATH)['bindings_digest'],posts)
 try:return publish_receipt(receipt_path,body,fault_name)
 except Exception as exc:return receipt_body('SETTLEMENT_REQUIRED',True,7,False,load(BINDINGS_PATH)['bindings_digest'],posts,type(exc).__name__)
def inspect():
 b=load(BINDINGS_PATH);return {'state':'INSPECTED','target_count':7,'rows':preflight(b['bindings'],SOURCE_MAP,AGENT),'all_prestates_match':True,'mutation_performed':False}
def validate_auth(path,receipt):
 a=load(path);expected={'schema_version','approved','platform_permission_verified','approval_text_path','approval_text_sha256','executor_sha256','contract_sha256','bindings_sha256','receipt_path','mutation_authority'}
 if set(a)!=expected or a['approved'] is not True or a['platform_permission_verified'] is not True or a['mutation_authority'] is not False:raise RuntimeError('AUTHORITY')
 if a['executor_sha256']!=sha(Path(__file__)) or a['contract_sha256']!=sha(CONTRACT_PATH) or a['bindings_sha256']!=sha(BINDINGS_PATH) or Path(a['receipt_path'])!=receipt:raise RuntimeError('AUTH_BINDING')
 ap=Path(a['approval_text_path']);st=ap.lstat()
 if ap.is_symlink() or not stat.S_ISREG(st.st_mode) or stat.S_IMODE(st.st_mode)!=0o600 or st.st_nlink!=1 or sha(ap)!=a['approval_text_sha256']:raise RuntimeError('APPROVAL')
 return a
def main():
 ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest='cmd',required=True);sub.add_parser('inspect');p=sub.add_parser('apply');p.add_argument('--authorization',required=True);p.add_argument('--receipt',required=True);a=ap.parse_args()
 if a.cmd=='inspect':print(json.dumps(inspect(),sort_keys=True));return 0
 receipt=Path(a.receipt).resolve(strict=False);validate_auth(Path(a.authorization).resolve(),receipt);result=apply_transaction(load(BINDINGS_PATH)['bindings'],SOURCE_MAP,AGENT,receipt);print(json.dumps(result,sort_keys=True));return 0 if result.get('state')=='COMMITTED' and result.get('durable') else 5
if __name__=='__main__':raise SystemExit(main())
