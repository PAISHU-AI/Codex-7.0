"""Primary-owned concurrent readonly native commands; claims serialized, leases native."""
import runpy,subprocess,json,threading,concurrent.futures,os
n=runpy.run_path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-closure-20261001/NATIVE-DRIVER.py');e=n['engine'];r=n['REPORT'];r.mkdir(exist_ok=True)
claim_lock=threading.Lock();local=threading.local();original_claim=e.claim_task;original_run=subprocess.run
manifest=n['PROJECT']/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json'
raw=e.sha256_file(manifest)
os.environ['PAISHU_PACKAGE_SOURCE_MANIFEST']=str(manifest);os.environ['PAISHU_PACKAGE_SOURCE_SHA256']=raw
(r/'AUDIT-PRODUCTION-SOURCE-CALLER-BINDING.json').write_text(json.dumps({'source_manifest_path':str(manifest),'raw_source_manifest_sha256':raw,'provenance':'actual current frozen raw Source file; no ZIP projection hash substituted','caller_no_source_writes':True},indent=2)+'\n')
def claim(*a,**k):
 out=original_claim(*a,**k)
 if getattr(local,'held',False):local.held=False;claim_lock.release()
 return out
def record(*a,**k):
 argv=a[0] if a else k.get('args')
 if argv==['node',str(n['PROJECT']/'portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs')]:
  import runpy
  scope=runpy.run_path(str(n['REPORT']/'MEMORY-CANONICAL-CHILD-ENV.py'))
  k['env']=scope['child_environment'](argv,k.get('env',os.environ))
 done=original_run(*a,**k)
 if argv==getattr(local,'argv',None):
  for stream in ['stdout','stderr']:
   value=getattr(done,stream)
   if isinstance(value,bytes):(r/(local.task+'.'+stream+'.txt')).write_bytes(value)
 return done
e.claim_task=claim;subprocess.run=record
import sys
prefix=sys.argv[1] if len(sys.argv)>1 else 'AUDIT-'
q=n['queue']();tasks=[k for k,v in q['tasks'].items() if v['status']=='READY' and k.startswith(prefix) and v['definition']['kind']=='command']
def execute(task):
 claim_lock.acquire();local.held=True;local.task=task
 try:
  q=n['queue']();local.argv=e.handler_argv(q,task,n['QUEUE']);out=e.execute_task(n['QUEUE'],task,q['revision']);rec=out['tasks'][task]
  (r/(task+'.json')).write_text(json.dumps({'revision':out['revision'],'task_id':task,'status':rec['status'],'result':rec['result'],'command_evidence':rec.get('command_evidence')},indent=2)+'\n')
  print(json.dumps({'task_id':task,'revision':out['revision'],'status':rec['status'],'exit_code':(rec.get('command_evidence') or {}).get('exit_code')}),flush=True)
  if rec['status']=='FAILED':raise RuntimeError('true native failure '+task)
 finally:
  if getattr(local,'held',False):local.held=False;claim_lock.release()
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 futures=[pool.submit(execute,t) for t in tasks]
 for f in concurrent.futures.as_completed(futures):f.result()
print('readonly native command batch completed; Source and Current unchanged',flush=True)
