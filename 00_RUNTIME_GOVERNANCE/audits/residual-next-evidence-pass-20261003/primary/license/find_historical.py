import urllib.request,json,pathlib,re,hashlib,datetime,concurrent.futures
O=pathlib.Path(__file__).resolve().parent;configs=[('anthropic-frontend-design','anthropics/skills','skills/frontend-design/SKILL.md'),('supabase-postgres-best-practices','supabase/agent-skills','skills/supabase-postgres-best-practices/SKILL.md')]
def fetch(u):
 with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'PAISHU-bounded-license-review'}),timeout=20) as r:return r.read()
def normalize(s):return re.sub(r'^name: .*$', 'name: NORMALIZED',s,flags=re.M).strip()
reports=[]
for n,repo,path in configs:
 url='https://api.github.com/repos/'+repo+'/commits?path='+path+'&per_page=20';hist=json.loads(fetch(url));(O/(n+'-official-history.json')).write_text(json.dumps({'url':url,'accessed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commits':hist},indent=2));local=(pathlib.Path('portable-runtime/.codex/skills')/n/'SKILL.md').read_text()
 def candidate(c):
  try:b=fetch('https://raw.githubusercontent.com/'+repo+'/'+c['sha']+'/'+path);return c,b
  except Exception:return c,None
 selected=None
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
  for c,b in p.map(candidate,hist):
   if b and normalize(b.decode())==normalize(local):selected=(c,b);break
 if selected:
  c,b=selected; d=O/'official-historical'/n;d.mkdir(parents=True,exist_ok=True);(d/'SKILL.md').write_bytes(b);report={'asset':n,'commit':c['sha'],'commit_date':c['commit']['committer']['date'],'sha256':hashlib.sha256(b).hexdigest(),'name_normalized_equal':True,'historical_candidates_max':20,'url':'https://github.com/'+repo+'/blob/'+c['sha']+'/'+path}
 else:report={'asset':n,'match':None,'historical_candidates_max':20}
 reports.append(report);print(report,flush=True)
(O/'HISTORICAL-MATCHES.json').write_text(json.dumps(reports,indent=2)+'\n')
