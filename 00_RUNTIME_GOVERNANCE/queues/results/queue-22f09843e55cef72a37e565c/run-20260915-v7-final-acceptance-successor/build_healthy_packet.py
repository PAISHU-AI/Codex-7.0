#!/usr/bin/env python3
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[5];Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260915-v7-final-acceptance-successor.json";E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";O=P/"00_RUNTIME_GOVERNANCE/queues/authorizations/queue-22f09843e55cef72a37e565c-healthy-current-acceptance-rev166.json"
def main():
 s=importlib.util.spec_from_file_location("q",E);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);q=m.load_queue(Q);sha=m.sha256_file(Q)
 if q["revision"]!=166 or sha!="45d61adff16d3b6986b39caca5e8e1fa11b431ab4a26cf0c6c64a371968b52d7" or O.exists():raise SystemExit("drift")
 rec=q["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"];v=m.healthy_current_expected(q,rec,Q,sha,166);v["issued_at"]=datetime.now(ZoneInfo("Asia/Shanghai")).isoformat();m.validate_healthy_current_acceptance_receipt(v,q,rec);fd=os.open(O,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,(json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode());os.close(fd);print(json.dumps({"ok":True,"path":str(O),"sha256":m.sha256_file(O),"current_surface_digest":v["current_surface_digest"],"build_performed":False,"mutation_authority":False},indent=2))
if __name__=="__main__":main()
