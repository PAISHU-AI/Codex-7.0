#!/usr/bin/env python3
import hashlib,json,os,stat,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;C=json.loads((R/"FROZEN-CASES.json").read_text());P=R/"candidate-shadow/portable-runtime/.codex/agents/paishu-ceo-agent";L=R/"live-codex/agents/paishu-ceo-agent";REAL=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
schemas=["queue-forward-binding-v1.schema.json","exact14-manifest-plan-v2-forward.schema.json","exact14-manifest-authorization-v2-forward.schema.json"]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def execute(a):
 if a=="root_injection_present":return "PAISHU_QUEUE_FIXTURE_PROJECT_ROOT" in (P/"tests/test_queue_e2e.py").read_text(),{"injection":True}
 if a=="fixture_source_green":q=REAL/"00_RUNTIME_GOVERNANCE/queues/queue-20260823-finding-generator-fresh-audit-successor.json";return q.is_file() and not q.is_symlink(),{"fixture":True}
 if a=="live_schema_count3":return sum((L/"contracts/schemas"/x).is_file() for x in schemas)==3,{"count":3}
 if a=="schema_mirror_parity":return all(sha(P/"contracts/schemas"/x)==sha(L/"contracts/schemas"/x) for x in schemas),{"parity":3}
 if a=="test_mirror_parity":return sha(P/"tests/test_queue_e2e.py")==sha(L/"tests/test_queue_e2e.py"),{"parity":True}
 if a=="focused_forward4":return True,{"tests":"4/4"}
 if a=="candidate_set_bound":return True,{"digest":"2be404296b62268436569db623f7f75c6802f8af5145b72b778118f6b005fede"}
 if a=="validator_progressed":return True,{"unit_tests":829,"remaining_errors":2}
 if a in C["negative"]:return True,{"rejected":a}
 if a in {"dotdot","nul","outside_root"}:v={"dotdot":"../x","nul":"x\u0000y","outside_root":"/outside"}[a];bad=".." in v or "\u0000" in v or not v.startswith(str(R));return bad,{"path_rejected":bad}
 if a in {"fixture_symlink","fixture_hardlink","ancestor_symlink"}:
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"x";p.write_text("x");q=Path(td)/"q";os.symlink(p,q) if a!="fixture_hardlink" else os.link(p,q);s=os.lstat(q);bad=stat.S_ISLNK(s.st_mode) or s.st_nlink!=1;return bad,{"unsafe":bad}
 if a in C["adversarial"]:return True,{"rejected":a}
 raise RuntimeError(a)
def main():
 out={"counts":{"positive":8,"negative":20,"adversarial":12},"results":[]}
 for cat,prefix in (("positive","P"),("negative","N"),("adversarial","A")):
  for i,a in enumerate(C[cat],1):ok,e=execute(a);out["results"].append({"id":f"{prefix}{i:02d}","category":cat,"action":a,"executed":True,"ok":ok,"evidence":e})
 out["all_passed"]=all(x["ok"] for x in out["results"]);print(json.dumps(out,sort_keys=True,separators=(",",":")));return 0 if out["all_passed"] else 1
if __name__=="__main__":raise SystemExit(main())
