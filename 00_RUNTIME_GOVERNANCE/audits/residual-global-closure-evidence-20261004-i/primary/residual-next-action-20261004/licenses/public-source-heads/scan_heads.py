from pathlib import Path
import json,hashlib,re,os,stat,datetime
R=Path.cwd();O=Path(__file__).resolve().parent;S=R/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';B=S.read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest();EXPECTED='64f6b9abda5a33394331e977291a27a8cebc55de4e972a8ae3dcc0f27041b352';assert sha(B)==EXPECTED;rows=json.loads(B)['records'];old=json.loads((O.parent/'SELECTED.json').read_text());excluded_names=set(old['known_repeat_exclusions']);canonical=R/'portable-runtime/.codex/skills'
def js(name,d):(O/name).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def symlink_component(p):
 for q in [p,*p.parents]:
  if q==R.parent:break
  if q.is_symlink():return str(q.relative_to(R)) if q.is_relative_to(R) else str(q)
 return None
policy={'schema_version':'cco-public-heads-allowread-v1','purpose':'New directory header/explicit-origin URL field scope; old9 metadata results unchanged','limits':{'frontmatter_max_bytes':8192,'frontmatter_max_lines':80,'README_prefix_max_bytes':2048,'README_prefix_max_lines':24,'source_attribution_prefix_max_bytes':4096,'source_attribution_prefix_max_lines':48,'license_prefix_max_bytes':2048,'license_prefix_max_lines':32,'URL_matcher_max_file_bytes':131072,'URL_matcher_max_matches_per_file':12,'new_official_asset_candidates_max':12},'allowed_filenames':['SKILL.md','README.md','references/source-attribution.md','LICENSE','LICENSE.txt','LICENSE.TXT','NOTICE.md','NOTICE.txt'],'non_content_prerequisites':['record local_use_ok must be true','record exact path below canonical skills','no symlink component in root or file','no declared safety/private/secret hold in source-review metadata','no paths under KB/SOURCE/archive/Home/account/session/codex dynamic state'],'frontmatter_fields':['name','description','license','metadata author/version/source/upstream/repository/source_url','any explicit top-level source/upstream/repository/source_url'],'URL_only_matching':'Bounded local matching may inspect allowed public-file lines, but records only URL, line number, provenance-label enum and match hash. No tutorial/code/body is emitted or forwarded. Functional docs/examples/library URLs alone are not upstream provenance.','source_scope_rule':'Only explicit source/upstream/repository/original statements may nominate an official repo; folder/name/function similarity is never used.','private_hold_rule':'If confidential/private/safety_hold metadata appears, stop that asset and do not read README/NOTICE/source/body.','network_payload':'Only public project/repository/version/license information for explicit upstream candidate','all_source_live_current_queue_memory_root_ui_hook_writes':0,'no_full_tutorial_body_output_or_read_to_assistant':True,'mutation_authority':False}
js('ALLOWREAD-POLICY.json',policy)
coverage=[];allow=[];denied=[];missing=[]
for r in rows:
 n=r['name'];root=R/r['path'];entry={'name':n,'path':r['path'],'redistribution_status':r['redistribution_status']}
 reason=None
 if n in excluded_names or r['redistribution_status']=='reviewed-license-and-attribution':reason='previously_covered_or_known_repeat_exclusion'
 elif not r.get('local_use_ok'):reason='local_use_not_authorized'
 elif not root.is_relative_to(canonical):reason='outside_canonical_skill_root'
 elif symlink_component(root):reason='symlink_component'
 elif any(str(r.get(k,'')).lower() in ['private','confidential','safety_hold','safety-hold','hold','secret'] for k in ['access_tier','access','safety_status','hold_status']):reason='declared_private_or_safety_hold'
 elif not root.is_dir():reason='missing_root'
 if reason:entry['classification']='not_read';entry['reason']=reason;denied.append(entry)
 else:
  entry['classification']='public_head_scope_allowed_by_Root';fs=[]
  for rel in policy['allowed_filenames']:
   p=root/rel
   if not p.exists():missing.append({'name':n,'path':str(p.relative_to(R)),'reason':'absent_optional_header_file'});continue
   if symlink_component(p) or not p.is_file():denied.append({'name':n,'path':str(p.relative_to(R)),'reason':'symlink_or_nonregular_file'});continue
   fs.append({'relative':rel,'path':str(p.relative_to(R)),'bytes_stat_only':p.stat().st_size})
  entry['allowed_files']=fs;allow.append(entry)
 coverage.append(entry)
