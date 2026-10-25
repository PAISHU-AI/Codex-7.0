#!/usr/bin/env python3
"""Capture immutable read-only pre-fresh memory and exact10 runtime snapshots."""
import hashlib,importlib.util,json,os,stat
from pathlib import Path
ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');OUT=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s6-post-live-fresh-settlement';TQ=Path('/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py');TQ_SHA='65c0406fa70fa59918c01d7d337c0f0b3a5a43c049f17e6975a173d9a2f16555';BIND=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s3-live-plan/successor-l2-last/target-bindings.json';RECEIPT=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s3-live-plan/successor-l2-last/executor-staging/r7/LIVE-A2-R7-RECEIPT.json'
def sha(b):return hashlib.sha256(b).hexdigest()
if sha(TQ.read_bytes())!=TQ_SHA:raise RuntimeError('canonical task_queue drift')
s=importlib.util.spec_from_file_location('task_queue',TQ);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def frow(path):
 st=os.lstat(path)
 if not stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode) or st.st_nlink!=1:raise RuntimeError('unsafe runtime target')
 return {'sha256':'sha256:'+sha(path.read_bytes()),'mode':stat.S_IMODE(st.st_mode),'size':st.st_size,'inode':st.st_ino,'nlink':st.st_nlink}
memory=m.snapshot_fresh_memory_roots(ROOT/'portable-runtime/.codex/memories',Path('/Users/hinchamtsang/.codex/memories'))
rows=json.loads(BIND.read_text())['targets'];assets=[]
for x in rows:
 source=ROOT/x['source'];target=Path(x['target']);assets.append({'slice':x['slice'],'portable_path':str(source),'live_path':str(target),'portable':frow(source),'live':frow(target),'parity':sha(source.read_bytes())==sha(target.read_bytes())})
def digest(rows):return 'sha256:'+sha(json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
payload={'schema_version':'paishu-skill-health/pre-fresh-snapshot-v1','captured_read_only':True,'live_receipt_sha256':'sha256:'+sha(RECEIPT.read_bytes()),'memory':memory,'memory_roots':{'portable':str(ROOT/'portable-runtime/.codex/memories'),'live':'/Users/hinchamtsang/.codex/memories','excluded':['.git'],'cache_directories_observed':0},'transaction_assets':assets,'transaction_assets_digest':digest(assets),'exact10_parity':all(x['parity'] for x in assets),'portable_skill_tree_digest':digest([x for x in assets if x['slice']=='L2-SKILL4']),'live_skill_tree_digest':digest([x for x in assets if x['slice']=='L2-SKILL4']),'ceo5_digest':digest([x for x in assets if x['slice']=='L1-CEO5']),'index_digest':digest([x for x in assets if x['slice']=='L3-INDEX']),'agent_runtime_mutation':False}
(OUT/'PRE-FRESH-SNAPSHOT.json').write_text(json.dumps(payload,indent=2,sort_keys=True)+'\n')
print(json.dumps({'memory_portable':memory['portable_digest'],'memory_live':memory['live_digest'],'difference_count':memory['difference_count'],'assets':len(assets),'exact10_parity':payload['exact10_parity']},sort_keys=True))
