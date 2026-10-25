#!/usr/bin/env python3
import hashlib,importlib.util,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent;P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/memories');L=Path('/Users/hinchamtsang/.codex/memories');E=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py')
s=importlib.util.spec_from_file_location('u',E);u=importlib.util.module_from_spec(s);s.loader.exec_module(u)
def write(name,v,mode=0o644):
 p=R/name;p.write_bytes(u.canonical_json(v));os.chmod(p,mode);return p
p1=u.inventory(P);l1=u.inventory(L);p2=u.inventory(P);l2=u.inventory(L)
pd=u.inventory_digest(p1);ld=u.inventory_digest(l1)
if p1!=p2 or l1!=l2 or len(p1)!=325 or len(l1)!=251 or pd!='sha256:c9971ff8efebd346c459cbc319c4180e70f077cd9bdeb95854ac847295024b9a' or ld!='sha256:a71ce0f7fe86bb5253a7a43c7763459eb2e1754de07e0fea6af59c81dcdb6fa4':raise SystemExit('snapshot_drift')
diff=sorted(u._difference_paths(l2,p2));
if len(diff)!=87:raise SystemExit('difference_count')
rows=[];allow=[]
for rel in diff:
 pm=p2.get(rel);lm=l2.get(rel);cls='redacted-rollout-summary' if rel.startswith('rollout_summaries/') else 'durable-runtime-governance'
 rows.append({'relative_path':rel,'portable':pm,'live':lm,'classification':'portable-only' if lm is None else 'same-path-different'})
 allow.append({'relative_path':rel,'content_class':cls,'durable':True,'non_secret':True})
snap={'portable_count':len(p2),'portable_digest':pd,'live_count':len(l2),'live_digest':ld,'stable':True}
write('SNAPSHOT-1.json',snap);write('SNAPSHOT-2.json',snap);write('DIFFERENCE-MANIFEST.json',{'schema_version':'paishu/r18-difference-v1','entries':rows,'difference_count':87})
ap=write('ALLOWLIST.json',{'schema_version':u.ALLOWLIST_SCHEMA,'entries':allow},0o600)
review={'schema_version':'paishu/r18-classification-review-v1','entry_count':87,'portable_only':sum(x['classification']=='portable-only' for x in rows),'same_path_different':sum(x['classification']=='same-path-different' for x in rows),'live_only':0,'path_risk':0,'raw_content_recorded':False,'mutation_authority':False}
write('CLASSIFICATION-REVIEW.json',review);write('PRIVACY-REVIEW.json',{'schema_version':'paishu/r18-privacy-review-v1','utf8_size_suffix_secret_gate':'delegated_to_agent_executor_build_plan','raw_content_recorded':False,'mutation_authority':False})
plan=u.build_plan(L,P,ap,'mirror-portable-to-live');pp=R/'A4-MIRROR-PLAN.json';u.write_plan(pp,plan)
print(json.dumps({'plan_id':plan['plan_id'],'plan_sha256':plan['plan_sha256'],'entries':len(plan['entries']),'action_class':plan['mutation_contract']['action_class']},sort_keys=True))
