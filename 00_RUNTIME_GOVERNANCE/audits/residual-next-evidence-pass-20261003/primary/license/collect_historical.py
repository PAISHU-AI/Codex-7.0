import pathlib,json,urllib.request,hashlib,datetime,difflib,concurrent.futures
O=pathlib.Path(__file__).resolve().parent;matches=json.loads((O/'HISTORICAL-MATCHES.json').read_text());jobs=[]
for m in matches:
 n=m['asset'];repo='anthropics/skills' if n.startswith('anthropic') else 'supabase/agent-skills';prefix='skills/frontend-design' if n.startswith('anthropic') else 'skills/supabase-postgres-best-practices';root=pathlib.Path('portable-runtime/.codex/skills')/n
 for f in sorted(root.rglob('*')):
  if f.is_file():jobs.append((m,repo,prefix+'/'+f.relative_to(root).as_posix(),f))
 for p in ['LICENSE','NOTICE','NOTICE.md','THIRD_PARTY_NOTICES.md','README.md']:jobs.append((m,repo,p,None))
def work(j):
 m,repo,p,f=j;u='https://raw.githubusercontent.com/'+repo+'/'+m['commit']+'/'+p;e={'asset':m['asset'],'commit':m['commit'],'url':u,'upstream_path':p,'accessed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'PAISHU-bounded-license-review'}),timeout=20) as r:b=r.read();e['http_status']=r.status
 except Exception as x:e['error']=str(x);return e
 dest=O/'official-historical'/m['asset']/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);e.update({'sha256':hashlib.sha256(b).hexdigest(),'size':len(b),'retained_evidence_path':str(dest)})
 if f:
  e.update({'local_path':str(f),'local_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'exact_equal':f.read_bytes()==b})
  if not e['exact_equal']:
   diff=''.join(difflib.unified_diff(b.decode().splitlines(True),f.read_text().splitlines(True),fromfile=u,tofile=str(f)));dest=O/'historical-diffs'/m['asset']/(f.name+'.diff');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(diff);e['diff_path']=str(dest)
 return e
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:res=list(pool.map(work,jobs))
(O/'HISTORICAL-BYTE-OBSERVATIONS.json').write_text(json.dumps(res,indent=2)+'\n')
for m in matches:
 a=[x for x in res if x['asset']==m['asset']];print(m['asset'],'exact',sum(x.get('exact_equal',False) for x in a),'diff',[(x.get('local_path'),x.get('diff_path')) for x in a if x.get('local_path') and not x.get('exact_equal')]);print([(x['upstream_path'],x.get('http_status',x.get('error'))) for x in a if not x.get('local_path')])
