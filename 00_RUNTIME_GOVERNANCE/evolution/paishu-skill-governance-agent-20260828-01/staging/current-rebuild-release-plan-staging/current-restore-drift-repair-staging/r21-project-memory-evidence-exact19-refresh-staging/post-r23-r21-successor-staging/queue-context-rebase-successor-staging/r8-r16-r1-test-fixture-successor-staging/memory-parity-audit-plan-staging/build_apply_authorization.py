#!/usr/bin/env python3
import json,os,pathlib
here=pathlib.Path(__file__).resolve().parent
plan=json.loads((here/'A4-MIRROR-PLAN.json').read_text())
live=pathlib.Path(plan['roots']['live'])
targets=sorted(str((live/x['relative_path']).resolve(strict=False)) for x in plan['entries'] if x['operation']=='atomic-copy-no-delete')
assert len(targets)==88 and len(set(targets))==88
auth={'schema_version':'paishu-ceo-agent/durable-memory-reconciliation-authorization-v2','approved':True,'action_class':'A4','plan_id':plan['plan_id'],'plan_sha256':plan['plan_sha256'],'target_realpaths':targets}
path=here/'A4-EXACT88-APPLY-AUTHORIZATION.json'
fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,'w') as f: json.dump(auth,f,ensure_ascii=False,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
