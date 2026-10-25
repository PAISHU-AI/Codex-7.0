import json,hashlib,datetime,stat,zipfile,collections
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');R=P/'00_RUNTIME_GOVERNANCE/audits/agent-role-handoff-repair-20261002';B=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261002-233700';D=R/'PAISHU-Codex-Global-Audit-20261002-233700'
assert not D.exists() or not any(D.iterdir());D.mkdir(exist_ok=True);now=datetime.datetime.now(datetime.timezone.utc).isoformat();aid='audit-20261002-233700';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();evidence=[];cache={};domains=[]
def proof(domain,p,summary):
 p=p.absolute();assert p.is_file() and not p.is_symlink();key=(domain,str(p));eid='EV-ATTR-'+hashlib.sha256((domain+str(p)).encode()).hexdigest()[:24].upper()
 if key not in cache:
  evidence.append({'id':eid,'domain':domain,'timestamp':now,'source':str(p),'sha256':'sha256:'+sha(p),'command':'not_run','exit_code':None,'command_class':'not_run_manual','reason':'Artifactwriter reviewed actual hashed linkedreceipt; original commandoutputs inside exactrefs, not replayed bywriter.','redacted_summary':summary,'sensitive_data_included':False,'raw_session_content_included':False});cache[key]=eid
 return eid
for i in range(1,16):
 dom='G%02d'%i;p=R/('AUDIT-'+dom+'.json');v=json.loads(p.read_text());refs=[proof(dom,p,'Currentnative G01-G15 domain result')]
 for ref in v['evidence_refs']:refs.append(proof(dom,P/ref,'Actual bounded observation/proof with scope and uncertainty retained'))
 domains.append({'id':dom,'name':dom,'status':'pass' if v['outcome']=='SUCCEEDED' else 'manual_check','summary':v['redacted_summary'],'evidence_ids':list(dict.fromkeys(refs)),'critical_runtime':i in (1,7,8,14,15)})
inv=json.loads((B/'INVENTORY-PARITY.json').read_text());counts=collections.Counter();changes=[];allowed=[P/'portable-runtime',P/'scripts',P/'00_RUNTIME_GOVERNANCE/manifests',P/'skill_system/codex'];promotion=json.loads((R/'SOURCE29-LIVE29-CURRENT6-PROMOTION-PLAN.json').read_text());named={Path(x['target_path']) for x in promotion['Source29']};named.add(P/'portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_v7_internal_current_selection.py');zpath=P/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
with zipfile.ZipFile(zpath) as z:headers={x.filename:x for x in z.infolist()}
for row in inv['assets']:
 loc=row['locator'];row['observed_at']=now
 if '!' in loc and loc.split('!',1)[0]==str(zpath):
  info=headers.get(loc.split('!',1)[1].lstrip('/'));counts['ZIP_header']+=1
  if info is None:row.update(static_validation='unavailable',reason='Currentcentralheader not present; payload not read.')
  continue
 f=Path(loc)
 if not f.is_absolute() or not f.exists() or f.is_symlink():counts['unavailable']+=1;row.update(static_validation='unavailable',reason='Namedpath unavailable/symlink; nofollow boundary.');continue
 st=f.stat();row['mode']=oct(stat.S_IMODE(st.st_mode));row['size']=st.st_size;counts['named_stat']+=1
 if f.is_file() and (f in named or row.get('observed_sha256') and any(root==f or root in f.parents for root in allowed)):
  new='sha256:'+sha(f);old=row.get('observed_sha256');row['observed_sha256']=new;counts['Source_hash']+=1
  if old!=new:changes.append({'path':loc,'old':old,'current':new})
 elif row.get('observed_sha256'):
  row['historical_sha256']=row.pop('observed_sha256');row.update(static_validation='manual_check',reason='Fresh metadata only; previousdigest preserved as historical, no protected/privatebody hash read thisbatch.')
existing={row['locator'] for row in inv['assets']}
for target in json.loads((R/'LIVE30-EXACT-MIRROR-PLAN.json').read_text())['targets']:
 for f,layer in [(Path(target['source']),'canonical_portable'),(Path(target['target']),'live')]:
  if str(f) in existing:continue
  assert f.is_file() and not f.is_symlink();st=f.stat()
  inv['assets'].append({'asset_id':'new-mit-'+hashlib.sha256(str(f).encode()).hexdigest()[:24],'layer':layer,'locator':str(f),'asset_type':'named asset metadata','state':'current','static_validation':'pass','reason':'Exact approved Source/Live file SHA and mode; not full production behavior','mode':oct(stat.S_IMODE(st.st_mode)),'size':st.st_size,'observed_sha256':'sha256:'+sha(f),'evidence_ids':[],'observed_at':now});existing.add(str(f));counts['exact_new_Source_Live']+=1
