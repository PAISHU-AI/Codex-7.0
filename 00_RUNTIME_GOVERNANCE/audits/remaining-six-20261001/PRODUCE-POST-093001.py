"""Primary-owned independent post seven: fresh typed receipts and scoped inventory review."""
import json,hashlib,datetime,os,stat,zipfile,collections
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');R=P/'00_RUNTIME_GOVERNANCE/audits/remaining-six-20261001';B=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261001-093000';D=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261001-093001';assert not D.exists();D.mkdir()
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat();aid='audit-20261001-093001';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();evidence=[];cache={};domains=[]
def proof(domain,p,summary,currentness='fresh_reviewed_this_post'):
 p=p.resolve();assert p.is_file() and not p.is_symlink();key=(domain,str(p));eid='EV-POST-'+hashlib.sha256((domain+str(p)).encode()).hexdigest()[:24].upper()
 if key not in cache:
  evidence.append({'id':eid,'domain':domain,'timestamp':now,'source':str(p),'sha256':'sha256:'+sha(p),'command':'not_run','exit_code':None,'command_class':'not_run_manual','reason':'Bound actualreceipt/hash review; subprocess outcomes inside linkedreceipt, not replayed byartifactwriter.','redacted_summary':summary,'sensitive_data_included':False,'raw_session_content_included':False,'observation_scope':currentness});cache[key]=eid
 return eid
for i in range(1,16):
 dom='G%02d'%i;p=R/('VERIFY-POST-AUDIT-'+dom+'.json');v=json.loads(p.read_text());v=v.get('result',v);refs=[proof(dom,p,'Freshnative postdomain result')]
 for ref in v['evidence_refs']:refs.append(proof(dom,P/ref,'Current post review ofbounded linkedfact; history/unknown scopes retained'))
 domains.append({'id':dom,'name':dom,'status':'pass' if v['outcome']=='SUCCEEDED' else 'manual_check','summary':v['redacted_summary'],'evidence_ids':list(dict.fromkeys(refs)),'critical_runtime':i in (1,7,8,14,15)})
inv=json.loads((B/'INVENTORY-PARITY.json').read_text());counts=collections.Counter();changed=[];allowed=[P/'portable-runtime',P/'scripts',P/'00_RUNTIME_GOVERNANCE/manifests',P/'skill_system/codex'];zip_path=P/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
with zipfile.ZipFile(zip_path) as z:headers={x.filename:x for x in z.infolist()}
for row in inv['assets']:
 loc=row['locator'];row['observed_at']=now
 if '!' in loc and loc.split('!',1)[0]==str(zip_path):
  member=loc.split('!',1)[1];member=member.lstrip('/');info=headers.get(member);counts['zip_headers']+=1
  if info is None:row['static_validation']='unavailable';row['reason']='Current ZIP header absent; no payload read.'
  continue
 p=Path(loc)
 if not p.is_absolute() or not p.exists() or p.is_symlink():counts['unavailable']+=1;continue
 st=p.stat();row['mode']=oct(stat.S_IMODE(st.st_mode));row['size']=st.st_size;counts['namedstat']+=1
 if row.get('observed_sha256') and p.is_file() and any(root==p or root in p.parents for root in allowed):
  new='sha256:'+sha(p);old=row['observed_sha256'];row['observed_sha256']=new;counts['Source_hash']+=1
  if old!=new:changed.append({'path':loc,'old':old,'post':new})
