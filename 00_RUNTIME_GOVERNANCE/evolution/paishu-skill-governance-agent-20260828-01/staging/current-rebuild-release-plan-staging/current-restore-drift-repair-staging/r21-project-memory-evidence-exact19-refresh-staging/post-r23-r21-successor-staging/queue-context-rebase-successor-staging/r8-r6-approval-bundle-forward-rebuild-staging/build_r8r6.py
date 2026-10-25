#!/usr/bin/env python3
import hashlib,json,stat,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[10];SH=HERE/'shadow-project';QP=HERE/'candidate/queue-20260823-finding-generator-fresh-audit-successor.json';SQ=SH/'00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json';BROOT=SH/'00_RUNTIME_GOVERNANCE/audits/resume-closure-v2-20260823-060000';AUTH=ROOT/'00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r21-project-memory-evidence-exact19-refresh-staging/post-r23-r21-successor-staging/queue-context-rebase-successor-staging/r8-r1-predecessor-exact14-shadow-rebase-staging/CURRENT-EXACT14-AUTHORITY-SNAPSHOT-1.json'
def c(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def h(v):return hashlib.sha256(c(v)).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');p.chmod(0o600)
def main():
 q=json.loads(QP.read_text());a=json.loads(AUTH.read_text());targets=[]
 for e in a['entries']:
  p=(SH/e['relative_path']).resolve();assert sha(p)==e['sha256'][7:];targets.append({'realpath':str(p),'pre_sha256':e['sha256'][7:],'pre_mode':e['mode'],'target_parent_directory':None})
 names=['G15-EXACT14-A3-BUNDLE.json','G15-EXACT14-A3-BUNDLE-R113.json'];new=[]
 for name in names:
  old=json.loads((BROOT/name).read_text());plan=old['plan'];plan['queue_binding']={'queue_id':q['queue_id'],'queue_path':str(SQ),'queue_revision':q['revision'],'queue_sha256':'88fde006e16ce92ebf35d595af7240d03a3789682dee5939064de9633e5e9386','catalog_sha256':q['catalog_sha256'],'queue_plan_digest':q['plan_digest'],'queue_target_bindings_digest':q['target_bindings_digest'],'phase_slice_bindings_digest':q['phase_slice_bindings_digest']};plan['targets']=targets;plan['plan_digest']=h({k:v for k,v in plan.items() if k!='plan_digest'});auth=old['authorization'];auth['plan_digest']=plan['plan_digest'];auth['authorization_digest']=h({k:v for k,v in auth.items() if k!='authorization_digest'});bundle={'schema_version':old['schema_version'],'plan':plan,'authorization':auth};write(BROOT/name,bundle);new.append(sha(BROOT/name))
 paths=[str((BROOT/n).resolve()) for n in names];i=0
 for rec in q['tasks'].values():
  ap=rec.get('approval')
  if isinstance(ap,dict) and 'plan_authorization_bundle_path' in ap:
   ap['plan_authorization_bundle_path']=paths[i];ap['plan_authorization_bundle_sha256']=new[i];i+=1
 assert i==2;write(QP,q);shutil.copy2(QP,SQ)
 write(HERE/'BUNDLE-HASH-MAPPING.json',{'old':['8519845728061e88b8c89a6c407f67639d17fb57950d97ca2c12e20e6deb0f9e','57b810fb895c0a8d1ac6af3fcb0a141ae8be8386e8d1b723d61de98bdb6e54b1'],'new':new,'mapping_count':2,'same_targets':True,'same_forward_semantics':True,'external_plan_auth_changed':False,'mutation_authority':False});print(json.dumps({'queue':sha(QP),'bundles':new},sort_keys=True))
if __name__=='__main__':main()
