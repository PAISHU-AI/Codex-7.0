#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,math,os,re,zipfile
from pathlib import Path
ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2");PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");ZIP=ROOT/"current-six-staging/PAISHU-Codex-Current.zip";SOURCE_REVIEW=ROOT/"CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT59.json";OUT=ROOT/"CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT37-SOURCE-BACKED.json";QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json";EXPECTED_REVIEW="63c832106cdf5e1b40707d2adfd03ef6a72774e9df9573816a3ff99dd9358614";PREFIX="PAISHU-Codex-Current/";ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');PLACE=re.compile(r'(?i)(your[_-]?|replace|change[-_]?me|placeholder|example|dummy|fake|test|xxx|not[-_]?a[-_]?real|\$\{|\$[A-Z_]+)');ENV=re.compile(r'(?i)(getenv|environ|process\.env|import\.meta\.env|settings\.|config\.|secretstr|env\[|os\.getenv|system\.getenv)')
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):return sha_bytes(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def entropy(s):
 if not s:return 0
 return -sum((s.count(c)/len(s))*math.log2(s.count(c)/len(s)) for c in set(s))
def matches(text):
 rows=[('private_key','',m) for m in PRIVATE.finditer(text)];rows += [('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)];return sorted(rows,key=lambda x:x[2].start())
def classify(name,text,m,kind,value,source_parity):
 start,end=m.start(),m.end();expanded=text[max(0,start-900):min(len(text),end+900)];v=value.strip('"\'` ,;') if value else '';high=len(v)>=20 and entropy(v)>=3.5 and re.fullmatch(r'[A-Za-z0-9_./+=:-]+',v or '') is not None
 if kind=='private_key':return 'real_or_unresolved','private key marker'
 if not source_parity:return 'real_or_unresolved','canonical source byte mismatch'
 if high and not PLACE.search(v):return 'real_or_unresolved','high entropy literal'
 if PLACE.search(v):return 'placeholder','explicit placeholder RHS'
 if ENV.search(v) or ENV.search(expanded):return 'env_or_config_reference','explicit environment/config expression'
 before=text[max(0,start-1400):start]
 test_fn=bool(re.search(r'(?m)(?:def\s+test_[A-Za-z0-9_]+\s*\(|\b(?:it|test|describe)\s*\()',before[-900:])) and bool(re.search(r'(?i)(assert|fixture|mock|sample|expected)',expanded))
 if test_fn and not high:return 'test_fixture','test function plus fixture/assert/mock evidence'
 fenced=text[:start].count('```')%2==1
 doc=name.lower().endswith(('.md','.txt','.html','.ps1','.sh'))
 if doc and fenced and re.search(r'(?i)(example|sample|placeholder|template|configuration|usage)',expanded) and not high:return 'fenced_documentation_example','fenced example with explicit example semantics'
 template=('.env.example' in name.lower() or '/examples/' in name.lower()) and bool(re.search(r'(?i)(example|replace|placeholder|template|sample)',expanded))
 if template and not high:return 'template','explicit template semantics'
 code_ext=Path(name).suffix.lower() in {'.py','.js','.ts','.sh','.ps1','.html'}
 nonliteral=bool(re.search(r'[()\[\]$+.]',value)) or bool(re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$.-]*',v))
 if code_ext and nonliteral and not high:return 'code_reference','nonliteral source expression'
 return 'real_or_unresolved','insufficient explicit nonsecret evidence'
def main():
 q=json.loads(QUEUE.read_text());
 if q['revision']!=135 or q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status']!='WAITING_APPROVAL' or any(x.get('lease') for x in q['tasks'].values()):raise RuntimeError('Queue drift')
 if sha(SOURCE_REVIEW)!=EXPECTED_REVIEW or OUT.exists():raise RuntimeError('review drift')
 prior=json.loads(SOURCE_REVIEW.read_text());frozen=[]
 for record in prior['records']:
  for index,item in enumerate(record['matches']):
   if item['allowed_classification']=='real_or_unresolved':frozen.append({'member_path':record['member_path'],'member_sha256':record['member_sha256'],'pattern_class':item['pattern_class'],'context_sha256':item['context_sha256'],'match_index':index})
 if len(frozen)!=37:raise RuntimeError('frozen37 count drift')
 identities=[{'member_path_sha256':sha_bytes(x['member_path'].encode()),'member_sha256':x['member_sha256'],'pattern_class':x['pattern_class'],'context_sha256':x['context_sha256'],'match_index':x['match_index']} for x in frozen];set_digest=sha_bytes(canon(identities))
 output=[]
 with zipfile.ZipFile(ZIP) as z:
  by_member={}
  for item in frozen:by_member.setdefault(item['member_path'],[]).append(item)
  for name,items in by_member.items():
   data=z.read(name)
   if sha_bytes(data)!=items[0]['member_sha256'] or not name.startswith(PREFIX):raise RuntimeError('member identity drift')
   rel=name[len(PREFIX):];source=PROJECT/rel;source_exists=source.is_file() and not source.is_symlink();source_sha=sha(source) if source_exists else None;parity=source_exists and source_sha==sha_bytes(data)
   text=data.decode('utf-8');current=matches(text)
   for frozen_item in items:
    candidates=[]
    for kind,value,m in current:
     ctx=sha_bytes(text[max(0,m.start()-180):min(len(text),m.end()+180)].encode())
     if kind==frozen_item['pattern_class'] and ctx==frozen_item['context_sha256']:candidates.append((kind,value,m))
    if len(candidates)!=1:raise RuntimeError('frozen context identity drift')
    kind,value,m=candidates[0];cls,reason=classify(name,text,m,kind,value,parity)
    output.append({'record_id_sha256':sha_bytes(canon({'member':frozen_item['member_path'],'index':frozen_item['match_index'],'context':frozen_item['context_sha256']})),'member_path_sha256':sha_bytes(name.encode()),'member_sha256':sha_bytes(data),'canonical_source_path_sha256':sha_bytes(str(source).encode()),'canonical_source_sha256':source_sha,'source_byte_parity':parity,'pattern_class':kind,'allowed_classification':cls,'redacted_reason':reason,'context_sha256':frozen_item['context_sha256']})
 unresolved=sum(x['allowed_classification']=='real_or_unresolved' for x in output)
 artifact={'schema_version':'paishu-rule-governor/current-zip-exact37-source-backed-review-v1','status':'SAFE' if unresolved==0 else 'BLOCKED','source_review_sha256':EXPECTED_REVIEW,'frozen_record_count':37,'frozen_record_set_digest':set_digest,'resolved_count':37-unresolved,'unresolved_count':unresolved,'raw_values_emitted':False,'records':output}
 fd=os.open(OUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(artifact));os.fsync(fd)
 finally:os.close(fd)
 print(json.dumps({'ok':unresolved==0,'status':artifact['status'],'frozen_record_count':37,'frozen_record_set_digest':set_digest,'resolved_count':37-unresolved,'unresolved_count':unresolved,'artifact_sha256':sha(OUT)},sort_keys=True));return 0 if unresolved==0 else 2
if __name__=='__main__':raise SystemExit(main())
