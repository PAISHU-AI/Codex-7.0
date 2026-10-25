"""Two real calls of exactly the frozen packaged v2 parser in own synthetic tmp."""
from pathlib import Path
import sys,json,hashlib,zipfile,tempfile,importlib.util,stat,traceback
D=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan_path=D/'PACKAGED-V2-EXACT-INTERFACE-PLAN.json'
assert H(plan_path)=='0b78a4e9bb7fb28a603521d7f46e196d223a01a15183428e93f3f4b8a93964fd'
plan=json.loads(plan_path.read_text());zpath=Path(plan['zip_path']);assert H(zpath)==plan['zip_sha256']
out=Path(plan['owned_output']);assert not out.exists();out.mkdir()
phase={'read_only':False}
def audit(event,args):
 if event.startswith(('socket.connect','socket.bind')):raise RuntimeError('network_forbidden')
 if phase['read_only'] and event=='open':
  mode=args[1];flags=args[2]
  if (isinstance(mode,str) and any(x in mode for x in 'wax+')) or (isinstance(flags,int) and flags & 0x3):raise RuntimeError('write_in_loader_call')
sys.addaudithook(audit);sys.dont_write_bytecode=True
receipt={'zip_sha256':H(zpath),'member_count':234,'cases':{},'runtime_asset_writes':0,'provider_calls':0,'HOME_CODEX_HOME_repurpose':False,'global_rights_grant':False}
fixture=None
try:
 with tempfile.TemporaryDirectory(prefix=plan['fixture_prefix'],dir=plan['fixture_parent'])as tmp:
  fixture=Path(tmp).resolve();receipt['fixture_root']=str(fixture)
  with zipfile.ZipFile(zpath)as z:
   for row in plan['members']:
    rel=Path(row['relative_path']);assert not rel.is_absolute() and '..' not in rel.parts
    i=z.getinfo(row['member']);assert not i.is_dir() and not stat.S_ISLNK(i.external_attr>>16)
    data=z.read(row['member']);assert hashlib.sha256(data).hexdigest()==row['sha256'] and len(data)==row['bytes']
    p=fixture/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);p.chmod(row['mode'])
  def inventory():return {str(p.relative_to(fixture)):{'sha256':H(p),'mode':stat.S_IMODE(p.stat().st_mode)}for p in fixture.rglob('*')if p.is_file()}
  scripts=fixture/'scripts';sys.path.insert(0,str(scripts));p=scripts/'skill_ownership_declarations.py';s=importlib.util.spec_from_file_location('packaged_v2_ownership_probe',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
  packet_path=fixture/'00_RUNTIME_GOVERNANCE/manifests/skill-ownership-declarations.json';packet=json.loads(packet_path.read_text());assert packet['schema_version']=='paishu/skill-ownership-declarations-v2'
  before=inventory();phase['read_only']=True
  try:actual=m.load_ownership(fixture,packet_path)
  finally:phase['read_only']=False
  expected={r['name']:{k:r[k]for k in m.OWNERSHIP_FIELDS if k in r}|{'ownership_scope':r['ownership_evidence']['scope']}for r in packet['ownership_reviews']}
  assert actual==expected and len(actual)==227 and before==inventory()
  receipt['cases']['positive']={'status':'passed','records':227,'exact_all_ownership_fields_equal':True,'fixture_unchanged_during_call':True,'result_sha256':hashlib.sha256(m.source.packed(actual)).hexdigest(),'historical_baseline_review_sha256':packet['baseline_review_sha256'],'historical_baseline_records_sha256':packet['baseline_records_sha256']}
  lic=fixture/'portable-runtime/.codex/skills/doubt-driven-development/LICENSE';lic.write_bytes(lic.read_bytes()+b'X');before=inventory();code=None;phase['read_only']=True
  try:m.load_ownership(fixture,packet_path)
  except ValueError as e:code=str(e)
  finally:phase['read_only']=False
  assert code=='rights_ownership_successor_license_bytes' and before==inventory()
  receipt['cases']['negative']={'status':'passed','error_code':code,'fixture_unchanged_during_call':True,'fixture_license_corruption_setup_only':True}
 receipt['fixture_absent_after_finally']=not fixture.exists();assert receipt['fixture_absent_after_finally'];receipt['status']='passed'
except BaseException as e:
 receipt.update(status='failed',error_type=type(e).__name__,error_code=str(e),fixture_absent_after_finally=fixture is None or not fixture.exists());(out/'ACTUAL-RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');raise
(out/'ACTUAL-RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
