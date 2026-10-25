#!/usr/bin/env python3
import hashlib,json,os,zipfile
from collections import Counter,defaultdict
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact31-secure-resolution-v22-20260824';V21=AUD/'current-v2-exact31-delivery-impact-v21-20260824';INV=V21/'EXACT31-DELIVERY-IMPACT-INVENTORY.json';OLDP=V21/'EXACT31-DELIVERY-RESOLUTION-PROPOSAL.json';MAN=V21/'EXACT31-MANUAL-BOUNDARY.json';ZIP=AUD/'current-v2-exact5-source-satisfied-v18-20260824/temp-current-v2/PAISHU-Codex-Current.zip'
EXPECTED={'i':'6c4aa0bf6b7d0b7ad73870b9b3d5bfab2d62cb472360e8e826b5d418ddda3b06','p':'e56f1c70a6a45169bf25cb7c6457a92ea47e4aa2c73ec5dd667193fe9577bb03','m':'4c24b8da70a9a3bb66a66e4c186d0f4d8279641195ffda5ab1510a3c92f4e6d0','z':'2f6ec59de25a5bf8b40e710677460579cfe11c2a609d1850b174ed51b9fdee55'}
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def write(n,v):p=ROOT/n;p.write_bytes(canon(v));os.chmod(p,0o600);return sha(p)
def main():
 for p,k in ((INV,'i'),(OLDP,'p'),(MAN,'m'),(ZIP,'z')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 d=json.loads(INV.read_text());records=[]
 with zipfile.ZipFile(ZIP) as z:names={shab(n.encode()):n for n in z.namelist()}
 for r in d['records']:
  x=dict(r)
  if x['disposition']=='MANUAL_CHECK':
   if x['artifact_role']!='installer':raise RuntimeError('manual role drift')
   x['disposition']='SOURCE_REMEDIATION_REQUIRED';x['redacted_reason']='user_confirmed_installer_source_remediation_planning_only'
  name=names[x['member_path_sha256']];x['language']=Path(name).suffix.lstrip('.') or 'text';x['syntax_role']='installer_entry' if x['artifact_role']=='installer' else ('runtime_expression' if x['artifact_role']=='runtime_source' else 'delivery_content');records.append(x)
 counts=dict(Counter(r['disposition'] for r in records));expected={'PACKAGE_REDACT_DOCUMENTATION':13,'PACKAGE_REDACT_TEST_FIXTURE':6,'SOURCE_REMEDIATION_REQUIRED':10,'PACKAGE_EXCLUDE_MEMBER':1,'CREDENTIAL_ROTATION_REQUIRED':1}
 if counts!=expected or len(records)!=31 or len({r['record_id_sha256'] for r in records})!=31:raise RuntimeError('secure counts drift')
 grouped=defaultdict(list)
 for r in records:
  if r['disposition']=='SOURCE_REMEDIATION_REQUIRED':grouped[(r['source_path_sha256'],r['source_sha256'],r['language'],r['syntax_role'])].append(r['record_id_sha256'])
 source_targets=[{'target_path_sha256':k[0],'pre_sha256':k[1],'language':k[2],'syntax_role':k[3],'record_ids':sorted(v),'recommended_transform':'replace_literal_with_environment_reference_or_safe_placeholder','focused_tests':['syntax_parser','owner_behavior','secret_reclassification'],'runtime_postgates':['portable_overlay','full_runtime_overlay','package_build','final_secret_unresolved0']} for k,v in sorted(grouped.items())]
 package_records=[{'record_id_sha256':r['record_id_sha256'],'member_path_sha256':r['member_path_sha256'],'member_sha256':r['member_sha256'],'context_sha256':r['context_sha256'],'poststate':'REDACTED_EXAMPLE','disposition':r['disposition']} for r in records if r['disposition'] in {'PACKAGE_REDACT_DOCUMENTATION','PACKAGE_REDACT_TEST_FIXTURE'}]
 exclude_records=[{'record_id_sha256':r['record_id_sha256'],'member_path_sha256':r['member_path_sha256'],'member_sha256':r['member_sha256'],'dependency_evidence_digest':r['dependency_evidence_digest'],'gates':['member_absent','payload_dependency_pass','zip_integrity']} for r in records if r['disposition']=='PACKAGE_EXCLUDE_MEMBER']
 credential=next(r for r in records if r['disposition']=='CREDENTIAL_ROTATION_REQUIRED');field=credential['pattern_class'].split(':',1)[1] if credential['pattern_class'].startswith('assignment:') else None
 sets={'schema_version':'paishu-rule-governor/exact31-secure-resolution-sets-v1','record_count':31,'counts':counts,'source_targets':source_targets,'package_records':package_records,'exclude_records':exclude_records,'credential_record_id_sha256':credential['record_id_sha256'],'record_set_digest':d['record_set_digest'],'raw_values_included':False};sets_sha=write('EXACT31-SECURE-RESOLUTION-SETS.json',sets)
 rotation={'schema_version':'paishu-rule-governor/credential-rotation-request-v1','status':'MANUAL_IDENTIFICATION_REQUIRED','record_id_sha256':credential['record_id_sha256'],'source_path_sha256':credential['source_path_sha256'],'source_sha256':credential['source_sha256'],'member_path_sha256':credential['member_path_sha256'],'member_sha256':credential['member_sha256'],'field_name_class':field if field in {'api_key','access_token','password','client_secret'} else None,'provider':'unknown','account':'unknown','rotation_completed':False,'release_blocked_until_rotation':True,'mutation_authority':False,'credential_value_included':False,'raw_values_emitted':False};rotation_sha=write('CREDENTIAL-ROTATION-REQUEST.json',rotation)
 target_binding={'source_targets':source_targets,'package_records':package_records,'exclude_records':exclude_records,'credential_request_sha256':rotation_sha};proposal={'schema_version':'paishu-rule-governor/exact31-secure-resolution-proposal-v1','status':'WAITING_SOURCE_PACKAGE_ROTATION_AUTHORITY','mutation_authority':False,'sets_sha256':sets_sha,'rotation_request_sha256':rotation_sha,'counts':counts,'record_set_digest':d['record_set_digest'],'target_bindings':target_binding,'execution_performed':False,'release_blocked_until_rotation':True,'raw_values_included':False};proposal['target_digest']=shab(canon(target_binding));proposal['apply_digest']=shab(canon({'target_digest':proposal['target_digest'],'order':['source_remediation','package_redaction','package_exclusion','credential_rotation','verification']}));proposal['closure_digest']=shab(canon({'records':31,'manual':0,'rotation_completed':True,'secret_unresolved':0,'release_green':True}));proposal['plan_digest']=shab(canon(proposal));proposal_sha=write('EXACT31-SECURE-RESOLUTION-PROPOSAL.json',proposal)
 print(json.dumps({'ok':True,'sets_sha256':sets_sha,'rotation_request_sha256':rotation_sha,'proposal_sha256':proposal_sha,'counts':counts,'source_record_count':10,'source_target_count':len(source_targets),'package_record_count':19,'exclude_count':1,'credential_count':1,'target_digest':proposal['target_digest'],'apply_digest':proposal['apply_digest'],'closure_digest':proposal['closure_digest'],'plan_digest':proposal['plan_digest'],'raw_values_emitted':False},sort_keys=True))
if __name__=='__main__':main()
