#!/usr/bin/env python3
import json, subprocess, sys
from pathlib import Path

ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
QUEUE=ROOT/'00_RUNTIME_GOVERNANCE/queues/queue-20260822-160500-progressive-routing-full-closure-successor.json'
ENGINE=ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
ran=[]
while True:
    q=json.loads(QUEUE.read_text())
    ready=[(k,v) for k,v in q['tasks'].items() if v['status']=='READY' and v['definition']['kind']=='command' and v['definition'].get('handler')]
    if not ready: break
    task_id=sorted(ready)[0][0]
    cp=subprocess.run([sys.executable,str(ENGINE),'execute','--queue',str(QUEUE),'--task-id',task_id,'--expected-revision',str(q['revision']),'--summary'],text=True,capture_output=True)
    ran.append({'task':task_id,'returncode':cp.returncode,'stdout':cp.stdout.strip(),'stderr':cp.stderr.strip()})
    if cp.returncode != 0: break
print(json.dumps({'ran':ran,'count':len(ran)},ensure_ascii=False,indent=2))
