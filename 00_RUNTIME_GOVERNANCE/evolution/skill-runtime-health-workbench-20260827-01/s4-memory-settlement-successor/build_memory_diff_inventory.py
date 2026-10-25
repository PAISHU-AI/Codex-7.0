#!/usr/bin/env python3
"""Build a metadata-only Portable/Live memory difference inventory."""
import hashlib,json,os,re,stat
from pathlib import Path
ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');OUT=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s4-memory-settlement-successor';P=ROOT/'portable-runtime/.codex/memories';L=Path('/Users/hinchamtsang/.codex/memories')
RISK=re.compile(r'(?i)(token|secret|password|passwd|credential|cookie|session|oauth|api[-_.]?key|private[-_.]?key|\.env)')
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return 'sha256:'+h.hexdigest()
def scan(root):
 out={};unsafe=[]
 def walk(d,rel):
  entries=sorted(os.scandir(d),key=lambda x:x.name)
  for e in entries:
   child=rel/e.name
   if '.git' in child.parts:continue
   p=Path(e.path);st=e.stat(follow_symlinks=False)
   if e.is_symlink():unsafe.append({'relative_path':child.as_posix(),'reason':'symlink'});out[child.as_posix()]={'type':'symlink','mode':stat.S_IMODE(st.st_mode),'size':st.st_size};continue
   if e.is_dir(follow_symlinks=False):walk(p,child);continue
   if not e.is_file(follow_symlinks=False):unsafe.append({'relative_path':child.as_posix(),'reason':'special'});out[child.as_posix()]={'type':'special','mode':stat.S_IMODE(st.st_mode),'size':st.st_size};continue
   out[child.as_posix()]={'type':'file','sha256':sha(p),'mode':stat.S_IMODE(st.st_mode),'size':st.st_size}
 walk(root,Path());return out,unsafe
p,pu=scan(P);l,lu=scan(L);rows=[]
for rel in sorted(set(p)|set(l)):
 a=p.get(rel);b=l.get(rel)
 if a is None:kind='live-only'
 elif b is None:kind='portable-only'
 elif a['type']!='file' or b['type']!='file':kind='type-symlink-unsafe'
 elif a['sha256']!=b['sha256']:kind='content-different'
 elif a['mode']!=b['mode']:kind='mode-different'
 else:continue
 disposition={'live-only':'preserve-live-review-portable-candidate','portable-only':'review-portable-to-live-mirror','content-different':'manual-conflict-review','mode-different':'review-portable-mode-mirror','type-symlink-unsafe':'blocked-unsafe'}[kind]
 rows.append({'relative_path':rel,'classification':kind,'path_risk':bool(RISK.search(rel)),'portable':a,'live':b,'disposition':disposition,'content_review_required':kind!='type-symlink-unsafe'})
counts={k:sum(x['classification']==k for x in rows) for k in ('portable-only','live-only','content-different','mode-different','type-symlink-unsafe')}
digest='sha256:'+hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()
payload={'schema_version':'paishu-skill-health/memory-difference-inventory-v1','portable_root':str(P),'live_root':str(L),'scanned_portable':len(p),'scanned_live':len(l),'difference_count':len(rows),'classification_counts':counts,'review_set_digest':digest,'mutation_target_binding_digest':None,'unsafe_entries':pu+lu,'rows':rows,'contents_exposed':False,'mutation_authority':False}
(OUT/'MEMORY-DIFFERENCE-INVENTORY.json').write_text(json.dumps(payload,indent=2,sort_keys=True)+'\n')
print(json.dumps({'difference_count':len(rows),'counts':counts,'review_set_digest':digest,'path_risk':sum(x['path_risk'] for x in rows)},sort_keys=True))
