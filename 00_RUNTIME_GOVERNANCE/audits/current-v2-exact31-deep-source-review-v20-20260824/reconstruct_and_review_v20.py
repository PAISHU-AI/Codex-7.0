#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,math,os,re,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-exact31-deep-source-review-v20-20260824';V19=AUD/'current-v2-frozen-zip-secret-review-v19-20260824';SCOPE=V19/'FINAL-SECRET-SCOPE-RECEIPT.json';BLOCK=V19/'FINAL-SECRET-SOURCE-REVIEW-COMBINED-BLOCKER.json';ZIP=AUD/'current-v2-exact5-source-satisfied-v18-20260824/temp-current-v2/PAISHU-Codex-Current.zip';CAND=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates';INDEX=ROOT/'EXACT31-RECONSTRUCTED-INDEX.json'
EXPECTED={'scope':'5f70b4e9374e3f6e642892653ce99695860ea1ce9240eade8bfc35c25dda6d2e','block':'71ee1cd32021dd800c2389fe7b62ebd265281e5a58fe627f296a8d148a237395','zip':'2f6ec59de25a5bf8b40e710677460579cfe11c2a609d1850b174ed51b9fdee55','path':'d38ba29ee7c3f5161768cd4a7ff0f575ea6fe8dafd9671d402d59accb3c32a5b','record':'86e971cb53db818d7236b5ac496786e24a933d0251d6fe321447e0c5f7aacc7f','pattern':'11bf55e77a38c0f0dbf1b34fda303f02527688d3a8c8a1dcc6749844527222a2','members':'5bea92950054634f2ef643d93022a8633d2d0568696e2212be881c3af238d903'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');PLACE=re.compile(r'(?i)(your[_-]?|replace|change[-_]?me|placeholder|example|dummy|fake|test|xxx|<[^>]+>|\$\{|\$[A-Z_]+|not[-_]?a[-_]?real)');ENV=re.compile(r'(?i)(getenv|environ|process\.env|import\.meta\.env|settings\.|config\.|secretstr|env\[|os\.getenv|system\.getenv)');CODE=re.compile(r'^[A-Za-z_$][A-Za-z0-9_$.]*(?:\([^)]*\))?[;,)]?$')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def ent(s):
 if not s:return 0
 return -sum((s.count(c)/len(s))*math.log2(s.count(c)/len(s)) for c in set(s))
def main():
 for p,k in ((SCOPE,'scope'),(BLOCK,'block'),(ZIP,'zip')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 old=json.loads(SCOPE.read_text());blocked=set(json.loads(BLOCK.read_text())['unresolved_record_ids']);raw=[];members=[]
 with zipfile.ZipFile(ZIP) as z:
  for info in z.infolist():
   if info.is_dir():continue
   data=z.read(info.filename)
   if b'\0' in data:continue
   try:text=data.decode()
   except UnicodeDecodeError:continue
   hits=[('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)]
   if not hits:continue
   ph=shab(info.filename.encode());mh=shab(data);members.append({'path_sha256':ph,'member_sha256':mh})
   for ordinal,(kind,value,m) in enumerate(sorted(hits,key=lambda x:x[2].start())):
    ctx=text[max(0,m.start()-180):min(len(text),m.end()+180)];rid=shab(canon({'path':ph,'member':mh,'kind':kind,'index':ordinal,'context':shab(ctx.encode()),'value':shab(value.encode())}));raw.append({'rid':rid,'ph':ph,'mh':mh,'name':info.filename,'kind':kind,'ordinal':ordinal,'value':value,'value_hash':shab(value.encode()),'context':ctx,'context_hash':shab(ctx.encode()),'text':text})
 scope_rows=[{'record_id_sha256':r['rid'],'path_hash':r['ph'],'member_sha':r['mh'],'kind':r['kind'],'context_sha':r['context_hash']} for r in raw]
 checks={'members':len(members),'records':len(raw),'path':shab(canon(sorted(m['path_sha256'] for m in members))),'record':shab(canon(scope_rows)),'members_sha':shab(canon(sorted(m['member_sha256'] for m in members)))}
 if checks!={'members':55,'records':86,'path':EXPECTED['path'],'record':EXPECTED['record'],'members_sha':EXPECTED['members']} or old['pattern_digest']!=EXPECTED['pattern']:raise RuntimeError('scope reconstruction drift')
 selected=[r for r in raw if r['rid'] in blocked]
 if len(selected)!=31 or {r['rid'] for r in selected}!=blocked:raise RuntimeError('exact31 set drift')
 locators=[]
 for r in selected:
  rel=r['name'].split('/',1)[1] if '/' in r['name'] else r['name'];source=PROJECT/rel;candidate=CAND/rel;effective=candidate if candidate.is_file() else source;locators.append({'record_id_sha256':r['rid'],'member_path_sha256':r['ph'],'member_sha256':r['mh'],'pattern_class':r['kind'],'ordinal':r['ordinal'],'value_sha256':r['value_hash'],'context_sha256':r['context_hash'],'source_path_sha256':shab(str(effective).encode()),'source_sha256':sha(effective) if effective.is_file() and not effective.is_symlink() else None,'raw_values_included':False})
 index={'schema_version':'paishu-rule-governor/exact31-reconstructed-index-v1','status':'PASS','scope_receipt_sha256':EXPECTED['scope'],'record_count':31,'record_set_digest':shab(canon(sorted(blocked))),'locators':locators,'raw_values_included':False,'scan_count':1};fd=os.open(INDEX,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(index));os.fsync(fd)
 finally:os.close(fd)
 reviewed=[];unresolved=[]
 for r in selected:
  v=r['value'].strip('"\'` ,;') if r['value'] else '';high=len(v)>=20 and ent(v)>=3.5 and re.fullmatch(r'[A-Za-z0-9_./+=:-]+',v or '') is not None;extended=r['text'][max(0,r['text'].find(r['context'])-512):min(len(r['text']),r['text'].find(r['context'])+len(r['context'])+512)];lower=r['name'].lower();explicit=bool(re.search(r'(?i)(example|sample|placeholder|replace|dummy|fake|fixture|mock|template)',extended));fence='```' in extended
  if r['kind']=='private_key':cls='real_or_unresolved';reason='private_key'
  elif high:cls='real_or_unresolved';reason='high_entropy_literal'
  elif PLACE.search(v):cls='safe_placeholder';reason='placeholder'
  elif ENV.search(v):cls='env-config';reason='environment_config'
  elif CODE.fullmatch(v):cls='nonliteral';reason='nonliteral_expression'
  elif ('/test' in lower or 'tests/' in lower) and explicit:cls='test';reason='test_fixture'
  elif ('.example' in lower or '/examples/' in lower) and explicit:cls='template';reason='template'
  elif ('/docs/' in lower or '/references/' in lower or lower.endswith('/skill.md')) and (explicit or fence):cls='documentation';reason='documentation_example'
  else:cls='real_or_unresolved';reason='insufficient_source_evidence'
  if cls=='real_or_unresolved':unresolved.append(r['rid'])
  reviewed.append({'record_id_sha256':r['rid'],'member_path_sha256':r['ph'],'member_sha256':r['mh'],'pattern_class':r['kind'],'source_path_sha256':next(x['source_path_sha256'] for x in locators if x['record_id_sha256']==r['rid']),'source_sha256':next(x['source_sha256'] for x in locators if x['record_id_sha256']==r['rid']),'source_context_class':cls,'source_context_sha256':shab(extended.encode()),'redacted_reason':reason,'classification':cls,'raw_values_included':False,'raw_context_included':False})
 counts=dict(Counter(r['classification'] for r in reviewed));base={'index_sha256':sha(INDEX),'record_count':31,'classification_counts':counts,'unresolved_count':len(unresolved),'raw_values_emitted':False,'rescan_count':0}
 if unresolved:
  out={'schema_version':'paishu-rule-governor/exact31-deep-source-review-blocker-v1','status':'BLOCKED_REAL_OR_UNRESOLVED',**base,'unresolved_record_ids':sorted(unresolved)};op=ROOT/'EXACT31-DEEP-SOURCE-REVIEW-COMBINED-BLOCKER.json'
 else:
  out={'schema_version':'paishu-rule-governor/exact31-deep-source-review-receipt-v1','status':'PASS',**base,'records':reviewed};op=ROOT/'EXACT31-DEEP-SOURCE-REVIEW-RECEIPT.json'
 op.write_bytes(canon(out));os.chmod(op,0o600);print(json.dumps({'ok':not unresolved,'index_sha256':sha(INDEX),'decision_sha256':sha(op),'record_count':31,'classification_counts':counts,'unresolved_count':len(unresolved),'raw_values_emitted':False},sort_keys=True));return 0 if not unresolved else 2
if __name__=='__main__':raise SystemExit(main())
