#!/usr/bin/env python3
import hashlib,json,os,shutil,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve();ROOT=next(p for p in HERE.parents if (p/"scripts/current_package_contract.py").is_file())
OUT=Path(__file__).resolve().parent;SHADOW=OUT/"shadow"
sys.path.insert(0,str(ROOT/"scripts"))
from current_package_contract import INCLUDED_PATHS,EXCLUDED_NAMES,is_current_source_excluded
R21=OUT.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def excluded(rel,p):return any(x in EXCLUDED_NAMES or x=="__pycache__" for x in rel.parts) or p.name.endswith((".pyc",".pyo",".swp")) or is_current_source_excluded(rel.parts)
def inventory():
 rows=[]
 for top in INCLUDED_PATHS:
  p=ROOT/top
  if not p.exists():continue
  seq=[p] if p.is_file() else [x for x in p.rglob("*")]
  for x in seq:
   rel=x.relative_to(ROOT)
   if excluded(rel,x):continue
   s=os.lstat(x)
   if stat.S_ISLNK(s.st_mode):raise RuntimeError("source_symlink:"+rel.as_posix())
   if stat.S_ISDIR(s.st_mode):rows.append({"path":rel.as_posix(),"type":"directory","mode":stat.S_IMODE(s.st_mode),"size":0,"sha256":None})
   elif stat.S_ISREG(s.st_mode):rows.append({"path":rel.as_posix(),"type":"file","mode":stat.S_IMODE(s.st_mode),"size":s.st_size,"sha256":"sha256:"+sha(x)})
   else:raise RuntimeError("source_special:"+rel.as_posix())
 return sorted(rows,key=lambda x:x["path"])
def digest(rows):return "sha256:"+hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def write(name,d):(OUT/name).write_text(json.dumps(d,sort_keys=True,ensure_ascii=False,indent=2)+"\n")
def main():
 a=inventory();b=inventory();da=digest(a);db=digest(b);write("SOURCE-SNAPSHOT-1.json",{"count":len(a),"digest":da,"entries":a});write("SOURCE-SNAPSHOT-2.json",{"count":len(b),"digest":db,"entries":b})
 if a!=b:raise RuntimeError("source_drift")
 SHADOW.mkdir(parents=True)
 for row in a:
  dst=SHADOW/row["path"]
  if row["type"]=="directory":dst.mkdir(parents=True,exist_ok=True);os.chmod(dst,row["mode"])
  else:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/row["path"],dst)
 shutil.copy2(R21/"candidate-evidence.jsonl",SHADOW/"docs/memory/evidence/index.jsonl");shutil.copy2(R21/"candidate-invalidations.jsonl",SHADOW/"docs/memory/invalidations.jsonl")
 exact8=json.loads((R21/"EXACT8-FIXTURE-MANIFEST.json").read_text());verified=[]
 for row in exact8["entries"]:
  src=ROOT/row["relative_path"];s=os.lstat(src)
  if not stat.S_ISREG(s.st_mode) or stat.S_ISLNK(s.st_mode) or s.st_nlink!=1 or sha(src)!=row["sha256"] or s.st_size!=row["size"] or stat.S_IMODE(s.st_mode)!=row["mode"]:raise RuntimeError("exact8_drift")
  dst=SHADOW/row["relative_path"];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);verified.append(row)
 write("EXACT8-REVALIDATION.json",{"count":8,"entries":verified,"source_mutation":False})
 write("SHADOW-BUILD.json",{"source_count":len(a),"source_digest":da,"candidate_overlay":True,"exact8":8,"shadow":str(SHADOW)})
 print(json.dumps({"count":len(a),"digest":da,"shadow":str(SHADOW)}))
if __name__=="__main__":main()
