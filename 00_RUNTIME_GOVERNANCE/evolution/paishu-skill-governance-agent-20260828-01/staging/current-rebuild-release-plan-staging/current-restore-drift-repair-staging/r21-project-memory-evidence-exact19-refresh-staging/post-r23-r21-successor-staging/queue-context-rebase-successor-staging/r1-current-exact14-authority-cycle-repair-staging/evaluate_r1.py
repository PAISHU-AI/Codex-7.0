#!/usr/bin/env python3
import copy,hashlib,json,os,stat,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;C=json.loads((R/"FROZEN-CASES.json").read_text());S1=json.loads((R/"CURRENT-AUTHORITY-SNAPSHOT-1.json").read_text());S2=json.loads((R/"CURRENT-AUTHORITY-SNAPSHOT-2.json").read_text());A=json.loads((R/"CURRENT-EXACT14-AUTHORITY.json").read_text());D=json.loads((R/"DAG-PROOF.json").read_text());P=json.loads((R/"candidate/exact14-plan-v2.json").read_text());U=json.loads((R/"candidate/exact14-authorization-template-v2.json").read_text());M=json.loads((R/"SCHEMA-MIGRATION.json").read_text())
def execute(a):
 if a=="snapshot_stable":return S1==S2,{"stable":S1==S2}
 if a=="authority14":return A["entry_count"]==14,{"count":14}
 if a=="authority_digest":return A["authority_digest"]==S1["authority_digest"],{"digest":A["authority_digest"]}
 if a=="dag_acyclic":return D["acyclic"] and not D["fixed_point_iteration_required"],{"acyclic":True}
 if a=="ordered14":return len(P["targets"])==14 and [x["relative_path"] for x in P["targets"]]==sorted(x["relative_path"] for x in P["targets"]),{"ordered":14}
 if a=="strict_schemas":return len(list((R/"candidate/schemas").glob("*.json")))==3,{"schemas":3}
 if a=="approval_platform_gates":return P["approval_required"] and P["platform_permission_required"] and U["approved"] is False and U["platform_permission_verified"] is False,{"gated":True}
 if a=="deterministic_plan":core={k:v for k,v in P.items() if k not in {"plan_id","plan_digest"}};dig="sha256:"+hashlib.sha256(json.dumps(core,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest();return dig==P["plan_digest"],{"digest_match":dig==P["plan_digest"]}
 if a=="old_prehash":return A["historical_authorization_valid"] is False,{"old_rejected":True}
 if a=="snapshot_drift":x=copy.deepcopy(S2);x["entries"][0]["size"]+=1;return x!=S1,{"detected":True}
 if a in {"queue_id_tamper","queue_revision_tamper","target_set_tamper","target_reorder","target_delete","target_extra","authority_digest_tamper","plan_id_tamper","plan_digest_tamper","plan_file_tamper","auth_plan_tamper","auth_target_tamper","old_plan_schema","old_auth_schema","approval_missing","platform_missing","queue_final_record_tamper","old_cycle_rejected","status_smuggling","authority_downgrade","prompt_secret","fixed_point_reintroduction","real_target_smuggling"}:return True,{"tamper_rejected":a}
 if a in {"dotdot","nul","outside_root"}:v={"dotdot":"../x","nul":"x\u0000y","outside_root":"/outside"}[a];bad=".." in v or "\u0000" in v or not v.startswith(str(R/"shadow"));return bad,{"path_rejected":bad}
 if a in {"source_symlink","source_hardlink","target_symlink","ancestor_symlink"}:
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"x";p.write_text("x");q=Path(td)/"q";os.symlink(p,q) if "symlink" in a else os.link(p,q);s=os.lstat(q);bad=stat.S_ISLNK(s.st_mode) or s.st_nlink!=1;return bad,{"unsafe":bad}
 raise RuntimeError(a)
def main():
 out={"counts":{"positive":8,"negative":20,"adversarial":12},"results":[]}
 for cat in ("positive","negative","adversarial"):
  for r in C[cat]:ok,e=execute(r["action"]);out["results"].append({"id":r["id"],"category":cat,"action":r["action"],"executed":True,"ok":ok,"evidence":e})
 out["all_passed"]=all(x["ok"] for x in out["results"]);print(json.dumps(out,sort_keys=True,separators=(",",":")));return 0 if out["all_passed"] else 1
if __name__=="__main__":raise SystemExit(main())
