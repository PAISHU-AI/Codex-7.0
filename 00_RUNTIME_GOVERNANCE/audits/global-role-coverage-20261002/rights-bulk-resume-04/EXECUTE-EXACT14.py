"""Exact native fixed14 executor and stream recorder; Root approval required."""
import runpy,json,sys,os
from pathlib import Path
R=Path(__file__).resolve().parent;d=runpy.run_path(str(R/'FRESH-NATIVE-DRIVER.py'));e=d['engine'];q=d['queue']();tid='REMEDIATE-REFRESH-MANIFESTS';rev=q['revision'];assert q['tasks'][tid]['status']=='READY'
a=Path(sys.argv[1]).resolve();assert e.sha256_path(a)==sys.argv[2],'Root approval SHA drift'
# Native helper separately validates the exact plan/auth deployed by Root.
outer=e.handler_argv(q,tid,d['QUEUE']);e.preflight_handler_argv(q,tid,outer,d['QUEUE']);native=e.subprocess.run;captured=[]
def record(*args,**kwargs):
    result=native(*args,**kwargs)
    argv=args[0] if args else kwargs.get('args')
    if argv==outer:
        assert isinstance(result.stdout,bytes) and isinstance(result.stderr,bytes)
        (R/f'EXACT14-{rev}.stdout.txt').write_bytes(result.stdout);(R/f'EXACT14-{rev}.stderr.txt').write_bytes(result.stderr);captured.append({'argv':argv,'exit_code':result.returncode,'stdout_sha256':e.sha256_bytes(result.stdout),'stderr_sha256':e.sha256_bytes(result.stderr),'stdout_bytes':len(result.stdout),'stderr_bytes':len(result.stderr)})
    return result
e.subprocess.run=record
out=e.execute_task(d['QUEUE'],tid,rev);assert len(captured)==1
receipt={'queue_revision_before':rev,'queue_revision_after':out['revision'],'task_id':tid,'native_status':out['tasks'][tid]['status'],'command_evidence':out['tasks'][tid]['command_evidence'],'capture':captured[0],'root_approval_path':str(a),'root_approval_sha256':sys.argv[2],'Source_code_writes':0,'Live_writes':0,'Host_memory_writes':0,'Current_writes':0}
p=R/f'EXACT14-{rev}-ACTUAL-RECEIPT.json';p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');os.chmod(p,0o600);print(json.dumps({'receipt':str(p),'receipt_sha256':e.sha256_path(p),'revision':out['revision'],'status':receipt['native_status']}))
