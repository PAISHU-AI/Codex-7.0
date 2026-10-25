from pathlib import Path
import urllib.request,json,hashlib,concurrent.futures
out=Path(__file__).parent; public=out/'public';public.mkdir(exist_ok=True);events=[]
def fetch(label,url):
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'PAISHU-bounded-component-provenance/1.0','Accept':'application/vnd.github+json' if 'api.github.com' in url else '*/*'})
  with urllib.request.urlopen(req,timeout=30) as r:raw=r.read();status=r.status
  p=public/label;p.write_bytes(raw);e={'url':url,'status':status,'saved_path':str(p.resolve()),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)};events.append(e);return raw
 except Exception as x:events.append({'url':url,'error':str(x)});return None
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 tasks=[('addy-tree.json','https://api.github.com/repos/addyosmani/agent-skills/git/trees/c1974de476a39cb002a3b8e51e6a7e8e57b808c6?recursive=1'),('anthropic-current-commit.json','https://api.github.com/repos/anthropics/claude-plugins-official/commits/main'),('motion-11.11.17.json','https://registry.npmjs.org/motion/11.11.17')]
 got=list(pool.map(lambda x:fetch(*x),tasks))
for label,raw in zip(['addy','anthropic','motion'],got):
 if raw:
  d=json.loads(raw)
  if label=='addy':print('ADDY PATHS',[r['path'] for r in d['tree'] if any(x in r['path'].lower() for x in ['license','notice','doubt','interview','refine'])])
  elif label=='anthropic':print('ANTHROPIC FIXED',d['sha'])
  else:print('MOTION',d.get('license'),d.get('repository'),d.get('dist'),d.get('dependencies'))
(out/'PUBLIC-FETCH-READSET.json').write_text(json.dumps(events,ensure_ascii=False,indent=2)+'\n')
