#!/usr/bin/env python3
import hashlib,importlib.util,json,shutil,sys,tempfile
from pathlib import Path
PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");sys.path.insert(0,str(PROJECT/"scripts"));spec=importlib.util.spec_from_file_location("b",PROJECT/"scripts/build_current_package.py");B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B);from current_package_contract import INCLUDED_PATHS,PACKAGE_NAME
R=Path(__file__).resolve().parent;OUT=R/"fresh-candidate";OUT.mkdir(exist_ok=True)
def inventory_digest():
 rows=[]
 for rel in INCLUDED_PATHS:
  root=PROJECT/rel
  if not root.exists():continue
  paths=[root] if root.is_file() else sorted(x for x in root.rglob("*") if x.is_file() and not B.is_current_source_excluded(x.relative_to(PROJECT).parts))
  for p in paths:
   if any(x in {".git","__pycache__"} for x in p.relative_to(PROJECT).parts):continue
   rows.append((p.relative_to(PROJECT).as_posix(),B.sha256(p)))
 return hashlib.sha256(json.dumps(rows,separators=(",",":"),ensure_ascii=False).encode()).hexdigest(),len(rows)
before=inventory_digest()
with tempfile.TemporaryDirectory(dir=R,prefix="build-") as td:
 payload=Path(td)/PACKAGE_NAME;payload.mkdir()
 for rel in INCLUDED_PATHS:B.copy_item(PROJECT/rel,payload/rel)
 managed=payload/"portable-runtime/.codex/skills/.system"
 if managed.exists():shutil.rmtree(managed)
 B.write_condensed_runtime_memory(payload);B.write_packaged_system_prompts(payload);B.scrub_package_brand_tree(payload);archive=OUT/f"{PACKAGE_NAME}.zip";B.write_archive(payload,archive);(OUT/f"{PACKAGE_NAME}.SHA256.txt").write_text(f"{B.sha256(archive)}  {archive.name}\n");B.write_external_installer(OUT);B.write_external_runtime_prompt(OUT)
after=inventory_digest();(R/"SOURCE-SNAPSHOT.json").write_text(json.dumps({"before_digest":before[0],"before_count":before[1],"after_digest":after[0],"after_count":after[1],"stable":before==after},sort_keys=True,indent=2)+"\n");print(json.dumps({"stable":before==after,"source_digest":before[0],"source_count":before[1],"zip_sha256":B.sha256(archive)},sort_keys=True))