review={'audit_id':aid,'baseline':str(B/'INVENTORY-PARITY.json'),'baseline_sha256':sha(B/'INVENTORY-PARITY.json'),'rows':len(inv['assets']),'counts':dict(counts),'actual_changed_Source_hashes':changes,'approved_named_Source6':sorted(str(x) for x in named),'Current_zip_header_only':True,'Live_Quark_private_or_Hostmemory_body_read':False,'scope':'Existingnamed25395 records; metadata/allowedCanonicalCode/hash plus exactRootapprovedDoc3+G09 Source6, ZIPcentralheaders. Staticaccounting not fullsemanticcoverage; unknowns retained.'};rp=R/'PRE233700-INVENTORY-REVIEW.json';rp.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n');ie=proof('GLOBAL',rp,review['scope']);inv.update(audit_id=aid,generated_at=now,actual_refresh=review)
for row in inv['assets']:row['evidence_ids']=[ie]
for row in inv['layers']:row['evidence_ids']=[ie]
inv['parity_summary']={'status':'manual_check','reason':'SourceMIT29/extra3/clock Source+Live accepted; oldCurrenta5c physicalacceptedhistorically but Source-stale. RawHost226, Live3strictermodes/privateQuark536 and externalunknown not hidden.','evidence_ids':[ie]}
findings=[json.loads(l) for l in (B/'FINDINGS.jsonl').read_text().splitlines()]
for row in findings:
 row['evidence']=next(x['evidence_ids'] for x in domains if x['id']==row['domain'])
 if row['domain']=='G15':row.update(status='open',risk='Currenta5c historically accepted but stale after rebuiltMITSource29/extra3/clocktest. Required newexact14/finalSource/profile/Current6 chain.',root_cause='CapturedSource changed; no oldCurrent verification reuse.',recommended_fix='Exact14READY Root approval, distinctpost233701/newV3+RootV8/zero-memorysettlement/stage-first/Current6A2/platform and fullnewrequiredgates.')
 if row['id']=='G05-REDISTRIBUTION-RIGHTS213':row.update(risk='Historical213rights evidence retained; current rawSource records207manual/84license-recorded-before-sharing/47reviewed. Six rebuiltMIT roots accepted with prospective extent-licensable contribution disposition; no historicalintake orwholepackagegrant.',recommended_fix='Keep publicfullpayload gate failclosed, unresolvedsource evidence and provider conditions; no fabricated rightsgrant.')
 if row['domain']=='G11':row.update(risk='ActualregisteredCQO parameter fixes built-in inheritedCEO identity mismatch, scopedindependentpaperreview plusCCOqualifiedNOTICE review; full18runtime/anonymous/backend/production notproved.',recommended_fix='Preserve originalidentity refusal andactualregistered-role scope; no capretry or falsegeneralcoverage.')
 if row['domain']=='G14':row.update(risk='InitialAUDITrestore conflict was Sourceclock test1 before exactLive1 mirror; pair now independentlyaccepted, originalmanual remains. NewCurrent/Restore/Release stillpending.',recommended_fix='Newrequired Currentdependent verification, no HostMemory restore or oldresultrewrites.')
for ident,domain,summary,ref in [('G05-SIX-MIT-RECONSTRUCTION-SCOPED','G05','ActualSource29/Live30 rebuilt from fixedMIT originals and qualifiedRoot prospective contribution scope, historicalintake notretrogranted, wholepublicguard unchanged.','SOURCE29-REPAIRED-ACTUAL-promote-source29-RECEIPT.json'),('G01-HISTORICAL-FIXTURE-CLOCK','G01','First953run949pass/3skip/1fail retained; immutablepolicy/test-only fixedvalidwindow and exactexpiry negative focused1pass, Source/Livepair accepted. Fullfresh953 pending at snapshot; productionexpiry unchanged.','HISTORICAL-CLOCK-SOURCE1-FOCUSED-ACTUAL-RECEIPT.json')]:
 eid=proof(domain,R/ref,summary);findings.append({'id':ident,'domain':domain,'severity':'medium','status':'fixed','scope':'project','risk':summary,'root_cause':'Bounded reconstructed-source or historicalfixture qualification; distinct actual checks retained.','recommended_fix':'Preserve newscoped evidence and nativehistory; no implicit public/production/Host grants.','verification':summary,'owner':'paishu-ceo-agent','evidence':[eid],'action_class':'approval_required'})
ui_proof=proof('G04',P/'00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/root-observations/ROOT-RESUME-01-USER-UI-ACCEPTANCE.json','Actual user confirms both current-chat cards normal; not inferred native rendering across sessions.')
for row in findings:
 if row['domain']=='G04':row['evidence'].append(ui_proof)
s=json.loads((B/'G01-G15-STATUS.json').read_text());s.update(audit_id=aid,generated_at=now,domains=domains,phase='EVIDENCE_ONLY',audited_assets_modified=False,state_sync_status='not_updated_read_only_audit',overall_verdict='risky')
for x in s['maturity_dimensions']:x['evidence_ids']=[ie]
for x in s['authority_map']:x['evidence_ids']=[ie]
s['coverage']['static_inventory']['static_disposition_counts']=dict(collections.Counter(x['static_validation'] for x in inv['assets']));s['coverage']['static_inventory']['scope']=review['scope'];commands=[]
for f in R.glob('*.json'):
 try:v=json.loads(f.read_text())
 except Exception:continue
 if isinstance(v,dict) and v.get('task_id','').startswith(('STATUS-','AUDIT-')) and v.get('command_evidence') and 'status' in v:commands.append(v)
