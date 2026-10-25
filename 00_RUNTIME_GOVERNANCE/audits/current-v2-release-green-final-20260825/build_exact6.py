#!/usr/bin/env python3
from __future__ import annotations
import hashlib,importlib.util,json,os,stat
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');R=Path(os.environ.get('PAISHU_BUILD_ROOT',Path(__file__).resolve().parent));S=P/'00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/build_package20.py';O=P/'00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2/PRINT-IMAGE-PORTABLE-TREE-PLAN.json';T=P/'portable-runtime/.codex/skills/print-image-reconstruction';F=R/'PRINT-IMAGE-EXACT8-EXCLUSION-PROFILE.json';G=R/'temp-current-exact6'
h=lambda b:hashlib.sha256(b).hexdigest();c=lambda v:json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode();o=json.loads(O.read_text());rows=[]
for p in sorted(T.rglob('*')):
    if p.is_symlink():raise RuntimeError('symlink')
    if p.is_file():rows.append({'path':p.relative_to(T).as_posix(),'sha256':h(p.read_bytes()),'bytes':p.stat().st_size,'mode':stat.S_IMODE(p.stat().st_mode)})
if len(rows)!=8 or {x['path'] for x in rows}!={x['path'] for x in o['files']}:raise RuntimeError('scope')
d=h(c([{'path':x['path'],'sha256':x['sha256'],'bytes':x['bytes']} for x in rows]));f=dict(o);f['files']=rows;f['candidate_tree_digest']=d;f['plan_digest']=h(c({k:v for k,v in f.items() if k!='plan_digest'}));F.write_text(json.dumps(f,ensure_ascii=False,sort_keys=True,indent=2)+'\n');os.chmod(F,0o600)
q=importlib.util.spec_from_file_location('final_builder',S);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);m.STAGE=G;m.PRINT=F;m.EXPECTED['print_tree']=d;m.main()
