#!/usr/bin/env python3
import importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];cases=json.loads((R/'eval/cases.json').read_text())['cases'];s=importlib.util.spec_from_file_location('sc',R/'tests/scenarios.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);out=[]
for c in cases:
 try:o=bool(m.SCENARIOS[c['id']]());st='pass' if o else 'fail'
 except Exception as e:o=type(e).__name__;st='fail'
 out.append({**c,'observed':o,'status':st})
p={'schema_version':'paishu-skill-health/s3-live-exact10-eval-v1','total':len(out),'passed':sum(x['status']=='pass' for x in out),'counts':{k:sum(x['status']=='pass' and x['class']==k for x in out) for k in ('positive','negative','adversarial')},'results':out};print(json.dumps(p,indent=2,sort_keys=True));sys.exit(0 if p['passed']==p['total'] else 1)