actual=R/'PRE233700-ACTUAL-COMMAND-REVIEW.json';actual.write_text(json.dumps({'count':len(commands),'records':[{'task_id':v['task_id'],'status':v['status'],'command_evidence':v['command_evidence']} for v in commands],'private_body_scope':'MemoryNode exactCanonical childenv; other registeredcollectors bounded outputscope. Not wholeHost/remote acceptance.'},indent=2)+'\n');ce=proof('GLOBAL',actual,'Actual21 native command receipts/streams hash observations; explicitnonzero acceptedmanual, not allPASS')
s['coverage']['safe_runtime']={'total':len(commands),'tested':len(commands),'manual_check':0,'unavailable':0,'coverage_percent':100,'exit_zero':sum(v['command_evidence']['exit_code']==0 for v in commands),'exit_nonzero':sum(v['command_evidence']['exit_code']!=0 for v in commands),'evidence_ids':[ce],'scope':'Executedprocess accounting only; commands exit1/manual are notsemanticPASS.21freshregisteredSTATUS/AUDIT commands, noexternalproviders/Hostmemory writes.'}
for f,x in [('G01-G15-STATUS.json',s),('INVENTORY-PARITY.json',inv)]: (D/f).write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
for f,x in [('EVIDENCE-INDEX.jsonl',evidence),('FINDINGS.jsonl',findings)]: (D/f).write_text(''.join(json.dumps(y,ensure_ascii=False,separators=(',',':'))+'\n' for y in x))
sections={'Overall Verdict':'risky; Source29 reconstruction plusextra3 andSource/Live clockfixture repair accepted; Currenta5c Source-stale. No globalgreen.','Audit Coverage':'15domains/25395scopedrecords;21actualregisteredcommands, accountingnotsemantic100.','Authority Map':'CanonicalSource only; Rootexactapprovals separatefromplatform; Liveexecutionmirror/Currentderivative; Hostmemoryobserveonly.','G01-G15 Status Matrix':'\n'.join(x['id']+': '+x['status']+' '+x['summary'] for x in domains),'Maturity Dimensions':'\n'.join(x['id']+': '+x['status'] for x in s['maturity_dimensions']),'Critical Findings':'\n'.join(x['id']+': '+x['status']+' '+x['risk'] for x in findings),'Validation':'First953 actual949pass/3skip/1fail preserved; focusedclock1pass; 35/35+8/8 actualpassed. Freshcomplete953 pending separately. SixSourceMIT reconstruction+Live30 accepted; rawattributionnonzero/manual retained. No fresh18 or whole derivative grant.','Residual Risks':'RawcurrentSource207manual/84license-recorded/47reviewed; historical213table retained; Hostrawparity separateobserve-only; privateQuarkmetadata; role/backend/externalautomation/privacyunknown; current-chat two cards humanaccepted; priorstage6closed/known50reportonly. HistoricalLivecollectorincident retainedseparate, currentNodeexactCanonical; no new Source grants, MIT declarations do not complete intake/adaptation proof.','Next Actions':'Rootexact14READYauthorization, post233701/newSourceRootprofile/registry/memorysettlement, freshCurrent6A2/platform oncebuild/fullverification andcloseout. No furtherSourcecodechange planned.'}
report='# Independent Source audit233700\n\noverall_verdict: risky\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false\n\n'+'\n\n'.join('## '+k+'\n\n'+v for k,v in sections.items())+'\n';(D/'GLOBAL-AUDIT-REPORT.md').write_text(report)
(D/'REMEDIATION-PLAN.md').write_text('# Remediation plan\n\nExactlyone mutable G15 newSource/package closure; source-consumer/publicguard/current-chatUI/SourceMITsix/clockfixture scopedfixed evidence; remaining manual findings report-only.\n\n'+ '\n'.join('- '+x['id']+' ['+x['action_class']+']: '+x['recommended_fix'] for x in findings)+'\n')
(D/'VALIDATION-SUMMARY.md').write_text('# Validation summary\n\noverall_verdict: risky\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false\n\nSevenartifacts,15freshdomains,25395namedinventory;21actualnativeprocesses, nonzero/manual retained.1mutable Currentprebuild +manualrawdomains+UI/sourceconsumer/publicguardfixed; no wholelicencegreen. Artifactwriter onlynewauditfiles, while PrimaryforegroundQueue claims/settlements are separateactualwrites.\n')
print(json.dumps({'directory':str(D),'evidence_count':len(evidence),'inventory_rows':len(inv['assets']),'findings':len(findings),'command_count':len(commands),'inventory_bytes':(D/'INVENTORY-PARITY.json').stat().st_size,'Source_changes_observed':len(changes)}))
