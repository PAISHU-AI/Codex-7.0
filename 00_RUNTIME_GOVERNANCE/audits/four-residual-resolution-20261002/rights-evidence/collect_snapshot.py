from pathlib import Path
import json,hashlib,urllib.request,concurrent.futures,datetime,difflib
OUT=Path(__file__).parent
PRE=Path('00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/rights-bulk-resume-04')
SHA='8ca22dba9a94f28898bbce59f2537ff4d87c747d'
def h(b):return hashlib.sha256(b).hexdigest()
def get(u):
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'PAISHU-bounded-rights-audit'}),timeout=30) as r: return r.read(),r.status
 except Exception as e:return str(e).encode(),getattr(e,'code',0)
items=[json.loads(l) for l in (PRE/'ITEMS213.jsonl').read_text().splitlines()]
proofs=[]
for item in items:
 for proof in item['complete_local_proof_reads']:
  p=Path(item['root'])/proof['path']; b=p.read_bytes()
  proofs.append({'skill_name':item['skill_name'],'path':str(p),'expected_sha256':proof['sha256'],'actual_sha256':h(b),'size':len(b),'matches':h(b)==proof['sha256'],'complete_read':True})
(OUT/'PROOFS267-RECHECK.json').write_text(json.dumps(proofs,indent=2)+'\n')
treeurl=f'https://api.github.com/repos/obra/superpowers/git/trees/{SHA}?recursive=1'
b,status=get(treeurl); tree=json.loads(b)
selected=[x for x in items if x['skill_name'].startswith('superpowers-')]
paths=['LICENSE']
for x in selected:
 prefix='skills/'+x['skill_name'][len('superpowers-'):]+ '/'
 paths += [n['path'] for n in tree['tree'] if n['path'].startswith(prefix) and n['type']=='blob']
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 results=list(ex.map(lambda p:(p,*get(f'https://raw.githubusercontent.com/obra/superpowers/{SHA}/{p}')),paths))
raw={p:(data,code) for p,data,code in results}
license_data,code=raw['LICENSE'];(OUT/'OFFICIAL-LICENSE.txt').write_bytes(license_data)
receipt={'schema':'paishu/bounded-official-upstream-observation-v1','observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'repo':'https://github.com/obra/superpowers','commit':SHA,'commit_kind':'current-main-observed-on-review-not-historical-intake','tree_url':treeurl,'tree_http_status':status,'tree_sha256':h(b),'tree_truncated':tree.get('truncated'),'selected_whole_skill_count':len(selected),'license':{'url':f'https://github.com/obra/superpowers/blob/{SHA}/LICENSE','http_status':code,'sha256':h(license_data),'notice_lines':[{'line':i,'text':l} for i,l in enumerate(license_data.decode().splitlines(),1)],'license_family':'MIT' if 'MIT License' in license_data.decode() else 'unknown'},'items':[]}
for x in selected:
 name=x['skill_name'];root=Path(x['root']);prefix='skills/'+name[len('superpowers-'):]+ '/'; local={n['path'] for n in x['inventory'] if n['type']=='file'};upstream={p[len(prefix):] for p in paths if p.startswith(prefix)}
 record={'skill_name':name,'canonical_root':str(root),'old_SKILL_sha256':x['SKILL_sha256'],'local_paths':sorted(local),'upstream_paths':sorted(upstream),'local_extra_paths':sorted(local-upstream),'upstream_extra_paths':sorted(upstream-local),'components':[],'historical_intake_proven':False,'whole_current_local_rights_proven':False,'raw_public_grant':False}
 for rel in sorted(local|upstream):
  loc=(root/rel).read_bytes() if rel in local else None
  data,code=raw.get(prefix+rel,(None,None));same=loc is not None and data is not None and loc==data
  component={'local_relative_path':rel,'local_sha256':h(loc) if loc is not None else None,'upstream_url':f'https://github.com/obra/superpowers/blob/{SHA}/{prefix}{rel}' if data is not None else None,'upstream_sha256':h(data) if data is not None else None,'http_status':code,'byte_equal':same,'upstream_complete_read':code==200,'local_complete_read':loc is not None,'notice_coverage':'official root MIT covers upstream repository file; local delta copyright provenance unknown' if not same else 'exact bytes of official MIT repository component; retain full root MIT notice in a future candidate'}
  if loc is not None and data is not None and code==200:
   diff=list(difflib.unified_diff(data.decode(errors='replace').splitlines(),loc.decode(errors='replace').splitlines(),fromfile='official-pinned',tofile='local',n=0))
   component['diff_line_count']=len(diff);component['local_changes_summary']=diff[:12]
  record['components'].append(component)
 record['exact_component_count']=sum(c['byte_equal'] for c in record['components']);record['local_component_count']=len(local)
 record['exact_original_replacement_candidate']=True if all(raw[p][1]==200 for p in paths if p.startswith(prefix)) and code==200 else False
 record['replacement_candidate_only_not_raw_grant']=True
 receipt['items'].append(record)
(OUT/'SUPERPOWERS6-OFFICIAL-COMPONENT-REVIEW.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'proofs':len(proofs),'hash_matches':sum(x['matches'] for x in proofs),'selected':[(x['skill_name'],x['exact_component_count'],x['local_component_count'],len(x['upstream_paths'])) for x in receipt['items']],'license_status':receipt['license']['http_status'],'license_hash':receipt['license']['sha256']}))
