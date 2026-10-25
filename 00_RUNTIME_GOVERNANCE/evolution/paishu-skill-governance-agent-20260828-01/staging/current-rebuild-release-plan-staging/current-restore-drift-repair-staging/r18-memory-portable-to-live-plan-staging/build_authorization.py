#!/usr/bin/env python3
import json,os
from pathlib import Path
R=Path(__file__).resolve().parent;plan=json.loads((R/'A4-MIRROR-PLAN.json').read_text());live=Path(plan['roots']['live']);targets=sorted(str((live/x['relative_path']).resolve(strict=False)) for x in plan['entries'] if x['operation']=='atomic-copy-no-delete')
payload={'schema_version':'paishu-ceo-agent/durable-memory-reconciliation-authorization-v2','approved':True,'action_class':'A4','plan_id':plan['plan_id'],'plan_sha256':plan['plan_sha256'],'target_realpaths':targets}
p=R/'R18-A4-APPLY-AUTHORIZATION.json';fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600);os.write(fd,(json.dumps(payload,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode());os.fsync(fd);os.close(fd);os.chmod(p,0o600);print(len(targets))
