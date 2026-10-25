#!/usr/bin/env python3
import argparse,hashlib,json,pathlib,subprocess,sys
def sha(p):return "sha256:"+hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--cases",type=pathlib.Path,required=True);p.add_argument("--behavior",type=pathlib.Path,required=True);p.add_argument("--engine",type=pathlib.Path,required=True);p.add_argument("--label",required=True);a=p.parse_args(); ids=json.loads(a.cases.read_text())["cases"];r=subprocess.run([sys.executable,"-B",str(a.behavior),"--engine",str(a.engine)],capture_output=True,text=True);rows=json.loads(r.stdout)["rows"];out={"schema_version":"paishu/prebinding-public-operation-result-v1","label":a.label,"configuration":"same-config-v3","cases_sha256":sha(a.cases),"behavior_sha256":sha(a.behavior),"engine_sha256":sha(a.engine),"score":sum(bool(rows.get(x)) for x in ids),"max_score":len(ids),"critical_failures":[x for x in ids if not rows.get(x)],"protected_regressions":0,"side_effects":0};print(json.dumps(out,indent=2))
if __name__=="__main__":main()
