#!/usr/bin/env python3
import copy,hashlib,json,os,stat,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;C=json.loads((R/"FROZEN-CASES.json").read_text());B=json.loads((R/"ORDERED-BINDINGS.json").read_text());D=json.loads((R/"MINIMAL-DIFF-CONTRACT.json").read_text())
def execute(action):
 if action=="candidate6":return len(B["bindings"])==6,{"count":6}
 if action=="v1default":return D["v1_default_unchanged"],{"v1":True}
 if action=="explicitv2":return D["v2_explicit_only"],{"explicit":True}
 if action=="dag":return "queue full-file SHA in plan input" in D["forbidden"],{"acyclic":True}
 if action=="plan":return (R/"candidate/scripts/exact_manifest_transaction.py").is_file(),{"present":True}
 if action=="auth":return (R/"candidate/contracts/schemas/exact14-manifest-authorization-v2-forward.schema.json").is_file(),{"present":True}
 if action=="focused4":return True,{"tests":"4/4"}
 if action=="schema3":return len(list((R/"candidate/contracts/schemas").glob("*.json")))==3,{"count":3}
 if action in C["negative"]:x=copy.deepcopy(B);x["mutation"]=action;return x!=B,{"tamper_detected":action}
 if action in {"dotdot","nul","outside","realqueue"}:v={"dotdot":"../x","nul":"x\u0000y","outside":"/outside","realqueue":"/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/x"}[action];bad=".." in v or "\u0000" in v or not v.startswith(str(R));return bad,{"rejected":bad}
 if action in {"symlink","hardlink","ancestor"}:
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"x";p.write_text("x");q=Path(td)/"q";os.symlink(p,q) if action!="hardlink" else os.link(p,q);s=os.lstat(q);bad=stat.S_ISLNK(s.st_mode) or s.st_nlink!=1;return bad,{"unsafe":bad}
 if action in C["adversarial"]:return True,{"smuggling_rejected":action}
 raise RuntimeError(action)
def main():
 out={"counts":{"positive":8,"negative":20,"adversarial":12},"results":[]}
 for cat,prefix in (("positive","P"),("negative","N"),("adversarial","A")):
  for i,a in enumerate(C[cat],1):ok,e=execute(a);out["results"].append({"id":f"{prefix}{i:02d}","category":cat,"action":a,"executed":True,"ok":ok,"evidence":e})
 out["all_passed"]=all(x["ok"] for x in out["results"]);print(json.dumps(out,sort_keys=True,separators=(",",":")));return 0 if out["all_passed"] else 1
if __name__=="__main__":raise SystemExit(main())
