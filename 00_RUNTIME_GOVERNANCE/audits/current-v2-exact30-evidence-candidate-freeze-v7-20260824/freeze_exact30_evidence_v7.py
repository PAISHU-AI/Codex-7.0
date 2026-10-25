#!/usr/bin/env python3
from __future__ import annotations
import ast,hashlib,json,math,os,re,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824';V6A=AUD/'current-v2-exact3-bounded-linear-proof-v6-20260824/EXACT3-BOUNDED-LINEAR-TRANSFORM-AUDIT.json';V6P=AUD/'current-v2-exact3-bounded-linear-proof-v6-20260824/EXACT3-SOURCE-TRANSFORMATION-PROPOSAL.json';PLAN=AUD/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';ZIP=AUD/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip'
EXPECTED={'v6a':'294044c28ca886f5fb4116ab00cf4bced27f6f8e81e937209e8a1a62e8873f66','v6p':'a09d9938760fe9f446f861e73721b33bd504a67a2c831d25c7df645ec9094fbf','plan':'73bd8119a77a0d1fafa483826ba6415493ff089262a9bdc81f5636f64d7cc7af','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def main():
 for p,k in ((V6A,'v6a'),(V6P,'v6p'),(PLAN,'plan'),(ZIP,'zip')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 plan=json.loads(PLAN.read_text());v6p=json.loads(V6P.read_text());exact3=set(v6p['targets'][0]['record_ids']);records=[];unresolved=[]
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  for row in plan['records']:
   rid=row['record_id_sha256'];name=names[row['member_path_sha256']];relative=name.split('/',1)[1];source=PROJECT/relative;language=source.suffix.lstrip('.') or 'text'
   if rid in exact3:
    classification='safe_placeholder';syntax_role='documentation_example_literal';reason='v6_bounded_linear_exact5_lineage_safe_source_placeholder';context_hash=row['context_sha256'];transform='replace_frozen_source_value_with_REDACTED_EXAMPLE'
   else:
    text=z.read(name).decode('utf-8');hits=[]
    for kind,value,m in sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start()):
     if shab(value.encode())==row['matched_value_sha256']:hits.append((kind,value,m))
    if len(hits)!=1:classification='real_or_unresolved';syntax_role='ambiguous_frozen_position';reason='nonunique_or_missing_frozen_match';context_hash=row['context_sha256'];transform='none'
    else:
     kind,value,m=hits[0];context=text[max(0,m.start()-160):min(len(text),m.end()+160)];context_hash=shab(context.encode());lower=value.lower();stripped=value.strip('"\'` ,;)]}')
     credential=(kind=='private_key' or stripped.startswith(('sk-','ghp_','gho_','ghu_','ghs_','ghr_')))
     placeholder=any(x in (lower+' '+context.lower()) for x in ('placeholder','example','dummy','sample','template','test fixture','redacted_example','your_','your-'))
     env_semantics=(('getenv' in value or 'os.environ' in value) if language=='py' else (('process.env' in value or 'import.meta.env' in value) if language=='js' else (value.startswith(('$','${')) or '${' in value or '$env:' in value)))
     nonliteral=(not value[:1] in {'"',"'",'`'} and bool(re.match(r'^[A-Za-z_$][A-Za-z0-9_$.\[\](){}:+-]*',value)))
     if credential:classification='real_or_unresolved';syntax_role='credential_format';reason='credential_format_not_safe';transform='none'
     elif env_semantics:classification='env_reference';syntax_role='existing_language_environment_access';reason='current_expression_resolves_from_environment';transform='retain_no_change'
     elif nonliteral:classification='nonliteral_expression';syntax_role='variable_function_or_config_expression';reason='expression_not_credential_literal';transform='retain_no_change'
     elif placeholder:classification='safe_placeholder';syntax_role='explicit_example_test_or_template';reason='explicit_placeholder_evidence';transform='retain_no_change'
     elif value[:1] in {'"',"'",'`'}:classification='config_literal';syntax_role='literal_configuration_value';reason='requires_controlled_placeholder_transform';transform='replace_frozen_value_with_REDACTED_EXAMPLE'
     else:classification='real_or_unresolved';syntax_role='insufficient_language_evidence';reason='expression_or_literal_role_unproven';transform='none'
   if classification=='real_or_unresolved':unresolved.append(rid)
   records.append({'record_id_sha256':rid,'language':language,'source_path_sha256':row['canonical_source_path_sha256'],'source_sha256':row['canonical_source_sha256'],'context_sha256':context_hash,'syntax_role':syntax_role,'classification':classification,'redacted_reason':reason,'transformation':transform,'raw_value_included':False,'raw_context_included':False})
 counts=dict(Counter(r['classification'] for r in records));record_digest=shab(canon(sorted(r['record_id_sha256'] for r in records)))
 if unresolved:
  blocker={'schema_version':'paishu-rule-governor/current-v2-exact30-evidence-blocker-v1','status':'BLOCKED_REAL_OR_UNRESOLVED','record_count':30,'record_set_digest':record_digest,'classification_counts':counts,'unresolved_record_ids':sorted(unresolved),'raw_values_emitted':False,'evidence_map_created':False,'transformation_map_created':False,'candidate_proposal_created':False,'rollback':'not_required'};bp=ROOT/'EXACT30-EVIDENCE-COMBINED-BLOCKER.json';bp.write_bytes(canon(blocker));os.chmod(bp,0o600);print(json.dumps({'ok':False,'blocker_sha256':sha(bp),'classification_counts':counts,'unresolved_count':len(unresolved)},sort_keys=True));return 2
 evidence={'schema_version':'paishu-rule-governor/current-v2-exact30-language-evidence-map-v1','status':'COMPLETE','record_count':30,'record_set_digest':record_digest,'classification_counts':counts,'records':records,'raw_values_emitted':False,'raw_context_emitted':False};ep=ROOT/'EXACT30-LANGUAGE-EVIDENCE-MAP.json';ep.write_bytes(canon(evidence));os.chmod(ep,0o600)
 transforms=[{'record_id_sha256':r['record_id_sha256'],'source_path_sha256':r['source_path_sha256'],'source_sha256':r['source_sha256'],'language':r['language'],'classification':r['classification'],'transformation':r['transformation'],'context_sha256':r['context_sha256']} for r in records];tm={'schema_version':'paishu-rule-governor/current-v2-exact30-transformation-map-v1','record_count':30,'evidence_sha256':sha(ep),'records':transforms,'raw_values_included':False};tp=ROOT/'EXACT30-TRANSFORMATION-MAP.json';tp.write_bytes(canon(tm));os.chmod(tp,0o600)
 target_rows=[]
 for t in plan['targets']:
  trs=[r for r in transforms if r['source_path_sha256']==t['target_path_sha256']];changed=any(r['transformation']!='retain_no_change' for r in trs);target_rows.append({'target_path_sha256':t['target_path_sha256'],'pre_sha256':t['pre_sha256'],'mode':t['mode'],'record_ids':sorted(r['record_id_sha256'] for r in trs),'candidate_change_required':changed})
 proposal={'schema_version':'paishu-rule-governor/current-v2-exact30-candidate-proposal-v1','status':'AUTHORIZED_FOR_ISOLATED_CANDIDATE_GENERATION','mutation_authority':False,'evidence_sha256':sha(ep),'transformation_map_sha256':sha(tp),'record_set_digest':record_digest,'targets':target_rows,'candidate_write_scope':'new_v7_staging_only','source_write':False};proposal['target_digest']=shab(canon(target_rows));proposal['plan_digest']=shab(canon(proposal));pp=ROOT/'EXACT30-CANDIDATE-PROPOSAL.json';pp.write_bytes(canon(proposal));os.chmod(pp,0o600)
 print(json.dumps({'ok':True,'evidence_sha256':sha(ep),'transformation_map_sha256':sha(tp),'proposal_sha256':sha(pp),'classification_counts':counts,'record_set_digest':record_digest,'target_digest':proposal['target_digest'],'plan_digest':proposal['plan_digest']},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
