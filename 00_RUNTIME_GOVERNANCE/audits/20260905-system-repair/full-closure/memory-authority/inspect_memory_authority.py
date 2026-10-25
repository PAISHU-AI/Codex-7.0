"""Read-only memory inventory; writes only redacted diagnostic evidence beside script.
Never reads sessions or parses memory contents. SHA256 streams identify bytes only.
"""
import ast, collections, datetime, fnmatch, hashlib, json, os, stat, subprocess
from pathlib import Path
PROJECT=Path.cwd()
OUT=Path(__file__).resolve().parent
ROOTS={'portable':PROJECT/'portable-runtime/.codex/memories','live':Path('/Users/hinchamtsang/.codex/memories')}
module=ast.parse((PROJECT/'scripts/audit_portable_runtime.py').read_text())
EXCLUDES=next(ast.literal_eval(n.value) for n in module.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='DIFF_EXCLUDES' for t in n.targets))
def digest_file(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def category(rel):
 p=Path(rel)
 if rel in {'MEMORY.md','memory_summary.md','raw_memories.md'}:return 'host_generated_aggregate'
 if p.parts[0]=='rollout_summaries':return 'host_generated_rollout'
 if p.parts[0]=='skills':return 'host_memory_skill'
 if p.parts[:3]==('extensions','ad_hoc','notes'):return 'user_note_append_surface'
 if p.parts[0]=='extensions':return 'legacy_extension_manual_check'
 return 'other_manual_check'
def inventory(root):
 result={}; rejected=[]
 def walk(path,parts=()):
  for e in sorted(os.scandir(path),key=lambda x:x.name):
   rel='/'.join((*parts,e.name));p=Path(e.path)
   if e.name=='.git':continue
   if e.is_symlink():rejected.append({'path_sha256':hashlib.sha256(rel.encode()).hexdigest(),'type':'symlink'});continue
   if e.is_dir(follow_symlinks=False):walk(p,(*parts,e.name));continue
   if not e.is_file(follow_symlinks=False):rejected.append({'path_sha256':hashlib.sha256(rel.encode()).hexdigest(),'type':'nonregular'});continue
   s=e.stat(follow_symlinks=False)
   result[rel]={'category':category(rel),'path_sha256':hashlib.sha256(rel.encode()).hexdigest(),'content_sha256':digest_file(p),'size':s.st_size,'mode':stat.S_IMODE(s.st_mode),'mtime_ns':s.st_mtime_ns,'audit_included':not any(fnmatch.fnmatch(part,x) for part in rel.split('/') for x in EXCLUDES)}
 walk(root)
 return result,rejected
first={};reject={}
for k,r in ROOTS.items():first[k],reject[k]=inventory(r)
second={k:inventory(r)[0] for k,r in ROOTS.items()}
stable=first==second
rows=[]
for p in sorted(set(first['portable'])|set(first['live'])):
 a,b=first['portable'].get(p),first['live'].get(p)
 status='portable_only' if b is None else 'live_only' if a is None else 'same' if (a['content_sha256'],a['mode'],a['size'])==(b['content_sha256'],b['mode'],b['size']) else 'different'
 rows.append({'path_sha256':hashlib.sha256(p.encode()).hexdigest(),'category':category(p),'status':status,'audit_included':(a or b)['audit_included'],'portable':a,'live':b})
cmd=['diff','-qr']
for e in EXCLUDES:cmd+=['-x',e]
cmd += [str(ROOTS['live']),str(ROOTS['portable'])]
r=subprocess.run(cmd,capture_output=True,text=True)
legacy=[]
for line in r.stdout.splitlines():
 rel=''; side='';typ='unknown'
 if line.startswith('Only in '):
  parent,name=line[len('Only in '):].rsplit(': ',1)
  for k,root in ROOTS.items():
   if parent==str(root) or parent.startswith(str(root)+'/'):
    rel=str((Path(parent)/name).relative_to(root));side=k;break
  typ='only_in_directory' if (ROOTS[side]/rel).is_dir() else 'only_in_file'
 elif line.startswith('Files '):
  prefix='Files '+str(ROOTS['live'])+'/'
  if line.startswith(prefix):rel=line[len(prefix):].split(' and '+str(ROOTS['portable'])+'/',1)[0]
  typ='same_path_content_difference'
 legacy.append({'line_sha256':hashlib.sha256(line.encode()).hexdigest(),'path_sha256':hashlib.sha256(rel.encode()).hexdigest(),'category':category(rel) if rel else 'unparsed','type':typ,'side':side})
def counts(rows,key):return dict(sorted(collections.Counter(x[key] for x in rows).items()))
summary={'schema':'paishu-memory-authority-readonly-v1','created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'mutation_authority':False,'memory_contents_parsed':False,'sessions_accessed':False,'two_inventory_passes_stable':stable,'excludes':EXCLUDES,'rejected_entries':reject,'legacy_diff':{'exit_code':r.returncode,'stderr_bytes':len(r.stderr.encode()),'total_lines':len(legacy),'categories':counts(legacy,'category'),'types':counts(legacy,'type')},'regular_file_inventory':{},'differences':{}}
for k in ROOTS:
 vals=list(first[k].values());summary['regular_file_inventory'][k]={'non_git_files':len(vals),'audit_included_files':sum(x['audit_included'] for x in vals),'categories':counts(vals,'category')}
for scope,rr in [('settlement_non_git',rows),('audit_excludes', [x for x in rows if x['audit_included']])]:
 dif=[x for x in rr if x['status']!='same']
 summary['differences'][scope]={'total':len(dif),'statuses':counts(dif,'status'),'categories':counts(dif,'category'),'by_category':{c:counts([x for x in dif if x['category']==c],'status') for c in sorted(set(x['category'] for x in dif))}}
for name,obj in [('SUMMARY.json',summary),('REDACTED-INVENTORY.json',rows),('LEGACY-DIFF-REDACTED.json',legacy)]:
 (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
