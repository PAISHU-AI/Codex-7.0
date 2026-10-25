#!/usr/bin/env python3
import argparse,importlib.util,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--scenarios',type=Path,required=True);p.add_argument('--cases',type=Path,required=True);a=p.parse_args();s=importlib.util.spec_from_file_location('scenarios',a.scenarios.resolve());m=importlib.util.module_from_spec(s);s.loader.exec_module(m);cases=json.loads(a.cases.read_text())['cases'];out=[]
 for c in cases:
  try:observed=bool(m.SCENARIOS[c['id']]())
  except Exception:observed=False
  out.append({'id':c['id'],'class':c['class'],'observed':observed,'status':'pass' if observed else 'fail'})
 passed=sum(x['status']=='pass' for x in out);result={'schema_version':'paishu-s2b-executor/r5-eval-result-v1','case_count':len(out),'passed':passed,'failed':len(out)-passed,'results':out};print(json.dumps(result,indent=2));return 0 if passed==len(out) else 1
if __name__=='__main__':raise SystemExit(main())
