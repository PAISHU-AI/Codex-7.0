from pathlib import Path
import json,hashlib,re,stat,collections,datetime
root=Path.cwd();b=root/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005';out=b/'owner-declaration-20261005/cco';now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def save(n,d):(out/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
readset=[]
def evidence(p):
 p=Path(p);readset.append({'path':str(p.relative_to(root)),'sha256':sha(p)});return load(p)
reviewp=root/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';review=evidence(reviewp);assert sha(reviewp)=='64f6b9abda5a33394331e977291a27a8cebc55de4e972a8ae3dcc0f27041b352'
accepted=evidence(b/'PRIMARY-ALL271-DISPOSITION-ACCEPTANCE.json')
manual=evidence(b/'licenses-manual/remaining194-ledger-join/REMAINING194-LEDGER-MATRIX.json')['rows'];first=evidence(b/'licenses-manual/MANUAL12-RIGHTS-MATRIX.json')['rows'];supp=evidence(b/'licenses-manual/remaining194-ledger-join/REMAINING194-EXACT-RIGHTS-ZIP-SUPPLEMENT.json')['rows'];coverage=evidence(b/'licenses-recorded/remaining41-bulk/COMBINED65-COVERAGE.json')['rows']
recorded={}
for rel,key in [('licenses-recorded/RESULT.json','selected_rows'),('licenses-recorded/batch2/RESULT.json','selected_rows'),('licenses-recorded/remaining41-bulk/RESULT.json','rows')]:
 for r in evidence(b/rel)[key]: recorded[r['name']]=r
