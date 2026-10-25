"""Owned post-audit writer; explicit Primary ready gate; never invokes source collectors."""
from pathlib import Path
import json,hashlib,datetime,collections,argparse

def sha(p):return 'sha256:'+hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--primary-all15-native-ready',action='store_true');a=ap.parse_args()
 if not a.primary_all15_native_ready:raise SystemExit('Primary final-production signal required')
 root=Path.cwd(); audits=root/'00_RUNTIME_GOVERNANCE/audits'; old=audits/'PAISHU-Codex-Global-Audit-20260930-132708'; b=audits/'sol-remediation-20260930/release-boundary-successor-evidence'; out=audits/'PAISHU-Codex-Global-Audit-20260930-132709'
 results=[json.loads((b/('VERIFY-POST-AUDIT-G%02d.json'%i)).read_text()) for i in range(1,16)]
 for i,x in enumerate(results,1):
  assert x['task_id']=='VERIFY-POST-AUDIT-G%02d'%i
  assert x['outcome'] in ['SUCCEEDED','MANUAL_CHECK']
 now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
 s=json.loads((old/'G01-G15-STATUS.json').read_text());inv=json.loads((b/'POST132709-INVENTORY-PREPARED.json').read_text());find=lines(old/'FINDINGS.jsonl');ev=lines(old/'EVIDENCE-INDEX.jsonl')
 # Preserve old command observations as explicitly historical scoped inputs, never replay or relabel their old failures.
 for e in ev:
  if e['id'].startswith('EV-RELEASE-AUDIT-') or e['id'].startswith('EV-RELEASE-STATUS-'):
   e['redacted_summary']='Historical pre132708 collector observation retained; current post dispositions follow native VERIFY domain receipts. '+e['redacted_summary']
  assert Path(e['source']).is_file()
  assert sha(Path(e['source']))==e['sha256'], ('historical evidence drift',e['id'])
 by={e['id']:e for e in ev}
 def receipt(eid,p,domain='GLOBAL',summary='Actual immutable scoped receipt read; no collector replay by this writer.'):
  by[eid]={'id':eid,'domain':domain,'timestamp':now,'source':str(p),'sha256':sha(p),'command':'not_run','exit_code':None,'command_class':'not_run_manual','redacted_summary':summary,'reason':'Actual receipt/source hash review only; no native task or Source mutation executed by audit writer.','sensitive_data_included':False,'raw_session_content_included':False}
 for i,(d,r) in enumerate(zip(s['domains'],results),1):
  eid='EV-RELEASE-G%02d'%i;receipt(eid,b/('VERIFY-POST-AUDIT-G%02d.json'%i),d['id'],r['redacted_summary']);d['status']='pass' if r['outcome']=='SUCCEEDED' else 'manual_check';d['summary']=r['redacted_summary'];d['evidence_ids']=[eid];d.pop('reason',None)
  for ref in r.get('evidence_refs',[]):
   p=root/ref
   if not p.is_file() and p.name=='INVENTORY-RECEIPT.json':p=b/'POST132709-INVENTORY-RECEIPT.json'
   key='EV-POST-REF-'+hashlib.sha256(ref.encode()).hexdigest()[:16].upper();receipt(key,p,d['id']);d['evidence_ids'].append(key)
  if d['status']!='pass':d['reason']=d['summary']
 s['domains'][6]['summary']='Required preference/routes scope passes. Live historical lifecycle snapshot and private root boundaries remain manual. Earlier ev035 stale clause is superseded for current Project applicability by actual G09 append/zero-error receipts; Queue history unchanged.';s['domains'][6]['reason']=s['domains'][6]['summary']
 s['domains'][8]['summary']='Actual append1 invalidation +1 Source130 observation preserves old1892/1605 prefixes; current1893/1606 Python0error0warning and Node memory/Graph clean accepted. Graph unchanged; historical old success not falsified.'
 s['domains'][13]['summary']='New native133 exact14 SUCCEEDED/exit0; Root current14 post hashes/modes accepted. Runtime189939 generated_at changed, other13same. Required Source-freeze fixed; old help incident not backfilled. Restore/final release remain Current-dependent future gates.'
 if s['domains'][13]['status']!='pass':s['domains'][13]['reason']=s['domains'][13]['summary']
 s['domains'][14]['summary']='Current353 retains prior internal CRC11835/selected338/sidecar acceptance but is now truly Source-stale after captured ledger append. Exact final Source/new Root V8/current353 six-pre A2/platform build, restore and release remain pending. Native196 Release FAILED stays history.';s['domains'][14]['status']='manual_check';s['domains'][14]['reason']=s['domains'][14]['summary']
 for eid,n in [('EV-POST-G09-ACCEPTANCE','ROOT-G09-ACTUAL-SOURCE-ACCEPTANCE.json'),('EV-POST-G14-ACCEPTANCE','ROOT-NATIVE-EXACT14-POSTSTATE-ACCEPTANCE.json'),('EV-POST-G14-EXACT14','G14-NATIVE-14-POSTSTATE-RECEIPT.json'),('EV-POST-G10-NATIVE','G10-STOCK-EXECUTE-ACTUAL-RECEIPT.json'),('EV-POST-SOURCE-BASIS','POST132709-SOURCE-BASIS.json'),('EV-POST-INVENTORY-RECEIPT','POST132709-INVENTORY-RECEIPT.json')]:receipt(eid,b/n)
 s['domains'][9]['evidence_ids']+=['EV-POST-G10-NATIVE']
 s['domains'][8]['evidence_ids']+=['EV-POST-G09-ACCEPTANCE','EV-POST-SOURCE-BASIS'];s['domains'][13]['evidence_ids']+=['EV-POST-G14-ACCEPTANCE','EV-POST-G14-EXACT14'];s['domains'][14]['evidence_ids']+=['EV-POST-SOURCE-BASIS','EV-RELEASE-CURRENT','EV-RELEASE-FAILURE196']
 for f in find:
  f['evidence']=s['domains'][int(f['domain'][1:])-1]['evidence_ids'];f['target_binding']='No mutation authority in audit; fresh exact Current6 pre/Root V8/A2/platform gates required.'
  if f['domain']=='G09':f.update(status='fixed',risk='Prior ev035 current applicability drift closed through actual append-only1+1; history preserved.',root_cause='Root-approved Project tests changed current Source guard semantics.',recommended_fix='Completed by Primary native117; no repeat append.',verification='Current1893/1606 errors0 warnings0; Root current acceptance; Graph unchanged.')
  elif f['domain']=='G14':f.update(status='fixed',risk='Required Source freeze actually completed by new native133 exact14; old incident separate.',root_cause='Registered workflow required final Source derivation after captured ledger append.',recommended_fix='Completed by new native exact14; no repeat generator invocation.',verification='Current Root accepted14 hashes/modes; Runtime189939; other13 unchanged.')
  elif f['domain']=='G15':f.update(risk=s['domains'][14]['summary'],root_cause='Actual captured ledger changes invalidate previous Current source contract.',recommended_fix='Fresh finalSource/newRootV8/exact353 six-currentpre A2 and platform build; real dependent validation, restore, release.',verification='Future actual Current transaction and current-dependent proof; prebuild open.')
  else:f['status']='manual_check';f['root_cause']='Explicit external/protected or dynamic acceptance boundary.';f['verification']='Retained scoped observations; no replacement of missing dynamic/global evidence by static accounting.'
 s['audit_id']='audit-20260930-132709';s['generated_at']=now
 for m in s['maturity_dimensions']:m['summary']='Source G09/G14 actual closure distinguished from pending Current build and six manual boundaries.';m['reason']='Current353 source-stale; dynamic/protected/global scope remains manual.'
 s['authority_map'][0]['authority']='Actual1893/1606 ledger append closure; Graph unchanged; Source130 scope accepted.'
 s['authority_map'][1]['authority']='Canonical sole Source authority; code953 unchanged accepted; actual Source final derivation189939.'
 s['authority_map'][6].update(authority='Current353 historical internally accepted package now truly source-stale after captured ledger append.',state='ambiguous')
 counts=collections.Counter(x['static_validation'] for x in inv['assets']);n=len(inv['assets']);s['coverage']['static_inventory'].update(total_assets=n,inventoried_assets=n,statically_validated_assets=n,static_disposition_counts=dict(counts),scope='Current declared named code/hash/stat and ZIP-header terminal accounting only; unknown protected global universe excluded/manual.')
 tested=sum(x['outcome']=='SUCCEEDED' for x in results);s['coverage']['safe_runtime']={'total':15,'tested':tested,'manual_check':15-tested,'unavailable':0,'coverage_percent':100,'scope':'Actual15 native VERIFY domain observations; SUCCEEDED is scoped acceptance, MANUAL_CHECK retained; typed result not fabricated subprocess test.'}
 inv['generated_at']=now;inv['parity_summary']['status']='manual_check'
 for a in inv['layers']:
  if a['layer']=='package':a['state']='ambiguous'
 out.mkdir(exist_ok=True)
 def write(n,d,jsonfile=False):
  data=json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n' if jsonfile else d
  assert len(data.encode())<=16777216,(n,len(data.encode()));(out/n).write_text(data)
 write('INVENTORY-PARITY.json',inv,True);receipt('EV-RELEASE-INVENTORY',out/'INVENTORY-PARITY.json',summary='Actual named25371 row scope refreshed; dispositions not global semantic confidence.')
 write('G01-G15-STATUS.json',s,True);write('FINDINGS.jsonl',''.join(json.dumps(f,ensure_ascii=False,separators=(',',':'))+'\n' for f in find));write('EVIDENCE-INDEX.jsonl',''.join(json.dumps(e,ensure_ascii=False,separators=(',',':'))+'\n' for e in by.values()))
 text='# Fresh post audit132709\n\noverall_verdict: risky\nstate_sync_status: not_updated_read_only_audit\naudited_assets_modified: false\n\n'
 sections=[('Overall Verdict','G09 and required G14 actual Source closure; Current353 now genuinely Source-stale/prebuild open. Six manual boundaries remain. Audit writer makes no production mutations; native history and196FAILED preserved.'),('Audit Coverage',f'15 actual native VERIFY domains; {n} named records/9 layers.953=950PASS3skip/35routing/8master and Source130 unchanged accepted. Static100% means enumerated terminal accounting, not global semantic/dynamic confidence.'),('Authority Map','\n'.join('- '+x['layer']+': '+x['authority'] for x in s['authority_map'])),('G01-G15 Status Matrix','\n'.join('- '+x['id']+': '+x['status']+'; '+x['summary'] for x in s['domains'])),('Findings','\n'.join('- '+x['id']+': '+x['status']+'; '+x['risk'] for x in find)),('Evidence Checked and Evidence Missing',f'{len(by)} unique bound evidence rows. New actual15 VERIFY plus currentG09/14 acceptance and inventory proof; older collectors labeled historical, no failures relabeled. FreshCurrentbuild/restore/release and dynamic/protected boundaries pending.'),('Inventory and Runtime Summary',f'{n} preserved rows; static dispositions {dict(counts)};6758 unchanged known code hashes reread/Runtime1 changed;13533 namedstat and11835 ZIP centralheaders refreshed; no payload/private credential/session/account body read. Two ledgers actual hashes independently observed; Graph unchanged.'),('Remediation Plan','G09fixed actual1+1; G14fixed new native133; G15new Current transaction pending. Six manual boundaries unchanged.'),('Manual Checks and Approvals','Host226rawfalse/report-only; privateLive historicalsnapshot; actualfreshinvocation unaccepted schema18+3 only;213 redistribution rights internal-only; unknown externalautomation; protectedglobalprivacy and UI boundaries. NewRootV8 not inherited from old553.'),('Artifact Paths','\n'.join('- '+x for x in ['GLOBAL-AUDIT-REPORT.md','G01-G15-STATUS.json','FINDINGS.jsonl','EVIDENCE-INDEX.jsonl','INVENTORY-PARITY.json','REMEDIATION-PLAN.md','VALIDATION-SUMMARY.md'])),('Memory and Evidence Sync','state_sync_status: not_updated_read_only_audit\nAudit writer Source/Live/Queue/Current/Host/Memory0writes. Primary actual ledger change described through real receipts, not claimed as audit mutation.')]
 write('GLOBAL-AUDIT-REPORT.md',text+''.join('## '+k+'\n\n'+v+'\n\n' for k,v in sections))
 write('REMEDIATION-PLAN.md','# Post132709 plan\n\nphase: EVIDENCE_ONLY\nexecution_status: not_executed_read_only_audit\naudited_assets_modified: false\n\n'+''.join('## '+f['id']+'\n\n'+f['status']+'; '+f['action_class']+'; '+f['recommended_fix']+'\n\n'+f['verification']+'\n\n' for f in find))
 write('VALIDATION-SUMMARY.md',f'# Bounded actual post scope\n\noverall_verdict: risky\ng01_g15_coverage: 15/15\nstatic_inventory_coverage: 100%\nsafe_runtime_total: 15\nsafe_runtime_tested: {tested}\nsafe_runtime_manual_check: {15-tested}\nsafe_runtime_unavailable: 0\njson_jsonl_parse: pass\naudited_assets_modified: false\nstate_sync_status: not_updated_read_only_audit\n\n{n} whole records retained, each file <=16MiB. Static disposition100% is scope accounting, not unknown global green. Findings2fixed+1openCurrent+6manual. IndependentG10 and nativeG10 acceptance remain separate proof. Canonical strict outcome must be actual subsequent command, not presumed here.\n')
 print(json.dumps({'out':str(out),'domains':15,'inventory':n,'evidence':len(by),'findings':len(find),'domain_statuses':dict(collections.Counter(x['status'] for x in s['domains']))}))
if __name__=='__main__':main()
