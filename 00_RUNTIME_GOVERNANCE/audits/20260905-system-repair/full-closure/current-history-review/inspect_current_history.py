import hashlib,json,re,zipfile,collections
from pathlib import Path
OUT=Path(__file__).resolve().parent;project=Path.cwd();zip_path=project/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
def sha_file(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
base='00_RUNTIME_GOVERNANCE/remediation/'
prefixes=[base+x for x in [
'authority-hierarchy-p0-p4-20260721/g08-union-preflight/run-20260721-085800/candidate-portable-memory/portable-memory/',
'g10-release-successor-20260821/staging-memory-union/candidate/',
'memory-merge-candidate-20260728-phase1/review/same-path-conflict-variants/',
'memory-merge-candidate-20260728-phase1-corrected/review/same-path-conflict-variants/',
'motion-kimi-final-closure-20260803/G08-lossless-candidate/portable-memory/',
'memory-merge-candidate-20260728-phase1/candidate/live-only-to-portable/',
'memory-merge-candidate-20260728-phase1-corrected/candidate/live-only-to-portable/',
'memory-merge-candidate-20260728-phase3-manual-candidates/candidate/skills/',
'memory-merge-candidate-20260728-phase5-rebased-candidates/candidate/skills/']]
exact=[base+'same-session-memory-fusion-review-20260822/'+x for x in ['MEMORY.candidate.md','MEMORY.candidate-v2.md','FUSED-CANDIDATES.md']]
old=json.loads((OUT.parent/'memory-authority/REDACTED-INVENTORY.json').read_text());canon_hashes={r['portable']['content_sha256'] for r in old if r['portable']};live_old_hashes={r['live']['content_sha256'] for r in old if r['live']}
rows=[];outside=[]
with zipfile.ZipFile(zip_path) as z:
 names=[n for n in z.namelist() if not n.endswith('/')];assert all(n.startswith('PAISHU-Codex-Current/') for n in names)
 for n in names:
  rel=n.removeprefix('PAISHU-Codex-Current/');pref=next((x for x in prefixes if rel.startswith(x)),None)
  possible=('/rollout_summaries/' in rel or '/memories/' in rel or '/portable-memory/' in rel or re.search(r'/(?:MEMORY|memory_summary|raw_memories)(?:[._-].*)?\.md$',rel))
  if not pref and rel not in exact:
   if possible:outside.append(rel)
   continue
  data=z.read(n);h=hashlib.sha256(data).hexdigest();src=project/rel;t=data.decode('utf-8',errors='replace')
  typ='aggregate_named' if Path(rel).name in {'MEMORY.md','memory_summary.md','raw_memories.md'} else 'rollout_summary' if '/rollout_summaries/' in rel else 'user_note_copy' if '/extensions/ad_hoc/notes/' in rel else 'memory_skill_candidate' if '/skills/' in rel else 'memory_candidate_document' if rel in exact else 'other_history_payload_manual_check'
  rows.append({'zip_member':n,'source_relative_path':rel,'source_path_sha256':hashlib.sha256(rel.encode()).hexdigest(),'prefix_or_exact':pref or rel,'category':typ,'zip_sha256':h,'bytes':len(data),'project_source_exists':src.is_file() and not src.is_symlink(),'project_source_sha256':sha_file(src) if src.is_file() and not src.is_symlink() else None,'matches_prior_canonical_memory_hash':h in canon_hashes,'matches_prior_live_memory_hash':h in live_old_hashes,'thread_summary_structure':all(re.search(r'(?m)^'+k+r':',t) for k in ['thread_id','updated_at','cwd','rollout_path']),'skill_frontmatter_structure':all(re.search(r'(?m)^'+k+r':',t) for k in ['name','description']),'mutation_authority':False})
summary={'schema':'paishu-current-historical-memory-review-v1','mutation_authority':False,'zip_sha256':sha_file(zip_path),'all_zip_members_enumerated':len(names),'selected_history_payload_files':len(rows),'categories':dict(collections.Counter(r['category'] for r in rows)),'all_selected_source_hashes_match_zip':all(r['project_source_sha256']==r['zip_sha256'] for r in rows),'matches_prior_canonical_hash':sum(r['matches_prior_canonical_memory_hash'] for r in rows),'matches_prior_live_hash':sum(r['matches_prior_live_memory_hash'] for r in rows),'candidate_prefixes':[],'exact_file_exclusions':exact,'uncovered_name_candidates':outside,'unique_canonical_source_claim':False}
for pref in prefixes:
 rr=[r for r in rows if r['prefix_or_exact']==pref];canonical=json.dumps(sorted((r['source_relative_path'][len(pref):],r['zip_sha256'],r['bytes']) for r in rr),separators=(',',':')).encode()
 summary['candidate_prefixes'].append({'source_relative_prefix':pref,'zip_file_count':len(rr),'payload_sha256':hashlib.sha256(canonical).hexdigest(),'digest_algorithm':'sha256 canonical compact JSON sorted relative-path/content-sha256/size tuples','category_counts':dict(collections.Counter(r['category'] for r in rr))})
(OUT/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n');(OUT/'MEMBERS.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(summary,indent=2))