review={'post_audit_id':aid,'baseline_path':str(B/'INVENTORY-PARITY.json'),'baseline_sha256':sha(B/'INVENTORY-PARITY.json'),'rows':len(inv['assets']),'fresh_counts':dict(counts),'changed_Source_hashes':changed,'ZIP_payload_read':False,'Host_memory_or_Live_private_body_read':False,'scope':'Fixed namedboundary currentstat/allowedSourcehash/actualcentralheaders only. Static accounting notsemantic100; unknown/protected/unavailable retained.'};rp=R/'POST-INVENTORY-REVIEW.json';rp.write_text(json.dumps(review,indent=2)+'\n');ie=proof('GLOBAL',rp,review['scope']);inv.update(audit_id=aid,generated_at=now,actual_refresh=review)
for row in inv['assets']:row['evidence_ids']=[ie]
for row in inv['layers']:row['evidence_ids']=[ie]
inv['parity_summary']={'status':'manual_check','reason':'Current olded Source-stale pending approvednewtransaction; RootSource selectedcodeparity true and rawHost226/private/globalunknown separate.','evidence_ids':[ie]}
findings=[json.loads(x) for x in (B/'FINDINGS.jsonl').read_text().splitlines()]
for row in findings:row['evidence']=next(x['evidence_ids'] for x in domains if x['id']==row['domain'])
s=json.loads((B/'G01-G15-STATUS.json').read_text());s.update(audit_id=aid,generated_at=now,domains=domains,phase='EVIDENCE_ONLY',audited_assets_modified=False,state_sync_status='not_updated_read_only_audit',overall_verdict='risky')
for x in s['maturity_dimensions']:x['evidence_ids']=[ie]
for x in s['authority_map']:x['evidence_ids']=[ie]
s['coverage']['static_inventory']['static_disposition_counts']=dict(collections.Counter(x['static_validation'] for x in inv['assets']));s['coverage']['static_inventory']['scope']=review['scope'];s['coverage']['safe_runtime']={'total':6,'tested':6,'manual_check':0,'unavailable':0,'coverage_percent':100,'exit_zero':4,'exit_nonzero':2,'evidence_ids':[proof('GLOBAL',R/'POST-READONLY-COLLECTORS.py','Freshpost actual4collector calls includingunsupportedcheck exit2 preserved; correctedregisteredpackageargv exit1; nativeG10exit0. Testedcounts notPASS.')],'scope':'Actual6 postprocesses: NativeG10 + SourceMemory/Evidence/SourceReview + initialunsupportedpackageflag2 + correctedregisteredpackage1. No953rerun. Typed domains excluded.'}
for f,data in [('G01-G15-STATUS.json',s),('INVENTORY-PARITY.json',inv)]: (D/f).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
for f,data in [('EVIDENCE-INDEX.jsonl',evidence),('FINDINGS.jsonl',findings)]: (D/f).write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in data))
report='# Independent post audit093001\n\noverall_verdict: risky\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false\n\n## Overall Verdict\n\nSource14 actual two derivedchanges and snapshot4f accepted. Current olded remains Source-stale prebuild; sevenmanual boundaries retained. Root newSourceProfile bc267/policy8f936 accepted; no Current mutation approval implied.\n\n## Audit Coverage\n\n15 fresh typed postreceipts and6 actual boundedprocesses accounted.25371 locators scoped; accounting100 is notsemantic100. InitialLive-root two collectors incident retained, not overwritten; actual postNode exactCanonical root exit0.\n\n## Authority Map\n\n'+ '\n'.join('- '+x['layer']+': '+x['state'] for x in s['authority_map'])+'\n\n## G01-G15 Status Matrix\n\n'+'\n'.join('- '+x['id']+': '+x['status']+'; '+x['summary'] for x in domains)+'\n\n## Maturity Dimensions\n\n'+ '\n'.join('- '+x['id']+': '+x['status'] for x in s['maturity_dimensions'])+'\n\n## Critical Findings\n\n'+'\n'.join('- '+x['id']+': '+x['severity']+'/'+x['status']+' '+x['risk'] for x in findings)+'\n\n## Validation\n\nNativepostG10 actualexit0; freshSourceMemory/Evidence/Review0, Currentfreshness1(expectedstale), firstunsupportedflag2 preserved. Full953pre950pass3skips and35/8 history reviewed unchanged code, not repeated.\n\n## Residual Risks\n\nHost226/rawfalse; license213 internal-only; privacyglobalunknown and initialLivecollector scopeincident; unknownexternalautomation/accounts; allAgent/backend/nativeUI not proved. Historical fixture2 reads accepted, currentrosterpendingEyes/absentCTO unknown.\n\n## Next Actions\n\nRootregistry/currentmemoryzerochange settlement, freshCurrent6A2/expectedprestate/platform, actualbuild CRC/projection/restore/parity/freshness/checksum/Release/nativecloseout. Sourcewritersstopped.\n';(D/'GLOBAL-AUDIT-REPORT.md').write_text(report)
plan='# Remediation plan\n\nNo Sourcecode/ledger/Live/Host changes. Actualderived14 andsnapshotRootfix remainaccepted.\n\n'+ '\n'.join('- '+x['id']+' ['+x['action_class']+']: '+x['recommended_fix'] for x in findings)+'\n';(D/'REMEDIATION-PLAN.md').write_text(plan)
(D/'VALIDATION-SUMMARY.md').write_text('# Validation summary\n\noverall_verdict: risky\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false\n\nG01-G15 15/15; staticinventory25371/25371 scopedaccounting, notsemanticpass; safe_runtime6/6 processobservations,4exit0/2nonzero. 8Findings:1Currentmutableprebuild/7manual. NoCurrentwriteauthority; oldLivecollectorincident retained.\n')
print(json.dumps({'audit':aid,'evidence':len(evidence),'assets':len(inv['assets']),'counts':dict(counts),'changed':changed,'inventorybytes':(D/'INVENTORY-PARITY.json').stat().st_size}))
