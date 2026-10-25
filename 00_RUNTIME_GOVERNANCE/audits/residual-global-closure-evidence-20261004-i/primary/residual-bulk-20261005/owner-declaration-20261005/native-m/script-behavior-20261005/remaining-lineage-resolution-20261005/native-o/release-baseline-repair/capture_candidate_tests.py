import subprocess,sys,os,json,hashlib,time
from pathlib import Path
D=Path(__file__).parent
paths=[D/'CANDIDATE43.stdout',D/'CANDIDATE43.stderr',D/'CANDIDATE43-COMMAND-RECEIPT.json']
assert all(not p.exists() for p in paths)
argv=['/opt/homebrew/bin/python3','-I','-B',str(D/'execute_candidate_tests.py')]
env={k:os.environ[k] for k in ['PATH','LANG','LC_ALL','HOME','CODEX_HOME','TMPDIR'] if k in os.environ}
started=time.monotonic();r=subprocess.run(argv,env=env,cwd='/private/tmp',stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
paths[0].write_bytes(r.stdout);paths[1].write_bytes(r.stderr)
paths[2].write_text(json.dumps({'argv':argv,'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-started,'stdout_sha256':hashlib.sha256(r.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(r.stderr).hexdigest(),'candidate_parser_sha256':hashlib.sha256((D/'skill_ownership_declarations.py').read_bytes()).hexdigest(),'candidate_test_sha256':hashlib.sha256((D/'test_skill_ownership_declarations.py').read_bytes()).hexdigest(),'Source_Live_Current_Queue_Memory_write':False,'fixture_scope':'existing synthetic tempfile fixtures with per-test teardown; no HOME/CODEX_HOME redirection'},indent=2)+'\n')
sys.stdout.buffer.write(r.stdout);sys.stderr.buffer.write(r.stderr);raise SystemExit(r.returncode)
