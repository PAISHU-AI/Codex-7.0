from pathlib import Path
import json,urllib.request,hashlib,datetime
R=Path.cwd();O=Path(__file__).resolve().parent;repo='QuantumNous/new-api';network=[];sha=lambda b:hashlib.sha256(b).hexdigest()
def fetch(url,name,cap=3000000):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PAISHU-one-repo-fixed-license-check'}),timeout=25) as r:b=r.read(cap+1);status=r.status;resolved=r.url
 assert len(b)<=cap;p=O/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);network.append({'url':url,'resolved_url':resolved,'status':status,'bytes':len(b),'sha256':sha(b),'output':str(p.relative_to(R)),'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()});return b
c=json.loads(fetch('https://api.github.com/repos/'+repo+'/commits/HEAD','OFFICIAL-FIXED-COMMIT.json'));pin=c['sha'];t=json.loads(fetch('https://api.github.com/repos/'+repo+'/git/trees/'+c['commit']['tree']['sha']+'?recursive=1','OFFICIAL-FIXED-TREE.json'));assert not t['truncated'];blobs=[e for e in t['tree'] if e['type']=='blob'];legal=[e for e in blobs if '/' not in e['path'] and Path(e['path']).name.lower().startswith(('license','notice','copying','copyright'))]
for e in legal:
 b=fetch('https://raw.githubusercontent.com/'+repo+'/'+pin+'/'+e['path'],'official-legal/'+e['path'],1000000);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==e['sha']
# Official README is public upstream, only for explicit copyright/license applicability context.
for e in blobs:
 if e['path'] in ['README.md','README.en.md']:
  b=fetch('https://raw.githubusercontent.com/'+repo+'/'+pin+'/'+e['path'],'official-public/'+e['path'],1000000);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==e['sha']
local=R/'portable-runtime/.codex/skills/newapi/SKILL.md';b=local.read_bytes();gitsha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();matches=[e for e in blobs if e['sha']==gitsha];skills=[e for e in blobs if Path(e['path']).name.upper()=='SKILL.MD'];local_front=b[:b.index(b'\n---',4)+4];headers=[]
for f in ['LICENSE','LICENSE.txt','LICENSE.TXT','NOTICE.md','NOTICE.txt']:
 p=local.parent/f
 if p.exists() and not p.is_symlink():
  a=p.read_bytes();headers.append({'path':str(p.relative_to(R)),'bytes':len(a),'sha256':sha(a),'prefix_sha256':sha(a[:2048]),'prefix_bytes':min(len(a),2048)})
res={'official_repo':repo,'fixed_commit':pin,'tree_sha':t['sha'],'tree_entries':len(t['tree']),'official_root_legal_files':legal,'official_SKILL_paths':skills,'local_whole_skill_hash_only':{'path':str(local.relative_to(R)),'bytes':len(b),'sha256':sha(b),'git_blob_sha1':gitsha,'frontmatter_sha256':sha(local_front),'frontmatter_bytes':len(local_front)},'official_blobs_exactly_matching_local_whole_skill':matches,'local_legal_file_bindings':headers,'local_tutorial_body_used_as_content':False,'local_payload_uploaded':False,'network_egress':'Only official public repository/commit/tree/file paths','source_writes':0}
(O/'OFFICIAL-AND-LOCAL-BINDING.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');(O/'NETWORK-READSET.json').write_text(json.dumps(network,indent=2)+'\n');print(json.dumps({'commit':pin,'entries':len(t['tree']),'legal':[e['path'] for e in legal],'skill_paths':[e['path'] for e in skills],'local_exact_matches':[e['path'] for e in matches],'local_legal':headers},ensure_ascii=False))
