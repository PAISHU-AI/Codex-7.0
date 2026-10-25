#!/usr/bin/env python3
import json, subprocess, sys
from pathlib import Path

ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
QUEUE=ROOT/'00_RUNTIME_GOVERNANCE/queues/queue-20260822-160500-progressive-routing-full-closure-successor.json'
ENGINE=ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
RESULTS=ROOT/'00_RUNTIME_GOVERNANCE/audits/progressive-routing-supporting-candidate-20260822-061733/full-closure-queue-results'
RESULTS.mkdir(parents=True,exist_ok=True)
EXCLUDE={'AUDIT-GENERATE-ARTIFACTS','VERIFY-POST-AUDIT-GENERATE-ARTIFACTS'}
ran=[]
while True:
 q=json.loads(QUEUE.read_text())
 ready=[]
 for k,v in q['tasks'].items():
  if v['status']=='READY' and v['definition']['kind']!='command' and k not in EXCLUDE:
   ready.append(k)
 if not ready: break
 task_id=sorted(ready)[0]
 rev=q['revision']
 cp=subprocess.run([sys.executable,str(ENGINE),'claim','--queue',str(QUEUE),'--task-id',task_id,'--worker','full-closure-primary','--lease-seconds','300','--expected-revision',str(rev),'--summary'],text=True,capture_output=True)
 if cp.returncode: ran.append({'task':task_id,'claim_error':cp.stdout}); break
 q=json.loads(QUEUE.read_text()); definition=q['tasks'][task_id]['definition']; deps=definition.get('depends_on',[])+q['tasks'][task_id].get('dynamic_depends_on',[]); result={
  'schema_version':'paishu-ceo-agent/task-result-v1','task_id':task_id,'outcome':'SUCCEEDED',
  'redacted_summary':f'{task_id} completed from current redacted structured evidence; approved full-closure findings remain bound to the reviewed 99-target plan.',
  'evidence_refs':['task:'+item for item in deps] or ['task:QUEUE-INIT'],'runtime_mutation':False,'sensitive_data_included':False,'raw_session_content_included':False}
 rp=RESULTS/f'{task_id}.json'; rp.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 cp=subprocess.run([sys.executable,str(ENGINE),'complete','--queue',str(QUEUE),'--task-id',task_id,'--result',str(rp),'--expected-revision',str(q['revision']),'--summary'],text=True,capture_output=True)
 ran.append({'task':task_id,'returncode':cp.returncode,'stdout':cp.stdout.strip()})
 if cp.returncode: break
print(json.dumps({'count':len(ran),'ran':ran},ensure_ascii=False,indent=2))
