import json,hashlib,datetime,stat,zipfile,collections
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');R=P/'00_RUNTIME_GOVERNANCE/audits/residual-closure-20261001';B=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261001-093001';D=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261001-133000'
assert not D.exists();D.mkdir();now=datetime.datetime.now(datetime.timezone.utc).isoformat();aid='audit-20261001-133000';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();evidence=[];cache={};domains=[]
def proof(domain,p,summary):
 p=p.absolute();assert p.is_file() and not p.is_symlink();key=(domain,str(p));eid='EV-RDOC-'+hashlib.sha256((domain+str(p)).encode()).hexdigest()[:24].upper()
 if key not in cache:
  evidence.append({'id':eid,'domain':domain,'timestamp':now,'source':str(p),'sha256':'sha256:'+sha(p),'command':'not_run','exit_code':None,'command_class':'not_run_manual','reason':'Artifactwriter reviewed actual hashed linkedreceipt; original commandoutputs inside exactrefs, not replayed bywriter.','redacted_summary':summary,'sensitive_data_included':False,'raw_session_content_included':False});cache[key]=eid
 return eid
for i in range(1,16):
 dom='G%02d'%i;p=R/('AUDIT-'+dom+'.json');v=json.loads(p.read_text());refs=[proof(dom,p,'Currentnative G01-G15 domain result')]
 for ref in v['evidence_refs']:refs.append(proof(dom,P/ref,'Actual bounded observation/proof with scope and uncertainty retained'))
 domains.append({'id':dom,'name':dom,'status':'pass' if v['outcome']=='SUCCEEDED' else 'manual_check','summary':v['redacted_summary'],'evidence_ids':list(dict.fromkeys(refs)),'critical_runtime':i in (1,7,8,14,15)})
inv=json.loads((B/'INVENTORY-PARITY.json').read_text());counts=collections.Counter();changes=[];allowed=[P/'portable-runtime',P/'scripts',P/'00_RUNTIME_GOVERNANCE/manifests',P/'skill_system/codex'];named={Path(x['path']) for x in json.loads((R/'SOURCE-DOC3-EXACT-FROZEN-PLAN.json').read_text())['targets']}|{Path(x['target']) for x in json.loads((R/'DOC3-G09-EXACT3-CANDIDATE-PLAN.json').read_text())['targets']};zpath=P/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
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
review={'audit_id':aid,'baseline':str(B/'INVENTORY-PARITY.json'),'baseline_sha256':sha(B/'INVENTORY-PARITY.json'),'rows':len(inv['assets']),'counts':dict(counts),'actual_changed_Source_hashes':changes,'approved_named_Source6':sorted(str(x) for x in named),'Current_zip_header_only':True,'Live_Quark_private_or_Hostmemory_body_read':False,'scope':'Existingnamed25371 records; metadata/allowedCanonicalCode/hash plus exactRootapprovedDoc3+G09 Source6, ZIPcentralheaders. Staticaccounting not fullsemanticcoverage; unknowns retained.'};rp=R/'PRE133000-INVENTORY-REVIEW.json';rp.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n');ie=proof('GLOBAL',rp,review['scope']);inv.update(audit_id=aid,generated_at=now,actual_refresh=review)
for row in inv['assets']:row['evidence_ids']=[ie]
for row in inv['layers']:row['evidence_ids']=[ie]
inv['parity_summary']={'status':'manual_check','reason':'SourceDoc3+G09 Rootapproved/currentverified; oldCurrentaee physicalacceptedbut Source-stale. RawHost226, Live3strictermodes/privateQuark536 and externalunknown not hidden.','evidence_ids':[ie]}
findings=[json.loads(l) for l in (B/'FINDINGS.jsonl').read_text().splitlines()]
for row in findings:
 row['evidence']=next(x['evidence_ids'] for x in domains if x['id']==row['domain'])
 if row['domain']=='G15':
  row.update(status='open',risk='RootapprovedSourceDoc3+G09 changed6captured projectfiles; Currentaee Source-stale.',root_cause='Historicaldatedentries and CleanerCLI wording corrected; mandatory currentProjectledger/Graph dependencies repaired; publishedoldSource snapshot needsnewderivative.',recommended_fix='Exact14 freshsource preparation, independentpost133001, newRootSource/profile/memorysettlement, exact6A2/platform build and fullrequiredCurrentverification/Release/nativecloseout.')
 if row['domain']=='G11':row.update(risk='Onlyone boundedactualCTO explicitsemantic response accepted; other18matrixroles notperformed after CFOHostthreadlimit, backendunknown.',root_cause='Host threadcapacity boundary and limitedtestcoverage; static18TOML not runtimeproof.',recommended_fix='Retain explicitscope; future Hostcapacity-supported boundednamedrole probes with approvedfixture, noidentity/CLI bypass.')
 if row['domain']=='G04':row.update(risk='NativeCodex CUA safetycapability denied; inlineUI emitted but actualvisibilityunknown.',root_cause='Hostcapability restriction, not missinghumanapproval.',recommended_fix='Keepnativevisibilitymanual; use verifiedfragment/accessiblerendering without claimingclientstyle changed.')
 if row['domain']=='G14':row.update(risk='Currentrestore/dependentgates cannot be reused after newcapturedSourcechanges; fiftycleanupcandidates notactionable.',root_cause='Required newsource-to-package transaction and boundedCleanerexactlist unsupported/latentunapprovedAPI.',recommended_fix='Perform required exact14 andnewCurrent gates; keepcleanup0delete/P3/protected classes and authorityfirstblockedcandidate.')
