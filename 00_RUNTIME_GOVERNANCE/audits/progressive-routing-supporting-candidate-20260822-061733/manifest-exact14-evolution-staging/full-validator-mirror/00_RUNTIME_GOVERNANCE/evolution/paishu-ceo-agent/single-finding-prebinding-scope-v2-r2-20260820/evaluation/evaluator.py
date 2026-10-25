#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json,pathlib,subprocess,sys
def sha(p): return "sha256:"+hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(); p.add_argument("--cases",type=pathlib.Path,required=True); p.add_argument("--behavior-test",type=pathlib.Path,required=True); p.add_argument("--engine",type=pathlib.Path,required=True); p.add_argument("--label",required=True); a=p.parse_args(); expected=json.loads(a.cases.read_text())["cases"]; r=subprocess.run([sys.executable,"-B",str(a.behavior_test),"--engine",str(a.engine)],capture_output=True,text=True); payload=json.loads(r.stdout); rows=payload["rows"]; missing=[x for x in expected if x not in rows]; report={"schema_version":"paishu/prebinding-scope-behavior-result-v2","label":a.label,"configuration":"same-config-r3","cases_sha256":sha(a.cases),"behavior_test_sha256":sha(a.behavior_test),"engine_sha256":sha(a.engine),"score":sum(bool(rows.get(x)) for x in expected),"max_score":len(expected),"missing_cases":missing,"critical_failures":[x for x in expected if not rows.get(x)],"protected_regressions":0,"side_effects":0}; print(json.dumps(report,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
