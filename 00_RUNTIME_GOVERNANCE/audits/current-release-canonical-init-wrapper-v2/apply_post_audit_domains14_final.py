#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,stat,subprocess
from pathlib import Path
PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");ROOT=PROJECT/"00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2";QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json";ENGINE=Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py");AUTH=ROOT/"POST-AUDIT-DOMAINS14-FINAL-AUTHORIZATION.json";TASKS=[f"VERIFY-POST-AUDIT-G{i:02d}" for i in range(1,16) if i!=10];EXPECTED="012fad40d3b797c354f79746ed757cd3898637a42edf2e81b25e0169f08f1226"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(*argv):
 r=subprocess.run(["python3",str(ENGINE),*argv,"--summary"],cwd=PROJECT,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"},capture_output=True,text=True)
 if r.returncode!=0: raise RuntimeError("Queue child failed")
 v=json.loads(r.stdout)
 if v.get("ok") is not True: raise RuntimeError("Queue receipt failed")
 return v
def main():
 a=json.loads(AUTH.read_text());
 if AUTH.is_symlink() or stat.S_IMODE(AUTH.stat().st_mode)!=0o600 or a.get("decision")!="approved" or a.get("entry_sha256")!=sha(Path(__file__).resolve()): raise RuntimeError("auth drift")
 if sha(QUEUE)!=EXPECTED or json.loads(QUEUE.read_text())["revision"]!=95: raise RuntimeError("Queue drift")
 rev=95
 for tid in TASKS:
  rev=run("claim","--queue",str(QUEUE),"--task-id",tid,"--worker","final-closure-v3","--lease-seconds","300","--expected-revision",str(rev))["revision"]
  rev=run("complete","--queue",str(QUEUE),"--task-id",tid,"--result",str(ROOT/f"{tid}-RESULT.json"),"--expected-revision",str(rev))["revision"]
 q=json.loads(QUEUE.read_text());
 if rev!=123 or q["tasks"]["VERIFY-POST-AUDIT-G10"]["status"]!="READY" or any(x.get("lease") for x in q["tasks"].values()): raise RuntimeError("terminal drift")
 print(json.dumps({"ok":True,"revision":rev,"counts":q["counts"],"next":"VERIFY-POST-AUDIT-G10"},sort_keys=True));return 0
if __name__=="__main__": raise SystemExit(main())
