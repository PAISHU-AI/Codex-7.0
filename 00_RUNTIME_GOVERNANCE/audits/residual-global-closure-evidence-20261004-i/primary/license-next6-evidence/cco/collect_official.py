from pathlib import Path
import json,hashlib,urllib.request,difflib
R=Path.cwd();O=Path(__file__).resolve().parent;G=R/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/primary/license15';net=[];sha=lambda b:hashlib.sha256(b).hexdigest()
def save(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def fetch(url,p):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PAISHU-bounded-license-six-review'}),timeout=25) as r:b=r.read(2000001);status=r.status
 assert len(b)<=2000000;save(p,b);net.append({'url':url,'status':status,'bytes':len(b),'sha256':sha(b),'path':str(p.relative_to(R))});return b
# Reuse fixed genuine official OpenAI tree; vercel-deploy not reviewed in old selected15.
ot=json.loads((G/'network/openai-skills-tree.json').read_text());assert not ot['truncated'];commit='49f948faa9258a0c61caceaf225e179651397431';prefix='skills/.curated/vercel-deploy/';off={}
for e in ot['tree']:
 if e['type']=='blob' and e['path'].startswith(prefix):
  rel=e['path'][len(prefix):];b=fetch('https://raw.githubusercontent.com/openai/skills/'+commit+'/'+e['path'],O/'official/vercel-deploy'/rel);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==e['sha'];off[rel]=b
print('vercel files',len(off))
repo='PAISHU-AI/Claude-design-html-to-pptx';pin='6f9fa6df806d072094fc6b8e3745b3ff309b18d9'
tree=json.loads(fetch('https://api.github.com/repos/'+repo+'/git/trees/'+pin+'?recursive=1',O/'official/html-to-editable-pptx-fixed-tree.json'));assert not tree['truncated']
local=R/'portable-runtime/.codex/skills/html-to-editable-pptx'
for e in tree['tree']:
 if e['type']!='blob':continue
 rel=e['path']
 if (local/rel).is_file():
  b=fetch('https://raw.githubusercontent.com/'+repo+'/'+pin+'/'+rel,O/'official/html-to-editable-pptx'/rel);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==e['sha']
print('html official paths',[(e['path'],e.get('size')) for e in tree['tree'] if e['type']=='blob'])
(O/'NETWORK-READSET.json').write_text(json.dumps(net,indent=2)+'\n')
for n in ['html-to-editable-pptx','vercel-deploy']:
 local=R/'portable-runtime/.codex/skills'/n;rows=[];parts=[]
 for p in sorted(local.rglob('*')):
  if not p.is_file():continue
  rel=str(p.relative_to(local));up=O/'official'/n/rel;b=p.read_bytes();a=up.read_bytes() if up.exists() else None
  rows.append({'path':rel,'local_sha256':sha(b),'official_sha256':sha(a) if a else None,'relation':'exact' if a==b else 'adapted' if a else 'local_only_unknown'})
  if a!=b:
   try:parts+=list(difflib.unified_diff((a or b'').decode().splitlines(True),b.decode().splitlines(True),fromfile='official/'+rel if a is not None else '/dev/null',tofile='local/'+rel))
   except UnicodeDecodeError:parts.append('Binary difference '+rel+'; exact hashes provided.\n')
 save(O/'comparisons'/(n+'.diff'),''.join(parts).encode());save(O/'comparisons'/(n+'.json'),(json.dumps(rows,indent=2)+'\n').encode());print(n,[(r['path'],r['relation']) for r in rows])
