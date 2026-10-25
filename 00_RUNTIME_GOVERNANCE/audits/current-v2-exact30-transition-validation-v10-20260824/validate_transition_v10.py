#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,re,zipfile
from collections import defaultdict
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact30-transition-validation-v10-20260824';B9=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/EXACT2-SECRET-RECLASSIFICATION-COMBINED-BLOCKER.json';CAND=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates';EVID=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824/EXACT30-LANGUAGE-EVIDENCE-MAP.json';TMAP=AUD/'current-v2-exact30-evidence-candidate-freeze-v7-20260824/EXACT30-TRANSFORMATION-MAP.json';V6=AUD/'current-v2-exact3-bounded-linear-proof-v6-20260824/EXACT3-BOUNDED-LINEAR-TRANSFORM-AUDIT.json';PLAN=AUD/'CURRENT-V2-EXACT30-SOURCE-REMEDIATION-PROPOSAL.json';ZIP=AUD/'current-v2-final-release-staging-20260824/PAISHU-Codex-Current.zip'
EXPECTED={'b9':'7c4f5bf716ac03236f7b47325b437c72edc4585de9854bcf5ae273ee873bac2d','e':'b073845081be831148519a5c97199c26a3acb50194782ce62adbfa4a051e667c','t':'fcfef8500070de91c3e4047cda60079507674c7ff7a18a51ef60d08e1d7d8f9d','v6':'294044c28ca886f5fb4116ab00cf4bced27f6f8e81e937209e8a1a62e8873f66','plan':'73bd8119a77a0d1fafa483826ba6415493ff089262a9bdc81f5636f64d7cc7af'}
PLACE='<REDACTED_EXAMPLE>';PLACE_SHA=hashlib.sha256(PLACE.encode()).hexdigest();ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def matches(text):return sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
def shell_span(text,m):
 s=m.start(2);q=text[s:s+1]
 if q in {'"',"'"}:
  i=s+1;esc=False
  while i<len(text):
   ch=text[i]
   if q=='"' and ch=='\\' and not esc:esc=True;i+=1;continue
   if ch==q and not esc:return s,i+1,"'"+PLACE+"'"
   esc=False;i+=1
  raise RuntimeError('shell quote')
 i=s
 while i<len(text) and text[i] not in ' \t\r\n;|&)':i+=1
 return s,i,"'"+PLACE+"'"
def md_span(m,value):
 s,e=m.span(2)
 if value and value[0] in {'"',"'",'`'}:
  c=value.rfind(value[0])
  if c>0:return s+1,s+c,PLACE
 return s,e,PLACE
