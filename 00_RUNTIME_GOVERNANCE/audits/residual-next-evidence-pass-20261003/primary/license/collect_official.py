import pathlib,json,hashlib,urllib.request,concurrent.futures,datetime,difflib,re
O=pathlib.Path(__file__).resolve().parent; W=pathlib.Path.cwd(); plan=json.loads((O/'PLAN-AND-READSET.json').read_text()); now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat(); sha=lambda b:hashlib.sha256(b).hexdigest()
cfg={
'i-have-adhd':('ayghri/i-have-adhd','58494af57962b2d7a996b4d419474380a299af5e','skills/i-have-adhd'),
'superpowers-verification-before-completion':('obra/superpowers','8ca22dba9a94f28898bbce59f2537ff4d87c747d','skills/verification-before-completion'),
'anthropic-frontend-design':('anthropics/skills','8a1541c4a3ffa5a20a5a91de0dcf3f0bab1d1ef4','skills/frontend-design'),
'anthropic-webapp-testing':('anthropics/skills','8a1541c4a3ffa5a20a5a91de0dcf3f0bab1d1ef4','skills/webapp-testing'),
'supabase-postgres-best-practices':('supabase/agent-skills','c9be0e931b7930f7d02126d04774d904c381e7d7','skills/supabase-postgres-best-practices')}
def get(url):
 at=now()
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PAISHU-bounded-license-review'}),timeout=25) as r:b=r.read(); status=r.status
  return {'url':url,'accessed_at':at,'http_status':status,'sha256':sha(b),'size':len(b)},b
 except Exception as e:return {'url':url,'accessed_at':at,'error':str(e)},None
jobs=[]
for rec in plan['selected']:
 name=rec['name']; repo,commit,prefix=cfg[name];root=W/rec['path']
 for f in sorted(root.rglob('*')):
  if not f.is_file() or f.is_symlink():continue
  rel=f.relative_to(root).as_posix()
  if name=='i-have-adhd' and rel=='LICENSE':remote='LICENSE'
  elif name.startswith('superpowers') and rel=='LICENSE':remote='LICENSE'
  elif rel in ['NOTICE.md','references/source-attribution.md'] or rel.startswith('references/semantic-routing'):continue
  else:remote=prefix+'/'+rel
  jobs.append((name,rel,remote,repo,commit,f))
 # explicit repository notices are read as scope evidence, never blanket grant
 for remote in ['LICENSE','NOTICE','NOTICE.md','THIRD_PARTY_NOTICES.md','README.md']:
  if name=='supabase-postgres-best-practices' or name.startswith('anthropic'):
   jobs.append((name,None,remote,repo,commit,None))
def fetch(j):
 name,rel,remote,repo,commit,f=j; e,b=get('https://raw.githubusercontent.com/'+repo+'/'+commit+'/'+remote)
 e.update({'asset':name,'upstream_path':remote,'commit':commit,'local_relative_path':rel})
 if f:e.update({'local_sha256':sha(f.read_bytes()),'local_size':f.stat().st_size,'exact_equal':b==f.read_bytes() if b else False})
 if b:
  dst=O/'official-bytes'/name/remote;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b); e['retained_evidence_path']=str(dst.relative_to(W))
  if f and b!=f.read_bytes():
   diff=''.join(difflib.unified_diff(b.decode('utf8',errors='replace').splitlines(True),f.read_text(errors='replace').splitlines(True),fromfile='official/'+remote,tofile=str(f.relative_to(W))))
   dest=O/'diffs'/name/(rel+'.diff');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(diff);e['full_diff_path']=str(dest.relative_to(W));e['diff_sha256']=sha(diff.encode())
 return e
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:results=list(pool.map(fetch,jobs))
(O/'OFFICIAL-BYTE-OBSERVATIONS.json').write_text(json.dumps({'collected_at':now(),'tool':'exec_command / Python urllib.request HTTPS read-only','evidence':results},ensure_ascii=False,indent=2)+'\n')
for n in cfg:
 a=[e for e in results if e['asset']==n];print(n,'compared',sum(e['local_relative_path'] is not None for e in a),'exact',sum(e.get('exact_equal',False) for e in a),'errors',sum('error'in e for e in a));print([(e['upstream_path'],e.get('http_status',e.get('error'))) for e in a if e['local_relative_path'] is None])
