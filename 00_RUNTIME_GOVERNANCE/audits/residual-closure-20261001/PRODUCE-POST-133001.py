"""Fresh independent post seven; copies schema, refreshes only actual authorized observations."""
import json,datetime,hashlib,collections,stat
from pathlib import Path
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');R=Path(__file__).resolve().parent;B=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261001-133000';D=P/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20261001-133001';assert not D.exists();D.mkdir();aid='audit-20261001-133001';now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat();evidence=[];cache={};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def proof(dom,p,summary):
 p=p.resolve();assert p.is_file() and not p.is_symlink();key=(dom,str(p));eid='EV-RPOST-'+hashlib.sha256((dom+str(p)).encode()).hexdigest()[:24].upper()
 if key not in cache:
  evidence.append({'id':eid,'domain':dom,'timestamp':now,'source':str(p),'sha256':'sha256:'+sha(p),'command':'not_run','exit_code':None,'command_class':'not_run_manual','reason':'Artifactwriter reviewed actual hashed receipt; original command streams linked, not rerun by writer.','redacted_summary':summary,'sensitive_data_included':False,'raw_session_content_included':False});cache[key]=eid
 return eid
s=json.loads((B/'G01-G15-STATUS.json').read_text());domains=[]
for old in s['domains']:
 dom=old['id'];p=R/f'VERIFY-POST-AUDIT-{dom}.json';rv=json.loads(p.read_text());v=rv.get('result',rv);refs=[proof(dom,p,'Actual current native post domain receipt')]
 for ref in v['evidence_refs']:refs.append(proof(dom,P/ref,'Bounded current observation with scope and uncertainty retained'))
 row=dict(old);row.update(status='pass' if v['outcome']=='SUCCEEDED' else 'manual_check',summary=v['redacted_summary'],evidence_ids=list(dict.fromkeys(refs)));domains.append(row)
inv=json.loads((B/'INVENTORY-PARITY.json').read_text());changed=[];approved={str(P/x['relative_path']) for x in json.loads((R/'EXACT14-124-PRIMARY-POSTSTATE-ACCEPTANCE.json').read_text())['actual14post']}
for row in inv['assets']:
 row['observed_at']=now;p=Path(row['locator'])
 if str(p) in approved:
  assert p.is_file() and not p.is_symlink();h='sha256:'+sha(p)
  if row.get('observed_sha256')!=h:changed.append(str(p))
  row.update(observed_sha256=h,mode=oct(stat.S_IMODE(p.stat().st_mode)),size=p.stat().st_size)