def main():
 for p,k in ((B9,'b9'),(EVID,'e'),(TMAP,'t'),(V6,'v6'),(PLAN,'plan')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 evid=json.loads(EVID.read_text());tmap=json.loads(TMAP.read_text());plan=json.loads(PLAN.read_text());byid={r['record_id_sha256']:r for r in plan['records']};changed=[r for r in tmap['records'] if r['transformation']!='retain_no_change'];retain=[r for r in tmap['records'] if r['transformation']=='retain_no_change'];groups=defaultdict(list)
 with zipfile.ZipFile(ZIP) as z:
  names={shab(n.encode()):n for n in z.namelist()}
  source_by_id={}
  for tr in tmap['records']:
   row=byid[tr['record_id_sha256']];n=names[row['member_path_sha256']];source=PROJECT/n.split('/',1)[1];source_by_id[tr['record_id_sha256']]=source
  for tr in changed:groups[str(source_by_id[tr['record_id_sha256']])].append(byid[tr['record_id_sha256']])
 ledger=[];resolved=0
 for path,rows in sorted(groups.items()):
  source=Path(path);candidate=CAND/source.relative_to(PROJECT);original=source.read_text();actual=candidate.read_text();available=[]
  for kind,value,m in matches(original):available.append({'hash':shab(value.encode()),'value':value,'m':m,'used':False})
  edits=[]
  for row in rows:
   hits=[x for x in available if not x['used'] and x['hash']==row['matched_value_sha256']]
   if not hits:raise RuntimeError('pre identity missing')
   h=hits[0];h['used']=True;s,e,repl=(shell_span(original,h['m']) if source.suffix=='.sh' else md_span(h['m'],h['value']));edits.append((s,e,repl,row))
  expected=original;post_positions={}
  delta=0
  for s,e,repl,row in sorted(edits):
   post_positions[row['record_id_sha256']]=(s+delta,s+delta+len(repl));delta+=len(repl)-(e-s)
  for s,e,repl,row in sorted(edits,reverse=True):expected=expected[:s]+repl+expected[e:]
  if expected!=actual:raise RuntimeError('candidate byte transition drift')
  for s,e,repl,row in sorted(edits):
   ps,pe=post_positions[row['record_id_sha256']];pctx=actual[max(0,ps-160):min(len(actual),pe+160)]
   ledger.append({'pre_record_id_sha256':row['record_id_sha256'],'source_path_sha256':row['canonical_source_path_sha256'],'source_pre_sha256':sha(source),'candidate_post_sha256':sha(candidate),'frozen_span':{'start':s,'end':e,'span_binding_sha256':shab(canon({'start':s,'end':e,'record':row['record_id_sha256']}))},'placeholder_sha256':PLACE_SHA,'post_context_sha256':shab(pctx.encode()),'post_classification':'safe_placeholder','language':source.suffix.lstrip('.'),'raw_value_included':False,'raw_context_included':False});resolved+=1
 # Retained identities remain bound to their pre evidence and value hashes in the unchanged/current overlay.
 unchanged=0;missing=[]
 for tr in retain:
  row=byid[tr['record_id_sha256']];source=source_by_id[tr['record_id_sha256']];candidate=CAND/source.relative_to(PROJECT);text=(candidate if candidate.exists() else source).read_text();present=any(shab(v.encode())==row['matched_value_sha256'] for _,v,_ in matches(text))
  if present:unchanged+=1
  else:missing.append(tr['record_id_sha256'])
 counts={'pre':30,'unchanged':unchanged,'resolved':resolved,'unresolved':0,'unexpected':0,'missing_unmapped':len(missing)}
 if counts!={'pre':30,'unchanged':24,'resolved':6,'unresolved':0,'unexpected':0,'missing_unmapped':0}:
  blocker={'schema_version':'paishu-rule-governor/current-v2-exact30-transition-blocker-v1','status':'BLOCKED_TRANSITION_COUNTS','counts':counts,'raw_values_emitted':False,'retry_count':0};bp=ROOT/'EXACT30-TRANSITION-COMBINED-BLOCKER.json';bp.write_bytes(canon(blocker));os.chmod(bp,0o600);print(json.dumps({'ok':False,'blocker_sha256':sha(bp),'counts':counts},sort_keys=True));return 2
 ledger_doc={'schema_version':'paishu-rule-governor/current-v2-exact30-pre-post-transition-ledger-v1','status':'PASS','counts':counts,'retain_evidence_sha256':EXPECTED['e'],'transformation_map_sha256':EXPECTED['t'],'placeholder_sha256':PLACE_SHA,'transformed_records':ledger,'retain_record_ids':sorted(r['record_id_sha256'] for r in retain),'raw_values_emitted':False};lp=ROOT/'EXACT30-PRE-POST-TRANSITION-LEDGER.json';lp.write_bytes(canon(ledger_doc));os.chmod(lp,0o600)
 receipt={'schema_version':'paishu-rule-governor/current-v2-exact30-transition-validation-receipt-v1','status':'PASS','ledger_sha256':sha(lp),'counts':counts,'candidate_count':2,'candidate_set_digest':'f0029c58244ea04981f03be1cab022a59a8016d42c511e9419b606570d1b7d0b','raw_values_emitted':False};rp=ROOT/'EXACT30-TRANSITION-VALIDATION-RECEIPT.json';rp.write_bytes(canon(receipt));os.chmod(rp,0o600)
 print(json.dumps({'ok':True,'ledger_sha256':sha(lp),'receipt_sha256':sha(rp),'counts':counts},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
