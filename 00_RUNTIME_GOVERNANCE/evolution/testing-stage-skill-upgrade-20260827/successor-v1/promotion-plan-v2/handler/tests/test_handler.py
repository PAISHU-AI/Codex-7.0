import ast, importlib.util, json, os, shutil, sys, tempfile, unittest
from pathlib import Path

HANDLER_PATH=Path(__file__).resolve().parents[1]/"promotion_handler.py"
spec=importlib.util.spec_from_file_location("promotion_handler_tests",HANDLER_PATH); h=importlib.util.module_from_spec(spec); sys.modules[spec.name]=h; spec.loader.exec_module(h)
def write(path,text,mode=0o644): path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text,encoding="utf-8"); path.chmod(mode)

class Fixture:
 def __init__(self,base,gate_ok=True):
  self.project=base/"project"; self.project.mkdir(parents=True); self.root=self.project/"00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/promotion-plan-v2"; self.root.mkdir(parents=True)
  self.handler=self.root/"handler/promotion_handler.py"; write(self.handler,HANDLER_PATH.read_text(),0o755)
  self.validator=self.root/"implementation/validate_poststate.py"; write(self.validator,"raise SystemExit(0)\n" if gate_ok else "raise SystemExit(9)\n")
  self.targets=[]
  for index,target_rel in enumerate(h.TARGETS):
   target=self.project/target_rel; pre=self.root/"preimages"/target_rel; post=self.root/"postimages"/target_rel
   if index<2:
    write(target/"SKILL.md",f"old-{index}\n"); shutil.copytree(target,pre); write(post/"SKILL.md",f"new-{index}\n"); kind="tree"
    record={"kind":kind,"target":target_rel,"preimage":pre.relative_to(self.root).as_posix(),"postimage":post.relative_to(self.root).as_posix(),"pre_tree_sha256":h.tree_hash(pre),"pre_inventory":h.tree_inventory(pre),"pre_directories":h.directory_inventory(pre),"post_tree_sha256":h.tree_hash(post),"post_inventory":h.tree_inventory(post),"post_directories":h.directory_inventory(post)}
   else:
    write(target,'[{"folder":"a","description":"old"}]\n'); write(pre,target.read_text()); write(post,'[{"folder":"a","description":"new"}]\n'); kind="file"
    record={"kind":kind,"target":target_rel,"preimage":pre.relative_to(self.root).as_posix(),"postimage":post.relative_to(self.root).as_posix(),"pre_sha256":h.sha_file(pre),"pre_bytes":pre.stat().st_size,"pre_mode":"0o644","post_sha256":h.sha_file(post),"post_bytes":post.stat().st_size,"post_mode":"0o644"}
   self.targets.append(record)
  self.plan={"schema":"fixture/v2","plan_id":"fixture","status":"test","mutation_authority":False,"apply_performed":False,"logical_target_count":3,"targets":self.targets,"target_set_sha256":h.sha_bytes(h.canonical(self.targets)),"exclusions":list(h.EXCLUSIONS),"handler":{"path":"handler/promotion_handler.py","sha256":h.sha_file(self.handler),"mode":"0o755"},"postgate":{"argv":list(h.POSTGATE_ARGV),"sha256":h.sha_file(self.validator)}}
  self.pre_manifest=self.root/"preimages/preimages-manifest.json"; write(self.pre_manifest,json.dumps({"targets":self.targets})+"\n"); self.plan["preimages_manifest"]="preimages/preimages-manifest.json"; self.plan["preimages_manifest_sha256"]=h.sha_file(self.pre_manifest)
  self.post_manifest=self.root/"postimages/postimages-manifest.json"; write(self.post_manifest,json.dumps({"targets":self.targets})+"\n"); self.plan["postimages_manifest"]="postimages/postimages-manifest.json"; self.plan["postimages_manifest_sha256"]=h.sha_file(self.post_manifest)
  self.excluded=[]
  for index,rel in enumerate(h.EXCLUSIONS[:6]): path=self.project/rel; write(path,f"excluded-{index}\n"); self.excluded.append(path)
  self.plan["plan_sha256"]=h.sha_bytes(h.canonical(self.plan)); self.plan_path=self.root/"implementation/transaction-binding.candidate.json"; write(self.plan_path,json.dumps(self.plan)+"\n")
 def load(self): return h.load_plan(self.plan_path,self.handler)
 def snapshot(self):
  return [h.tree_hash(self.project/x) if i<2 else h.sha_file(self.project/x) for i,x in enumerate(h.TARGETS)]+[h.sha_file(x) for x in self.excluded]
 def auth(self,**changes):
  flag=h.confirmation_token(self.plan["plan_sha256"]); payload={"schema":h.AUTH_SCHEMA,"approved":True,"apply":True,"plan_id":self.plan["plan_id"],"plan_file_sha256":h.sha_file(self.plan_path),"plan_sha256":self.plan["plan_sha256"],"handler_sha256":h.sha_file(self.handler),"target_set_sha256":self.plan["target_set_sha256"],"targets":list(h.TARGETS),"exclusions":list(h.EXCLUSIONS),"project_root":str(self.project.resolve()),"authorization_flag":flag}; payload.update(changes); path=self.project/"authorization.json"; write(path,json.dumps(payload),0o600); return path,flag

