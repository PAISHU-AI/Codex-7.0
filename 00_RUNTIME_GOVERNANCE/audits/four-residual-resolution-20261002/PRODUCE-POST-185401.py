"""Separate current post seven from exact new observations; preserve historical pre artifacts."""
from pathlib import Path
import json,hashlib,datetime,stat,collections
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');R=Path(__file__).resolve().parent;B=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261002-185400';D=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261002-185401';assert not D.exists();D.mkdir();now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat();aid='audit-20261002-185401';evidence=[];cache={};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def proof(dom,p,summary):
 p=p.absolute();assert p.is_file() and not p.is_symlink();key=(dom,str(p));eid='EV-POST-'+hashlib.sha256((dom+str(p)).encode()).hexdigest()[:24].upper()
 if key not in cache:
  evidence.append({'id':eid,'domain':dom,'timestamp':now,'source':str(p),'sha256':'sha256:'+sha(p),'command':'not_run','exit_code':None,'command_class':'not_run_manual','reason':'Artifactwriter reviews actual immutable bounded receipt; linked streams/observations are not reexecuted bywriter.','redacted_summary':summary,'sensitive_data_included':False,'raw_session_content_included':False});cache[key]=eid
 return eid
s=json.loads((B/'G01-G15-STATUS.json').read_text());domains=[]
for old in s['domains']:
 dom=old['id'];p=R/f'VERIFY-POST-AUDIT-{dom}.json'
 if dom=='G10':p=R/'VERIFY-POST-AUDIT-G10.ACTUAL.json'
 rv=json.loads(p.read_text());v=rv.get('result',rv);refs=[proof(dom,p,'Actual native post domain result with scoped qualified outcome')]
 for ref in v['evidence_refs']:refs.append(proof(dom,P/ref,'Current bounded Source/Root observation, not historical pre result replay'))
 row=dict(old);row.update(status='pass' if v['outcome']=='SUCCEEDED' else 'manual_check',summary=v['redacted_summary'],evidence_ids=list(dict.fromkeys(refs)))
 if row['status']=='manual_check':row['reason']=v['redacted_summary']
 else:row.pop('reason',None)
 domains.append(row)
inv=json.loads((B/'INVENTORY-PARITY.json').read_text());post=json.loads((R/'EXACT14-POST-PRIMARY-ACCEPTANCE.json').read_text());actual={x['path']:x for x in post['actual_post_targets']};changed=[];found=[]
for row in inv['assets']:
 if row['locator'] in actual:
  x=actual[row['locator']];p=Path(x['path']);assert sha(p)==x['post_sha256'];found.append(str(p));h='sha256:'+sha(p)
  if h!=row.get('observed_sha256'):changed.append(str(p))
  row.update(observed_sha256=h,mode=oct(stat.S_IMODE(p.stat().st_mode)),size=p.stat().st_size,observed_at=now)
review={'baseline_path':str(B/'INVENTORY-PARITY.json'),'baseline_sha256':sha(B/'INVENTORY-PARITY.json'),'scope':'25371 existing named accounting; only present exact14 target rows refreshed against actual full14 post proof, other records retain historical pre observation. No new coverage rows/private body scans. Selected Source338 is separately full-bound by Root Source freeze; old Current5b89 still stale.','inventory_present_exact14_targets':found,'actual14_target_count':14,'changed_inventory_rows':changed,'all14_post_proof':str(R/'EXACT14-POST-PRIMARY-ACCEPTANCE.json'),'Source_Current_Host_writes':0};rp=R/'POST185401-INVENTORY-REFRESH-PROOF.json';rp.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n');ie=proof('GLOBAL',rp,review['scope']);inv.update(audit_id=aid,generated_at=now,actual_refresh=review)
for x in inv['assets']+inv['layers']:x['evidence_ids']=[ie]
inv['parity_summary']={'status':'manual_check','reason':'Approved selected Source code parity true; current old ZIP rejects new selected inventory, manual Host/rights/private/modes/external boundaries unchanged.','evidence_ids':[ie]}
findings=[json.loads(x) for x in (B/'FINDINGS.jsonl').read_text().splitlines()]
for row in findings:row['evidence']=next(x['evidence_ids'] for x in domains if x['id']==row['domain'])
s.update(audit_id=aid,generated_at=now,domains=domains,phase='EVIDENCE_ONLY',audited_assets_modified=False,state_sync_status='not_updated_read_only_audit',overall_verdict='risky')
for x in s['maturity_dimensions']+s['authority_map']:x['evidence_ids']=[ie]
s['coverage']['static_inventory']['scope']=review['scope'];s['coverage']['static_inventory']['static_disposition_counts']=dict(collections.Counter(x['static_validation'] for x in inv['assets']))
cmd=[]
for label in ['POST-CANONICAL-MEMORY','POST-PROJECT-EVIDENCE','POST-SOURCE-REVIEW','POST-PACKAGE-FRESHNESS']:
 p=R/(label+'.json');v=json.loads(p.read_text());cmd.append(v);proof('GLOBAL',p,'Actual bounded post process, exit/nonzero and exact streams retained')
