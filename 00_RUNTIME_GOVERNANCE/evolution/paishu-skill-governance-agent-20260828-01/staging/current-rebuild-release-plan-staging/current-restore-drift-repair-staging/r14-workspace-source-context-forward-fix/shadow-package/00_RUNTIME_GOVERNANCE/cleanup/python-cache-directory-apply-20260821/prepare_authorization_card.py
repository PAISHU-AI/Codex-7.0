#!/usr/bin/env python3
from __future__ import annotations
import importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");MODULE=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/scripts/python_cache_directory.py");CLEANER=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py");SUMMARY=ROOT/"00_RUNTIME_GOVERNANCE/cleanup/current-release-residue-s2-parent-zones-20260821/SESSION-SUMMARY.json";OUTPUT=Path(__file__).resolve().parent/"A2-PER-ITEM-AUTHORIZATION-CARD.json"
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
p=load("live_python_cache",MODULE);c=load("live_cleaner_for_open",CLEANER);summary=json.loads(SUMMARY.read_text());entries=[]
for i,b in enumerate(summary["batches"],1):
 plan=p.inspect_cache(b["target"],supported_tags={"cpython-312","cpython-314"},open_checker=c._default_open_checker)
 entries.append({"index":i,"zone_id":b["zone_id"],"item_id":plan["item_id"],"target":plan["target"],"tree_sha256":plan["tree_sha256"],"plan_sha256":plan["plan_sha256"],"receipt_id":f"python-cache-20260821-{i:02d}-{plan['plan_sha256'][:12]}","pyc_count":len(plan["source_bindings"]),"approved":False})
doc={"schema_version":"paishu-cleaner/python-cache-per-item-authorization-card-v1","action_class":"A2","source_summary_path":str(SUMMARY),"source_summary_sha256":"8f909daaebb4e98659e5c09f1489f3b4fb9312dd3ab38def1cd3a24ae540f1bb","target_count":14,"per_item_only":True,"batch_authority":False,"mutation_authority":False,"current":False,"memory":False,"live":False,"entries":entries};data=json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode();fd=os.open(OUTPUT,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
print(json.dumps({"ok":True,"output":str(OUTPUT),"target_count":14,"all_approved":False}))
