#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,math,os,re,stat,zipfile
from pathlib import Path

PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
STAGE=PROJECT/'00_RUNTIME_GOVERNANCE/audits/current-v2-final-release-staging-20260824'
ZIP=STAGE/'PAISHU-Codex-Current.zip'
OUT=PROJECT/'00_RUNTIME_GOVERNANCE/audits/CURRENT-V2-FROZEN-ZIP-PRIVATE-SECRET-REVIEW.json'
BLOCKER=PROJECT/'00_RUNTIME_GOVERNANCE/audits/CURRENT-V2-EXACT6-SECRET-GATE-BLOCKER.json'
QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json'
EXPECTED={'blocker':'f3fcf9db6da99e8e4a9b23c7da82814e4b4c0f98c6c54e9e5be31309b668e93b','zip':'312e06cfa25b055e126477f1ea10d8fb85cb96cdb9fd60532b8b6f8d1fcd7b57','queue':'9de862f192db8ae1d0ff809623977e50d2afce4bb099273d3748a07f5c38bcaf'}
ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def entropy(value):
 if not value:return 0.0
 from collections import Counter
 n=len(value);return -sum((c/n)*math.log2(c/n) for c in Counter(value).values())
def classify(value,context,kind):
 lower=value.lower();clower=context.lower()
 explicit=(value=='<REDACTED_EXAMPLE>' or any(x in lower for x in ('placeholder','example','dummy','changeme','your_','your-','yourtoken','yourkey','fake','sample')) or value.startswith('${') or value.startswith('$') or 'os.environ' in value or 'getenv(' in value or 'process.env' in value)
 context_evidence=any(x in clower for x in ('placeholder','example','sample','test fixture','template','environment variable','env var','nonliteral','redacted_example'))
 high=entropy(value)>=4.3 and len(value)>=20
 if kind=='private_key':return 'unresolved_private_key','private_key_marker','high'
 if explicit and (context_evidence or value=='<REDACTED_EXAMPLE>' or value.startswith(('$','${'))):return 'safe_noncredential','explicit_placeholder_or_env','high' if high else 'low_or_medium'
 if high:return 'unresolved_high_entropy','high_entropy_nonplaceholder','high'
 return 'unresolved_insufficient','insufficient_explicit_evidence','low_or_medium'
def main():
 if OUT.exists() or OUT.is_symlink():raise RuntimeError('review already exists')
 if sha(BLOCKER)!=EXPECTED['blocker'] or sha(ZIP)!=EXPECTED['zip'] or sha(QUEUE)!=EXPECTED['queue']:raise RuntimeError('binding drift')
 if STAGE.is_symlink() or not STAGE.is_dir() or stat.S_IMODE(STAGE.stat().st_mode)!=0o700 or len([p for p in STAGE.iterdir() if p.is_file()])!=6:raise RuntimeError('staging drift')
 records=[]
 with zipfile.ZipFile(ZIP) as z:
  for info in z.infolist():
   if info.is_dir():continue
   data=z.read(info.filename)
   if b'\0' in data:continue
   try:text=data.decode('utf-8')
   except UnicodeDecodeError:continue
   matches=sorted([('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)],key=lambda x:x[2].start())
   for index,(kind,value,match) in enumerate(matches):
    context=text[max(0,match.start()-240):min(len(text),match.end()+240)]
    final,reason,bucket=classify(value,context,kind)
    records.append({'record_id_sha256':shab(canon({'member':shab(info.filename.encode()),'member_sha':shab(data),'kind':kind,'index':index,'context':shab(context.encode()),'value':shab(value.encode())})),'member_path_sha256':shab(info.filename.encode()),'member_sha256':shab(data),'pattern_class':kind,'context_sha256':shab(context.encode()),'matched_value_sha256':shab(value.encode()),'matched_value_length':len(value),'entropy_bucket':bucket,'source_context_class':reason,'final_classification':final,'raw_value_included':False,'raw_context_included':False})
 unresolved=[r for r in records if r['final_classification']!='safe_noncredential']
 artifact={'schema_version':'paishu-security-owner/current-v2-frozen-secret-review-v1','status':'SAFE' if not unresolved else 'UNRESOLVED','zip_sha256':EXPECTED['zip'],'scanner_identity_sha256':shab((ASSIGN.pattern+'\n'+PRIVATE.pattern).encode()),'scan_count':1,'record_count':len(records),'record_set_digest':shab(canon(records)),'safe_count':len(records)-len(unresolved),'unresolved_count':len(unresolved),'raw_values_included':False,'raw_context_included':False,'paths_included':False,'records':records,'zip_modified':False,'rebuild_performed':False}
 fd=os.open(OUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(artifact));os.fsync(fd)
 finally:os.close(fd)
 print(json.dumps({'ok':not unresolved,'artifact_sha256':sha(OUT),'record_count':len(records),'safe_count':len(records)-len(unresolved),'unresolved_count':len(unresolved),'record_set_digest':artifact['record_set_digest']},sort_keys=True))
 return 0 if not unresolved else 2
if __name__=='__main__':raise SystemExit(main())
