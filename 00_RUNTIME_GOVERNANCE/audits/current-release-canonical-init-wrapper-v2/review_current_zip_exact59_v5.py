#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,math,os,re,stat,zipfile
from pathlib import Path
ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2");ZIP=ROOT/"current-six-staging/PAISHU-Codex-Current.zip";QUEUE=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json");OUT=ROOT/"CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT59.json";BUILD=ROOT/"CURRENT-SIX-BUILD-CANDIDATE-RECEIPT.json";EXPECTED_ZIP="e9f43781cc3f8305b8d3f1ec631009696a0ea2a52019771dcc81c177518aa46a";EXPECTED_PATHS="08c65aba958b33821117690d1b604ec85981e97fd70b300837671cbe01981645";ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');PLACE=re.compile(r'(?i)(your[_-]?|replace|change[-_]?me|placeholder|example|dummy|fake|test|xxx|<[^>]+>|\$\{|\$[A-Z_]+|not[-_]?a[-_]?real)');ENV=re.compile(r'(?i)(getenv|environ|process\.env|import\.meta\.env|settings\.|config\.|secretstr|env\[|os\.getenv|system\.getenv)');CODE=re.compile(r'^[A-Za-z_$][A-Za-z0-9_$.]*(?:\([^)]*\))?[;,)]?$')
def sha(p):
 d=hashlib.sha256()
 with Path(p).open('rb') as h:
  for b in iter(lambda:h.read(1024*1024),b''):d.update(b)
 return d.hexdigest()
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def ent(s):
 if not s:return 0
 return -sum((s.count(c)/len(s))*math.log2(s.count(c)/len(s)) for c in set(s))
def classify(name,text,m,kind,value):
 ctx=text[max(0,m.start()-180):min(len(text),m.end()+180)];ch=hashlib.sha256(ctx.encode()).hexdigest();v=value.strip('"\'` ,;') if value else '';high=len(v)>=20 and ent(v)>=3.5 and re.fullmatch(r'[A-Za-z0-9_./+=:-]+',v or '') is not None
 if kind=='private_key':return 'real_or_unresolved','private key marker is never allowlisted',ch
 if high:return 'real_or_unresolved','high entropy literal',ch
 if PLACE.search(v):return 'placeholder','explicit placeholder RHS',ch
 if ENV.search(v):return 'env_reference','explicit environment/config RHS',ch
 if CODE.fullmatch(v):return 'code_reference','nonliteral code RHS',ch
 lower=name.lower();explicit_example=bool(re.search(r'(?i)(example|sample|placeholder|replace|dummy|fake|fixture|mock)',ctx));code_fence='```' in ctx
 if ('/test' in lower or 'tests/' in lower) and explicit_example:return 'test_fixture','explicit fixture/mock/sample context',ch
 if ('.example' in lower or '/examples/' in lower) and explicit_example:return 'template','explicit template/example context',ch
 if ('/docs/' in lower or '/references/' in lower or lower.endswith('/skill.md')) and (explicit_example or code_fence):return 'documentation_example','explicit example wording or code fence',ch
 return 'real_or_unresolved','unknown nonplaceholder RHS',ch
def main():
 q=json.loads(QUEUE.read_text());
 if q['revision']!=135 or q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status']!='WAITING_APPROVAL' or any(x.get('lease') for x in q['tasks'].values()):raise RuntimeError('Queue drift')
 if sha(ZIP)!=EXPECTED_ZIP or sha(BUILD)!="f4f59d0ec66b8647cd5c2ac58b0d376b0d47989e09957d0ce8b144921b4f979b" or OUT.exists():raise RuntimeError('frozen input drift')
 paths=[];records=[]
 with zipfile.ZipFile(ZIP) as z:
  for name in sorted(i.filename for i in z.infolist() if not i.is_dir()):
   data=z.read(name)
   if b'\0' in data:continue
   try:text=data.decode('utf-8')
   except UnicodeDecodeError:continue
   hits=[('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)]
   if not hits:continue
   paths.append(name);ms=[]
   for kind,value,m in sorted(hits,key=lambda x:x[2].start()):
    cls,reason,ch=classify(name,text,m,kind,value);ms.append({'pattern_class':kind,'allowed_classification':cls,'redacted_reason':reason,'context_sha256':ch})
   records.append({'member_path':name,'member_sha256':hashlib.sha256(data).hexdigest(),'match_count':len(ms),'matches':ms})
 pd=hashlib.sha256(canon(sorted(paths))).hexdigest()
 if len(paths)!=59 or pd!=EXPECTED_PATHS:raise RuntimeError('exact59 path set drift')
 unresolved=sum(x['allowed_classification']=='real_or_unresolved' for r in records for x in r['matches'])
 review={'schema_version':'paishu-rule-governor/current-zip-secret-classification-exact59-v1','status':'SAFE' if unresolved==0 else 'BLOCKED','zip_sha256':EXPECTED_ZIP,'build_candidate_receipt_sha256':sha(BUILD),'matching_member_count':59,'path_set_digest':pd,'match_count':sum(r['match_count'] for r in records),'unresolved_count':unresolved,'raw_values_emitted':False,'records':records}
 fd=os.open(OUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(review));os.fsync(fd)
 finally:os.close(fd)
 print(json.dumps({'ok':unresolved==0,'status':review['status'],'matching_member_count':59,'path_set_digest':pd,'match_count':review['match_count'],'unresolved_count':unresolved,'review_sha256':sha(OUT)},sort_keys=True));return 0 if unresolved==0 else 2
if __name__=='__main__':raise SystemExit(main())
