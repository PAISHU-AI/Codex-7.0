import importlib.util,json,os,tempfile,unittest
from pathlib import Path
from unittest import mock
SCRIPT=Path(__file__).with_name("exact_manifest_transaction.py")
if not SCRIPT.is_file():SCRIPT=Path(__file__).resolve().parents[1]/"scripts/exact_manifest_transaction.py"
spec=importlib.util.spec_from_file_location("tx",SCRIPT);tx=importlib.util.module_from_spec(spec);spec.loader.exec_module(tx)
class Tests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();(self.root/"AGENTS.md").write_text("x");self.targets=[]
  for rel in sorted(tx.EXPECTED):
   p=self.root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text("old:"+rel);p.chmod(0o644);self.targets.append({"relative_path":rel,"pre_sha256":tx.fsha(p),"pre_mode":0o644})
  self.gen=self.root/"generator.py";self.gen.write_text("from pathlib import Path\nOUT=Path('.')\ndef main():\n"+"\n".join([f" p=OUT/{rel.removeprefix('00_RUNTIME_GOVERNANCE/')!r};p.parent.mkdir(parents=True,exist_ok=True);p.write_text({('{}' if rel.endswith('.json') else 'new:'+rel)!r})" for rel in sorted(tx.EXPECTED)]))
  self.qb={"queue_id":"queue-test","queue_path":str(self.root/"queue.json"),"binding_revision":7,"queue_sha256":"1"*64,"catalog_sha256":"2"*64,"engine_sha256":"3"*64,"audit_id":"audit-test","artifact_set_sha256":"4"*64,"task_id":"REMEDIATE-REFRESH-MANIFESTS","target_set_digest":"5"*64}
 def tearDown(self):self.t.cleanup()
 def plan(self):return tx.make_plan(self.root,self.gen,self.targets,tx.fsha(self.gen),self.qb)
 def files(self,p):
  pf=self.root/"plan.json";pf.write_text(json.dumps(p));a=self.root/"auth.json";a.write_text(json.dumps({"schema_version":tx.AUTH,"approved":True,"plan_id":p["plan_id"],"plan_sha256":tx.fsha(pf),"queue_binding":p["queue_binding"],"target_realpaths":[str(self.root/x["relative_path"]) for x in p["targets"]]}));a.chmod(0o600);return pf,a
 def test_plan_preview_ready(self):self.assertEqual(tx.validate_plan(self.plan()),"ready")
 def test_apply_exact14(self):
  p=self.plan();pf,a=self.files(p);r=tx.apply(pf,a);self.assertEqual(len(r["targets"]),14);self.assertFalse(r["legacy_deleted"])
 def test_prehash_drift(self):p=self.plan();(self.root/p["targets"][0]["relative_path"]).write_text("drift");self.assertEqual(tx.validate_plan(p),"drifted")
 def test_legacy_path_fail_closed(self):p=self.plan();(self.root/tx.LEGACY).mkdir(parents=True);self.assertEqual(tx.validate_plan(p),"drifted")
 def test_generator_hash_drift(self):p=self.plan();self.gen.write_text(self.gen.read_text()+"\n#drift");self.assertEqual(tx.validate_plan(p),"drifted")
 def test_generator_outside_project_rejected(self):
  outside=Path(self.t.name).parent/(self.root.name+"-outside-generator.py");outside.write_text(self.gen.read_text())
  try:self.assertRaises(tx.TxError,tx.make_plan,self.root,outside,self.targets,tx.fsha(outside),self.qb)
  finally:outside.unlink()
 def test_generator_symlink_rejected(self):
  real=self.root/"real-generator.py";real.write_text(self.gen.read_text());link=self.root/"linked-generator.py";link.symlink_to(real)
  self.assertRaises(tx.TxError,tx.make_plan,self.root,link,self.targets,tx.fsha(real),self.qb)
 def test_target_symlink_rejected(self):
  p=self.root/self.targets[0]["relative_path"];p.unlink();p.symlink_to(self.root/"AGENTS.md");self.assertRaises(tx.TxError,self.plan)
 def test_unexpected_output_rejected(self):
  self.gen.write_text(self.gen.read_text()+"\n p=OUT/'extra.txt';p.write_text('x')\n");p=self.plan();pf,a=self.files(p);self.assertRaises(tx.TxError,tx.apply,pf,a)
 def test_replace_failure_restores_preimages(self):
  p=self.plan();pf,a=self.files(p);before={x["relative_path"]:(self.root/x["relative_path"]).read_bytes() for x in p["targets"]};original=tx._replace;count={"n":0}
  def flaky(dst,data,mode):
   count["n"]+=1
   if count["n"]==4:raise OSError("injected")
   return original(dst,data,mode)
  with mock.patch.object(tx,"_replace",flaky):self.assertRaises(OSError,tx.apply,pf,a)
  self.assertTrue(all((self.root/r).read_bytes()==b for r,b in before.items()))
 def test_post_replace_failure_restores_preimages(self):
  p=self.plan();pf,a=self.files(p);before={x["relative_path"]:(self.root/x["relative_path"]).read_bytes() for x in p["targets"]};original=tx._replace;count={"n":0}
  def flaky(dst,data,mode):
   count["n"]+=1;result=original(dst,data,mode)
   if count["n"]==4:raise OSError("injected after publish")
   return result
  with mock.patch.object(tx,"_replace",flaky):self.assertRaises(OSError,tx.apply,pf,a)
  self.assertTrue(all((self.root/r).read_bytes()==b for r,b in before.items()))
 def test_parent_drift_rejected(self):
  p=self.root/self.targets[0]["relative_path"];p.unlink();p.parent.rename(p.parent.with_name(p.parent.name+"-moved"));self.assertRaises(tx.TxError,self.plan)
if __name__=="__main__":unittest.main()
