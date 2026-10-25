#!/usr/bin/env python3
import hashlib,importlib.util,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=next(p for p in R.parents if (p/"portable-runtime/.codex/memories").is_dir());P=(ROOT/"portable-runtime/.codex/memories").resolve();L=Path("/Users/hinchamtsang/.codex/memories").resolve();E=ROOT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py";OLD=ROOT/"00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/current-restore-drift-repair-staging/r24-memory-exact88-plan-staging/EXACT88-ALLOWLIST.json"
s=importlib.util.spec_from_file_location("u",E);u=importlib.util.module_from_spec(s);s.loader.exec_module(u)
def write(name,v,mode=0o644):
 p=R/name;p.write_bytes(u.canonical_json(v));os.chmod(p,mode);return p
p1=u.inventory(P);l1=u.inventory(L);p2=u.inventory(P);l2=u.inventory(L);pd=u.inventory_digest(p1);ld=u.inventory_digest(l1)
if p1!=p2 or l1!=l2:raise SystemExit("freshness_drift")
diff=sorted(u._difference_paths(l2,p2));po=sum(x not in l2 for x in diff);sd=sum(x in l2 and x in p2 for x in diff);eq=sum(x in l2 and x in p2 and l2[x]==p2[x] for x in set(l2)&set(p2));lo=sum(x not in p2 for x in diff)
if lo!=0 or len(diff)!=88:raise SystemExit("classification_drift")
diff_digest=u.sha256_bytes(u.canonical_json(diff))
old={x["relative_path"]:x["content_class"] for x in json.loads(OLD.read_text())["entries"]};rows=[];allow=[];targets=[]
for rel in diff:
 pm=p2[rel];lm=l2.get(rel);cls=old.get(rel,"redacted-rollout-summary" if rel.startswith("rollout_summaries/") else "durable-runtime-governance")
 u._privacy_check(P/rel,rel,cls);sinfo=os.lstat(P/rel)
 if not stat.S_ISREG(sinfo.st_mode) or stat.S_ISLNK(sinfo.st_mode) or sinfo.st_nlink!=1:raise SystemExit("source_risk")
 parent=(L/rel).parent
 if not parent.is_dir() or parent.is_symlink():raise SystemExit("target_parent_risk")
 row={"order":len(rows)+1,"relative_path":rel,"classification":"portable-only" if lm is None else "same-path-different","source":{"realpath":str((P/rel).resolve()),**pm,"nlink":sinfo.st_nlink},"target":{"realpath":str((L/rel).resolve(strict=False)),"precondition":{"kind":"absent"} if lm is None else {"kind":"file",**lm,"nlink":os.lstat(L/rel).st_nlink}},"operation":"atomic-copy-no-delete","action_class":"A4"};rows.append(row);targets.append(row["target"]["realpath"]);allow.append({"relative_path":rel,"content_class":cls,"durable":True,"non_secret":True})
snap={"portable_count":len(p2),"portable_digest":pd,"live_count":len(l2),"live_digest":ld,"stable":True,"portable_inventory":p2,"live_inventory":l2}
write("ENTRY-SNAPSHOT-1.json",snap);write("ENTRY-SNAPSHOT-2.json",snap);write("AGENT-SNAPSHOT-1.json",{k:v for k,v in snap.items() if not k.endswith("inventory")});write("AGENT-SNAPSHOT-2.json",{k:v for k,v in snap.items() if not k.endswith("inventory")})
write("DIFFERENCE-MANIFEST.json",{"schema_version":"paishu/current-memory-difference-v1","entries":rows,"difference_count":len(diff),"portable_only":po,"same_path_different":sd,"live_only":lo,"equal":eq,"difference_set_digest":diff_digest,"ordered_target_realpaths_digest":u.sha256_bytes(u.canonical_json(targets)),"host_side_effect_observed":True})
ap=write("EXACT88-ALLOWLIST.json",{"schema_version":u.ALLOWLIST_SCHEMA,"entries":allow},0o600)
write("CLASSIFICATION-REVIEW.json",{"entry_count":len(diff),"portable_only":po,"same_path_different":sd,"live_only":lo,"unknown":0,"classes":{x:sum(y["content_class"]==x for y in allow) for x in u.SAFE_CONTENT_CLASSES},"current_bytes_revalidated":True,"raw_content_recorded":False,"mutation_authority":False})
write("PRIVACY-REVIEW.json",{"entry_count":len(diff),"utf8":len(diff),"safe_suffix":len(diff),"within_2mib":len(diff),"secret_hits":0,"denied_name_hits":0,"symlink_risk":0,"hardlink_risk":0,"special_file_risk":0,"raw_content_recorded":False,"mutation_authority":False})
plan=u.build_plan(L,P,ap,"mirror-portable-to-live");pp=R/"A4-MIRROR-PLAN.json";u.write_plan(pp,plan);write("PLAN-DIGEST.json",{"plan_id":plan["plan_id"],"plan_sha256":plan["plan_sha256"],"entry_count":len(plan["entries"]),"mode":384});write("TARGET-BINDINGS.json",{"entries":plan["entries"],"target_realpaths_digest":u.sha256_bytes(u.canonical_json(targets)),"difference_set_digest":diff_digest})
write("PREVIEW.json",u.preview(pp));print(json.dumps({"plan_id":plan["plan_id"],"plan_sha256":plan["plan_sha256"],"entry_count":len(plan["entries"]),"preview":u.preview(pp)["state"]},sort_keys=True))
