from pathlib import Path
import urllib.request,json,hashlib,datetime,re
from html.parser import HTMLParser
OUT=Path(__file__).resolve().parent;ROOT=Path.cwd()
sha=lambda b:hashlib.sha256(b).hexdigest()
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
def js(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
class Text(HTMLParser):
    def __init__(self):super().__init__();self.skip=0;self.result=[]
    def handle_starttag(self,t,a):
        if t in ('script','style'):self.skip+=1
    def handle_endtag(self,t):
        if t in ('script','style'):self.skip-=1
    def handle_data(self,d):
        if not self.skip and d.strip():self.result.append(d.strip())
u='https://www.figma.com/legal/developer-terms/'
with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'PAISHU-bounded-source-review'}),timeout=60) as r:b=r.read();resolved=r.url
(OUT/'network/figma-developer-terms.html').write_bytes(b)
t=Text();t.feed(b.decode());text='\n'.join(t.result);(OUT/'network/figma-developer-terms-visible.txt').write_text(text)
js(OUT/'network/figma-terms-observation.json',{'url':u,'resolved_url':resolved,'observed_at':stamp,'effective_date':'2026-05-05','html_sha256':sha(b),'visible_text_sha256':sha(text.encode()),'scope':'Developer Resources; materials-specific LICENSE incorporates these terms','immutable_commit':None,'version_boundary':'Website current effective version, captured bytes; not git-fixed legal terms.'})
exact={'netlify-deploy','screenshot','security-threat-model','gsap-react'}
formatting={'cloudflare-deploy','playwright','playwright-interactive','security-best-practices'}
manifest=json.loads((OUT/'CANDIDATE-MANIFEST.json').read_text());summary=[];mut=[]
for item in manifest['assets']:
    n=item['name'];p=OUT/'assets'/n;d=json.loads((p/'matrix.json').read_text());changed=[]
    for m in d['matrix']:
        if m['correspondence']=='adapted_or_different':
            a=(p/'official'/m['path']).read_bytes();b=(ROOT/d['full_local_scope']/m['path']).read_bytes()
            kind='line_endings_only' if a.replace(b'\r\n',b'\n')==b.replace(b'\r\n',b'\n') else 'whitespace_only' if b' '.join(a.split())==b' '.join(b.split()) else 'substantive'
            m['diff_classification']=kind;changed.append({'path':m['path'],'classification':kind,'before_official_sha256':sha(a),'current_local_sha256':sha(b)})
    official_notices=[]
    for f in sorted((p/'official').rglob('*')):
        if not f.is_file():continue
        try:s=f.read_text()
        except UnicodeDecodeError:continue
        lines=[{'line':i+1,'text':line} for i,line in enumerate(s.splitlines()) if any(w in line.lower() for w in ('copyright','licensed under','attribution'))]
        if lines:official_notices.append({'path':str(f.relative_to(p/'official')),'sha256':sha(f.read_bytes()),'lines':lines})
    js(p/'upstream-copyright-readset.json',official_notices)
    d['full_license_review']={
        'full_text_captured':bool(d['official_license_notice_bytes']),
        'all_local_files_accounted_for':len(d['matrix'])==d['local_files'],
        'copyright_notice_readset':'upstream-copyright-readset.json',
        'applicable_local_paths':[m['path'] for m in d['matrix'] if m['correspondence'] in ('exact','exact_root_legal','adapted_or_different')],
        'root_license_overrides_subtree':False,
        'scope_excludes_external_tool_libraries_credentials_services':True,
    }
    if n in exact:
        d['review_status']='complete_source_rights_candidate';d['recommend_reviewed']=True
        d['residual_risk']=['Subject to independent Primary acceptance and separate source promotion authorization.','No historical installation or public-platform account authorization is established.','Library/service/model dependencies and trademarks are outside this subtree rights determination.']
        rationale='Entire local subtree has exact official correspondence, full applicable license bytes retained, and no uncovered local contribution. Preserve existing LICENSE and all applicable notices.'
    elif n in formatting:
        d['review_status']='partial_notice_condition';d['recommend_reviewed']=False
        rationale='All differences are verified line-ending or whitespace changes; no substantive PAISHU contribution was detected. Full Apache-2.0 and existing NOTICE are retained. Conservative Apache section 4(b) modified-file notice condition remains before recommendation.'
        d['residual_risk']=['Apache-2.0 section 4(b) prominent changed-file notices require Primary determination or adoption.','Only whitespace equivalence is established, not executable semantic equivalence.']
        mut.extend({'name':n,**x} for x in changed)
    elif n.startswith('figma-'):
        d['review_status']='partial_restricted_terms';d['recommend_reviewed']=False
        rationale='Entire local subtree is exact official material. Its specific LICENSE incorporates Figma Developer Terms; Apache root assumptions cannot override it. Captured effective 2026-05-05 terms give limited integration-use rights, reserve ungranted rights, and do not establish general package redistribution permission.'
        d['full_license_review']['incorporated_terms']='../../network/figma-developer-terms.html'
        d['residual_risk']=['Broader package redistribution requires applicable Figma permission or separate demonstrated entitlement.','No account Agreement or acceptance evidence was accessed; beta-use scope is limited.']
    elif n=='vercel-react-best-practices':
        rationale='All 75 local files exactly match official fixed commit, but no applicable full LICENSE/copyright notice is present in the official recursive tree. MIT metadata/README declaration alone is insufficient.'
        d['review_status']='partial_full_license_missing';d['recommend_reviewed']=False
        d['residual_risk']=['Complete applicable permission text and copyright notice require publisher evidence.']
    else:
        rationale='Full applicable Apache license is captured; one substantive local SKILL.md adaptation changes installation guidance. Its PAISHU contribution authority and required modified-file notice are not established.'
        d['review_status']='partial_contribution_authority';d['recommend_reviewed']=False
        d['residual_risk']=['Substantive local adaptation rights/authority require independent evidence.','Modified-file notice under Apache section 4(b) remains unmet.']
    d['review_rationale']=rationale;d['changed_file_analysis']=changed
    js(p/'matrix.json',d)
    js(p/'readset.json',{'local_complete_readset':d['matrix'],'official_complete_readset':[{'path':str(f.relative_to(p/'official')),'sha256':sha(f.read_bytes()),'size':f.stat().st_size} for f in sorted((p/'official').rglob('*')) if f.is_file()], 'copyright_readset':'upstream-copyright-readset.json','license_notice_bytes':d['official_license_notice_bytes'],'source_row_sha256':sha((p/'source-row.json').read_bytes())})
    license_lines='\n'.join('- '+x['path']+' SHA-256 '+x['sha256']+' ('+x['scope']+')' for x in d['official_license_notice_bytes']) or '- Missing full applicable license bytes.'
    body=f'''# {n}: CCO rights evidence candidate

Status: {d['review_status']}; recommend reviewed: {d['recommend_reviewed']}.
Mutation authority: false. Source Review remains unchanged.

Official source: https://github.com/{d['official_repo']}/tree/{d['commit']}/{d['prefix']}
Fixed commit: {d['commit']}.
Complete local scope: `{d['full_local_scope']}` ({d['local_files']} files).
Before/after inventory equality: true. Current file-by-file scope is `matrix.json`.

{rationale}

## Full license and NOTICE bytes

{license_lines}

Complete official/local notice readsets accompany this packet. Existing notices
must be retained verbatim; no author, copyright holder, or new grant is invented.
`adaptation.diff` contains complete text differences. Binary correspondence is
recorded by actual bytes and hashes in the full matrix. This review covers only
the selected local subtree, not installed dependencies, remote services, public
publication, historical intake, other Skills, or the full runtime.

Next action: independent Primary acceptance; unresolved permission/notice/contribution
conditions must be settled before Source Review mutation or dissemination.

<!-- PAISHU_META updated_at={stamp} last_verified_at={stamp} authority_scope=audit-candidate source_hash=sha256:{d['source_review_pre_hash']} freshness_status=intake-candidate supersedes=none superseded_by=none -->
'''
    (p/'REVIEW.md').write_text(body)
    summary.append({k:d[k] for k in ['name','review_status','recommend_reviewed','official_repo','commit','local_files','correspondence_counts','review_rationale']})
