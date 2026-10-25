#!/usr/bin/env python3
from __future__ import annotations
import importlib.util,json,sys
from pathlib import Path
M=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/scripts/python_cache_directory.py");C=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py");TARGET="/Users/hinchamtsang/GPT Codex PAISHU HONE /scripts/__pycache__";ITEM="python-cache-6c52f990fa71e97a78808041";PLAN="b0ec7e01515f1f328a8bb8b39b568f2d1ee246c3ed58786cbd738a9658b66d34"
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
m=load("cache_side_effect",M);c=load("cleaner_side_effect",C);plan=m.inspect_cache(TARGET,supported_tags={"cpython-314"},open_checker=c._default_open_checker)
if plan["item_id"]!=ITEM or plan["plan_sha256"]!=PLAN:raise SystemExit("plan drift")
approval={"approved":True,"item_id":ITEM,"target":TARGET,"plan_sha256":PLAN,"receipt_id":"python-cache-side-effect-20260821-b0ec7e01515f"};r=m.apply_exact(plan,approval,mutation_authority=True,replayed_receipt_ids=set(),open_checker=c._default_open_checker)
print(json.dumps(r,sort_keys=True));raise SystemExit(0 if r.get("status")=="succeeded" else 1)
