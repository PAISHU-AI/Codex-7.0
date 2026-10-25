"""Validate an owned typed result before stock claim/complete; no asset writes."""
import runpy,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
d=runpy.run_path(str(R/'FRESH-NATIVE-DRIVER.py'));e=d['engine'];Q=d['QUEUE'];q=d['queue']()
p=Path(sys.argv[1]).resolve();assert p.parent==R
v=json.loads(p.read_text());tid=v['task_id'];assert q['tasks'][tid]['status']=='READY'
e.validate_result(v,tid,q['tasks'][tid],q)
c=e.claim_task(Q,tid,'sol-primary',180,q['revision'])
out=e.complete_task(Q,tid,p,c['revision'])
print(json.dumps({'task_id':tid,'revision':out['revision'],'status':out['tasks'][tid]['status'],'queue_sha256':e.sha256_path(Q)}))
