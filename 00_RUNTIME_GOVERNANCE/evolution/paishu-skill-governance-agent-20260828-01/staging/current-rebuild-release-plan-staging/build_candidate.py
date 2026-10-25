#!/usr/bin/env python3
import importlib.util,json,shutil,sys,tempfile
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[5]
SCRIPTS=PROJECT/"scripts";sys.path.insert(0,str(SCRIPTS))
spec=importlib.util.spec_from_file_location("builder",SCRIPTS/"build_current_package.py");B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
from current_package_contract import INCLUDED_PATHS,PACKAGE_NAME
ROOT=Path(__file__).resolve().parent;OUT=ROOT/"candidate-current";OUT.mkdir(parents=True,exist_ok=True)
for child in list(OUT.iterdir()):
 if child.is_file() and not child.is_symlink():child.unlink()
 else:raise SystemExit("candidate_output_not_empty_safe")
with tempfile.TemporaryDirectory(prefix="candidate-build-",dir=ROOT) as td:
 stage=Path(td);payload=stage/PACKAGE_NAME;payload.mkdir()
 for rel in INCLUDED_PATHS:B.copy_item(PROJECT/rel,payload/rel)
 managed=payload/"portable-runtime/.codex/skills/.system"
 if managed.exists():shutil.rmtree(managed)
 B.write_condensed_runtime_memory(payload);B.write_packaged_system_prompts(payload);B.scrub_package_brand_tree(payload)
 archive=OUT/f"{PACKAGE_NAME}.zip";B.write_archive(payload,archive)
 (OUT/f"{PACKAGE_NAME}.SHA256.txt").write_text(f"{B.sha256(archive)}  {archive.name}\n",encoding="utf-8")
B.write_external_installer(OUT);B.write_external_runtime_prompt(OUT)
print(json.dumps({"output":str(OUT),"files":sorted(p.name for p in OUT.iterdir())},sort_keys=True))
