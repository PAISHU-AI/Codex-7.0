#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,math,os,re,stat,zipfile
from pathlib import Path
from typing import Any
ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2");STAGE=ROOT/"current-six-staging";ZIP=STAGE/"PAISHU-Codex-Current.zip";QUEUE=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json");REVIEW=ROOT/"CURRENT-ZIP-SECRET-CLASSIFICATION.json";RECEIPT=ROOT/"CURRENT-SIX-BUILD-CANDIDATE-RECEIPT.json";NAMES=["PAISHU-Codex-Current.zip","PAISHU-Codex-Current.SHA256.txt","PAISHU-Codex-Current.install.sh","PAISHU-Codex-Current.install.sh.SHA256.txt","PAISHU-Codex-Current.system-prompt-runtime.txt","PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt"]
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{1,200})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');TOKEN=re.compile(r'\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,})\b');PLACE=re.compile(r'(?i)(your[_-]?|replace|change[-_]?me|placeholder|example|dummy|fake|test|xxx|<[^>]+>|\$\{|\$[A-Z_]+)');ENVREF=re.compile(r'(?i)(getenv|environ|process\.env|import\.meta\.env|settings\.|config\.|secretstr|env\[|os\.getenv)');CODE=re.compile(r'^[A-Za-z_$][A-Za-z0-9_$.]*(?:\([^)]*\))?[;,)]?$')
def sha(p):
 d=hashlib.sha256()
 with Path(p).open('rb') as h:
  for b in iter(lambda:h.read(1024*1024),b''):d.update(b)
 return d.hexdigest()
def canonical(v:Any)->bytes:return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def entropy(s):
 if not s:return 0.0
 return -sum((s.count(c)/len(s))*math.log2(s.count(c)/len(s)) for c in set(s))
def classify(member,text,start,end,kind,value):
 context=text[max(0,start-120):min(len(text),end+120)];ctx_hash=hashlib.sha256(context.encode()).hexdigest();v=value.strip('"\'` ,;') if value else ''
 high=len(v)>=20 and entropy(v)>=3.5 and re.fullmatch(r'[A-Za-z0-9_./+=:-]+',v or '') is not None
 if kind in {'private_key','credential_token'}:return 'real_or_unresolved','credential marker is never allowlisted',ctx_hash
 if PLACE.search(v) or PLACE.search(context):return 'placeholder','explicit placeholder marker',ctx_hash
 if ENVREF.search(v) or ENVREF.search(context):return 'env_reference','explicit environment or configuration reference',ctx_hash
 if CODE.fullmatch(v) and not high:return 'code_reference','nonliteral code reference',ctx_hash
 lower=member.lower()
 if (('/test' in lower or 'tests/' in lower) and re.search(r'(?i)(fixture|assert|sample|mock)',context) and not high):return 'test_fixture','explicit test fixture context with non-high-entropy value',ctx_hash
 if (('.example' in lower or '/examples/' in lower) and not high):return 'template','explicit example template with non-high-entropy value',ctx_hash
 if (('/docs/' in lower or '/references/' in lower or lower.endswith('/skill.md')) and re.search(r'(?i)(example|placeholder|environment|template|sample)',context) and not high):return 'documentation_example','explicit documentation example context',ctx_hash
 return 'real_or_unresolved','not proven placeholder, reference, fixture, or template',ctx_hash
def exclusive(path,payload):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,payload);os.fsync(fd)
 finally:os.close(fd)
def main():
 q=json.loads(QUEUE.read_text());
 if q['revision']!=135 or q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status']!='WAITING_APPROVAL' or any(x.get('lease') for x in q['tasks'].values()):raise RuntimeError('Queue drift')
 if STAGE.is_symlink() or stat.S_IMODE(STAGE.stat().st_mode)!=0o700 or sorted(p.name for p in STAGE.iterdir())!=sorted(NAMES):raise RuntimeError('staging drift')
 if REVIEW.exists() or RECEIPT.exists():raise RuntimeError('review output exists')
 six={name:sha(STAGE/name) for name in NAMES};zip_sha=six[NAMES[0]]
 build={'schema_version':'paishu-rule-governor/current-six-build-candidate-receipt-v1','queue_revision':135,'queue_sha256':'f590d84e2559051cb1a4c1a29d247b2b8f858b1c33b62496f011e91d01fd31c7','staging':str(STAGE),'exact_file_count':6,'file_sha256':six,'zip_sha256':zip_sha,'published_to_current':False,'white_label':True,'private_raw_excluded':True}
 exclusive(RECEIPT,canonical(build));build_sha=sha(RECEIPT)
 records=[];paths=set()
 with zipfile.ZipFile(ZIP) as z:
  members=sorted(i.filename for i in z.infolist() if not i.is_dir())
  for name in members:
   data=z.read(name)
   if b'\0' in data:continue
   try:text=data.decode('utf-8')
   except UnicodeDecodeError:continue
   hits=[]
   for m in PRIVATE.finditer(text):hits.append(('private_key','',m.start(),m.end()))
   for m in TOKEN.finditer(text):hits.append(('credential_token','',m.start(),m.end()))
   for m in ASSIGN.finditer(text):hits.append(('assignment:'+m.group(1).lower(),m.group(2),m.start(),m.end()))
   if not hits:continue
   paths.add(name);member_sha=hashlib.sha256(data).hexdigest()
   classified=[]
   for kind,value,start,end in hits:
    cls,reason,ctx=classify(name,text,start,end,kind,value);classified.append({'pattern_class':kind,'allowed_classification':cls,'redacted_reason':reason,'context_sha256':ctx})
   records.append({'member_path':name,'member_sha256':member_sha,'match_count':len(hits),'matches':classified})
 path_digest=hashlib.sha256(canonical(sorted(paths))).hexdigest();unresolved=sum(m['allowed_classification']=='real_or_unresolved' for r in records for m in r['matches'])
 review={'schema_version':'paishu-rule-governor/current-zip-secret-classification-v1','status':'SAFE' if unresolved==0 else 'BLOCKED','zip_sha256':zip_sha,'build_candidate_receipt_sha256':build_sha,'matching_member_count':len(paths),'path_set_digest':path_digest,'record_count':len(records),'unresolved_count':unresolved,'raw_values_emitted':False,'records':records}
 exclusive(REVIEW,canonical(review));print(json.dumps({'ok':unresolved==0,'status':review['status'],'zip_sha256':zip_sha,'matching_member_count':len(paths),'path_set_digest':path_digest,'match_count':sum(r['match_count'] for r in records),'unresolved_count':unresolved,'review_sha256':sha(REVIEW),'build_receipt_sha256':build_sha},sort_keys=True));return 0 if unresolved==0 else 2
if __name__=='__main__':raise SystemExit(main())