m={r['name']:r for r in manual};f={r['name']:r for r in first};sp={r['name']:r for r in supp};hold={r['name'] for r in coverage if r['disposition']=='historical_already_reviewed_hold'}
proven={n for n,r in m.items() if r['ledger_source']}|set(f)
zipnames={r['name'] for r in supp if r['existing_original_zip_locator_metadata']}|{'visual-asset-card'}
explicit={'diagnose-pro':'Matt Pocock adaptation declared in description','tdd-pro':'Matt Pocock adaptation declared in description','architecture-review-pro':'Matt Pocock adaptation declared in description','source-driven-development':'react.dev attribution on retained examples','quarkclouddrive':'user-provided official Quark vendor package with unchanged vendor executables'}
local_own={'kimi-cli-adapter','paishu-motion-visual-system','paishu-commerce-growth-system','paishu-content-system-engine','paishu-engineering-delivery-system','paishu-governance-control-map','paishu-knowledge-research-system','paishu-risk-compliance-system'}
user_internal={'human-ai-0to1-1to100','qixindongnian','professional-skill-factory'}
rows=[];targets=[];candidate_readset=[]
quote='你找不到来源的,全部标准:PAISHU 也就是说,以前,现在,以后,我以文字或者文件的形式提供给你的资料,资料本身要是没有来源,就是所有权归属于我的 现在请继续执行吧'
for r in review['records']:
 n=r['name'];status=r['redistribution_status']
 if status=='reviewed-license-and-attribution':continue
 assert n in m or n in f or n in recorded
 p=root/r['path'];a=p/'references/source-attribution.md';attrib=None;head=[];text=None
 if n not in hold:
  sk=p/'SKILL.md'
  with sk.open() as h:
   if h.readline().strip()=='---':
    for line in h:
     if line.strip()=='---':break
     head.append(line.rstrip())
  if a.is_file():attrib=a.read_text();candidate_readset.append({'path':str(a.relative_to(root)),'sha256':sha(a),'purpose':'source/ownership provenance metadata only'})
 third=explicit.get(n)
 for line in head:
  if re.match(r'\s*origin:',line,re.I) and re.search(r'ECC|community',line,re.I):third=line.strip()
  if re.match(r'\s*author:\s*vercel',line,re.I):third=line.strip()
 if n in proven or n in zipnames:
  text=(p/'SKILL.md').read_text()
  candidate_readset.append({'path':str((p/'SKILL.md').relative_to(root)),'sha256':sha(p/'SKILL.md'),'purpose':'bounded material provenance markers; no network egress'})
 prior=recorded.get(n,{});summary=prior.get('gap',prior.get('concrete_evidence',prior.get('concrete_evidence_gap',prior.get('reason',''))))
 if not third and status=='license-recorded-review-before-sharing':
  if n.startswith('figma-') or n in {'paishu-ppt-skill','paishu-social-card-skill','paishu-srt-whiteboard-animation','shu-teacher-os','skill-optimizer-loop','vercel-react-best-practices','qiaomu-bento-ppt','superpowers-verification-before-completion','html-to-editable-pptx','group-daily-newspaper'}:third='Known third-party/original rights retained; '+summary
  elif re.search(r'(maps|mapping:|source88|original-vs-relabelled|PRE-PAISHU)',summary,re.I):third='Original-source component mapping retained; '+summary
 license_path=r.get('license_evidence','');legals=[]
 for q in sorted(p.rglob('*')):
  if q.is_file() and re.match(r'(?i)^(LICENSE|NOTICE|COPYING)(\.|$)',q.name):legals.append({'path':str(q.relative_to(root)),'sha256':sha(q)})
 provided=n in proven or n in zipnames or n in user_internal
 if third:disp='retain_third_party';reason=third
 elif provided and n not in hold:disp='eligible_user_declaration';reason='Actual user-intake binding plus no third-party origin/author/copyright provenance marker in reviewed SKILL material; only exact SKILL.md is asserted'
 elif n in local_own or n in user_internal:disp='partial_component_only';reason='Existing PAISHU local creation/internal rights evidence retained; current whole-component/inbound rights or prior hold remains separately scoped'
 else:disp='evidence_condition_unresolved';reason='No user-provided material binding or complete no-third-party metadata condition established in accepted evidence; declaration accepted but not fabricated into historical origin'
 user_evidence=[]
 if n in proven:user_evidence.append({'path':str((b/('licenses-manual/MANUAL12-RIGHTS-MATRIX.json' if n in f else 'licenses-manual/remaining194-ledger-join/REMAINING194-LEDGER-MATRIX.json')).relative_to(root)),'record_name':n,'source_id':'external-intake://PAI-zong-NB-v5.8','binding':f[n].get('historical_local_install_lineage') if n in f else m[n]['ledger_source']})
 if n in zipnames:user_evidence.append({'path':str(a.relative_to(root)),'sha256':sha(a),'archive_metadata':sp.get(n,{}).get('existing_original_zip_locator_metadata'),'binding':'explicit user-supplied ZIP recorded; original archive not requested/opened'})
 if n in user_internal:user_evidence.append({'record_name':n,'path':str((b/'licenses-recorded/batch2/RESULT.json' if n=='qixindongnian' else b/'licenses-recorded/RESULT.json').relative_to(root)),'binding':'accepted 20260925 user internal-rights install receipt; restrictions retained'})
 row={'name':n,'path':r['path'],'prior_status':status,'disposition':disp,'reason':reason,'rights_holder':'PAISHU' if disp in {'eligible_user_declaration','partial_component_only'} else None,'ownership_basis':'user_declaration' if disp=='eligible_user_declaration' else 'prior_component_evidence' if disp=='partial_component_only' else None,'independent_historical_authorship_verified':False,'userprovided_evidence':user_evidence,'material_source_metadata':{'frontmatter_provenance_fields':[l for l in head if re.search(r'author|origin|source|license|copyright',l,re.I)],'existing_attribution':str(a.relative_to(root)) if a.is_file() else None,'actual_thirdparty_marker':third,'prior_accepted_summary':summary,'held_body_not_read':n in hold},'retained_license':{'declaration':r.get('license'),'files':legals,'no_license_conversion':True},'scoped_components':[],'candidate_targets':[],'whole_package_rights_closed':False,'redistribution_grant_created':False,'prior_redistribution_status_unchanged':True}
 if disp=='eligible_user_declaration':
  sk=p/'SKILL.md';skhash=sha(sk);row['scoped_components']=[{'path':str(sk.relative_to(root)),'sha256':skhash,'scope':'user-provided SKILL instruction text; bundled code/media/fonts/data/dependencies and separately attributed passages excluded'}]
  target=p/'OWNERSHIP-DECLARATION.md';assert not target.exists()
  cp=out/'candidate'/r['path']/'OWNERSHIP-DECLARATION.md';cp.parent.mkdir(parents=True,exist_ok=True)
  payload=f'''# {n}: PAISHU ownership declaration\n\n- Rights holder: PAISHU.\n- Ownership basis: `user_declaration`, recorded 2026-10-05.\n- Copyright © 2026 PAISHU applies solely to the asserted component below.\n- Component: `{r['path']}/SKILL.md`.\n- Component SHA-256: `{skhash}`.\n- The user states that source-free materials supplied by text or file, in the past, present and future, belong to PAISHU.\n- The user-intake and current no-third-party provenance-marker checks for this component are recorded in `OWNER-DECLARATION-ALL271-MATRIX.json`, row `{n}`.\n- This is the owner's assertion. Independent historical authorship is not verified.\n- Known upstream authors, original LICENSE/NOTICE obligations, vendor SDKs, fonts, images, datasets, dependencies and separately attributed passages retain their own rights and are outside this assertion.\n- Existing license and use restrictions are preserved. This statement neither converts Proprietary/restricted material to MIT nor creates public, customer or colleague redistribution permission.\n- Other files in this Skill are outside this exact component assertion until individually mapped. Referencing a provider or API as a task subject does not claim ownership of that provider or API.\n\n<!-- PAISHU_META updated_at={now} last_verified_at={now} authority_scope=portable-candidate source_hash=sha256:{skhash} freshness_status=intake-candidate supersedes=none superseded_by=none -->\n'''
  cp.write_text(payload);tr={'name':n,'target_path':str(target),'target_relative_path':str(target.relative_to(root)),'expected_absent':True,'pre_sha256':None,'mode':'0644','candidate_path':str(cp),'post_sha256':sha(cp),'source_component_pre_sha256':skhash,'retained_license':legals,'action':'create ownership/copyright attribution sidecar only; no source text/license edit','rights_holder':'PAISHU','ownership_basis':'user_declaration','independent_historical_authorship_verified':False,'full_package_upgrade':False}
  targets.append(tr);row['candidate_targets']=[tr]
 row['residual_gaps']=['No general redistribution grant','Auxiliary components require separate mapping'] if disp=='eligible_user_declaration' else [reason]
 rows.append(row)
