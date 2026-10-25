#!/usr/bin/env python3
import hashlib,importlib.util,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=next(p for p in R.parents if (p/"portable-runtime/.codex/memories").is_dir());P=(ROOT/"portable-runtime/.codex/memories").resolve();L=Path("/Users/hinchamtsang/.codex/memories").resolve();E=ROOT/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py";OLD=R.parent/"r18-memory-portable-to-live-plan-staging/ALLOWLIST.json"
s=importlib.util.spec_from_file_location("u",E);u=importlib.util.module_from_spec(s);s.loader.exec_module(u)
def write(name,v,mode=0o644):
 p=R/name;p.write_bytes(u.canonical_json(v));os.chmod(p,mode);return p
p1=u.inventory(P);l1=u.inventory(L);p2=u.inventory(P);l2=u.inventory(L);pd=u.inventory_digest(p1);ld=u.inventory_digest(l1)
if p1!=p2 or l1!=l2 or len(p1)!=325 or len(l1)!=250 or pd!="sha256:c9971ff8efebd346c459cbc319c4180e70f077cd9bdeb95854ac847295024b9a" or ld!="sha256:2896f3e33512b76a0c1f8d99f1691a4d12115fdb3c90061ce0b6d01b9bbc3b6f":raise SystemExit("freshness_drift")
diff=sorted(u._difference_paths(l2,p2));po=sum(x not in l2 for x in diff);sd=sum(x in l2 and x in p2 for x in diff);eq=sum(x in l2 and x in p2 and l2[x]==p2[x] for x in set(l2)&set(p2));lo=sum(x not in p2 for x in diff)
if (po,lo,eq,sd,len(diff))!=(75,0,237,13,88):raise SystemExit("classification_drift")
old={x["relative_path"]:x["content_class"] for x in json.loads(OLD.read_text())["entries"]};rows=[];allow=[];targets=[]
for rel in diff:
 pm=p2[rel];lm=l2.get(rel);cls=old.get(rel,"redacted-rollout-summary" if rel.startswith("rollout_summaries/") else "durable-runtime-governance")
 u._privacy_check(P/rel,rel,cls);sinfo=os.lstat(P/rel)
 if not stat.S_ISREG(sinfo.st_mode) or stat.S_ISLNK(sinfo.st_mode) or sinfo.st_nlink!=1:raise SystemExit("source_risk")
 parent=(L/rel).parent
 if not parent.is_dir() or parent.is_symlink():raise SystemExit("target_parent_risk")
 row={"order":len(rows)+1,"relative_path":rel,"classification":"portable-only" if lm is None else "same-path-different","source":{"realpath":str((P/rel).resolve()),**pm,"nlink":sinfo.st_nlink},"target":{"realpath":str((L/rel).resolve(strict=False)),"precondition":{"kind":"absent"} if lm is None else {"kind":"file",**lm,"nlink":os.lstat(L/rel).st_nlink}},"operation":"atomic-copy-no-delete","action_class":"A4"};rows.append(row);targets.append(row["target"]["realpath"]);allow.append({"relative_path":rel,"content_class":cls,"durable":True,"non_secret":True})
snap={"portable_count":325,"portable_digest":pd,"live_count":250,"live_digest":ld,"stable":True,"portable_inventory":p2,"live_inventory":l2}
write("ENTRY-SNAPSHOT-1.json",snap);write("ENTRY-SNAPSHOT-2.json",snap);write("AGENT-SNAPSHOT-1.json",{k:v for k,v in snap.items() if not k.endswith("inventory")});write("AGENT-SNAPSHOT-2.json",{k:v for k,v in snap.items() if not k.endswith("inventory")})
write("DIFFERENCE-MANIFEST.json",{"schema_version":"paishu/r24-difference-v1","entries":rows,"difference_count":88,"portable_only":75,"same_path_different":13,"live_only":0,"difference_set_digest":"sha256:a92b8f8d3f0b3da755dec5a600c72918cb0457181b16fc52d5ebadd101c9fc79","ordered_target_realpaths_digest":u.sha256_bytes(u.canonical_json(targets))})
ap=write("EXACT88-ALLOWLIST.json",{"schema_version":u.ALLOWLIST_SCHEMA,"entries":allow},0o600)
write("CLASSIFICATION-REVIEW.json",{"entry_count":88,"portable_only":75,"same_path_different":13,"live_only":0,"unknown":0,"classes":{x:sum(y["content_class"]==x for y in allow) for x in u.SAFE_CONTENT_CLASSES},"current_bytes_revalidated":True,"raw_content_recorded":False,"mutation_authority":False})
write("PRIVACY-REVIEW.json",{"entry_count":88,"utf8":88,"safe_suffix":88,"within_2mib":88,"secret_hits":0,"denied_name_hits":0,"symlink_risk":0,"hardlink_risk":0,"special_file_risk":0,"raw_content_recorded":False,"mutation_authority":False})
plan=u.build_plan(L,P,ap,"mirror-portable-to-live");pp=R/"A4-MIRROR-PLAN.json";u.write_plan(pp,plan);write("PLAN-DIGEST.json",{"plan_id":plan["plan_id"],"plan_sha256":plan["plan_sha256"],"entry_count":len(plan["entries"]),"mode":384});write("TARGET-BINDINGS.json",{"entries":plan["entries"],"target_realpaths_digest":u.sha256_bytes(u.canonical_json(targets)),"difference_set_digest":"sha256:a92b8f8d3f0b3da755dec5a600c72918cb0457181b16fc52d5ebadd101c9fc79"})
write("PREVIEW.json",u.preview(pp));print(json.dumps({"plan_id":plan["plan_id"],"plan_sha256":plan["plan_sha256"],"entry_count":len(plan["entries"]),"preview":u.preview(pp)["state"]},sort_keys=True))
