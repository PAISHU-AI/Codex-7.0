#!/usr/bin/env python3
import hashlib,importlib.util,json,shutil,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;PROJECT=R.parents[6];sys.path.insert(0,str(PROJECT/"scripts"))
spec=importlib.util.spec_from_file_location("builder",PROJECT/"scripts/build_current_package.py");B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
from current_package_contract import INCLUDED_PATHS,PACKAGE_NAME
OUT=R/"candidate-exact6";OUT.mkdir(exist_ok=True)
def inventory():
 rows=[]
 for rel in INCLUDED_PATHS:
  root=PROJECT/rel
  if not root.exists():continue
  paths=[root] if root.is_file() else sorted(x for x in root.rglob("*") if x.is_file() and not B.is_current_source_excluded(x.relative_to(PROJECT).parts))
  for p in paths:
   if any(x in {".git","__pycache__"} for x in p.relative_to(PROJECT).parts):continue
   rows.append((p.relative_to(PROJECT).as_posix(),B.sha256(p)))
 return rows,hashlib.sha256(json.dumps(rows,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
a,ad=inventory();b,bd=inventory()
if a!=b or ad!=bd or len(a)!=7360:raise SystemExit("source_snapshot_drift")
with tempfile.TemporaryDirectory(dir=R,prefix="build-") as td:
 payload=Path(td)/PACKAGE_NAME;payload.mkdir()
 for rel in INCLUDED_PATHS:B.copy_item(PROJECT/rel,payload/rel,project_root=PROJECT)
 managed=payload/"portable-runtime/.codex/skills/.system"
 if managed.exists():shutil.rmtree(managed)
 B.write_condensed_runtime_memory(payload);B.write_packaged_system_prompts(payload);B.scrub_package_brand_tree(payload)
 archive=OUT/f"{PACKAGE_NAME}.zip";B.write_archive(payload,archive)
 (OUT/f"{PACKAGE_NAME}.SHA256.txt").write_text(f"{B.sha256(archive)}  {archive.name}\n")
 B.write_external_installer(OUT);B.write_external_runtime_prompt(OUT)
c,cd=inventory()
if c!=a or cd!=ad:raise SystemExit("source_changed_during_build")
print(json.dumps({"source_count":len(a),"snapshot1_digest":ad,"snapshot2_digest":bd,"post_digest":cd,"stable":True,"zip_sha256":B.sha256(archive)},sort_keys=True))
