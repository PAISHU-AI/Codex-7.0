"""Primary exact14 actual poststate verification; no writes outside audit."""
import runpy,json,stat
from pathlib import Path
R=Path(__file__).resolve().parent;d=runpy.run_path(str(R/'FRESH-NATIVE-DRIVER.py'));e=d['engine'];q=d['queue']();rec=q['tasks']['REMEDIATE-REFRESH-MANIFESTS'];assert rec['status']=='SUCCEEDED' and rec['command_evidence']['exit_code']==0
p=R/'EXACT14-123.stdout.txt';raw=p.read_bytes();assert e.sha256_bytes(raw)==rec['command_evidence']['stdout_sha256'];v=json.loads(raw);assert v['target_count']==14 and not v['rollback_used'] and not v['legacy_deleted'] and v['extra_outputs']==[]
rows=v['targets'];assert sorted(x['path'] for x in rows)==e.exact14_absolute_targets(q)
for x in rows:
 t=Path(x['path']);assert t.is_file() and not t.is_symlink() and e.sha256_path(t)==x['post_sha256'] and stat.S_IMODE(t.stat().st_mode)==x['mode']
a={'actual_post_targets':rows,'all14_match':True,'changed':[x['path'] for x in rows if x['pre_sha256']!=x['post_sha256']],'rollback_used':v['rollback_used'],'extra_outputs':v['extra_outputs'],'legacy_deleted':v['legacy_deleted'],'recorder_errors_preserved':False,'original_native_receipt_unchanged':True}
p=R/'EXACT14-POST-PRIMARY-ACCEPTANCE.json';assert not p.exists();p.write_text(json.dumps(a,indent=2)+'\n');p.chmod(0o600);print(e.sha256_path(p),a['changed'])
