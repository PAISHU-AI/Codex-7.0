#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,math,os,re,stat,zipfile
from pathlib import Path
ROOT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2");PROJECT=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");ZIP=ROOT/"current-six-staging/PAISHU-Codex-Current.zip";SOURCE=ROOT/"CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT37-SOURCE-BACKED.json";BUILD=ROOT/"CURRENT-SIX-BUILD-CANDIDATE-RECEIPT.json";OUTDIR=ROOT/"security-owner-exact21-v1";OUT=OUTDIR/"EXACT21-PRIVATE-SECURITY-REVIEW.json";QUEUE=PROJECT/"00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json";EXPECTED_SOURCE="99675c11ec390db0729337aa1bad20edc1222e07465f9eab958d999d55e88c41";EXPECTED_ZIP="e9f43781cc3f8305b8d3f1ec631009696a0ea2a52019771dcc81c177518aa46a";PREFIX="PAISHU-Codex-Current/";ASSIGN=re.compile(r'(?i)(api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s<]{8,})');PRIVATE=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----');PLACE=re.compile(r'(?i)(your[_-]?|replace|change[-_]?me|placeholder|example|dummy|fake|test|xxx|not[-_]?a[-_]?real|\$\{|\$[A-Z_]+)');ENV=re.compile(r'(?i)(getenv|environ|process\.env|import\.meta\.env|settings\.|config\.|secretstr|env\[|os\.getenv|system\.getenv|load_dotenv)')
def shab(b):return hashlib.sha256(b).hexdigest()
def sha(p):return shab(Path(p).read_bytes())
def canon(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def entropy(s):
 if not s:return 0.0
 return -sum((s.count(c)/len(s))*math.log2(s.count(c)/len(s)) for c in set(s))
def bucket(v):
 e=entropy(v)
 return 'high' if len(v)>=20 and e>=3.5 else 'medium' if e>=2.5 else 'low'
def fmt(name):
 s=Path(name).suffix.lower()
 return 'markdown' if s in {'.md','.txt'} else 'python' if s=='.py' else 'javascript' if s in {'.js','.ts'} else 'shell' if s in {'.sh','.ps1'} else 'html' if s=='.html' else 'config_template' if '.env.example' in name.lower() else 'other'
def locate(text,pattern_class,context_hash):
 rows=[('private_key','',m) for m in PRIVATE.finditer(text)]+[('assignment:'+m.group(1).lower(),m.group(2),m) for m in ASSIGN.finditer(text)]
 found=[]
 for kind,value,m in rows:
  ctx=shab(text[max(0,m.start()-180):min(len(text),m.end()+180)].encode())
  if kind==pattern_class and ctx==context_hash:found.append((kind,value,m))
 if len(found)!=1:raise RuntimeError('frozen context identity drift')
 return found[0]
def classify(name,text,kind,value,m,parity):
 v=value.strip('"\'` ,;') if value else '';eb=bucket(v);expanded=text[max(0,m.start()-1800):min(len(text),m.end()+1800)];before=text[max(0,m.start()-2200):m.start()];f=fmt(name)
 if kind=='private_key':return eb,f,'private_key_marker','real_credential','private key marker remains unsafe'
 if not parity:return eb,f,'source_byte_mismatch','real_or_unresolved','canonical source byte parity failed'
 if ENV.search(v) or ENV.search(expanded):return eb,f,'explicit_env_reference','safe_env_reference','explicit environment/config reference'
 if PLACE.search(v):return eb,f,'explicit_placeholder','safe_placeholder','explicit placeholder or dummy RHS'
 py_test=bool(re.search(r'(?m)def\s+test_[A-Za-z0-9_]+\s*\(',before[-1600:])) and bool(re.search(r'(?i)(assert|fixture|mock|dummy|fake|sample|expected)',expanded))
 js_test=bool(re.search(r'(?m)\b(?:it|test|describe)\s*\(',before[-1600:])) and bool(re.search(r'(?i)(expect|mock|fixture|dummy|fake|sample)',expanded))
 if (py_test or js_test) and (eb!='high' or re.search(r'(?i)(dummy|fake|test|example|fixture)',expanded)):return eb,f,'explicit_test_function','safe_test_fixture','test function plus explicit fixture/mock/dummy evidence'
 fenced=text[:m.start()].count('```')%2==1;doc_signal=bool(re.search(r'(?i)(example|sample|placeholder|template|configuration|usage|quickstart)',expanded))
 if f in {'markdown','shell','html'} and fenced and doc_signal and eb!='high':return eb,f,'fenced_example','safe_documentation_example','fenced example with explicit example semantics'
 template=(f=='config_template' or '/examples/' in name.lower()) and doc_signal
 if template and eb!='high':return eb,f,'explicit_template','safe_template','explicit template/example semantics'
 nonliteral=bool(re.search(r'[()\[\]$+.]',value)) or bool(re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$.-]*',v))
 if f in {'python','javascript','shell','html'} and nonliteral and eb!='high':return eb,f,'nonliteral_expression','safe_code_reference','nonliteral source expression'
 return eb,f,'insufficient_explicit_evidence','real_or_unresolved','source-backed context remains insufficient'
def main():
 q=json.loads(QUEUE.read_text());
 if q['revision']!=135 or q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status']!='WAITING_APPROVAL' or any(x.get('lease') for x in q['tasks'].values()):raise RuntimeError('Queue drift')
 if sha(SOURCE)!=EXPECTED_SOURCE or sha(ZIP)!=EXPECTED_ZIP or OUTDIR.exists():raise RuntimeError('frozen input drift')
 src=json.loads(SOURCE.read_text());frozen=[x for x in src['records'] if x['allowed_classification']=='real_or_unresolved']
 if len(frozen)!=21:raise RuntimeError('exact21 count drift')
 identities=[{'record_id_sha256':x['record_id_sha256'],'member_sha256':x['member_sha256'],'pattern_class':x['pattern_class'],'context_sha256':x['context_sha256']} for x in frozen];set_digest=shab(canon(identities));records=[]
 with zipfile.ZipFile(ZIP) as z:
  prior=json.loads((ROOT/'CURRENT-ZIP-SECRET-CLASSIFICATION-EXACT59.json').read_text());member_map={shab(r['member_path'].encode()):r['member_path'] for r in prior['records']}
  for item in frozen:
   name=member_map[item['member_path_sha256']];data=z.read(name)
   if shab(data)!=item['member_sha256'] or not name.startswith(PREFIX):raise RuntimeError('member drift')
   source=PROJECT/name[len(PREFIX):];source_exists=source.is_file() and not source.is_symlink();source_sha=sha(source) if source_exists else None;parity=source_exists and source_sha==shab(data);text=data.decode('utf-8');kind,value,m=locate(text,item['pattern_class'],item['context_sha256']);eb,fb,sc,fc,reason=classify(name,text,kind,value,m,parity)
   records.append({'record_id_sha256':item['record_id_sha256'],'member_sha256':item['member_sha256'],'canonical_source_sha256':source_sha,'source_byte_parity':parity,'original_class':'real_or_unresolved','entropy_bucket':eb,'format_bucket':fb,'source_context_class':sc,'final_classification':fc,'redacted_reason':reason,'context_sha256':item['context_sha256']})
 unresolved=sum(r['final_classification'] in {'real_or_unresolved','real_credential'} for r in records)
 artifact={'schema_version':'paishu-rule-governor/exact21-private-security-review-v1','status':'SAFE' if unresolved==0 else 'BLOCKED','source_review_sha256':EXPECTED_SOURCE,'build_candidate_receipt_sha256':sha(BUILD),'record_count':21,'record_set_digest':set_digest,'resolved_count':21-unresolved,'unresolved_count':unresolved,'raw_values_emitted':False,'records':records}
 os.mkdir(OUTDIR,0o700);fd=os.open(OUT,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:os.fchmod(fd,0o600);os.write(fd,canon(artifact));os.fsync(fd)
 finally:os.close(fd)
 print(json.dumps({'ok':unresolved==0,'status':artifact['status'],'record_count':21,'record_set_digest':set_digest,'resolved_count':21-unresolved,'unresolved_count':unresolved,'artifact_sha256':sha(OUT)},sort_keys=True));return 0 if unresolved==0 else 2
if __name__=='__main__':raise SystemExit(main())
