from pathlib import Path
import tempfile,zipfile,stat,subprocess,json,shutil
root=Path.cwd();out=root/'00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/package-runtime-verification';archive=root/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
with tempfile.TemporaryDirectory(prefix='paishu-current-scope-probe-') as t:
 dest=Path(t).resolve()
 with zipfile.ZipFile(archive) as z:
  for item in z.infolist():
   p=Path(item.filename)
   if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='PAISHU-Codex-Current' or stat.S_ISLNK(item.external_attr>>16):raise ValueError('unsafe_package')
  z.extractall(dest)
 project=dest/'PAISHU-Codex-Current'
 shutil.copy2(out/'candidate/scripts/validate_paishu_ceo_agent.py',project/'scripts/validate_paishu_ceo_agent.py')
 pre=subprocess.run(['python3','-B',str(project/'scripts/validate_paishu_ceo_agent.py'),'--package-runtime-preflight'],cwd=project,capture_output=True,text=True,timeout=30)
 result={'preflight_exit':pre.returncode,'preflight':json.loads(pre.stdout),'source_modified':False,'package_copy_only':True,'developer_regressions_requested':False}
 if pre.returncode==0:
  run=subprocess.run(['python3','-B',str(project/'scripts/validate_paishu_ceo_agent.py'),'--package-runtime','--portable-only'],cwd=project,capture_output=True,text=True,timeout=180)
  (out/'actual-package-runtime-stderr.txt').write_text(run.stderr)
  result['runtime_exit']=run.returncode;result['runtime']=json.loads(run.stdout)
 (out/'ACTUAL-CURRENT-PACKAGE-PROBE.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'preflight_exit':result['preflight_exit'],'runtime_exit':result.get('runtime_exit'),'errors':result.get('runtime',result['preflight']).get('errors'),'runtime_public_tests':result.get('runtime',{}).get('runtime_public_test_count')}))
