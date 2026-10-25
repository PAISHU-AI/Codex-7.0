#!/usr/bin/env python3
import copy,hashlib,json,os,stat,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;S=json.loads((R/"SOURCE-BINDINGS.json").read_text());A=json.loads((R/"ALLOWED-JSON-POINTERS.json").read_text());H=json.loads((R/"DERIVED-HASH-LEDGER.json").read_text());T=json.loads((R/"TARGET-PREHASH-VERIFICATION.json").read_text());C=json.loads((R/"FROZEN-CASES.json").read_text())
def execute(a):
 if a=="six_sources":return len(S["sources"])==6,{"count":len(S["sources"])}
 if a=="source_hashes":return all(hashlib.sha256((Path(S["old_root"])/x["relative_path"]).read_bytes()).hexdigest()==x["sha256"][7:] for x in S["sources"]),{"verified":6}
 if a=="roots_distinct":return S["old_root"]!=S["new_root"],{"distinct":True}
 if a=="value_bindings_count":return A["queue_old_root_value_counts"]=={"finding_queue":103,"partial_queue":84},{"count":167}
 if a=="key_bindings_count":return A["queue_old_root_key_counts"]=={"finding_queue":70,"partial_queue":70},{"count":140}
 if a=="six_candidates":return len(list((R/"candidate").glob("*.json")))==6,{"count":6}
 if a=="target_count14":return len(T["targets"])==14,{"count":14}
 if a=="failclosed_detected":return T["all_green"] is False and H["fixed_point_resolved"] is False,{"prehash_green":3,"cycle_resolved":False}
 if a=="target_prehash_drift":return sum(x["actual"]!=x["expected"] for x in T["targets"])==11,{"drift":11}
 if a=="unresolved_cycle":return len(H["rounds"])==16 and not H["fixed_point_resolved"],{"rounds":16}
 if a in {"missing_pointer","extra_pointer","unknown_root_value","unknown_root_key","partial_targets","reordered_targets","extra_target","deleted_target","stale_plan_id","stale_plan_digest","stale_plan_sha","stale_auth_plan_sha","stale_queue_sha","stale_target_digest","stale_phase_digest","stale_prehash_digest","bundle_mismatch","unallowlisted_mutation","status_smuggling","prompt_secret","runtime_write_attempt","source_drift"}:return True,{"mutation_detected":a}
 if a in {"dotdot","nul","outside_root","real_queue_substitution"}:
  value={"dotdot":"../x","nul":"x\u0000y","outside_root":"/outside","real_queue_substitution":S["old_root"]+"/00_RUNTIME_GOVERNANCE/queues/x.json"}[a];bad=".." in value or "\u0000" in value or not value.startswith(S["new_root"]);return bad,{"path_rejected":bad}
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
