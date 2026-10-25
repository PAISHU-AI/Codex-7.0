#!/usr/bin/env python3
from __future__ import annotations
import hashlib, importlib.util, json, os, stat
from pathlib import Path

PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE '); ROOT=Path(__file__).resolve().parent
SOURCE=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/build_package20.py'
OLD_PLAN=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2/PRINT-IMAGE-PORTABLE-TREE-PLAN.json'
TREE=PROJECT/'portable-runtime/.codex/skills/print-image-reconstruction'; REFRESHED=ROOT/'PRINT-IMAGE-EXACT8-EXCLUSION-PROFILE.json'; STAGE=ROOT/'temp-current-exact6'
sha=lambda b:hashlib.sha256(b).hexdigest(); canon=lambda v:json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
old=json.loads(OLD_PLAN.read_text()); rows=[]
for path in sorted(TREE.rglob('*')):
    if path.is_symlink(): raise RuntimeError('print tree symlink')
    if path.is_file(): rows.append({'path':path.relative_to(TREE).as_posix(),'sha256':sha(path.read_bytes()),'bytes':path.stat().st_size,'mode':stat.S_IMODE(path.stat().st_mode)})
if len(rows)!=8 or {x['path'] for x in rows}!={x['path'] for x in old['files']}: raise RuntimeError('print exact8 scope drift')
tree_digest=sha(canon([{'path':x['path'],'sha256':x['sha256'],'bytes':x['bytes']} for x in rows])); refreshed=dict(old); refreshed['files']=rows; refreshed['candidate_tree_digest']=tree_digest; refreshed['plan_digest']=sha(canon({k:v for k,v in refreshed.items() if k!='plan_digest'})); REFRESHED.write_text(json.dumps(refreshed,ensure_ascii=False,sort_keys=True,indent=2)+'\n'); os.chmod(REFRESHED,0o600)
spec=importlib.util.spec_from_file_location('accepted_package20_builder_final',SOURCE); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); module.STAGE=STAGE; module.PRINT=REFRESHED; module.EXPECTED['print_tree']=tree_digest; module.main()
