from pathlib import Path
import json,hashlib,difflib,datetime,urllib.request
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent
G=ROOT/'00_RUNTIME_GOVERNANCE/audits/residual-license-host-evidence-20261004/primary/license15'
SOURCE=ROOT/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';EXPECTED='fe8db308841b9e7ccc03a402ea678dd5a717142247b12c8927617505ce454dac'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(SOURCE.read_bytes())==EXPECTED
names=['cloudflare-deploy','playwright','playwright-interactive','render-deploy','security-best-practices','sentry','vercel-react-best-practices','figma-code-connect-components','figma-create-design-system-rules','figma-implement-design']
rows={r['name']:r for r in json.loads(SOURCE.read_text())['records']}
write=lambda p,b:(p.parent.mkdir(parents=True,exist_ok=True),p.write_bytes(b))
def js(p,d):write(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
def inv(p):return [{'path':str(x.relative_to(p)),'sha256':sha(x.read_bytes()),'size':x.stat().st_size} for x in sorted(p.rglob('*')) if x.is_file() and not x.is_symlink()]
network=[]
# Network egress is public repository/commit/license paths only; no local payload is sent.
url='https://api.github.com/repos/openai/skills/commits/49f948faa9258a0c61caceaf225e179651397431'
try:
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PAISHU-bounded-license-review'}),timeout=25) as r:b=r.read()
 assert json.loads(b)['sha']=='49f948faa9258a0c61caceaf225e179651397431'
 write(OUT/'official-version-confirmation.json',b);network.append({'url':url,'sha256':sha(b),'status':200})
except Exception as e:network.append({'url':url,'status':'failed','error':str(e)})
alltargets=[];assets=[]
for n in names:
 row=rows[n];assert row['redistribution_status'] in ['manual-review-required','license-recorded-review-before-sharing']
 gp=G/'assets'/n;m=json.loads((gp/'matrix.json').read_text());local=ROOT/row['path'];before=inv(local)
 assert len(before)==m['local_files']
 old={e['path']:e for e in m['matrix']}
 assert set(old)=={e['path'] for e in before}
 for e in before:assert e['sha256']==old[e['path']]['sha256'],(n,e['path'],'G local drift')
 tree=json.loads((G/'network'/(m['official_repo'].replace('/','-')+'-tree.json')).read_text());assert tree['truncated'] is False
 blobs={e['path']:e for e in tree['tree'] if e['type']=='blob'}
 gp_off=gp/'official';official_rows=[]
 for p in sorted(gp_off.rglob('*')):
  if not p.is_file():continue
  rel=str(p.relative_to(gp_off));b=p.read_bytes();treepath=m['prefix']+rel
  assert treepath in blobs
  gitsha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert gitsha==blobs[treepath]['sha'],(n,rel,'blob mismatch')
  write(OUT/'assets'/n/'official'/rel,b)
  official_rows.append({'path':rel,'sha256':sha(b),'git_blob_sha1':gitsha,'official_url':'https://github.com/'+m['official_repo']+'/blob/'+m['commit']+'/'+treepath})
 js(OUT/'assets'/n/'official-tree-coverage.json',official_rows)
 for f in ['matrix.json','adaptation.diff','upstream-copyright-readset.json','local-notice-readset.json']:
  p=gp/f
  if p.is_file():write(OUT/'assets'/n/'g-evidence'/f,p.read_bytes())
 changes=[]
 for c in m.get('changed_file_analysis',[]):
  rel=c['path'];p=local/rel;pre=p.read_bytes();up=(gp_off/rel).read_bytes()
  if n in ['playwright','playwright-interactive']:
   assert c['classification']=='line_endings_only';assert pre.replace(b'\r\n',b'\n')==up.replace(b'\r\n',b'\n');post=up;kind='restore_full_official_license_bytes'
  elif n in ['cloudflare-deploy','security-best-practices']:
   assert c['classification']=='whitespace_only'
   normalize=lambda b:[s.rstrip() for s in b.replace(b'\r\n',b'\n').decode().rstrip().splitlines()]
   assert normalize(pre)==normalize(up)
   notice=('> Modified file notice: This file differs from the fixed official OpenAI Skills source at commit '+m['commit']+'. The pre-existing differences are whitespace normalization only. This visible notice was added for Apache-2.0 Section 4(b); see LICENSE.txt for the full license. No additional copyright holder is asserted.\n\n').encode()
   post=notice+pre;kind='add_visible_modified_file_notice'
  elif n in ['render-deploy','sentry']:
   assert rel=='SKILL.md';text=pre.decode();end=text.index('\n---',4)+4 if text.startswith('---\n') else 0
   notice=('\n\n> Modified file notice: This file was adapted from OpenAI Skills commit '+m['commit']+'. Local installation guidance replaces remote-script execution with approved package-manager or signed-release guidance. This notice records the modification for Apache-2.0 Section 4(b); it does not establish ownership or redistribution permission for the local contribution.\n')
   post=(text[:end]+notice+text[end:]).encode();kind='add_visible_modified_file_notice_contribution_still_unproved'
  else:continue
  target=row['path']+'/'+rel;payload=OUT/'candidate'/target;write(payload,post)
  # Diff includes newline-preserving original/desired content; full bytes remain authoritative.
  diff=''.join(difflib.unified_diff(pre.decode().splitlines(keepends=True),post.decode().splitlines(keepends=True),fromfile=target,tofile=target))
  dp=OUT/'diffs'/n/(rel+'.diff');write(dp,diff.encode())
  e={'target':target,'pre_sha256':sha(pre),'post_sha256':sha(post),'candidate_path':str(payload.relative_to(ROOT)),'diff_path':str(dp.relative_to(ROOT)),'operation':kind,'bytes_before':len(pre),'bytes_after':len(post)}
  changes.append(e);alltargets.append(e)
 assert before==inv(local)
 candidate_matrix=[]
 for e in before:
  rel=e['path'];cp=OUT/'candidate'/row['path']/rel;b=cp.read_bytes() if cp.is_file() else (local/rel).read_bytes();up=gp_off/rel
  candidate_matrix.append({'path':rel,'pre_sha256':e['sha256'],'post_sha256':sha(b),'official_sha256':sha(up.read_bytes()) if up.is_file() else None,'official_relation':'exact' if up.is_file() and b==up.read_bytes() else 'full_diff_retained'})
 status='candidate_notice_condition_closed' if n in ['cloudflare-deploy','security-best-practices'] else 'candidate_exact_official_license_restored' if n in ['playwright','playwright-interactive'] else 'blocked_local_contribution_authority' if n in ['render-deploy','sentry'] else 'blocked_missing_full_applicable_license' if n=='vercel-react-best-practices' else 'blocked_specific_figma_terms'
 action='Independent review of full source correspondence, license, preserved notices and candidate diff; then Primary may propose exact A1 source transaction.' if n in names[:6] and n not in ['render-deploy','sentry'] else 'Obtain exact local-contribution author/rights evidence and permission scope; preserve security adaptation.' if n in ['render-deploy','sentry'] else 'Obtain full applicable license plus copyright notice from repository owner bound to this exact commit/subtree; metadata MIT is insufficient.' if n=='vercel-react-best-practices' else 'Obtain explicit Figma redistribution permission covering exact Materials and intended package recipients; Developer Terms alone do not prove package redistribution.'
 packet={'name':n,'source_review_pre_hash':EXPECTED,'source_row':row,'official_repo':m['official_repo'],'commit':m['commit'],'prefix':m['prefix'],'g_matrix_sha256':sha((gp/'matrix.json').read_bytes()),'local_files':len(before),'pre_inventory':before,'candidate_matrix':candidate_matrix,'candidate_targets':changes,'official_license_notice_bytes':m['official_license_notice_bytes'],'status':status,'classification_changed':False,'proposed_classification':row['redistribution_status'],'next_minimal_action':action,'historical_install_provenance':'not_established','mutation_authority':False,'external_runtime_account_trademark_logo_rights':'not_granted','source_row_upgrade_performed':False}
 js(OUT/'assets'/n/'I-REVIEW-PACKET.json',packet);assets.append({k:packet[k] for k in ['name','official_repo','commit','local_files','status','next_minimal_action']})
js(OUT/'NETWORK-READSET.json',network)
# Freeze preserved repository tree evidence and effective Figma terms observation.
for f in ['openai-skills-tree.json','openai-skills-commit.json','vercel-labs-agent-skills-tree.json','vercel-labs-agent-skills-commit.json','figma-terms-observation.json','figma-developer-terms-visible.txt']:
 write(OUT/'official-retained-evidence'/f,(G/'network'/f).read_bytes())
js(OUT/'EXACT-CANDIDATE-PLAN.json',{'schema_version':'cco-license-next-candidate/v1','source_review_pre_hash':EXPECTED,'candidate_only':True,'mutation_authority':False,'assets':assets,'targets':alltargets,'target_count':len(alltargets),'write_scope':str(OUT.relative_to(ROOT)),'source_live_current_queue_memory_root_writes':0,'scope_exclusion':'No install, external runtime/account rights, trademark/logo grant, public-package release, Current build, Live mirror, unknown original contribution grant or source-review classification change.'})
assert sha(SOURCE.read_bytes())==EXPECTED
js(OUT/'VALIDATION.json',{'source_review_hash_unchanged':EXPECTED,'all10_local_trees_unchanged':True,'all_official_file_bytes_verified_against_retained_fixed_commit_git_blob_sha1':True,'candidate_target_count':len(alltargets),'network_egress':'public official repo and commit only','status':'partial_pending_primary_independent_review','upgraded_rows':0})
lines=['# I 批 CCO 下一批许可候选','', '仅候选证据，mutation_authority=false。Source/Live/Current/Queue/Memory/Root 均未写入。','', '| 资产 | 本地文件 | 候选状态 | 最小下一步 |','|---|---:|---|---|']
for a in assets:lines.append('| '+a['name']+' | '+str(a['local_files'])+' | '+a['status']+' | '+a['next_minimal_action']+' |')
lines+=['','保留 G 批固定来源的完整许可、NOTICE、每文件官方字节、全改编 diff；重新核验本地所有文件与 G 矩阵无漂移，官方字节与固定 Git tree blob SHA-1 相符。','', 'Playwright 两项候选直接恢复官方完整 LICENSE 原始字节，消除仅换行差异。Cloudflare 169 文件和 security-best-practices 4 文件加可见修改声明；render/sentry 各 1 文件加声明，但贡献权利未闭合。','', '未改 source-review 分类。四项条件闭合仅供独立审查；不得把该候选称为整包公开许可、外部工具/账户/商标/logo许可。','', '历史安装来源仍未建立，本批证明的是固定官方版本与本地适用文件的完整对应。','', '精确目标、前后 SHA-256 与差异：EXACT-CANDIDATE-PLAN.json；逐资产：assets/*/I-REVIEW-PACKET.json。']
write(OUT/'REPORT.md',('\n'.join(lines)+'\n').encode())
print(json.dumps({'assets':len(assets),'targets':len(alltargets),'statuses':[(a['name'],a['status']) for a in assets]},ensure_ascii=False))
