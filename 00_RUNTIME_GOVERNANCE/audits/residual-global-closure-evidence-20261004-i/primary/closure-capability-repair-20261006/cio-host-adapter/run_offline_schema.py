from pathlib import Path
import os,json,hashlib,subprocess,time,shutil
N=Path(__file__).resolve().parent
P=N/'OFFLINE-SCHEMA-PROBE-PLAN.json'
assert hashlib.sha256(P.read_bytes()).hexdigest()=='22fd393fc47d6226d48e1df3d194563cb38f7fbe85a1f07e9c16d2403b399c07'
v=json.loads(P.read_bytes());binary=Path(v['binary']);assert hashlib.sha256(binary.read_bytes()).hexdigest()==v['binary_sha256']
root=Path(v['fixture_root']);assert not os.path.lexists(root)
root.mkdir(mode=0o700);st=root.lstat();result={'argv':v['argv'],'plan_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'binary_sha256':v['binary_sha256'],'fixture_path':str(root),'official_fixed_commit':v['official_fixed_commit']['sha']}
try:
 start=time.monotonic();r=subprocess.run(v['argv'],cwd=N,stdout=subprocess.PIPE,stderr=subprocess.PIPE,stdin=subprocess.DEVNULL,timeout=120,check=False)
 (N/'schema-command.stdout').write_bytes(r.stdout);(N/'schema-command.stderr').write_bytes(r.stderr)
 result.update(exit_code=r.returncode,elapsed_seconds=time.monotonic()-start,stdout_sha256=hashlib.sha256(r.stdout).hexdigest(),stderr_sha256=hashlib.sha256(r.stderr).hexdigest())
 inventory=[];selected=[]
 if r.returncode==0:
  for p in sorted((root/'output').rglob('*.json')):
   assert not p.is_symlink() and p.is_file();raw=p.read_bytes();assert len(raw)<=25000000
   relative=p.relative_to(root/'output').as_posix();inventory.append({'path':relative,'sha256':hashlib.sha256(raw).hexdigest(),'size':len(raw)})
   if any(term in p.name.lower() for term in ('memory','externalagent','import','account','userverification')):
    j=json.loads(raw);out=N/('PUBLIC-SCHEMA-'+relative.replace('/','_'));assert not out.exists();out.write_bytes(raw);selected.append({'path':relative,'sha256':hashlib.sha256(raw).hexdigest(),'size':len(raw)})
  result['public_schema_inventory']=inventory;result['selected_public_schemas']=selected
finally:
 now=root.lstat();assert (now.st_dev,now.st_ino)==(st.st_dev,st.st_ino);shutil.rmtree(root)
 result['fixture_absent_after']=not os.path.lexists(root)
 (N/'OFFLINE-SCHEMA-ACTUAL-RECEIPT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'exit_code':result.get('exit_code'),'schema_count':len(result.get('public_schema_inventory',[])),'selected_count':len(result.get('selected_public_schemas',[])),'fixture_absent':result['fixture_absent_after']}))
