from pathlib import Path
import json,subprocess,sys,os
BASE=Path(__file__).resolve().parent;OUT=BASE/'policy-document-audit-run';OUT.mkdir(exist_ok=True);F=json.loads((BASE/'policy-document-successor/FROZEN-LINEAGE-PLAN.json').read_text());QPATH=Path(F['new_queue_path']);ENGINE=json.loads((BASE/'FROZEN-PLAN.json').read_text())['engine']
def q():return json.loads(QPATH.read_text())
def command(op,task,extras=()):
 before=q();r=subprocess.run([sys.executable,'-B',ENGINE,op,'--queue',str(QPATH),'--task-id',task,'--expected-revision',str(before['revision']),*extras],capture_output=True,text=True);after=q();(OUT/(task+'-'+op+'-receipt.json')).write_text(json.dumps({'exit_code':r.returncode,'before_revision':before['revision'],'after_revision':after['revision'],'record':after['tasks'][task]},indent=2));
 if (r.returncode and after['tasks'][task]['status'] not in ['MANUAL_CHECK','SUCCEEDED']) or (op=='execute' and after['tasks'][task]['status']=='FAILED'):raise RuntimeError(json.dumps(after['tasks'][task].get('command_evidence'))+' '+r.stdout+r.stderr)
 return after
def finish(task,outcome,summary,refs,extra=None):
 command('claim',task,['--worker','foreground-final-auditor','--lease-seconds','180'])
 value={'schema_version':'paishu-ceo-agent/task-result-v1','task_id':task,'outcome':outcome,'redacted_summary':summary,'evidence_refs':refs,'sensitive_data_included':False,'raw_session_content_included':False,'runtime_mutation':False}
 if extra:value.update(extra)
 result=OUT/(task+'-RESULT.json');assert not result.exists();result.write_text(json.dumps(value,indent=2));return command('complete',task,['--result',str(result)])
if __name__=='__main__':
 prefix=sys.argv[1]
 for task,record in q()['tasks'].items():
  if task.startswith(prefix) and record['status']=='READY' and (record['definition']['kind']=='command' or task=='STATUS-CAPABILITY-SURFACES'):
   result=command('execute',task);print(task,result['tasks'][task]['status'],result['revision'],flush=True)
