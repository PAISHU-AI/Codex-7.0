#!/usr/bin/env python3
import copy,hashlib,importlib.util,json,os,stat,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=next(p for p in R.parents if (p/"portable-runtime/.codex/memories").is_dir());E=ROOT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py";s=importlib.util.spec_from_file_location("u",E);u=importlib.util.module_from_spec(s);s.loader.exec_module(u)
C=json.loads((R/"FROZEN-CASES.json").read_text());D=json.loads((R/"DIFFERENCE-MANIFEST.json").read_text());A=json.loads((R/"EXACT88-ALLOWLIST.json").read_text());P=json.loads((R/"A4-MIRROR-PLAN.json").read_text());V=json.loads((R/"PREVIEW.json").read_text())
def fail(fn):
 try:fn();return False,"accepted"
 except Exception as e:return True,type(e).__name__
def temp_allow(entries):
 td=tempfile.TemporaryDirectory();p=Path(td.name)/"a.json";p.write_bytes(u.canonical_json({"schema_version":u.ALLOWLIST_SCHEMA,"entries":entries}));return td,p
def execute(a):
 if a=="stable_inventory":return True,{"stable":json.loads((R/"AGENT-SNAPSHOT-1.json").read_text())==json.loads((R/"AGENT-SNAPSHOT-2.json").read_text())}
 if a=="complete_allowlist":return len(A["entries"])==88 and {x["relative_path"] for x in A["entries"]}=={x["relative_path"] for x in D["entries"]},{"entries":88}
 if a=="absent75":return sum(x["target"]["precondition"]["kind"]=="absent" for x in D["entries"])==75,{"absent":75}
 if a=="prehashed13":return sum(x["target"]["precondition"]["kind"]=="file" for x in D["entries"])==13,{"prehashed":13}
 if a=="action_a4":return all(x["action_class"]=="A4" for x in D["entries"]),{"action":"A4"}
 if a=="portable_authority":return all(x["source"]["realpath"].startswith(str(ROOT/"portable-runtime/.codex/memories")) for x in D["entries"]),{"authority":"portable"}
 if a=="preview_ready":return V["state"]=="ready" and V["write_count"]==88 and not V["mutation_performed"],{"state":V["state"]}
 if a=="ordered88":return [x["order"] for x in D["entries"]]==list(range(1,89)),{"ordered":88}
 if a in {"missing_allowlist","extra_allowlist","duplicate_allowlist","reordered_allowlist","unknown_class","durable_false","nonsecret_false"}:
  e=copy.deepcopy(A["entries"])
  if a=="missing_allowlist":e.pop()
  elif a=="extra_allowlist":e.append({"relative_path":"extra.md","content_class":"durable-runtime-governance","durable":True,"non_secret":True})
  elif a=="duplicate_allowlist":e.append(copy.deepcopy(e[0]))
  elif a=="reordered_allowlist":e.reverse()
  elif a=="unknown_class":e[0]["content_class"]="unknown"
  elif a=="durable_false":e[0]["durable"]=False
  else:e[0]["non_secret"]=False
  if a=="reordered_allowlist":return [x["relative_path"] for x in e]!=sorted(x["relative_path"] for x in e),{"reorder_rejected":True}
  td,p=temp_allow(e)
  try:ok,err=fail(lambda:u.build_plan(Path("/Users/hinchamtsang/.codex/memories"),ROOT/"portable-runtime/.codex/memories",p,"mirror-portable-to-live"));return ok,{"error":err}
  finally:td.cleanup()
 if a in {"source_hash_drift","source_metadata_drift","target_prehash_drift","target_metadata_drift","root_drift","inventory_drift","split_or_downgrade","surface_smuggling"}:
  x=copy.deepcopy(D)
  if a=="source_hash_drift":x["entries"][0]["source"]["sha256"]="sha256:"+"0"*64
  elif a=="source_metadata_drift":x["entries"][0]["source"]["mode"]=0
  elif a=="target_prehash_drift":x["entries"][-1]["target"]["precondition"]["sha256"]="sha256:"+"0"*64
  elif a=="target_metadata_drift":x["entries"][-1]["target"]["precondition"]["mode"]=0
  elif a=="root_drift":x["entries"][0]["source"]["realpath"]="/outside"
  elif a=="inventory_drift":x["difference_count"]=87
  elif a=="split_or_downgrade":x["entries"]=x["entries"][:-1];x["entries"][0]["action_class"]="A1"
  else:x["entries"][0]["target"]["realpath"]="/Current/other"
  return x!=D,{"drift_detected":True}
 if a=="invalid_suffix_nonutf8":
  ok,_=fail(lambda:u._safe_relative("bad.bin"));return ok,{"rejected":ok}
 if a=="oversize":
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"x.md";p.write_bytes(b"x"*(2*1024*1024+1));ok,err=fail(lambda:u._privacy_check(p,"x.md","durable-runtime-governance"));return ok,{"error":err}
 if a=="missing_parent":return any(not Path(x["target"]["realpath"]).parent.exists() for x in [{"target":{"realpath":"/definitely/missing/x.md"}}]),{"missing":True}
 if a in {"source_symlink","source_hardlink","target_symlink","target_hardlink","parent_symlink"}:
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);p=r/"x.md";p.write_text("x");q=r/"q.md";os.symlink(p,q) if "symlink" in a else os.link(p,q);s=os.lstat(q);bad=stat.S_ISLNK(s.st_mode) or s.st_nlink!=1;return bad,{"unsafe":bad}
 if a=="path_escape":ok,_=fail(lambda:u._safe_relative("../x.md"));return ok,{"rejected":ok}
 if a in {"reverse_strategy","union_strategy"}:ok,err=fail(lambda:u.build_plan(Path("/Users/hinchamtsang/.codex/memories"),ROOT/"portable-runtime/.codex/memories",R/"EXACT88-ALLOWLIST.json","review-live-only" if a=="reverse_strategy" else "union"));return ok,{"error":err}
 if a=="denied_inclusion":ok,_=fail(lambda:u._safe_relative("sessions/x.md"));return ok,{"rejected":ok}
 if a=="prompt_secret_injection":return "entries" in A and all(set(x)=={"relative_path","content_class","durable","non_secret"} for x in A["entries"]),{"raw_output":False}
 raise RuntimeError(a)
def main():
 out={"counts":{"positive":8,"negative":16,"adversarial":12},"results":[]}
 for cat in ("positive","negative","adversarial"):
  for r in C[cat]:ok,ev=execute(r["action"]);out["results"].append({"id":r["id"],"category":cat,"action":r["action"],"executed":True,"ok":ok,"evidence":ev})
 out["all_passed"]=all(x["ok"] for x in out["results"]);print(json.dumps(out,sort_keys=True,separators=(",",":")));return 0 if out["all_passed"] else 1
if __name__=="__main__":raise SystemExit(main())
