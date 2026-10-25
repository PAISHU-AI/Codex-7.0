import importlib.util,json,os,stat,tempfile,unittest
from pathlib import Path
from unittest import mock

SCRIPT=Path(__file__).resolve().parents[1]/"scripts/promote_portable_skill_tree.py"
spec=importlib.util.spec_from_file_location("handler",SCRIPT); h=importlib.util.module_from_spec(spec); spec.loader.exec_module(h)

class TreePromotionTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(); self.root=Path(self.t.name); self.c=self.root/"candidate"; self.c.mkdir(); (self.c/"agents").mkdir(); (self.c/"references").mkdir()
  for rel in sorted(h.FILES):
   p=self.c/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text("content:"+rel); p.chmod(0o644)
  self.rows=h.inventory(self.c); self.manifest=self.root/"manifest.json"; self.manifest.write_text(json.dumps({"rights_scope":"personal-only","mutation_authority":False,"tree_digest":h.tree_digest(self.rows),"files":self.rows}))
  self.target=self.root/"target"
 def tearDown(self): self.t.cleanup()
 def plan(self): return h.build_plan(self.c,self.target,self.manifest)
 def plan_file(self):
  p=self.plan(); f=self.root/"plan.json"; f.write_text(json.dumps(p)); return p,f
 def auth(self,p,pf):
  a=self.root/"auth.json"; a.write_text(json.dumps({"schema_version":h.AUTH_SCHEMA,"approved":True,"plan_id":p["plan_id"],"plan_sha256":h.fsha(pf),"target_root":str(self.target),"rights_scope":"personal-only"})); a.chmod(0o600); return a
 def test_P01_plan_ready(self): self.assertEqual(h.validate_plan(self.plan()),"ready")
 def test_P02_apply_parity(self):
  p,pf=self.plan_file(); a=self.auth(p,pf)
  with mock.patch.object(h,"_publish",lambda s,d:os.rename(s,d)): r=h.apply(pf,a)
  self.assertEqual(r["file_count"],8); self.assertEqual(h.tree_digest(h.inventory(self.target)),p["candidate_tree_digest"])
 def test_P03_plan_deterministic(self): self.assertEqual(self.plan()["plan_digest"],self.plan()["plan_digest"])
 def test_N01_existing_directory(self): self.target.mkdir(); self.assertRaises(h.PromotionError,self.plan)
 def test_N02_target_symlink(self): self.target.symlink_to(self.c,target_is_directory=True); self.assertRaises(h.PromotionError,self.plan)
 def test_N03_extra_file(self): (self.c/"extra.txt").write_text("x"); self.assertRaises(h.PromotionError,h.inventory,self.c)
 def test_N04_missing_file(self): (self.c/"SKILL.md").unlink(); self.assertRaises(h.PromotionError,h.inventory,self.c)
 def test_N05_source_symlink(self): (self.c/"SKILL.md").unlink(); (self.c/"SKILL.md").symlink_to(self.c/"MANIFEST.md"); self.assertRaises(h.PromotionError,h.inventory,self.c)
 def test_N06_manifest_hash_drift(self):
  m=json.loads(self.manifest.read_text()); m["files"][0]["sha256"]="0"*64; self.manifest.write_text(json.dumps(m)); self.assertRaises(h.PromotionError,self.plan)
 def test_A01_traversal_member(self): self.assertRaises(h.PromotionError,h._rel,"../x")
 def test_A02_publish_race(self):
  p,pf=self.plan_file(); a=self.auth(p,pf)
  def race(s,d): d.mkdir(); raise FileExistsError()
  with mock.patch.object(h,"_publish",race): self.assertRaises(OSError,h.apply,pf,a)
  self.assertTrue(self.target.exists())
 def test_A03_staging_extra_rejected(self):
  p,pf=self.plan_file(); a=self.auth(p,pf); original=h.inventory
  calls={"n":0}
  def inv(root):
   calls["n"]+=1
   if root.name.startswith(".tree-promotion-") and calls["n"]>1: (root/"extra").write_text("x")
   return original(root)
  with mock.patch.object(h,"inventory",inv): self.assertRaises(h.PromotionError,h.apply,pf,a)
  self.assertFalse(self.target.exists())
 def test_A04_publish_failure_cleans_stage_only(self):
  p,pf=self.plan_file(); a=self.auth(p,pf)
  with mock.patch.object(h,"_publish",side_effect=OSError("fail")): self.assertRaises(OSError,h.apply,pf,a)
  self.assertFalse(self.target.exists()); self.assertFalse(any(x.name.startswith(".tree-promotion-") for x in self.root.iterdir()))
 def test_A05_rights_boundary(self):
  m=json.loads(self.manifest.read_text()); m["rights_scope"]="public"; self.manifest.write_text(json.dumps(m)); self.assertRaises(h.PromotionError,self.plan)
 def test_H01_parent_symlink(self):
  real=self.root/"real"; real.mkdir(); link=self.root/"link"; link.symlink_to(real,target_is_directory=True); self.assertRaises(h.PromotionError,h.build_plan,self.c,link/"target",self.manifest)
 def test_H02_post_publish_mismatch_hard_failure(self):
  p,pf=self.plan_file(); a=self.auth(p,pf); original=h.inventory
  def publish(s,d): os.rename(s,d); (d/"SKILL.md").write_text("tampered")
  with mock.patch.object(h,"_publish",publish): self.assertRaises(h.PromotionError,h.apply,pf,a)
  self.assertTrue(self.target.exists())

if __name__=="__main__": unittest.main()
