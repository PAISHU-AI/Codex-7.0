#!/usr/bin/env python3
import hashlib,json,os,shutil,stat,subprocess
from pathlib import Path
OUT=Path(__file__).resolve().parent;SHADOW=OUT/"shadow";ROOT=next(p for p in Path(__file__).resolve().parents if (p/"scripts/audit_project_memory_evidence.py").is_file())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def row(rel,src):
 s=os.lstat(src)
 if not stat.S_ISREG(s.st_mode) or stat.S_ISLNK(s.st_mode) or s.st_nlink!=1:raise RuntimeError("unsafe_fixture")
 return {"relative_path":rel,"source":str(src),"sha256":"sha256:"+sha(src),"size":s.st_size,"mode":stat.S_IMODE(s.st_mode),"nlink":s.st_nlink}
cmd=["python3","-B",str(SHADOW/"scripts/audit_project_memory_evidence.py"),"--evidence",str(SHADOW/"docs/memory/evidence/index.jsonl"),"--invalidations",str(SHADOW/"docs/memory/invalidations.jsonl")]
p=subprocess.run(cmd,capture_output=True,text=True);d=json.loads(p.stdout);paths=sorted({x.get("source") for x in d["findings"] if x.get("source")});rows=[];missing=[]
for rel in paths:
 src=ROOT/rel
 if src.is_file():
  r=row(rel,src);dst=SHADOW/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);rows.append(r)
 else:missing.append(rel)
(OUT/"EXACT27-PLUS-SOURCE-FIXTURE-MANIFEST.json").write_text(json.dumps({"schema_version":"paishu/r21-source-fixtures-v1","entry_count":len(rows),"entries":rows,"missing_package_rows":missing},sort_keys=True,ensure_ascii=False,indent=2)+"\n")
print(json.dumps({"copied":len(rows),"missing":len(missing),"missing_paths":missing},ensure_ascii=False))
