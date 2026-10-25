#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,math,os,re,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact31-delivery-impact-v21-20260824';V20=AUD/'current-v2-exact31-deep-source-review-v20-20260824';INDEX=V20/'EXACT31-RECONSTRUCTED-INDEX.json';BLOCK=V20/'EXACT31-DEEP-SOURCE-REVIEW-COMBINED-BLOCKER.json';SCOPE=AUD/'current-v2-frozen-zip-secret-review-v19-20260824/FINAL-SECRET-SCOPE-RECEIPT.json';ZIP=AUD/'current-v2-exact5-source-satisfied-v18-20260824/temp-current-v2/PAISHU-Codex-Current.zip';CAND=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates'
EXPECTED={'i':'7ea35277814bb228bc7831968a394dad69552d6fda6887d156af35124060f6b7','b':'f19bd4747b777e292b6e51aa61c7bdbaa7f122c46d3f522f1809a67f15fee3d9','s':'5f70b4e9374e3f6e642892653ce99695860ea1ce9240eade8bfc35c25dda6d2e','z':'2f6ec59de25a5bf8b40e710677460579cfe11c2a609d1850b174ed51b9fdee55'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');PLACE=re.compile(r'(?i)(placeholder|example|dummy|fake|test|sample|template|your[_-]?|\$\{|\$[A-Z_]+)');ENV=re.compile(r'(?i)(getenv|environ|process\.env|import\.meta\.env|settings\.|config\.|env\[)');CODE=re.compile(r'^[A-Za-z_$][A-Za-z0-9_$.]*(?:\([^)]*\))?[;,)]?$')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def ent(s):
 if not s:return 0
 return -sum((s.count(c)/len(s))*math.log2(s.count(c)/len(s)) for c in set(s))
def main():
 for p,k in ((INDEX,'i'),(BLOCK,'b'),(SCOPE,'s'),(ZIP,'z')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 idx=json.loads(INDEX.read_text());by={r['record_id_sha256']:r for r in idx['locators']};records=[]
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  for rid,loc in by.items():
   name=names[loc['member_path_sha256']];data=z.read(name);text=data.decode();hits=[('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)];hits=sorted(hits,key=lambda x:x[2].start());kind,value,m=hits[loc['ordinal']]
   ctx=text[max(0,m.start()-512):min(len(text),m.end()+512)];lower=name.lower();v=value.strip('"\'` ,;');high=len(v)>=20 and ent(v)>=3.5 and re.fullmatch(r'[A-Za-z0-9_./+=:-]+',v or '') is not None;placeholder=bool(PLACE.search(v));env=bool(ENV.search(v));nonliteral=bool(CODE.fullmatch(v));test_ev=bool(re.search(r'(?i)(test|fixture|mock)',ctx));doc_ev=bool(re.search(r'(?i)(example|sample|documentation|usage|template)',ctx) or '```' in ctx);template_ev=bool(re.search(r'(?i)(template|placeholder|replace)',ctx));parts=Path(name).parts
   if any('install' in p.lower() for p in parts):role='installer'
   elif any('manifest' in p.lower() for p in parts):role='manifest'
   elif any('restore' in p.lower() for p in parts):role='restore'
   elif test_ev:role='test_fixture'
   elif doc_ev:role='documentation'
   elif Path(name).suffix in {'.py','.js','.ts','.sh','.ps1','.json','.toml','.yaml','.yml'}:role='runtime_source'
   else:role='package_required'
   if kind=='private_key' or v.startswith(('sk-','ghp_','gho_','ghu_','ghs_','ghr_')):risk='credential_format'
   elif high:risk='high_entropy_literal'
   elif placeholder:risk='placeholder'
   elif env:risk='env_reference'
   elif nonliteral:risk='nonliteral_expression'
   else:risk='unknown_literal'
   if risk=='credential_format':disp='CREDENTIAL_ROTATION_REQUIRED'
   elif role=='test_fixture' and test_ev:disp='PACKAGE_REDACT_TEST_FIXTURE'
   elif role=='documentation' and doc_ev:disp='PACKAGE_REDACT_DOCUMENTATION'
   elif risk=='env_reference':disp='PACKAGE_REPLACE_WITH_ENV_REFERENCE'
   elif role=='runtime_source' and risk in {'high_entropy_literal','unknown_literal'}:disp='SOURCE_REMEDIATION_REQUIRED'
   elif role=='package_required' and template_ev:disp='PACKAGE_EXCLUDE_MEMBER'
   else:disp='MANUAL_CHECK'
   rel=name.split('/',1)[1] if '/' in name else name;source=PROJECT/rel;candidate=CAND/rel;effective=candidate if candidate.is_file() else source;source_sha=sha(effective) if effective.is_file() and not effective.is_symlink() else None
   dep={'runtime_import_or_call':bool(re.search(r'(?i)(import|require\(|source |\. |function|def |class )',ctx)),'installer_manifest_restore_required':role in {'installer','manifest','restore','package_required'},'exclusion_allowed':disp=='PACKAGE_EXCLUDE_MEMBER','env_config_entry':env,'source_package_profile':'candidate_overlay' if candidate.is_file() else ('direct_or_profiled' if source_sha else 'unavailable')};dep_digest=shab(canon(dep));postgates=['final_secret_unresolved0','zip_integrity','payload_diff']+(['runtime_behavior_tests'] if role=='runtime_source' else [])
   records.append({'record_id_sha256':rid,'member_path_sha256':loc['member_path_sha256'],'member_sha256':loc['member_sha256'],'source_path_sha256':loc['source_path_sha256'],'source_sha256':source_sha,'context_sha256':loc['context_sha256'],'artifact_role':role,'dependency_evidence_digest':dep_digest,'dependency_evidence':dep,'value_risk':risk,'disposition':disp,'postgates':postgates,'runtime_impact':'runtime_behavior' if role=='runtime_source' else 'package_delivery_only','redacted_reason':'evidence_unique' if disp!='MANUAL_CHECK' else 'insufficient_unique_evidence','raw_values_included':False,'raw_context_included':False})
 role_counts=dict(Counter(r['artifact_role'] for r in records));risk_counts=dict(Counter(r['value_risk'] for r in records));disp_counts=dict(Counter(r['disposition'] for r in records));manual=[r['record_id_sha256'] for r in records if r['disposition']=='MANUAL_CHECK'];resolved=len(records)-len(manual)
 inventory={'schema_version':'paishu-rule-governor/exact31-delivery-safety-impact-inventory-v1','status':'COMPLETE','record_count':31,'records':records,'role_counts':role_counts,'risk_counts':risk_counts,'disposition_counts':disp_counts,'resolved_count':resolved,'manual_count':len(manual),'dependency_digest':shab(canon(sorted(r['dependency_evidence_digest'] for r in records))),'record_set_digest':shab(canon(sorted(by))),'raw_values_emitted':False};ip=ROOT/'EXACT31-DELIVERY-IMPACT-INVENTORY.json';ip.write_bytes(canon(inventory));os.chmod(ip,0o600)
 sets={d:sorted(r['record_id_sha256'] for r in records if r['disposition']==d) for d in ('PACKAGE_EXCLUDE_MEMBER','PACKAGE_REDACT_DOCUMENTATION','PACKAGE_REDACT_TEST_FIXTURE','PACKAGE_REPLACE_WITH_ENV_REFERENCE','SOURCE_REMEDIATION_REQUIRED','CREDENTIAL_ROTATION_REQUIRED','MANUAL_CHECK')};targets=sorted({(r['source_path_sha256'],r['source_sha256']) for r in records if r['disposition']=='SOURCE_REMEDIATION_REQUIRED'});proposal={'schema_version':'paishu-rule-governor/exact31-delivery-resolution-proposal-v1','status':'WAITING_MANUAL_BOUNDARY' if manual else 'WAITING_AUTHORIZATION','mutation_authority':False,'inventory_sha256':sha(ip),'sets':sets,'target_bindings':[{'target_path_sha256':a,'pre_sha256':b} for a,b in targets],'record_set_digest':inventory['record_set_digest'],'target_digest':shab(canon(targets)),'execution_performed':False};proposal['plan_digest']=shab(canon(proposal));pp=ROOT/'EXACT31-DELIVERY-RESOLUTION-PROPOSAL.json';pp.write_bytes(canon(proposal));os.chmod(pp,0o600)
 boundary={'schema_version':'paishu-rule-governor/exact31-manual-boundary-v1','status':'MANUAL_CHECK' if manual else 'NO_MANUAL_ITEMS','inventory_sha256':sha(ip),'proposal_sha256':sha(pp),'manual_record_ids':manual,'manual_count':len(manual),'resolved_count':resolved,'raw_values_emitted':False};bp=ROOT/'EXACT31-MANUAL-BOUNDARY.json';bp.write_bytes(canon(boundary));os.chmod(bp,0o600)
 print(json.dumps({'ok':True,'inventory_sha256':sha(ip),'proposal_sha256':sha(pp),'manual_boundary_sha256':sha(bp),'role_counts':role_counts,'risk_counts':risk_counts,'disposition_counts':disp_counts,'resolved_count':resolved,'manual_count':len(manual),'raw_values_emitted':False},sort_keys=True))
if __name__=='__main__':main()
