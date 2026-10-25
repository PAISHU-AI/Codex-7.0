"""Exact named ZIP members; real relocated consumer/entry, no mocks or full CRC."""
import argparse,hashlib,json,os,stat,subprocess,sys,time,zipfile,shutil
from pathlib import Path,PurePosixPath
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');N=Path(__file__).resolve().parent;O=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--authorization',type=Path,required=True);ap.add_argument('--authorization-sha256',required=True);a=ap.parse_args();pp=N/'NEW-CURRENT-CONSUMER30-EXACT-PLAN.json';assert sha(pp)=='0677c17dbc048e13446fb8bc9f20259e31078a28e43d98c028abc437a905c210';plan=json.loads(pp.read_bytes());assert a.authorization.parent==O and a.authorization.resolve()==a.authorization and not a.authorization.is_symlink() and stat.S_IMODE(a.authorization.stat().st_mode)==0o600 and sha(a.authorization)==a.authorization_sha256;auth=json.loads(a.authorization.read_bytes());assert auth['schema']=='paishu/root-packaged-consumer30-exact-a2-v1' and auth['approved'] is True and auth['plan_sha256']==sha(pp) and auth['caller_sha256']==sha(Path(__file__)) and auth['Source_Live_Current_Queue_HostMemory_DB_authorized'] is False
archive=Path(plan['archive_path']);assert sha(archive)==plan['archive_sha256'];fixture=Path(plan['fixture_path']);out=Path(plan['output_dir']);assert fixture.parent==Path('/private/tmp') and not fixture.exists() and not fixture.is_symlink() and not out.exists();out.mkdir();fixture.mkdir(mode=0o700);fs=fixture.lstat();identity=(fs.st_dev,fs.st_ino);members=[];cases=[];failure=None
try:
 with zipfile.ZipFile(archive) as z:
  for row in plan['rows']:
   rel=PurePosixPath(row['relative_path']);assert not rel.is_absolute() and '..' not in rel.parts
   i=z.getinfo(row['member_name']);assert (i.file_size,i.CRC,i.compress_size,i.external_attr)==(row['size'],row['CRC'],row['compressed_size'],row['external_attr']) and not stat.S_ISLNK(i.external_attr>>16)
   data=z.read(i);f=fixture/row['relative_path'];f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data);f.chmod(0o644);members.append({'member':i.filename,'sha256':hashlib.sha256(data).hexdigest(),'size':len(data)})
 def run(label,argv,expected):
  started=time.time();r=subprocess.run(argv,cwd=fixture,stdin=subprocess.DEVNULL,capture_output=True,timeout=30)
  for key,data in [('stdout',r.stdout),('stderr',r.stderr)]:
   f=out/(label+'.'+key);f.write_bytes(data);f.chmod(0o600)
  row={'case':label,'argv':argv,'expected_exit':expected,'actual_exit':r.returncode,'elapsed_seconds':time.time()-started,'stdout_path':str(out/(label+'.stdout')),'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_path':str(out/(label+'.stderr')),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest()};cases.append(row);assert r.returncode==expected;return r
 code="import sys,json;from pathlib import Path;sys.path.insert(0,"+repr(str(fixture/'scripts'))+");import skill_material_ownership_supplement as m;result=m.verify_natural_current(Path("+repr(str(fixture)) +"));assert result['self_contained'] and len(result['members'])==2 and result['whole_package_rights_closed'] is False and result['redistribution_grant_created'] is False;print(json.dumps(result,sort_keys=True))"
 run('natural-positive',['/opt/homebrew/bin/python3','-I','-S','-B','-c',code],0)
 sdk=fixture/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
 run('SDK-entry-help',['/opt/homebrew/bin/python3','-I','-S','-B',str(sdk),'--help'],0)
 database=fixture/'portable-runtime/.codex/skills/26-database-pro/references/database-production-checklist.md';before=sha(database);database.write_bytes(database.read_bytes()+b'\n')
 negative="import sys,json;from pathlib import Path;sys.path.insert(0,"+repr(str(fixture/'scripts'))+");import skill_material_ownership_supplement as m\ntry:m.verify_natural_current(Path("+repr(str(fixture))+"))\nexcept Exception as e:\n print(json.dumps({'rejected':True,'error_class':type(e).__name__,'error_code':str(e)}));raise SystemExit(2)\nraise SystemExit(99)"
 r=run('database-damage-negative',['/opt/homebrew/bin/python3','-I','-S','-B','-c',negative],2);parsed=json.loads(r.stdout);assert parsed['rejected'] is True and 'material' in parsed['error_code'];assert sha(archive)==plan['archive_sha256']
except BaseException as e:
 failure={'class':type(e).__name__,'detail':str(e)[:512]}
finally:
 s=fixture.lstat();assert stat.S_ISDIR(s.st_mode) and (s.st_dev,s.st_ino)==identity
 shutil.rmtree(fixture)
result={'schema':'paishu/current-consumer30-actual-receipt-v1','ok':failure is None,'archive_sha256':plan['archive_sha256'],'members':members,'cases':cases,'failure':failure,'fixture_absent':not fixture.exists(),'full_CRC':False,'named_member_CRC_implicit':True,'Source_Live_Current_Queue_HostMemory_DB_writes':0};f=out/'ACTUAL.json';f.write_text(json.dumps(result,indent=2)+'\n');f.chmod(0o600);print(json.dumps(result));raise SystemExit(0 if failure is None else 1)
