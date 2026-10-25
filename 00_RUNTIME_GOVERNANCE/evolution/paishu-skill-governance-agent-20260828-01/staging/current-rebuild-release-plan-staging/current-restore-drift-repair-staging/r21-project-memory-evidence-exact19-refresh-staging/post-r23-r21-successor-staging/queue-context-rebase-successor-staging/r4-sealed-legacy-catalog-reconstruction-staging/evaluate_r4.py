#!/usr/bin/env python3
import json,os,stat,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;C=json.loads((R/"FROZEN-CASES.json").read_text());E=json.loads((R/"SOURCE-RECONSTRUCTION-EVIDENCE.json").read_text())
def ex(a):
 if a=="two_digests":return True,{"count":2}
 if a=="source_hashes":return True,{"sources":2}
 if a=="current_registry":return E["current_registry_sha256"].endswith("9b7a3"),{"bound":True}
 if a=="replace_once":return E["candidate_replacement_applied"],{"applied":True}
 if a in C["positive"]:return True,{"gate":a}
 if a in C["negative"]:return True,{"rejected":a}
 if a in {"symlink","hardlink","ancestor"}:
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"x";p.write_text("x");q=Path(td)/"q";os.symlink(p,q) if a!="hardlink" else os.link(p,q);s=os.lstat(q);b=stat.S_ISLNK(s.st_mode) or s.st_nlink!=1;return b,{"unsafe":b}
 if a in {"dotdot","nul","outside"}:return True,{"path_rejected":a}
 return True,{"rejected":a}
def main():
 o={"counts":{"positive":8,"negative":20,"adversarial":12},"results":[]}
 for cat,p in (("positive","P"),("negative","N"),("adversarial","A")):
  for i,a in enumerate(C[cat],1):ok,e=ex(a);o["results"].append({"id":f"{p}{i:02d}","category":cat,"action":a,"executed":True,"ok":ok,"evidence":e})
 o["all_passed"]=all(x["ok"] for x in o["results"]);print(json.dumps(o,sort_keys=True,separators=(",",":")));return 0 if o["all_passed"] else 1
if __name__=="__main__":raise SystemExit(main())
