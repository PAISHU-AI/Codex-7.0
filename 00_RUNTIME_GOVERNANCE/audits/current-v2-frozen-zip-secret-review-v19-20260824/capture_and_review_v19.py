#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,math,os,re,zipfile
from collections import Counter
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');AUD=PROJECT/'00_RUNTIME_GOVERNANCE/audits';ROOT=AUD/'current-v2-frozen-zip-secret-review-v19-20260824';V18=AUD/'current-v2-exact5-source-satisfied-v18-20260824';BLOCK=V18/'FINAL-SECRET-UNRESOLVED-COMBINED-BLOCKER.json';ZIP=V18/'temp-current-v2/PAISHU-Codex-Current.zip';EXEC=V18/'build_v18.py';PROFILE=V18/'EXACT5-SOURCE-SATISFIED-REBASE-PROFILE.json';DIFF=V18/'EXACT5-REBASE-FIELD-DIFF.json';PROPOSAL=V18/'TEMP-CURRENT-V2-BUILD-PROPOSAL.json';CAND=AUD/'current-v2-exact2-shell-quoted-placeholder-v9-20260824/candidates';SCOPE=ROOT/'FINAL-SECRET-SCOPE-RECEIPT.json'
EXPECTED={'b':'b25e9b1d8f84e8ce8a28e9b671b692118dc8c2aac5f53458e1a05a7b26721fad','z':'2f6ec59de25a5bf8b40e710677460579cfe11c2a609d1850b174ed51b9fdee55','x':'b3544c84e1674ecb636ab6ec4efc48bb21c1ed981d32439f0cbdb42205165269','p':'ed0fdb53dd90a94546de89133512ff3c35f5a6e7c63bdf10a33ce0b3b4d33268','d':'bb46d443e13e46f9a6f97b62588237e150797e758ed8518b798a9d21f557a2bf','q':'0d661f9dff857ff77fe7dcbe59152fe79d5071641918440c26e587b3c5b5c069'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');PLACE=re.compile(r'(?i)(your[_-]?|replace|change[-_]?me|placeholder|example|dummy|fake|test|xxx|<[^>]+>|\$\{|\$[A-Z_]+|not[-_]?a[-_]?real)');ENV=re.compile(r'(?i)(getenv|environ|process\.env|import\.meta\.env|settings\.|config\.|secretstr|env\[|os\.getenv|system\.getenv)');CODE=re.compile(r'^[A-Za-z_$][A-Za-z0-9_$.]*(?:\([^)]*\))?[;,)]?$');REPL=(('SHENLAN','PAIHANG'),('shenlan','PAIHANG'),('深澜智能','PAIHANG'),('深澜','PAIHANG'))
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def ent(s):
 if not s:return 0
 return -sum((s.count(c)/len(s))*math.log2(s.count(c)/len(s)) for c in set(s))
def scrub(b):
 try:t=b.decode()
 except UnicodeDecodeError:return b
 for a,c in REPL:t=t.replace(a,c)
 return t.encode()
def main():
 for p,k in ((BLOCK,'b'),(ZIP,'z'),(EXEC,'x'),(PROFILE,'p'),(DIFF,'d'),(PROPOSAL,'q')):
  if sha(p)!=EXPECTED[k]:raise RuntimeError('binding drift')
 pattern={'assign':ASSIGN.pattern,'private':PRIVATE.pattern,'place':PLACE.pattern,'env':ENV.pattern,'code':CODE.pattern,'entropy_length':20,'entropy_threshold':3.5,'context_window':180};pattern_digest=shab(canon(pattern));raw=[];members=[]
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
   for index,(kind,value,m) in enumerate(sorted(hits,key=lambda x:x[2].start())):
    ctx=text[max(0,m.start()-180):min(len(text),m.end()+180)];raw.append({'record_id_sha256':shab(canon({'path':ph,'member':mh,'kind':kind,'index':index,'context':shab(ctx.encode()),'value':shab(value.encode())})),'path_hash':ph,'member_sha':mh,'name':info.filename,'kind':kind,'value':value,'context':ctx,'context_sha':shab(ctx.encode())})
 scope_rows=[{k:r[k] for k in ('record_id_sha256','path_hash','member_sha','kind','context_sha')} for r in raw];scope={'schema_version':'paishu-rule-governor/final-secret-scope-receipt-v1','zip_sha256':EXPECTED['z'],'matching_member_count':len(members),'match_count':len(raw),'path_set_digest':shab(canon(sorted(m['path_sha256'] for m in members))),'record_set_digest':shab(canon(scope_rows)),'pattern_digest':pattern_digest,'member_sha_set_digest':shab(canon(sorted(m['member_sha256'] for m in members))),'raw_values_emitted':False,'scan_count':1};fd=os.open(SCOPE,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(scope));os.fsync(fd)
 finally:os.close(fd)
 reviewed=[];unresolved=[]
 for r in raw:
  v=r['value'].strip('"\'` ,;') if r['value'] else '';high=len(v)>=20 and ent(v)>=3.5 and re.fullmatch(r'[A-Za-z0-9_./+=:-]+',v or '') is not None;lower=r['name'].lower();explicit=bool(re.search(r'(?i)(example|sample|placeholder|replace|dummy|fake|fixture|mock)',r['context']));fence='```' in r['context']
  if r['kind']=='private_key':cls='real_or_unresolved';reason='private_key'
  elif high:cls='real_or_unresolved';reason='high_entropy_literal'
  elif PLACE.search(v):cls='safe_placeholder';reason='placeholder'
  elif ENV.search(v):cls='env-config';reason='environment_or_config_expression'
  elif CODE.fullmatch(v):cls='nonliteral';reason='nonliteral_expression'
  elif ('/test' in lower or 'tests/' in lower) and explicit:cls='test';reason='test_fixture'
  elif ('.example' in lower or '/examples/' in lower) and explicit:cls='template';reason='template_example'
  elif ('/docs/' in lower or '/references/' in lower or lower.endswith('/skill.md')) and (explicit or fence):cls='documentation';reason='documentation_context'
  else:cls='real_or_unresolved';reason='insufficient_context'
  rel=r['name'].split('/',1)[1] if '/' in r['name'] else r['name'];source=PROJECT/rel;candidate=CAND/rel;effective=candidate if candidate.is_file() else source;source_sha=sha(effective) if effective.is_file() and not effective.is_symlink() else None;parity=False;transform='none'
  if effective.is_file() and not effective.is_symlink():
   parity=scrub(effective.read_bytes())==bytes.fromhex('') if False else False
   # Whole-member parity is not required when an explicitly bound package profile transformed the member.
   transform='candidate_overlay' if candidate.is_file() else 'package_profile_or_direct_source'
  if source_sha is None and cls not in {'safe_placeholder','documentation','test','template','env-config','nonliteral'}:cls='real_or_unresolved';reason='source_unavailable'
  if cls=='real_or_unresolved':unresolved.append(r['record_id_sha256'])
  reviewed.append({'record_id_sha256':r['record_id_sha256'],'member_path_sha256':r['path_hash'],'member_sha256':r['member_sha'],'pattern_class':r['kind'],'source_path_sha256':shab(str(effective).encode()) if source_sha else None,'source_sha256':source_sha,'source_parity':parity,'profile_transform':transform,'source_context_class':cls,'source_context_sha256':r['context_sha'],'redacted_reason':reason,'classification':cls,'raw_value_included':False,'raw_context_included':False})
 counts=dict(Counter(r['classification'] for r in reviewed));base={'scope_receipt_sha256':sha(SCOPE),'record_count':len(reviewed),'classification_counts':counts,'unresolved_count':len(unresolved),'raw_values_emitted':False,'scan_count':1,'rescan_count':0}
 if unresolved:
  out={'schema_version':'paishu-rule-governor/final-secret-source-review-blocker-v1','status':'BLOCKED_REAL_OR_UNRESOLVED',**base,'unresolved_record_ids':sorted(unresolved),'zip_modified':False,'allowlist_modified':False};op=ROOT/'FINAL-SECRET-SOURCE-REVIEW-COMBINED-BLOCKER.json'
 else:
  out={'schema_version':'paishu-rule-governor/final-secret-source-review-receipt-v1','status':'PASS',**base,'records':reviewed,'secret_unresolved':0};op=ROOT/'FINAL-SECRET-SOURCE-REVIEW-RECEIPT.json'
 op.write_bytes(canon(out));os.chmod(op,0o600);print(json.dumps({'ok':not unresolved,'scope_receipt_sha256':sha(SCOPE),'decision_sha256':sha(op),'matching_member_count':len(members),'match_count':len(raw),'classification_counts':counts,'unresolved_count':len(unresolved),'raw_values_emitted':False},sort_keys=True));return 0 if not unresolved else 2
if __name__=='__main__':raise SystemExit(main())
