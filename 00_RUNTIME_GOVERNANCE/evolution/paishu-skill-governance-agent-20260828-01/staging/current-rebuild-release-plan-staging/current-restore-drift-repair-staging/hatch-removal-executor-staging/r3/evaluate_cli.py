#!/usr/bin/env python3
import hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parent;RUN=R/"cli_test_runner.py";CASES=["inspect","clean","pre-first","post-first","postterminal","receipt-publish","receipt-finalization","receipt-readback","platform","approval","contract","schema","tree","symlink","hardlink","reference"]
EXPECT={"inspect":0,"clean":0,"pre-first":3,"post-first":5,"postterminal":5,"receipt-publish":5,"receipt-finalization":5,"receipt-readback":5,"platform":3,"approval":3,"contract":3,"schema":3,"tree":3,"symlink":3,"hardlink":3,"reference":3}
def evaluate():
 rows=[]
 for c in CASES:
  p=subprocess.run([sys.executable,"-B",str(RUN),c],capture_output=True,text=True,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"});out={}
  try:out=json.loads(p.stdout)
  except Exception:out={"parse":False}
  for k in ("target","rows","birthtime_ns","mtime_ns"):out.pop(k,None)
  rows.append({"id":c,"exit":p.returncode,"ok":p.returncode==EXPECT[c],"result":out})
 return {"cases":len(rows),"passed":sum(x["ok"] for x in rows),"failed":sum(not x["ok"] for x in rows),"results":rows}
if __name__=="__main__":r=evaluate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
