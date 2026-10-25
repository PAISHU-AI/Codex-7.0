#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent;CARD=BASE/"A2-PER-ITEM-AUTHORIZATION-CARD.json";AUTH=BASE/"A2-EXECUTION-AUTHORIZATION.json";CARD_SHA="65c156d729dbf3892b22c4c90ae67ba38dc5225d0936987b5d9139504b2c6094";MODULE=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/scripts/python_cache_directory.py");CLEANER=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py")
def sha(b):return hashlib.sha256(b).hexdigest()
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def main():
 a=argparse.ArgumentParser();a.add_argument("--apply",action="store_true");x=a.parse_args();cr=CARD.read_bytes();ar=AUTH.read_bytes();card=json.loads(cr);auth=json.loads(ar)
 if CARD.is_symlink() or AUTH.is_symlink() or sha(cr)!=CARD_SHA or stat.S_IMODE(CARD.stat().st_mode)!=0o600 or stat.S_IMODE(AUTH.stat().st_mode)!=0o600:raise SystemExit("authority file drift")
 if auth.get("approved") is not True or auth.get("card_sha256")!=CARD_SHA or auth.get("per_item_only") is not True or auth.get("batch_authority") is not False or any(auth.get(k) is not False for k in ("current","memory","live","provider")):raise SystemExit("authorization drift")
 if len(card["entries"])!=14 or len(auth["entries"])!=14:raise SystemExit("target count drift")
 p=load("live_python_cache_apply",MODULE);c=load("live_cleaner_open_apply",CLEANER);plans=[]
 for ce,ae in zip(card["entries"],auth["entries"]):
  plan=p.inspect_cache(ce["target"],supported_tags={"cpython-312","cpython-314"},open_checker=c._default_open_checker)
  expected={"approved":True,"item_id":plan["item_id"],"target":plan["target"],"plan_sha256":plan["plan_sha256"],"receipt_id":ce["receipt_id"]}
  if plan["item_id"]!=ce["item_id"] or plan["tree_sha256"]!=ce["tree_sha256"] or plan["plan_sha256"]!=ce["plan_sha256"] or ae!=expected:raise SystemExit("per-item plan drift")
  plans.append((plan,expected))
 outputs=[BASE/f"ITEM-RECEIPT-{i:02d}.json" for i in range(1,15)];combined=BASE/"A2-EXECUTION-RECEIPT.json"
 if combined.exists() or any(o.exists() or o.is_symlink() for o in outputs):raise SystemExit("receipt path unavailable")
 if not x.apply:print(json.dumps({"ok":True,"operation":"preflight","target_count":14,"mutation_performed":False,"platform_permission_required":True}));return 0
 replay=set();results=[]
 for index,(plan,approval) in enumerate(plans):
  result=p.apply_exact(plan,approval,mutation_authority=True,replayed_receipt_ids=replay,open_checker=c._default_open_checker)
  data=json.dumps(result,sort_keys=True,separators=(",",":")).encode();fd=os.open(outputs[index],os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
  with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
  results.append(result)
  if result.get("status")!="succeeded":break
 status="SUCCEEDED" if len(results)==14 and all(r.get("status")=="succeeded" for r in results) else "PARTIAL"
 receipt={"schema_version":"paishu-cleaner/python-cache-14-item-receipt-v1","status":status,"card_sha256":CARD_SHA,"authorization_sha256":sha(ar),"executed_count":len(results),"success_count":sum(r.get("status")=="succeeded" for r in results),"target_count":14,"mutation_performed":bool(results),"current_mutated":False,"memory_mutated":False,"live_mutated":False,"results":results};data=json.dumps(receipt,sort_keys=True,separators=(",",":")).encode();fd=os.open(combined,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 print(json.dumps({"ok":status=="SUCCEEDED","status":status,"executed":len(results),"success":receipt["success_count"],"receipt":str(combined)}));return 0 if status=="SUCCEEDED" else 1
if __name__=="__main__":raise SystemExit(main())
