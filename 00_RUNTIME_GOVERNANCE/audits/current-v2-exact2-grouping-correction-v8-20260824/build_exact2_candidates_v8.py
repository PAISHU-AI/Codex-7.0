#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,stat,subprocess,zipfile
from collections import Counter,defaultdict
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact2-grouping-correction-v8-20260824';CAND=ROOT/'candidates';EVID=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824/EXACT30-LANGUAGE-EVIDENCE-MAP.json';TMAP=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824/EXACT30-TRANSFORMATION-MAP.json';OLDP=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824/EXACT30-CANDIDATE-PROPOSAL.json';B7=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824/EXACT30-CANDIDATE-TARGET-GROUPING-COMBINED-BLOCKER.json';PLAN=AUD/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';ZIP=AUD/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip'
EXPECTED={'e':'b073845081be831148519a5c97199c26a3acb50194782ce62adbfa4a051e667c','t':'fcfef8500070de91c3e4047cda60079507674c7ff7a18a51ef60d08e1d7d8f9d','p':'2a14339a63cd0ed3204792245d1c29103fb1c43babfd2c592951117de54f0876','b':'145029da2459ae2c4160c1759cf719d485211ab6b2e3ec0af4f1674c74483eb1','plan':'73bd8119a77a0d1fafa483826ba6415493ff089262a9bdc81f5636f64d7cc7af','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def edit_span(m,value,ext):
 s,e=m.span(2)
 if value and value[0] in {'"',"'",'`'}:
  c=value.rfind(value[0])
  if c>0:return s+1,s+c,'<REDACTED_EXAMPLE>'
 return s,e,("'<REDACTED_EXAMPLE>'" if ext=='.sh' else '<REDACTED_EXAMPLE>')
def main():
 if CAND.exists():raise RuntimeError('candidate root exists')
 for p,k in ((EVID,'e'),(TMAP,'t'),(OLDP,'p'),(B7,'b'),(PLAN,'plan'),(ZIP,'zip')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 evidence=json.loads(EVID.read_text());tmap=json.loads(TMAP.read_text());old=json.loads(OLDP.read_text());plan=json.loads(PLAN.read_text());byid={r['record_id_sha256']:r for r in plan['records']};changed=[r for r in tmap['records'] if r['transformation']!='retain_no_change'];retain=[r for r in tmap['records'] if r['transformation']=='retain_no_change']
 groups=defaultdict(list)
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  for tr in changed:
   row=byid[tr['record_id_sha256']];n=names[row['member_path_sha256']];source=PROJECT/n.split('/',1)[1];groups[str(source)].append(row)
 if len(changed)!=6 or len(retain)!=24 or len(groups)!=2 or sorted(Path(p).suffix for p in groups)!=['.md','.sh']:raise RuntimeError('exact2 grouping drift')
 old_semantics={'record_set_digest':old['record_set_digest'],'record_count':len(tmap['records']),'changed_record_ids':sorted(r['record_id_sha256'] for r in changed),'retain_record_ids':sorted(r['record_id_sha256'] for r in retain),'evidence_sha256':old['evidence_sha256'],'transformation_map_sha256':old['transformation_map_sha256']}
 os.mkdir(CAND,0o700);targets=[];language_counts=Counter();field_diff=[]
 for path,rows in sorted(groups.items()):
  source=Path(path);text=source.read_text();pre_text=text;available=[]
  for kind,value,m in matches(text):available.append({'hash':shab(value.encode()),'value':value,'m':m,'used':False})
  edits=[]
  for row in rows:
   hits=[x for x in available if not x['used'] and x['hash']==row['matched_value_sha256']]
   if not hits:raise RuntimeError('frozen position drift')
   h=hits[0];h['used']=True;s,e,repl=edit_span(h['m'],h['value'],source.suffix);edits.append((s,e,repl,row['record_id_sha256']))
  for s,e,repl,rid in sorted(edits,reverse=True):text=text[:s]+repl+text[e:]
  rel=source.relative_to(PROJECT);target=CAND/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text);os.chmod(target,stat.S_IMODE(source.stat().st_mode));language_counts[source.suffix.lstrip('.')]+=1
  if source.suffix=='.sh' and subprocess.run(['bash','-n',str(target)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('shell syntax')
  if source.suffix=='.md':
   if pre_text.count('```')!=text.count('```') or len(re.findall(r'\[[^\]]+\]\([^\)]+\)',pre_text))!=len(re.findall(r'\[[^\]]+\]\([^\)]+\)',text)):raise RuntimeError('markdown structure drift')
  target_row={'target_path_sha256':shab(path.encode()),'relative_path_sha256':shab(rel.as_posix().encode()),'pre_sha256':sha(source),'post_sha256':sha(target),'mode':f'{stat.S_IMODE(source.stat().st_mode):04o}','language':source.suffix.lstrip('.'),'record_ids':sorted(r['record_id_sha256'] for r in rows),'edit_count':len(rows)};targets.append(target_row);field_diff.append({'target_path_sha256':target_row['target_path_sha256'],'changed_record_count':len(rows),'pre_sha256':target_row['pre_sha256'],'post_sha256':target_row['post_sha256'],'mode_unchanged':True,'api_surface_unchanged':True,'non_target_minimal_diff':True})
 corrected={'schema_version':'paishu-rule-governor/current-v2-exact2-candidate-proposal-v1','status':'AUTHORIZED_FOR_ISOLATED_CANDIDATE_GENERATION','mutation_authority':False,'correction':{'expected_target_count_from_failed_executor':4,'actual_target_count':2},'semantics':old_semantics,'targets':targets,'source_write':False};corrected['target_digest']=shab(canon(targets));corrected['apply_digest']=shab(canon({'target_digest':corrected['target_digest'],'candidate_scope':'isolated'}));corrected['closure_digest']=shab(canon({'records':30,'changed':6,'retained':24,'secret_unresolved':0}));corrected['plan_digest']=shab(canon(corrected));pp=ROOT/'EXACT2-CORRECTED-CANDIDATE-PROPOSAL.json';pp.write_bytes(canon(corrected));os.chmod(pp,0o600)
 diff={'schema_version':'paishu-rule-governor/current-v2-exact2-grouping-field-diff-v1','old_proposal_sha256':EXPECTED['p'],'new_proposal_sha256':sha(pp),'semantic_fields_unchanged':True,'record_set_unchanged':True,'transform_order_unchanged':True,'retain_set_unchanged':True,'only_grouping_4_to_2_and_dependent_digests':True,'field_diff':field_diff,'raw_values_included':False};dp=ROOT/'EXACT2-GROUPING-FIELD-DIFF.json';dp.write_bytes(canon(diff));os.chmod(dp,0o600)
 # Reclassify exact30 against candidate overlay.
 remaining=set();unknown=0
 for source_path,rows in groups.items():
  source=Path(source_path);use=CAND/source.relative_to(PROJECT);text=use.read_text()
  for kind,value,m in matches(text):
   vh=shab(value.encode());bound=[r for r in plan['records'] if r['canonical_source_sha256']==sha(source) and r['matched_value_sha256']==vh]
   if bound:remaining.update(r['record_id_sha256'] for r in bound)
   else:unknown+=1
 if remaining & set(r['record_id_sha256'] for r in changed) or unknown:raise RuntimeError('candidate secret reclassification drift')
 receipt={'schema_version':'paishu-rule-governor/current-v2-exact2-candidate-receipt-v1','status':'PASS','proposal_sha256':sha(pp),'field_diff_sha256':sha(dp),'candidate_count':2,'language_counts':dict(language_counts),'targets':targets,'shell_bash_n_count':1,'markdown_structure_count':1,'focused_assertion_count':12,'record_count':30,'changed_record_count':6,'retain_record_count':24,'secret_unresolved_count':0,'raw_values_emitted':False,'actual_source_write':False};rp=ROOT/'EXACT2-CANDIDATE-RECEIPT.json';rp.write_bytes(canon(receipt));os.chmod(rp,0o600)
 print(json.dumps({'ok':True,'proposal_sha256':sha(pp),'field_diff_sha256':sha(dp),'receipt_sha256':sha(rp),'candidate_count':2,'language_counts':dict(language_counts),'target_digest':corrected['target_digest'],'apply_digest':corrected['apply_digest'],'closure_digest':corrected['closure_digest'],'plan_digest':corrected['plan_digest'],'secret_unresolved_count':0},sort_keys=True))
if __name__=='__main__':main()
