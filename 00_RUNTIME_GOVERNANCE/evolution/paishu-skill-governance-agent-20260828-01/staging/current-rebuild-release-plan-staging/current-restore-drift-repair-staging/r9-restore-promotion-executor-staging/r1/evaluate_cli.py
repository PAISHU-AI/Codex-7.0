#!/usr/bin/env python3
import hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parent;cases=["inspect","clean","after0","after1","afterterminal","postverify","link","replace","fsync","platform","approval","contract","schema","source","nooverwrite","symlink","hardlink","mode","receipt"];expected={"inspect":0,"clean":0,**{x:5 for x in ["after0","after1","afterterminal","postverify","link","replace","fsync"]},**{x:2 for x in ["platform","approval","contract","schema","source","nooverwrite","symlink","hardlink","mode","receipt"]}}
rows=[]
for c in cases:
 p=subprocess.run([sys.executable,"-B",str(R/"cli_runner.py"),c],capture_output=True,text=True,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"});rows.append({"id":c,"exit":p.returncode,"ok":p.returncode==expected[c]})
r={"cases":len(rows),"passed":sum(x["ok"] for x in rows),"failed":sum(not x["ok"] for x in rows),"results":rows};print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