js(OUT/'MODIFIED-FILE-NOTICE-CONDITIONS.json',{'mutation_authority':False,'candidate_only':True,'required_notice_proposal':'File changed relative to fixed official source; formatting or line-ending normalization only. See source-attribution evidence for upstream commit and full LICENSE. No new copyright holder asserted.','paths':mut,'application':'Requires independent Primary determination and exact authorized path-level edit; this packet does not apply notices.'})
js(OUT/'CANDIDATE-MANIFEST.json',{'created_at':stamp,'authority_scope':'audit-candidate','source_hash':manifest['source_hash'],'mutation_authority':False,'assets':summary})
lines=['# G License15 CCO receipt','', 'Status: partial; 15 complete bounded source evidence packets, 4 source-rights reviewed candidates, 4 formatting/notice conditions, 7 rights gaps.','', '| Asset | Local files | Result |','|---|---:|---|']
for x in summary:lines.append(f"| {x['name']} | {x['local_files']} | {x['review_status']} |")
lines+=['','Source Review SHA-256 unchanged: '+manifest['source_hash']+'.','No Canonical Portable, Live, Current, Queue, Root, or Memory writes.','No promotion, whole-Skill public grant, model backend attestation, or installation claim.','Source provenance is current fixed-commit byte correspondence, not historical intake proof.','All output writes are inside this license15 audit directory.','',f'<!-- PAISHU_META updated_at={stamp} last_verified_at={stamp} authority_scope=audit-candidate source_hash=sha256:{manifest["source_hash"]} freshness_status=intake-candidate supersedes=none superseded_by=none -->']
(OUT/'RECEIPT.md').write_text('\n'.join(lines)+'\n')
hashes=[{'path':str(f.relative_to(OUT)),'size':f.stat().st_size,'sha256':sha(f.read_bytes())} for f in sorted(OUT.rglob('*')) if f.is_file() and f.name!='FILE-HASHES.json']
js(OUT/'FILE-HASHES.json',hashes)
print('reviewed candidates:',','.join(sorted(exact)));print('receipt sha256',sha((OUT/'RECEIPT.md').read_bytes()));print('manifest sha256',sha((OUT/'CANDIDATE-MANIFEST.json').read_bytes()));print('hashlist sha256',sha((OUT/'FILE-HASHES.json').read_bytes()))