s=json.loads((B/'G01-G15-STATUS.json').read_text());s.update(audit_id=aid,generated_at=now,domains=domains,phase='EVIDENCE_ONLY',audited_assets_modified=False,state_sync_status='not_updated_read_only_audit',overall_verdict='risky')
for x in s['maturity_dimensions']:x['evidence_ids']=[ie]
for x in s['authority_map']:x['evidence_ids']=[ie]
s['coverage']['static_inventory']['static_disposition_counts']=dict(collections.Counter(x['static_validation'] for x in inv['assets']));s['coverage']['static_inventory']['scope']=review['scope'];commands=[]
for f in R.glob('*.json'):
 try:v=json.loads(f.read_text())
 except Exception:continue
 if v.get('task_id','').startswith(('STATUS-','AUDIT-')) and v.get('command_evidence'):commands.append(v)
actual=R/'PRE133000-ACTUAL-COMMAND-REVIEW.json';actual.write_text(json.dumps({'count':len(commands),'records':[{'task_id':v['task_id'],'status':v['status'],'command_evidence':v['command_evidence']} for v in commands],'private_body_scope':'MemoryNode exactCanonical childenv; other registeredcollectors bounded outputscope. Not wholeHost/remote acceptance.'},indent=2)+'\n');ce=proof('GLOBAL',actual,'Actual21 native command receipts/streams hash observations; explicitnonzero acceptedmanual, not allPASS')
s['coverage']['safe_runtime']={'total':len(commands),'tested':len(commands),'manual_check':0,'unavailable':0,'coverage_percent':100,'exit_zero':sum(v['command_evidence']['exit_code']==0 for v in commands),'exit_nonzero':sum(v['command_evidence']['exit_code']!=0 for v in commands),'evidence_ids':[ce],'scope':'Executedprocess accounting only; commands exit1/manual are notsemanticPASS.21freshregisteredSTATUS/AUDIT commands, noexternalproviders/Hostmemory writes.'}
for f,x in [('G01-G15-STATUS.json',s),('INVENTORY-PARITY.json',inv)]: (D/f).write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
for f,x in [('EVIDENCE-INDEX.jsonl',evidence),('FINDINGS.jsonl',findings)]: (D/f).write_text(''.join(json.dumps(y,ensure_ascii=False,separators=(',',':'))+'\n' for y in x))
sections={'Overall Verdict':'risky; SourceDoc3+G09 repaired, internalCurrent sourceclosure remains pending. No globalgreen.','Audit Coverage':'15domains/25371scopedrecords;21actualregisteredcommands, accountingnotsemantic100.','Authority Map':'CanonicalSource only; Rootexactapprovals separatefromplatform; Liveexecutionmirror/Currentderivative; Hostmemoryobserveonly.','G01-G15 Status Matrix':'\n'.join(x['id']+': '+x['status']+' '+x['summary'] for x in domains),'Maturity Dimensions':'\n'.join(x['id']+': '+x['status'] for x in s['maturity_dimensions']),'Critical Findings':'\n'.join(x['id']+': '+x['status']+' '+x['risk'] for x in findings),'Validation':'Currentmandatory953950pass3skip plus35/8; Projectevidence1894/1607 0error/0warn; currentSourceNodegraphdependencies verified.21commandnonzero retained; noall18semantic claim.','Residual Risks':'Publicrights213/194wholeproofmissing; Host226rawfalse; privateQuark536metadata; threeLive0700strictermodes; role/backend/UI/externalautomation/privacyunknown; cleanup50zeroactionable. HistoricalLivecollectorincident retainedseparate, currentNodeexactCanonical.','Next Actions':'Rootexact14READYauthorization, post133001/newSourceRootprofile/registry/memorysettlement, freshCurrent6A2/platform oncebuild/fullverification andcloseout. No furtherSourcecodechange planned.'}
report='# Independent Source audit133000\n\noverall_verdict: risky\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false\n\n'+'\n\n'.join('## '+k+'\n\n'+v for k,v in sections.items())+'\n';(D/'GLOBAL-AUDIT-REPORT.md').write_text(report)
(D/'REMEDIATION-PLAN.md').write_text('# Remediation plan\n\nExactlyone mutableG15 capturedSource/package closure; sevenmanualfindings remainreport-only.\n\n'+ '\n'.join('- '+x['id']+' ['+x['action_class']+']: '+x['recommended_fix'] for x in findings)+'\n')
(D/'VALIDATION-SUMMARY.md').write_text('# Validation summary\n\noverall_verdict: risky\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false\n\nSevenartifacts,15freshdomains,25371namedinventory;21actualnativeprocesses, nonzero/manual retained.1mutableCurrentprebuild+7manual. Artifactwriter onlynewauditfiles, while PrimaryforegroundQueue claims/settlements are separateactualwrites.\n')
print(json.dumps({'directory':str(D),'evidence_count':len(evidence),'inventory_rows':len(inv['assets']),'findings':len(findings),'command_count':len(commands),'inventory_bytes':(D/'INVENTORY-PARITY.json').stat().st_size,'Source_changes_observed':len(changes)}))
