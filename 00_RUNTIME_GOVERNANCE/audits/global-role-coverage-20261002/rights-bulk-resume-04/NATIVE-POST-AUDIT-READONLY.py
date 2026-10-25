"""Sequential mandatory stock VERIFY-POST-AUDIT commands; exact outer stream capture."""
import runpy,subprocess,json,hashlib,os
from pathlib import Path
R=Path(__file__).resolve().parent;n=runpy.run_path(str(R/'FRESH-NATIVE-DRIVER.py'));e=n['engine'];Q=n['QUEUE'];original_run=subprocess.run
memory=n['PROJECT']/'00_RUNTIME_GOVERNANCE/audits/residual-closure-20261001/MEMORY-CANONICAL-CHILD-ENV.py'
assert hashlib.sha256(memory.read_bytes()).hexdigest()=='a77af5b7b234a05b4f0b8b0c30dbee9ce8cb383e1a62dab967e55025b5c315f5'
scope=runpy.run_path(str(memory));outer=None;task=None
def capture(*a,**k):
 argv=a[0] if a else k.get('args')
 k['env']=scope['child_environment'](argv,k.get('env',os.environ))
 result=original_run(*a,**k)
 if argv==outer:
  for name in ['stdout','stderr']:
   b=getattr(result,name)
   if isinstance(b,bytes):
    p=R/(task+'.'+name+'.txt')
    with p.open('xb') as f:f.write(b)
    p.chmod(0o600)
 return result
subprocess.run=capture
q=n['queue']();tasks=[k for k,v in q['tasks'].items() if v['status']=='READY' and k.startswith('VERIFY-POST-AUDIT-') and v['definition']['kind']=='command']
for task in tasks:
 q=n['queue']();outer=e.handler_argv(q,task,Q);out=e.execute_task(Q,task,q['revision']);rec=out['tasks'][task]
 receipt={'task_id':task,'actual_revision':out['revision'],'status':rec['status'],'result':rec['result'],'command_evidence':rec.get('command_evidence')}
 p=R/(task+'.ACTUAL.json')
 with p.open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
 p.chmod(0o600)
 print(json.dumps({'task_id':task,'status':rec['status'],'revision':out['revision'],'exit_code':(rec.get('command_evidence') or {}).get('exit_code')}),flush=True)
 if rec['status']=='FAILED':raise RuntimeError('actual native failure: '+task)