class HandlerTests(unittest.TestCase):
 def setUp(self): self.temp=tempfile.TemporaryDirectory(); self.f=Fixture(Path(self.temp.name))
 def tearDown(self): self.temp.cleanup()
 def test_check_is_read_only_and_ready(self):
  before=self.f.snapshot(); self.assertEqual(h.preflight(self.f.load(),self.f.root,self.f.project)["status"],"ready"); self.assertEqual(before,self.f.snapshot())
 def test_failure_after_every_publish_index_rolls_back_exactly(self):
  for index in (1,2,3):
   with self.subTest(index=index):
    before=self.f.snapshot()
    with self.assertRaisesRegex(h.HandlerError,"injected"): h.apply_transaction(self.f.load(),self.f.root,self.f.project,authorization_validated=True,test_fail_after=index,run_external_postgate=False)
    self.assertEqual(self.f.snapshot(),before); self.assertFalse(any(p.name.startswith(".paishu-testing-promotion-") for p in self.f.project.iterdir()))
 def test_fixed_postgate_failure_rolls_back(self):
  f=Fixture(Path(self.temp.name)/"second",gate_ok=False); before=f.snapshot()
  with self.assertRaisesRegex(h.HandlerError,"postgate"): h.apply_transaction(f.load(),f.root,f.project,authorization_validated=True)
  self.assertEqual(f.snapshot(),before)
 def test_drift_mode_hash_and_symlink_reject(self):
  target=self.f.project/h.TARGETS[2]; target.chmod(0o600)
  with self.assertRaises(h.HandlerError): h.preflight(self.f.load(),self.f.root,self.f.project)
  target.chmod(0o644); write(target,"drift\n")
  with self.assertRaises(h.HandlerError): h.preflight(self.f.load(),self.f.root,self.f.project)
  target.unlink(); target.symlink_to(self.f.project/h.TARGETS[0]/"SKILL.md")
  with self.assertRaisesRegex(h.HandlerError,"symlink"): h.preflight(self.f.load(),self.f.root,self.f.project)
 def test_frozen_image_and_handler_hash_drift_reject(self):
  write(self.f.root/"postimages"/h.TARGETS[2],"drift\n")
  with self.assertRaises(h.HandlerError): h.preflight(self.f.load(),self.f.root,self.f.project)
  bad=dict(self.f.plan); bad["handler"]={"path":"handler/promotion_handler.py","sha256":"0"*64,"mode":"0o755"}; bad["plan_sha256"]=h.sha_bytes(h.canonical({k:v for k,v in bad.items() if k!="plan_sha256"})); write(self.f.plan_path,json.dumps(bad))
  with self.assertRaisesRegex(h.HandlerError,"handler"): h.load_plan(self.f.plan_path,self.f.handler)
 def test_production_postgate_hash_and_allowlist_cannot_drift(self):
  write(self.f.validator,"raise SystemExit(0)\n# drift\n")
  with self.assertRaisesRegex(h.HandlerError,"postgate"): h.load_plan(self.f.plan_path,self.f.handler)
  source=(HANDLER_PATH.parents[1]/"implementation/validate_poststate.py").read_text(encoding="utf-8")
  self.assertIn("FIXED_COMMANDS=(",source); self.assertIn("FIXED_ASSETS={",source)
  validator_tree=ast.parse(source); validator_imports={alias.name.split(".")[0] for node in ast.walk(validator_tree) if isinstance(node,ast.Import) for alias in node.names}
  self.assertNotIn("sys.argv",source); self.assertNotIn("argparse",validator_imports)
 def test_authorization_mode_symlink_and_binding_mismatch_reject(self):
  auth,flag=self.f.auth(handler_sha256="0"*64)
  with self.assertRaisesRegex(h.HandlerError,"binding"): h.validate_authorization(auth,self.f.plan_path,self.f.plan,self.f.project,self.f.handler,flag)
  auth,flag=self.f.auth(); auth.chmod(0o644)
  with self.assertRaisesRegex(h.HandlerError,"mode"): h.validate_authorization(auth,self.f.plan_path,self.f.plan,self.f.project,self.f.handler,flag)
  auth.unlink(); auth.symlink_to(self.f.plan_path)
  with self.assertRaises(h.HandlerError): h.validate_authorization(auth,self.f.plan_path,self.f.plan,self.f.project,self.f.handler,flag)
 def test_success_then_idempotent_noop(self):
  exclusions=[h.sha_file(x) for x in self.f.excluded]; result=h.apply_transaction(self.f.load(),self.f.root,self.f.project,authorization_validated=True,run_external_postgate=False); self.assertEqual(result["status"],"applied"); self.assertEqual(exclusions,[h.sha_file(x) for x in self.f.excluded])
  result=h.apply_transaction(self.f.load(),self.f.root,self.f.project,authorization_validated=True,run_external_postgate=False); self.assertEqual(result["status"],"noop")
 def test_static_no_network_and_fixed_process_surface(self):
  tree=ast.parse(HANDLER_PATH.read_text()); imports={n.names[0].name.split(".")[0] for n in ast.walk(tree) if isinstance(n,ast.Import)}; calls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
  self.assertTrue({"socket","urllib","requests","http","ftplib"}.isdisjoint(imports)); self.assertTrue({"urlopen","connect","request"}.isdisjoint(calls)); self.assertEqual(tuple(h.POSTGATE_ARGV),h.POSTGATE_ARGV)
 def test_exact_targets_and_exclusions_are_closed(self):
  bad=dict(self.f.plan); bad["targets"]=list(bad["targets"])+[{"target":"other"}]; bad["logical_target_count"]=4; bad["target_set_sha256"]=h.sha_bytes(h.canonical(bad["targets"])); bad["plan_sha256"]=h.sha_bytes(h.canonical({k:v for k,v in bad.items() if k!="plan_sha256"})); write(self.f.plan_path,json.dumps(bad))
  with self.assertRaisesRegex(h.HandlerError,"target"): h.load_plan(self.f.plan_path,self.f.handler)

if __name__=="__main__": unittest.main()
