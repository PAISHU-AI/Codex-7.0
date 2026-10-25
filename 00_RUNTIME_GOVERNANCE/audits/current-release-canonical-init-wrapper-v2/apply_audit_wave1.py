#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,stat,subprocess
from pathlib import Path
PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT=PROJECT/"00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2"
QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"
ENGINE=Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
AUTH=ROOT/"AUDIT-WAVE1-AUTHORIZATION.json"
COMMANDS=["AUDIT-COMMERCIAL-CONTENT","AUDIT-GLOBAL-MEMORY","AUDIT-KNOWLEDGE","AUDIT-PACKAGE-FRESHNESS","AUDIT-PRIVACY","AUDIT-PROJECT-MEMORY","AUDIT-PROJECT-RULES","AUDIT-RESTORE-DRY-RUN","AUDIT-SKILL-FRONTMATTER","AUDIT-SKILL-ROUTES","AUDIT-SKILL-SOURCE-REVIEW","AUDIT-SKILL-TIERS"]
INSPECTIONS=["AUDIT-AUTOMATION-SCRIPTS","AUDIT-G01","AUDIT-G02","AUDIT-G04","AUDIT-TOOLS-APPS"]
EXPECTED="98da01a0abdcdd41df5207c0ca1045bf3b08af75523f5ea2ec691c06fbebd380"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(*argv):
 r=subprocess.run(["python3",str(ENGINE),*argv,"--summary"],cwd=PROJECT,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"},capture_output=True,text=True)
 if r.returncode!=0: raise RuntimeError("Queue child failed")
 v=json.loads(r.stdout)
 if v.get("ok") is not True: raise RuntimeError("Queue child receipt failed")
 return v
def main():
 a=json.loads(AUTH.read_text())
 if AUTH.is_symlink() or stat.S_IMODE(AUTH.stat().st_mode)!=0o600 or a.get("decision")!="approved" or a.get("entry_sha256")!=sha(Path(__file__).resolve()): raise RuntimeError("auth drift")
 if sha(QUEUE)!=EXPECTED or json.loads(QUEUE.read_text())["revision"]!=26: raise RuntimeError("Queue drift")
 rev=26
 for tid in COMMANDS: rev=run("execute","--queue",str(QUEUE),"--task-id",tid,"--expected-revision",str(rev))["revision"]
 for tid in INSPECTIONS:
  result=ROOT/f"{tid}-RESULT.json"
  rev=run("claim","--queue",str(QUEUE),"--task-id",tid,"--worker","final-closure-v3","--lease-seconds","300","--expected-revision",str(rev))["revision"]
  rev=run("complete","--queue",str(QUEUE),"--task-id",tid,"--result",str(result),"--expected-revision",str(rev))["revision"]
 q=json.loads(QUEUE.read_text())
 if rev!=60 or any(x.get("lease") for x in q["tasks"].values()): raise RuntimeError("wave terminal drift")
 print(json.dumps({"ok":True,"revision":rev,"counts":q["counts"],"ready":[k for k,v in q["tasks"].items() if v["status"] in {"READY","WAITING_APPROVAL"}]},sort_keys=True));return 0
if __name__=="__main__": raise SystemExit(main())