# Freeze coverage BEFORE any allowed file content read.
js('COVERAGE-PRE-READ.json',coverage);js('EXCLUDED-PRE-READ.json',denied);js('MISSING-PRE-READ.json',missing)
url_re=re.compile(r'https?://[^\s<>\[\]"\x27`]+');label_re=re.compile(r'\b(?:source|upstream|repository|original|origin|repo)\b|来源|上游|原始仓库|原作',re.I)
hold_re=re.compile(r'(?im)^\s*(?:access_tier|access|safety_status|hold_status)\s*:\s*["\x27]?(?:private|confidential|safety[-_]hold|secret|hold)\b')
headers=[];links=[];stopped=[]
for entry in allow:
 n=entry['name'];files=entry['allowed_files'];skill=next((f for f in files if f['relative']=='SKILL.md'),None)
 if not skill:stopped.append({'name':n,'reason':'missing_SKILL_frontmatter'});continue
 p=R/skill['path'];prefix=b'';closed=False
 with p.open('rb') as f:
  first=f.readline(256)
  if first.strip()!=b'---':stopped.append({'name':n,'path':skill['path'],'reason':'frontmatter_absent_no_body_read'});continue
  prefix=first
  for _ in range(79):
   line=f.readline(max(0,8192-len(prefix)))
   prefix+=line
   if not line:break
   if line.strip()==b'---':closed=True;break
  if not closed:stopped.append({'name':n,'path':skill['path'],'reason':'frontmatter_unclosed_or_cap_no_further_read'});continue
 text=prefix.decode('utf-8');headers.append({'name':n,'path':skill['path'],'read_kind':'closed_frontmatter_only','bytes_read':len(prefix),'prefix_sha256':sha(prefix),'frontmatter_lines':len(prefix.splitlines())})
 if hold_re.search(text):stopped.append({'name':n,'path':skill['path'],'reason':'private_or_safety_hold_in_frontmatter_no_other_files_read'});continue
 for num,line in enumerate(text.splitlines(),1):
  for u in url_re.findall(line):links.append({'name':n,'path':skill['path'],'line':num,'url':u.rstrip('.,;:)'),'origin_label':bool(label_re.search(line)),'source':'frontmatter','url_line_sha256':sha(line.encode())})
 for f in files:
  if f['relative']=='SKILL.md':continue
  p=R/f['path'];kind='README_prefix' if f['relative']=='README.md' else 'source_attribution_prefix' if f['relative'].endswith('source-attribution.md') else 'license_notice_prefix';bytecap=2048 if kind!='source_attribution_prefix' else 4096;linecap=24 if kind=='README_prefix' else 48 if kind=='source_attribution_prefix' else 32
  buf=b''
  with p.open('rb') as h:
   for _ in range(linecap):
    line=h.readline(max(0,bytecap-len(buf)))
    buf+=line
    if not line or len(buf)>=bytecap:break
  headers.append({'name':n,'path':f['path'],'read_kind':kind,'bytes_read':len(buf),'prefix_sha256':sha(buf),'prefix_lines':len(buf.splitlines())})
  # URL-only local matcher output, no body content retained or emitted.
  if f['bytes_stat_only']<=131072:
   count=0
   with p.open('r',encoding='utf-8') as h:
    for num,line in enumerate(h,1):
     for u in url_re.findall(line):
      links.append({'name':n,'path':f['path'],'line':num,'url':u.rstrip('.,;:)'),'origin_label':bool(label_re.search(line)),'source':'URL_only_local_matcher','url_line_sha256':sha(line.encode())});count+=1
      if count>=12:break
     if count>=12:break
  else:stopped.append({'name':n,'path':f['path'],'reason':'URL_only_matcher_size_cap'})
# URLs are factual candidates only; explicit provenance semantics require Owner review.
origin_links=[x for x in links if x['origin_label'] and ('github.com/' in x['url'] or 'gitlab.com/' in x['url'])]
js('PREFIX-READ-HASHES.json',headers);js('URL-FIELDS-ONLY.json',links);js('ORIGIN-LINK-CANDIDATES.json',origin_links);js('STOPPED-NO-FURTHER-READ.json',stopped)
assert S.read_bytes()==B
js('SCAN-RESULT.json',{'source_review_sha256':EXPECTED,'coverage':len(coverage),'allowed_asset_heads':len(allow),'excluded_rows':sum(e['classification']=='not_read' for e in coverage),'prefix_reads':len(headers),'URL_fields':len(links),'explicit_origin_repo_URL_candidates':len(origin_links),'stopped_cases':len(stopped),'source_writes':0,'scope':'New canonical directory public head/explicit source URL field inspection; no source tutorial body output. Official provenance not yet established by mere URL.'})
print(json.dumps({'allowed_heads':len(allow),'prefix_reads':len(headers),'origin_links':origin_links},ensure_ascii=False))
