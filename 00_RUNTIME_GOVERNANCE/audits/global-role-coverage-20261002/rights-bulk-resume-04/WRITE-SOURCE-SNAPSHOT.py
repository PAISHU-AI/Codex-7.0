"""One approved Canonical snapshot write through the registered Node entry."""
import argparse,hashlib,json,os,stat,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE/'SOURCE-LIFECYCLE-EXACT-PLAN.json';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(P)=='44903c7aa4892746bd6faee3eb81170a80a1a0655cf9f70032df54d57d7d3953'
x=json.loads(P.read_text());source=Path(x['canonical_create']['path']);old=x['mandatory_snapshot_dependency']['source_pre'];snapshot=Path(old['path']);codex=source.parents[3];writer=codex/'skills/yonghu-preferences/scripts/audit-skill-lifecycle.mjs'
NODE=Path('/Users/hinchamtsang/.hermes/node/bin/node');NODE_SHA='5d9d3872911e2340a43b707962e68143de8a4e8d54628845c0c4f2de1fb7cd5c'
assert not writer.is_symlink() and H(writer)=='94cb3276f3a24531bb236d8fe859237db60acfe0cb803f546bbb5bcecac50830'
assert not NODE.is_symlink() and H(NODE)==NODE_SHA
assert H(snapshot)==old['sha256'] and stat.S_IMODE(snapshot.stat().st_mode)==old['mode']
argv=[str(NODE),str(writer),'--codex-home',str(codex),'--write-snapshot']
parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');parser.add_argument('--approval');parser.add_argument('--approval-sha256');parser.add_argument('--expected-caller-sha256');a=parser.parse_args()
ready=source.is_file() and H(source)==x['candidate']['sha256']
if not a.apply:print(json.dumps({'writes':0,'Source_doc_ready':ready,'argv':argv}));raise SystemExit(0)
assert ready and a.expected_caller_sha256==H(Path(__file__))
ap=Path(a.approval);assert not ap.is_symlink() and stat.S_IMODE(ap.stat().st_mode)==0o600 and H(ap)==a.approval_sha256
auth=json.loads(ap.read_text());assert auth['approved'] is True and auth['plan_sha256']==H(P) and auth['snapshot_caller_sha256']==a.expected_caller_sha256
assert auth['snapshot_source_target']==str(snapshot) and auth['snapshot_source_pre_sha256']==old['sha256']
before=json.loads(snapshot.read_text());env=dict(os.environ);env.pop('NODE_OPTIONS',None);env['CODEX_HOME']=str(codex)
result=subprocess.run(argv,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False)
for name,b in [('SOURCE-SNAPSHOT.stdout.txt',result.stdout),('SOURCE-SNAPSHOT.stderr.txt',result.stderr)]:
 p=HERE/name
 with p.open('xb') as f:f.write(b)
 p.chmod(0o600)
receipt={'argv':argv,'exit_code':result.returncode,'stdout_sha256':hashlib.sha256(result.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(result.stderr).hexdigest(),'post_sha256':H(snapshot),'Live_Current_Queue_HostMemory_writes':0}
p=HERE/'SOURCE-SNAPSHOT-ACTUAL-RESULT.json'
with p.open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
p.chmod(0o600)
assert result.returncode==0
actual=json.loads(result.stdout);after=json.loads(snapshot.read_text());assert actual['snapshotWritten'] is True and actual['suspiciousFindings']==[]
assert len(before['skills'])==len(after['skills'])==338
changed=[]
for a,b in zip(before['skills'],after['skills']):
 if a!=b:
  assert a['name']==b['name']=='web-design-guidelines'
  assert {k:v for k,v in a.items() if k!='hash'}=={k:v for k,v in b.items() if k!='hash'}
  changed.append(a['name'])
assert changed==['web-design-guidelines']
print(json.dumps(receipt))
