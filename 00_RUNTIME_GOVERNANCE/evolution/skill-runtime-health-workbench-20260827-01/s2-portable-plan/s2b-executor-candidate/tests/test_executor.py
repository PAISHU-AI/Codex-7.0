import hashlib,importlib.util,json,os,tempfile,unittest
from pathlib import Path
from unittest import mock
SCRIPT=Path(__file__).resolve().parents[1]/'candidate/s2b_executor.py';spec=importlib.util.spec_from_file_location('ex',SCRIPT);ex=importlib.util.module_from_spec(spec);spec.loader.exec_module(ex)
class Tests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.control=self.root/'control';self.control.mkdir();(self.root/'s2b-plan').mkdir();(self.root/'artifacts').mkdir();self.targets=[]
  for i in range(4):
   target=self.root/f'target{i}.txt';source=self.root/'artifacts'/f'source{i}.txt';target.write_text(f'old{i}');source.write_text(f'new{i}');self.targets.append({'slice':f'S2B-{i+1}','path':target.name,'pre_sha256':'sha256:'+hashlib.sha256(target.read_bytes()).hexdigest(),'post_sha256':'sha256:'+hashlib.sha256(source.read_bytes()).hexdigest(),'candidate_source':f'artifacts/{source.name}'})
  b=self.root/'s2b-plan/target-bindings.json';b.write_text(json.dumps({'schema_version':'paishu-skill-health/s2b-target-bindings-v1','targets':self.targets}));p=self.root/'s2b-plan/plan.json';p.write_text(json.dumps({'plan_digest':'sha256:'+hashlib.sha256(b'plan').hexdigest()}));ex.PROJECT_ROOT=self.root;ex.SOURCE_BASE=self.root;ex.CONTROL_ROOT=self.control;ex.BINDINGS_PATH=b;ex.S2B_PLAN_PATH=p;ex.BINDINGS_FILE_SHA=ex.fsha(b);ex.TARGET_DIGEST='sha256:'+ex.sha(ex.canon(self.targets));ex.S2B_PLAN_DIGEST=json.loads(p.read_text())['plan_digest']
 def tearDown(self):self.t.cleanup()
 def plan(self,s='S2B-1'):
  p=ex.make_plan(s);f=self.control/'plan.json';f.write_text(json.dumps(p));f.chmod(0o600);return p,f
 def auth(self,p,pf,mode=0o600):
  a=self.control/'auth.json';a.write_text(json.dumps({'schema_version':ex.AUTH_SCHEMA,'approved':True,'approval_is_identity_authentication':False,'platform_permission_verified':True,'plan_sha256':'sha256:'+ex.fsha(pf),'plan_digest':p['plan_digest'],'executor_sha256':p['executor_sha256'],'slice':p['slice'],'source':p['source'],'target':p['target'],'pre_sha256':p['pre_sha256'],'post_sha256':p['post_sha256']}));a.chmod(mode);return a
 def test_inspect_prepare(self):p,_=self.plan();self.assertEqual(ex.validate_plan(p)['slice'],'S2B-1')
 def test_apply_verify_idempotent(self):
  p,pf=self.plan();a=self.auth(p,pf);r=self.control/'receipt.json';self.assertEqual(ex.apply(pf,a,r)['state'],'APPLIED');self.assertTrue(ex.verify(pf,r)['ok']);self.assertTrue(ex.apply(pf,a,r)['ok'])
 def test_fault_compensates(self):
  p,pf=self.plan();a=self.auth(p,pf);r=self.control/'receipt.json'
  with mock.patch.object(ex,'_after_replace',side_effect=OSError('fault')),self.assertRaises(OSError):ex.apply(pf,a,r)
  self.assertEqual(json.loads(r.read_text())['state'],'COMPENSATED');self.assertEqual(Path(p['target']).read_text(),'old0')
 def test_recover_post(self):
  p,pf=self.plan();a=self.auth(p,pf);r=self.control/'receipt.json';ex.apply(pf,a,r);v=json.loads(r.read_text());v['state']='APPLYING';ex.replace_receipt(r,v);self.assertEqual(ex.recover(pf,a,r)['state'],'APPLIED')
 def test_bad_auth_mode_hash_fields(self):
  p,pf=self.plan();a=self.auth(p,pf,0o644);self.assertRaises(ex.Error,ex.apply,pf,a,self.control/'r.json');a.chmod(0o600);v=json.loads(a.read_text());v['plan_digest']='sha256:'+'0'*64;a.write_text(json.dumps(v));a.chmod(0o600);self.assertRaises(ex.Error,ex.apply,pf,a,self.control/'r2.json');v['extra']=1;a.write_text(json.dumps(v));self.assertRaises(ex.Error,ex.apply,pf,a,self.control/'r3.json')
 def test_nonallowlist_and_missing_extra_control(self):
  self.assertRaises(ex.Error,ex.make_plan,'OTHER');p,pf=self.plan();v=json.loads(pf.read_text());v['extra']=1;pf.write_text(json.dumps(v));self.assertRaises(ex.Error,ex.validate_plan,v)
 def test_prehash_and_source_drift(self):
  p,pf=self.plan();Path(p['target']).write_text('drift');self.assertRaises(ex.Error,ex.validate_plan,p);Path(p['target']).write_text('old0');Path(p['source']).write_text('drift');self.assertRaises(ex.Error,ex.validate_plan,p)
 def test_symlink_and_hardlink(self):
  p,pf=self.plan();t=Path(p['target']);real=t.with_name('real');t.rename(real);t.symlink_to(real);self.assertRaises(ex.Error,ex.validate_plan,p);t.unlink();os.link(real,t);self.assertRaises(ex.Error,ex.validate_plan,p)
 def test_target_race(self):
  p,pf=self.plan();a=self.auth(p,pf);r=self.control/'r.json';original=ex.open_regular;count={'n':0}
  def race(path,mode=os.O_RDONLY):
   out=original(path,mode);count['n']+=1
   if str(path)==p['target'] and count['n']>3:Path(path).write_text('third-party')
   return out
  with mock.patch.object(ex,'open_regular',side_effect=race),self.assertRaises(Exception):ex.apply(pf,a,r)
 def test_path_escape_and_no_arbitrary_api(self):
  outside=self.root/'outside.json';outside.write_text('{}');self.assertRaises(ex.Error,ex.control,outside);self.assertFalse(hasattr(ex,'exec'));self.assertFalse(hasattr(ex,'eval'))
if __name__=='__main__':unittest.main()
