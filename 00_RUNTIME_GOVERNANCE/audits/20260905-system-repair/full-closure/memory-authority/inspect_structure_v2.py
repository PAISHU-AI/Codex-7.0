"""Bounded structure-only classification. Never follows rollout_path or sessions.
Only key presence and whitelist markers leave this process; no body text/values.
"""
import collections, hashlib, json, re, datetime
from pathlib import Path
OUT=Path(__file__).resolve().parent
roots={'portable':Path.cwd()/'portable-runtime/.codex/memories','live':Path('/Users/hinchamtsang/.codex/memories')}
original=json.loads((OUT/'REDACTED-INVENTORY.json').read_text())
by_hash={r['path_sha256']:r for r in original}
keys=['thread_id','updated_at','rollout_path','cwd','schema_version','source','generator','generated_by','name','description']
rows=[]
for side,root in roots.items():
 for sub in ['rollout_summaries','skills']:
  for p in sorted((root/sub).rglob('*')):
   if not p.is_file() or p.is_symlink():continue
   rel=p.relative_to(root).as_posix(); h=hashlib.sha256(rel.encode()).hexdigest()
   found=set(); delimiters=0; explicit=False; lines=0
   with p.open(errors='replace') as f:
    for i,line in enumerate(f):
     if i>=80:break
     lines=i+1
     for k in keys:
      if re.match(r'^[#*\s`-]*'+k+r'\s*[:=]',line):found.add(k)
     if line.strip()=='---':delimiters+=1
     if re.match(r'^\s*(?:generator|generated_by)\s*:\s*["\']?(?:codex|openai)["\']?\s*$',line,re.I):explicit=True
   quartet={'thread_id','updated_at','rollout_path','cwd'}<=found
   cls='host_generated_candidate_structure' if sub=='rollout_summaries' and quartet else 'unknown_legacy_structure'
   raw=p.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
   baseline=by_hash.get(h,{}).get(side)
   rows.append({'side':side,'path_sha256':h,'path_category':sub,'classification':cls,'metadata_keys_present':sorted(found),'thread_metadata_quartet':quartet,'skill_frontmatter_name_description':sub=='skills' and {'name','description'}<=found and delimiters>=2,'explicit_host_generator_marker':explicit,'inspected_lines_max':80,'actual_lines_inspected':lines,'content_sha256':digest,'unchanged_from_v1':bool(baseline and baseline['content_sha256']==digest),'v1_difference_status':by_hash.get(h,{}).get('status','new_since_v1')})
summary={'schema':'paishu-memory-authority-structure-v2','created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'mutation_authority':False,'structure_keys_parsed':True,'body_values_exported':False,'sessions_accessed':False,'rollout_path_followed':False,'authorship_proven':False,'content_validity_assessed':False,'aggregate_exact_names':['MEMORY.md','memory_summary.md','raw_memories.md'],'aggregate_authorship':'Host interface surface by current platform instruction; historical authorship not proven','all_inspected_files_unchanged_from_v1':all(r['unchanged_from_v1'] for r in rows),'roots':{}}
for side in roots:
 rr=[r for r in rows if r['side']==side]
 summary['roots'][side]={'structure_candidates':sum(r['classification']=='host_generated_candidate_structure' for r in rr),'unknown_legacy_structure':sum(r['classification']=='unknown_legacy_structure' for r in rr),'rollout_unknown':sum(r['path_category']=='rollout_summaries' and r['classification']=='unknown_legacy_structure' for r in rr),'memory_skills_unknown':sum(r['path_category']=='skills' and r['classification']=='unknown_legacy_structure' for r in rr),'explicit_generator_markers':sum(r['explicit_host_generator_marker'] for r in rr),'recognized_skill_frontmatter':sum(r['skill_frontmatter_name_description'] for r in rr)}
summary['difference_path_structure']={}
for old in original:
 if old['status']=='same':continue
 rr=[r for r in rows if r['path_sha256']==old['path_sha256']]
 if old['category']=='host_generated_aggregate':label='aggregate_named_platform_surface'
 elif rr and all(r['classification']=='host_generated_candidate_structure' for r in rr):label='host_generated_candidate_structure'
 else:label='unknown_legacy_structure'
 summary['difference_path_structure'][label]=summary['difference_path_structure'].get(label,0)+1
for name,obj in [('STRUCTURE-V2-SUMMARY.json',summary),('STRUCTURE-V2-REDACTED.json',rows)]:
 (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
