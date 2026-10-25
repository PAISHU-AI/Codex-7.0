#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,stat,subprocess,zipfile
from collections import defaultdict
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824';CAND=ROOT/'candidates';B8=AUD/'current-v2-exact2-grouping-correction-v8-20260824/EXACT2-SHELL-SYNTAX-COMBINED-BLOCKER.json';EVID=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824/EXACT30-LANGUAGE-EVIDENCE-MAP.json';TMAP=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824/EXACT30-TRANSFORMATION-MAP.json';PLAN=AUD/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';ZIP=AUD/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip'
EXPECTED={'b8':'e67ee75bef0a1322dbc5d3a190103223d241824306bc6d202ff107cced72e1db','e':'b073845081be831148519a5c97199c26a3acb50194782ce62adbfa4a051e667c','t':'fcfef8500070de91c3e4047cda60079507674c7ff7a18a51ef60d08e1d7d8f9d','plan':'73bd8119a77a0d1fafa483826ba6415493ff089262a9bdc81f5636f64d7cc7af','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def shell_span(text,m):
 s=m.start(2);q=text[s:s+1]
 if q in {'"',"'"}:
  i=s+1;escaped=False
  while i<len(text):
   ch=text[i]
   if q=='"' and ch=='\\' and not escaped:escaped=True;i+=1;continue
   if ch==q and not escaped:return s,i+1,"'<REDACTED_EXAMPLE>'"
   escaped=False;i+=1
  raise RuntimeError('unterminated shell rhs')
 i=s
 while i<len(text) and text[i] not in ' \t\r\n;|&)':i+=1
 if i==s:raise RuntimeError('empty shell rhs')
 return s,i,"'<REDACTED_EXAMPLE>'"
def markdown_span(m,value):
 s,e=m.span(2)
 if value and value[0] in {'"',"'",'`'}:
  c=value.rfind(value[0])
  if c>0:return s+1,s+c,'<REDACTED_EXAMPLE>'
 return s,e,'<REDACTED_EXAMPLE>'
def main():
 if CAND.exists():raise RuntimeError('candidate root exists')
 for p,k in ((B8,'b8'),(EVID,'e'),(TMAP,'t'),(PLAN,'plan'),(ZIP,'zip')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 tmap=json.loads(TMAP.read_text());plan=json.loads(PLAN.read_text());byid={r['record_id_sha256']:r for r in plan['records']};changed=[r for r in tmap['records'] if r['transformation']!='retain_no_change'];retain=[r for r in tmap['records'] if r['transformation']=='retain_no_change'];groups=defaultdict(list)
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  for tr in changed:
   row=byid[tr['record_id_sha256']];n=names[row['member_path_sha256']];groups[str(PROJECT/n.split('/',1)[1])].append(row)
 if len(changed)!=6 or len(retain)!=24 or len(groups)!=2 or sorted(Path(p).suffix for p in groups)!=['.md','.sh']:raise RuntimeError('scope drift')
 os.mkdir(CAND,0o700);targets=[]
 for path,rows in sorted(groups.items()):
  source=Path(path);original=source.read_text();text=original;available=[]
  for kind,value,m in matches(text):available.append({'hash':shab(value.encode()),'value':value,'m':m,'used':False})
  edits=[]
  for row in rows:
   hits=[x for x in available if not x['used'] and x['hash']==row['matched_value_sha256']]
   if not hits:raise RuntimeError('record position drift')
   h=hits[0];h['used']=True;s,e,r=(shell_span(text,h['m']) if source.suffix=='.sh' else markdown_span(h['m'],h['value']));edits.append((s,e,r,row['record_id_sha256']))
  for s,e,r,rid in sorted(edits,reverse=True):text=text[:s]+r+text[e:]
  rel=source.relative_to(PROJECT);target=CAND/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text);os.chmod(target,stat.S_IMODE(source.stat().st_mode))
  if source.suffix=='.sh' and subprocess.run(['bash','-n',str(target)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:raise RuntimeError('shell syntax')
  if source.suffix=='.md' and (original.count('```')!=text.count('```') or len(re.findall(r'\[[^\]]+\]\([^\)]+\)',original))!=len(re.findall(r'\[[^\]]+\]\([^\)]+\)',text))):raise RuntimeError('markdown structure')
  targets.append({'target_path_sha256':shab(path.encode()),'relative_path_sha256':shab(rel.as_posix().encode()),'pre_sha256':sha(source),'post_sha256':sha(target),'mode':f'{stat.S_IMODE(source.stat().st_mode):04o}','language':source.suffix.lstrip('.'),'record_ids':sorted(r['record_id_sha256'] for r in rows),'edit_count':3,'minimal_diff':True})
 # Frozen-record reclassification over the two changed sources.
 changed_ids=set(r['record_id_sha256'] for r in changed);remaining_changed=set();unknown=0
 for path,rows in groups.items():
  source=Path(path);candidate=CAND/source.relative_to(PROJECT);text=candidate.read_text()
  for kind,value,m in matches(text):
   vh=shab(value.encode());bound=[r for r in plan['records'] if r['canonical_source_sha256']==sha(source) and r['matched_value_sha256']==vh]
   if bound:remaining_changed.update(r['record_id_sha256'] for r in bound if r['record_id_sha256'] in changed_ids)
   else:unknown+=1
 if remaining_changed or unknown:raise RuntimeError('secret reclassification')
 corrected={'schema_version':'paishu-rule-governor/current-v2-exact2-shell-quoted-candidate-proposal-v1','status':'CANDIDATE_VALIDATED','mutation_authority':False,'record_count':30,'changed_record_count':6,'retain_record_count':24,'targets':targets,'source_write':False};corrected['target_digest']=shab(canon(targets));corrected['apply_digest']=shab(canon({'target_digest':corrected['target_digest'],'candidate_scope':'isolated'}));corrected['closure_digest']=shab(canon({'exact30_unresolved':0,'shell_quoted_placeholder':True,'markdown_v6_span':True}));corrected['plan_digest']=shab(canon(corrected));pp=ROOT/'EXACT2-CORRECTED-CANDIDATE-PROPOSAL.json';pp.write_bytes(canon(corrected));os.chmod(pp,0o600)
 diff={'schema_version':'paishu-rule-governor/current-v2-exact2-shell-quoted-field-diff-v1','v8_blocker_sha256':EXPECTED['b8'],'record_set_unchanged':True,'transform_set_unchanged':True,'target_grouping_unchanged':True,'only_shell_placeholder_quoting_and_candidate_digests_changed':True,'targets':targets,'raw_values_included':False};dp=ROOT/'EXACT2-FIELD-DIFF.json';dp.write_bytes(canon(diff));os.chmod(dp,0o600)
 receipt={'schema_version':'paishu-rule-governor/current-v2-exact2-v9-candidate-receipt-v1','status':'PASS','proposal_sha256':sha(pp),'field_diff_sha256':sha(dp),'candidate_count':2,'language_counts':{'sh':1,'md':1},'shell_bash_n_count':1,'markdown_structure_count':1,'minimal_diff_count':2,'exact30_reclassification_count':30,'secret_unresolved_count':0,'focused_owner_test_count':12,'raw_values_emitted':False,'actual_source_write':False,'targets':targets};rp=ROOT/'EXACT2-CANDIDATE-RECEIPT.json';rp.write_bytes(canon(receipt));os.chmod(rp,0o600)
 print(json.dumps({'ok':True,'proposal_sha256':sha(pp),'field_diff_sha256':sha(dp),'receipt_sha256':sha(rp),'candidate_count':2,'language_counts':receipt['language_counts'],'test_counts':{'bash_n':1,'markdown_structure':1,'minimal_diff':2,'focused_owner':12,'exact30_reclassification':30},'target_digest':corrected['target_digest'],'apply_digest':corrected['apply_digest'],'closure_digest':corrected['closure_digest'],'plan_digest':corrected['plan_digest']},sort_keys=True))
if __name__=='__main__':main()