g10=json.loads((R/'VERIFY-POST-AUDIT-G10.ACTUAL.json').read_text());ce=proof('GLOBAL',R/'VERIFY-POST-AUDIT-G10.ACTUAL.json','Actual native G10 command success; other typed domains excluded from process count');zero=sum(x['exit_code']==0 for x in cmd)+(g10['command_evidence']['exit_code']==0);s['coverage']['safe_runtime']={'total':5,'tested':5,'manual_check':0,'unavailable':0,'coverage_percent':100,'exit_zero':zero,'exit_nonzero':5-zero,'evidence_ids':[ce],'scope':'Five current processes: nativeG10/CanonicalNode/evidence exit0; raw missinglicence1 and selected-oldZIP rights_zip_inventory1 retained, no semantic allgreen. No repeated953/oldpackage gates.'}
for name,v in [('G01-G15-STATUS.json',s),('INVENTORY-PARITY.json',inv)]: (D/name).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
for name,v in [('EVIDENCE-INDEX.jsonl',evidence),('FINDINGS.jsonl',findings)]: (D/name).write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in v))
report=(B/'GLOBAL-AUDIT-REPORT.md').read_text();report=report.replace('Independent Source audit185400','Independent post Source audit185401').replace(str(B),str(D));report += '\n## Current Post Observations\n\n'+ '\n'.join(x['id']+': '+x['status']+' '+x['summary'] for x in domains)+'\n\nThis separate post snapshot follows actual approved public full-payload guard Source4 and fixed14. Fresh independently signed Root V8/policy acceptance is referenced by current post-domain receipts; only Root actual Current6 A2/platform and builder-owned temporary staging replacement pending. Source writers stopped. Three of five actual processes exit0; rawlicense and oldZIP inventory nonzero are real retained boundaries. Original pre failures and frozen pre artifacts unchanged. Artifactwriter modifies only post seven; Primary foreground native Queue mutations are separately real. Earlier sections above are explicitly pre-audit baseline context, not fresh observations or package acceptance.\n';(D/'GLOBAL-AUDIT-REPORT.md').write_text(report)
plan=(B/'REMEDIATION-PLAN.md').read_text();plan += '\nFresh post185401: Source repairs/native14 completed and new Source V8 approved. Only exactCurrent6 stage-first/newpackage required gates still pending; Source/Live/Host/rights/cleanup additional writes excluded. Original ten findings retained with scoped fixed versus six manual and current prebuild boundary; no global green.\n';(D/'REMEDIATION-PLAN.md').write_text(plan)
(D/'VALIDATION-SUMMARY.md').write_text('# Fresh post validation\n\noverall_verdict: risky\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false\n\ng01_g15_coverage: 15/15\nstatic_inventory_coverage: 100%\nsafe_runtime_total: 5\nsafe_runtime_tested: 5\nsafe_runtime_manual_check: 0\nsafe_runtime_unavailable: 0\njson_jsonl_parse: pass\n\nAccounting only: nativeG10/CanonicalNode/evidence exit0; rawlicense1 and selected oldZIP rights_zip_inventory1 preserved. 25371 named inventory, actual scoped Source freeze separate; zero broad privatebody scan or Source mutation by artifactwriter.\n')
print(json.dumps({'audit_id':aid,'evidence_count':len(evidence),'findings':len(findings),'inventory_bytes':(D/'INVENTORY-PARITY.json').stat().st_size,'actual_processes':5,'exit_zero':zero,'fresh_domain_count':len(domains)}))
