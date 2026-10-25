import hashlib,json,re
from pathlib import Path
OUT=Path(__file__).resolve().parent
v2=json.loads((OUT/'STRUCTURE-V2-REDACTED.json').read_text())
ids={r['path_sha256'] for r in v2 if r['classification']=='unknown_legacy_structure' and r['v1_difference_status']=='different'}
assert len(ids)==4
root=Path.cwd()/'portable-runtime/.codex/memories';live=Path('/Users/hinchamtsang/.codex/memories')
# Project governance JSON only; never read candidate memory bodies or source paths.
projroots=[Path('00_RUNTIME_GOVERNANCE/remediation/same-session-memory-fusion-review-20260822'),Path('00_RUNTIME_GOVERNANCE/remediation/memory-generation-loop-root-fix-20260822'),Path('00_RUNTIME_GOVERNANCE/remediation/memory-reconciliation-v9-successor-20260821')]
docs={p:p.read_text() for d in projroots for p in d.glob('*.json') if p.is_file() and not p.is_symlink()}
rows=[]
for sub in ['rollout_summaries','skills']:
 for p in (root/sub).rglob('*'):
  if not p.is_file() or p.is_symlink():continue
  rel=p.relative_to(root);h=hashlib.sha256(rel.as_posix().encode()).hexdigest()
  if h not in ids:continue
  a=p.read_text();b=(live/rel).read_text();ah=hashlib.sha256(a.encode()).hexdigest();bh=hashlib.sha256(b.encode()).hexdigest()
  src=re.findall(r'(?m)^source_hash:\s*[\x22\x27]?(?:sha256:)?([a-f0-9]{64})',a)
  schemas=re.findall(r'(?m)^schema_version:\s*([a-zA-Z0-9/_-]{1,100})\s*$',a)
  references=[]
  for doc,text in docs.items():
   kinds=[]
   if rel.as_posix() in text or p.name in text:kinds.append('target_path_reference')
   if ah in text:kinds.append('current_portable_hash_reference')
   if bh in text:kinds.append('current_live_hash_reference')
   if any(s in text for s in src):kinds.append('declared_source_hash_reference')
   if kinds:references.append({'project_document':str(doc),'document_sha256':hashlib.sha256(text.encode()).hexdigest(),'match_kinds':kinds})
  rows.append({'path_sha256':h,'category':sub,'schemas':schemas,'source_hash_present':bool(src),'source_hash_matches_current_live':bh in src,'live_verbatim_substring_of_portable':b in a,'both_have_thread_metadata_somewhere':all(all(re.search(r'(?m)^'+k+r':',t) for k in ['thread_id','updated_at','cwd','rollout_path']) for t in [a,b]),'portable_sha256':ah,'live_sha256':bh,'portable_unchanged_v1':any(r['side']=='portable' and r['path_sha256']==h and r['content_sha256']==ah for r in v2),'live_unchanged_v1':any(r['side']=='live' and r['path_sha256']==h and r['content_sha256']==bh for r in v2),'classification':'project_review_wrapper_claim_source_partially_verifiable' if schemas else 'unknown_memory_skill_origin','project_reference_matches':references,'generator_verified':False,'historical_user_authorization_verified':False,'semantic_validity_verified':False})
result={'schema':'paishu-memory-unknown-readback-v3','mutation_authority':False,'bounded_differing_paths':4,'files_read':8,'sessions_read':False,'rollout_paths_followed':False,'memory_skill_invoked':False,'raw107_preserved':True,'project_json_files_checked':len(docs),'rows':rows}
(OUT/'UNKNOWN-V3-EVIDENCE.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'rows':[{'id':r['path_sha256'],'schemas':r['schemas'],'source_hash_matches_live':r['source_hash_matches_current_live'],'project_matches':r['project_reference_matches']} for r in rows]},indent=2))