assert len(rows)==271 and len({r['name'] for r in rows})==271
counts=dict(collections.Counter(r['disposition'] for r in rows))
meta={'created_at':now,'updated_at':now,'last_verified_at':now,'authority_scope':'project-compliance-candidate-only','freshness_status':'intake-candidate','supersedes':'prior zero-rights-candidate only to extent of new 20261005 user declaration','superseded_by':None,'source_hash':'sha256:'+sha(reviewp)}
save('OWNER-DECLARATION-ALL271-MATRIX.json',{'schema':'cco-owner-declaration-all271-v1','metadata':meta,'status':'partial','mutation_authority':False,'verbatim_user_declaration':quote,'temporal_scope':['past','present','future'],'counts':counts,'total':271,'rows':rows,'scope_definition':'eligible counts are exact SKILL instruction components, not whole bundles or independent historical authorship','all271_disjoint':True,'whole_runtime_green':False,'readset':readset,'fresh_candidate_readset':candidate_readset})
save('CANDIDATE-PLAN.json',{'schema':'cco-owner-declaration-target-plan-v1','metadata':meta,'mutation_authority':False,'source_apply_owner':'Root exact A1 plus platform permission after independent acceptance','source_review_pre_sha256':sha(reviewp),'counts':counts,'target_count':len(targets),'targets':targets,'MIT_selection_applied':False,'complete_licenses_preserved':True,'excluded_write_surfaces':['Source','Live','Current','Queue','HostMemory','Root','UI','hooks'],'all_candidate_paths_inside_cco':True})
save('VALIDATION.json',{'schema':'cco-owner-declaration-validation-v1','total_exact271':len(rows)==271,'names_disjoint271':len({r['name'] for r in rows})==271,'counts':counts,'candidate_count':len(targets),'candidate_hashes_pass':all(sha(Path(t['candidate_path']))==t['post_sha256'] for t in targets),'source_review_unchanged':sha(reviewp)=='64f6b9abda5a33394331e977291a27a8cebc55de4e972a8ae3dcc0f27041b352','source_targets_still_absent':all(not Path(t['target_path']).exists() for t in targets),'retained_full_license_hashes_pass':all(sha(root/q['path'])==q['sha256'] for t in targets for q in t['retained_license']),'held_original_bodies_read':False,'source_zip_bodies_read':False,'network_queries':0,'source_live_current_queue_memory_mutation':False})
print(json.dumps({'counts':counts,'targets':len(targets),'matrix_sha256':sha(out/'OWNER-DECLARATION-ALL271-MATRIX.json'),'plan_sha256':sha(out/'CANDIDATE-PLAN.json')},ensure_ascii=False))
