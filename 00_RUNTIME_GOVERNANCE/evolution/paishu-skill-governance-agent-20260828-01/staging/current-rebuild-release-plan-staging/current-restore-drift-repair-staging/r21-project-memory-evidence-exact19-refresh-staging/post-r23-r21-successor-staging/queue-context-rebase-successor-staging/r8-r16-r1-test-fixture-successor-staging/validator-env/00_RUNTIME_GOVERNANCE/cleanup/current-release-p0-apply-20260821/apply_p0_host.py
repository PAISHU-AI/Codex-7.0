#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
REPORT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/cleanup/current-release-residue-s1-20260821/SCAN-REPORT-V3.json");ENGINE=Path("/Users/hinchamtsang/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py");REPORT_SHA="12217d22378ed8282add9681a26f1f5babb5cfab6fc79979bef00852c478cfff";MANIFEST_SHA="a0060f35e37fc61b821a34eb276e28ae77ce45d7566b818d154ff11895de56e4";PLAN_SHA="91db27b14700ff667cfd51235f7c2b60bdcc03ae2fa56630175e74b9ed030b5f"
def sha(b):return hashlib.sha256(b).hexdigest()
def load_engine():
 s=importlib.util.spec_from_file_location("live_cleaner_p0",ENGINE);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def preflight(m,report):
 plan,by_id=m._validate_report(report);contexts=m._validate_roots([str(r["path"]) for r in report["roots"]]);cm={c.path:c for c in contexts};keep=m._validate_keep_roots(report.get("settings",{}).get("keep_roots",[]),contexts);rows=[]
 for t in plan["fixed_targets"]:rows.append(m._preflight_target(t,by_id[t["id"]],cm[t["root_path"]],keep,m._default_open_checker))
 if len(rows)!=11 or any(r.get("status")!="valid" for r in rows):raise RuntimeError("P0 preflight drift")
 return plan
def main():
 a=argparse.ArgumentParser();a.add_argument("--authorization",type=Path,required=True);a.add_argument("--receipt",type=Path,required=True);a.add_argument("--apply",action="store_true");x=a.parse_args();raw=REPORT.read_bytes();auth_raw=x.authorization.read_bytes();auth=json.loads(auth_raw)
 if REPORT.is_symlink() or sha(raw)!=REPORT_SHA or stat.S_IMODE(REPORT.stat().st_mode)!=0o600:raise SystemExit("report drift")
 if x.authorization.is_symlink() or stat.S_IMODE(x.authorization.stat().st_mode)!=0o600 or auth.get("approved") is not True or auth.get("report_sha256")!=REPORT_SHA or auth.get("p0_plan_sha256")!=PLAN_SHA or auth.get("target_count")!=11:raise SystemExit("authorization drift")
 if x.receipt.exists() or x.receipt.is_symlink():raise SystemExit("receipt unavailable")
 report=json.loads(raw);m=load_engine();plan=preflight(m,report)
 if not x.apply:print(json.dumps({"ok":True,"operation":"preflight","target_count":11,"mutation_performed":False,"platform_permission_required":True}));return 0
 result=m.apply_p0(str(REPORT),confirm_token=auth["confirm_token"],apply=True,mutation_authority=True)
 if result.get("status")!="complete" or len(result.get("deleted",[]))!=11 or result.get("skipped") or result.get("writes_performed") is not True:raise RuntimeError("P0 apply incomplete")
 items={i["id"]:i for i in report["items"] if i.get("priority")=="P0"};deleted=[{"id":r["id"],"path":r["path"],"fingerprint_sha256":items[r["id"]]["fingerprint"]["sha256"]} for r in result["deleted"]]
 receipt={"schema":"paishu-cleaner/p0-apply-receipt-v1","status":"SUCCEEDED","mutation_performed":True,"report_path":str(REPORT),"report_sha256":REPORT_SHA,"candidate_manifest_sha256":MANIFEST_SHA,"p0_plan_sha256":PLAN_SHA,"run_id":report["run_id"],"batch_id":report["batch_id"],"deleted":deleted,"delete_count":11,"actual_released_allocated_bytes":result["actual_released_allocated_bytes"],"current_mutated":False,"memory_mutated":False,"provider_mutated":False,"engine_receipt":result};data=json.dumps(receipt,sort_keys=True,separators=(",",":")).encode();fd=os.open(x.receipt,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 print(json.dumps({"ok":True,"operation":"apply","deleted":11,"mutation_performed":True,"receipt":str(x.receipt)}));return 0
if __name__=="__main__":raise SystemExit(main())
