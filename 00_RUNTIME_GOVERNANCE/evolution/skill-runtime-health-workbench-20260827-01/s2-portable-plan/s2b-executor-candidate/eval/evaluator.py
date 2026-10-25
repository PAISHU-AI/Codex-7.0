#!/usr/bin/env python3
import argparse,importlib.util,json,unittest
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--tests',type=Path,required=True);p.add_argument('--cases',type=Path,required=True);a=p.parse_args();s=importlib.util.spec_from_file_location('executor_tests',a.tests.resolve());m=importlib.util.module_from_spec(s);s.loader.exec_module(m);suite=unittest.defaultTestLoader.loadTestsFromModule(m);r=unittest.TestResult();suite.run(r);cases=json.loads(a.cases.read_text())['cases'];ok=r.wasSuccessful();out={'schema_version':'paishu-s2b-executor/eval-result-v1','unit_tests':r.testsRun,'errors':len(r.errors),'failures':len(r.failures),'case_count':len(cases),'passed':len(cases) if ok else 0,'failed':0 if ok else len(cases),'results':[{'id':x['id'],'class':x['class'],'status':'pass' if ok else 'fail'} for x in cases]};print(json.dumps(out,indent=2));return 0 if ok else 1
if __name__=='__main__':raise SystemExit(main())