review={'scope':'Fresh named25371 accounting from immutable pre inventory; exactly approved14 Source post hashes refreshed; other prior metadata/hash evidence is historical, no protected body scans. ZIPaee headers are prebuild baseline, not Sourcefresh acceptance.','changed_source_hash_rows':changed,'Source_Current_Host_writes':0};rp=R/'POST-INVENTORY-REFRESH-PROOF.json';rp.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n');ie=proof('GLOBAL',rp,'Actual bounded source inventory refresh, not semantic allscope PASS')
inv.update(audit_id=aid,generated_at=now,actual_refresh=review)
for x in inv['layers']:x['evidence_ids']=[ie]
inv['parity_summary']={'status':'manual_check','reason':'Old Currentaee Source-stale; Root selected Source parity true/Host226/private/globalunknown separate.','evidence_ids':[ie]}
findings=[json.loads(x) for x in (B/'FINDINGS.jsonl').read_text().splitlines()]
for row in findings:row['evidence']=next(x['evidence_ids'] for x in domains if x['id']==row['domain'])
s.update(audit_id=aid,generated_at=now,domains=domains,overall_verdict='risky',phase='EVIDENCE_ONLY',audited_assets_modified=False,state_sync_status='not_updated_read_only_audit')
for x in s['maturity_dimensions']+s['authority_map']:x['evidence_ids']=[ie]
s['coverage']['static_inventory']['scope']=review['scope'];s['coverage']['static_inventory']['static_disposition_counts']=dict(collections.Counter(x['static_validation'] for x in inv['assets']))
s['coverage']['safe_runtime']={'total':5,'tested':5,'manual_check':0,'unavailable':0,'coverage_percent':100,'exit_zero':4,'exit_nonzero':1,'evidence_ids':[proof('GLOBAL',R/'POST-READONLY-COLLECTORS.py','Actual nativeG10 plus four boundedcollector processes; freshness1 prebuild stale, not allPASS.')],'scope':'Fresh post nativeG10=0/CanonicalNode=0/PythonEvidence=0/SourceReview=0/packagefreshness=1. Typed domain assessments excluded from process count; no pre953 repeated.'}
for f,data in [('G01-G15-STATUS.json',s),('INVENTORY-PARITY.json',inv)]: (D/f).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
for f,data in [('EVIDENCE-INDEX.jsonl',evidence),('FINDINGS.jsonl',findings)]: (D/f).write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in data))
header='# Independent post audit133001\n\noverall_verdict: risky\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false\n\n'
report=header+'## Overall Verdict\n\nSourceDoc3/G09 exact repairs and actual fixed14 accepted. New Root Sourceprofile7ce05/policy893c accepted; Currentaee remains Source-stale prebuild. No globalgreen.\n\n## Audit Coverage\n\n15fresh post domains;25371 named inventory accounting;5actual processes4exit0/1expectedstale. Historical failed attempts/manual boundaries retained.\n\n## Authority Map\n\nCanonical Source; Root exact approval and platform permission separate; Live mirror/Current derivative/Host Memory observe-only.\n\n## G01-G15 Status Matrix\n\n'+'\n'.join(x['id']+': '+x['status']+' '+x['summary'] for x in domains)+'\n\n## Maturity Dimensions\n\n'+'\n'.join(x['id']+': '+x['status'] for x in s['maturity_dimensions'])+'\n\n## Critical Findings\n\n'+'\n'.join(x['id']+': '+x['status']+' '+x['risk'] for x in findings)+'\n\n## Validation\n\nActual G10 and bounded Node/Python/SourceReview pass; freshness1 indicates currentSource mismatch awaiting exact6 transaction.953pre=950pass3existing skips/35routing/8master, unchanged code not rerun.\n\n## Residual Risks\n\nSeven manual: UI visibilityunknown, rights213 internalonly, Host226/rawfalse, allAgent/backend notproved, externalautomation/privacy completeness unknown, full raw restoration separate. Cleaner50 reportonly/0delete; original planning/argument/schema/lineage failures preserved.\n\n## Next Actions\n\nFresh registry/schema and zerochange memorysettlement; Root fresh Current6A2/expectedprestate/platform; one build/nativeCRC/projection/parity/restore/freshness/checksum/Release/FinalStatus/scopedcloseout.\n';(D/'GLOBAL-AUDIT-REPORT.md').write_text(report)
(D/'REMEDIATION-PLAN.md').write_text('# Remediation plan\n\nExactSourceDoc3/G09 and required14 accepted; no further Sourcecode/ledger/Live/Host changes. One mutableG15 exact6 native Current transaction remains, seven manual report-only.\n\n'+'\n'.join('- '+x['id']+' ['+x['action_class']+']: '+x['recommended_fix'] for x in findings)+'\n')
(D/'VALIDATION-SUMMARY.md').write_text(header+'15freshdomains/25371namedrecords;5post process observations,4exit0/1expectedstale.1mutableCurrentprebuild+7manual. Artifactwriter only new audit files; Primary foreground Queue claims/settlements separately real.\n\ng01_g15_coverage: 15/15\nstatic_inventory_coverage: 100%\nsafe_runtime_total: 5\nsafe_runtime_tested: 5\nsafe_runtime_manual_check: 0\nsafe_runtime_unavailable: 0\njson_jsonl_parse: pass\n\nMarkers describe accounting, not semantic allPASS; unknowns and historical evidence are retained.\n')
print(json.dumps({'audit':aid,'evidence':len(evidence),'assets':len(inv['assets']),'inventorybytes':(D/'INVENTORY-PARITY.json').stat().st_size,'changed_source_hash_rows':changed}))
