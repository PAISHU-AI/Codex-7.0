#!/usr/bin/env python3
from __future__ import annotations
import importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
cases=json.loads((ROOT/'eval/cases.json').read_text())['cases']
spec=importlib.util.spec_from_file_location('s2c_scenarios',ROOT/'tests/scenarios.py');m=importlib.util.module_from_spec(spec);assert spec.loader;spec.loader.exec_module(m)
results=[]
for case in cases:
    try: observed=bool(m.SCENARIOS[case['id']]());status='pass' if observed else 'fail'
    except Exception as exc: observed=type(exc).__name__;status='fail'
    results.append({**case,'observed':observed,'status':status})
payload={'schema_version':'paishu-skill-health/s2c-runtime-manifest-eval-v1','total':len(results),'passed':sum(x['status']=='pass' for x in results),'counts':{c:sum(x['status']=='pass' and x['class']==c for x in results) for c in ('positive','negative','adversarial')},'results':results}
print(json.dumps(payload,indent=2,sort_keys=True));sys.exit(0 if payload['passed']==payload['total'] else 1)
