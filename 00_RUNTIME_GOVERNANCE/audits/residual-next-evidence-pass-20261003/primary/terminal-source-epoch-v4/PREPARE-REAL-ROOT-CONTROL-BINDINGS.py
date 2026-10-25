import sys,importlib.util,json,copy,hashlib,traceback
from pathlib import Path
p=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');o=p/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/terminal-source-epoch-v4';sys.path.insert(0,str(o));sys.path.insert(0,str(p/'scripts'))
s=importlib.util.spec_from_file_location('terminal_f_candidate',o/'task_queue.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT={'project_root':str(p),'queue_id':'queue-b4338a1fc282c8e06cd840f1','envelope_relative_path':'00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/root-observations/ROOT-FINAL-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json','envelope_sha256':'373363309191368fe4a8272d94375fd811b73bb10c394beff57ae23c320c129d'}
m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT={'receipt_path':str(p/'00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/root-observations/ROOT-V5-199-HISTORICAL-CONTROL.json'),'receipt_sha256':'c528bf0f3669269fab878b27e575fc5776acf2ed691f5224c7da2b685a1ece89'}
qpath=p/'00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json';before=qpath.read_bytes();q=json.loads(before);bindings=m.supersede_authorization_bindings(q,qpath)
(o/'ACTUAL-STAGE-SUPERSEDE-BINDINGS.json').write_text(json.dumps(bindings,indent=2)+'\n')
print(json.dumps({'engine_sha256':bindings['engine_sha256'],'revision':bindings['binding_revision'],'queue_pre_sha256':bindings['queue_pre_sha256'],'preserved_successful_results':len(bindings['preserved_successful_result_hashes'])}))
