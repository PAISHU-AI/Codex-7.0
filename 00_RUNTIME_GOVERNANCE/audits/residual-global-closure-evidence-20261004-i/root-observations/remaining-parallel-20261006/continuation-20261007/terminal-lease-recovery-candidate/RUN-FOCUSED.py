from pathlib import Path
import sys,json,hashlib,datetime,subprocess
C=Path(__file__).resolve().parent;A=C/'stage/portable-runtime/.codex/agents/paishu-ceo-agent'
label=sys.argv[1];names=sys.argv[2:];assert label.replace('-','').isalnum() and names
h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
plan=json.loads((C/'FREEZE-PLAN.json').read_bytes());refs=[{'candidate_path':x['source'],'sha256':h(x['source'])} for x in plan['targets']]
argv=[sys.executable,'-B','-m','unittest',*names,'-v'];start=datetime.datetime.now(datetime.timezone.utc).isoformat();out=C/(label+'.stdout');err=C/(label+'.stderr')
with out.open('wb') as o,err.open('wb') as e:res=subprocess.run(argv,cwd=A/'tests',stdout=o,stderr=e)
v={'schema':'paishu/lease-repair-focused-actual-v1','argv':argv,'exit_code':res.returncode,'started_at':start,'finished_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'tested_source_hashes':refs,'tested_sources_stable':all(h(x['candidate_path'])==x['sha256'] for x in refs),'stdout_path':str(out),'stdout_sha256':h(out),'stderr_path':str(err),'stderr_sha256':h(err),'formal_writes':False}
f=C/(label+'-ACTUAL-RECEIPT.json');f.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print('exit',res.returncode,'sha',h(f));print(err.read_text());raise SystemExit(res.returncode)
