from __future__ import annotations
import errno, io, json, os, shutil, tempfile, unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock
from scripts import apply_markdown_first_refresh_pilot as landing
from scripts import build_markdown_first_refresh_candidate as builder
from scripts import validate_markdown_first_knowledge_assets as validator

DAY="2026-09-17"; AUTH="user-continue-20260917-phase2-landing"
ROWS=[
 ("02_SOP/agent-system-prompt-intake-sop","60-AI能力层/65-AI工作流与智能体协作/agent-system-prompt-intake-sop",[("KB-CANDIDATE-65-AGENT-PROMPT-INTAKE-SOP","KB-65-AGENT-PROMPT-INTAKE-SOP")]),
 ("02_SOP/ai-project-proposal-review-sop","50-方法论与交付层/51-方法论与已验证规律/ai-project-proposal-review-sop",[("KB-CANDIDATE-51-AI-PROJECT-PROPOSAL-REVIEW-SOP","KB-51-AI-PROJECT-PROPOSAL-REVIEW-SOP"),("KB-CANDIDATE-51-AI-PROJECT-REVIEW-CARDS","KB-51-AI-PROJECT-REVIEW-CARDS")]),
 ("01_FAQ/ecommerce-operations-faq","50-方法论与交付层/53-服务FAQ与学员支持/ecommerce-operations-faq",[("KB-CANDIDATE-53-ECOMMERCE-OPERATIONS-FAQ","KB-53-ECOMMERCE-OPERATIONS-FAQ")]),
]

class LandingTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(dir="/private/tmp"); self.base=Path(self.tmp.name); self.root=self.base/"knowledge-retrieval"; self.root.mkdir()
  (self.root/".paishu-knowledge-root.json").write_text(json.dumps({"schema_version":"paishu/local-knowledge-root-v1","id":"test","metadata_globs":["**/metadata.yml"],"exclude_globs":[],"vector_projections":[]}),encoding="utf-8")
  self.candidate_spec={"schema_version":builder.SPEC_SCHEMA,"mutation_authority":False,"batch_id":"PILOT-20260917-01","assets":[]}
  roots=set()
  for n,(legacy,target,ids) in enumerate(ROWS):
   asset=self.root/legacy; roots.add(asset); (asset/"source").mkdir(parents=True); (asset/"source"/"source.md").write_text("source "+str(n),encoding="utf-8"); (asset/"kb").mkdir()
   if len(ids)>1: (asset/"source"/"source-two.md").write_text("source two",encoding="utf-8")
   docs=[]
   for x,(old,_) in enumerate(ids):
    name=f"doc{x}.md"; (asset/"kb"/name).write_text(f"# {old}\n\nExact {old} token.",encoding="utf-8")
    docs.append({"legacy_kb":"kb/"+name,"knowledge_id":old,"title":"Doc "+str(x),"filename":f"文档{n}{x}__20260917.md","genre":"sop","knowledge_types":["action"],"tags":["tag"+str(n)+str(x)],"review_due_at":DAY})
   (asset/"metadata.yml").write_text("id: a\nowner: Owner\naccess_tier: internal\nsource_ref: source/source.md\n",encoding="utf-8")
   self.candidate_spec["assets"].append({"legacy_asset":legacy,"expected_asset_tree_sha256":builder.legacy_tree_digest(asset,roots),"target_relative_path":target,"jd_area":"50-69","jd_category":"51","jd_entry":None,"mapping_status":"proposed_pending_owner","allow_legacy_kb_as_source":False,"documents":docs})
  # hashes must include all registered roots; refresh after all assets are present.
  for entry in self.candidate_spec["assets"]: entry["expected_asset_tree_sha256"]=builder.legacy_tree_digest(self.root/entry["legacy_asset"],roots)
  cp=self.base/"candidate-spec.json"; cp.write_text(json.dumps(self.candidate_spec,ensure_ascii=False),encoding="utf-8"); self.candidates=self.base/"candidates"; builder.build(self.root,cp,self.candidates,DAY)
  self.spec=self.make_spec(); self.spec_path=self.base/"landing-spec.json"; self.write_spec()
 def tearDown(self): self.tmp.cleanup()
 def make_spec(self):
  roots={self.root/x[0] for x in ROWS}; targets=[]
  for legacy,target,ids in ROWS: targets.append({"legacy_asset":legacy,"expected_legacy_tree_sha256":builder.legacy_tree_digest(self.root/legacy,roots),"candidate_relative_path":target,"target_relative_path":target,"id_map":dict(ids)})
  return {"schema_version":landing.SPEC_SCHEMA,"authorization_class":"A2","authorization_id":AUTH,"scope":landing.SCOPE,"business_date":DAY,"expected_ledger_digest":landing.ledger_digest(self.root),"expected_candidate_tree_sha256":landing.tree_digest(self.candidates),"targets":targets}
 def write_spec(self): self.spec_path.write_text(json.dumps(self.spec,ensure_ascii=False),encoding="utf-8")
 def cli(self,*tail):
  with redirect_stdout(io.StringIO()) as out,redirect_stderr(io.StringIO()): code=landing.main(["--root",str(self.root),"--candidate-root",str(self.candidates),"--spec",str(self.spec_path),"--authorization-id",AUTH,*tail])
  return code,json.loads(out.getvalue()) if out.getvalue() else None
 def state(self): return landing.root_state(self.root)
 def test_success_exact_ids_source_parity_validator_and_determinism(self):
  before=self.state(); a=landing.apply(self.root,self.candidates,self.spec_path,AUTH); after=self.state(); self.assertTrue(a["mutation_authority_consumed"])
  self.assertEqual({k:v for k,v in after["files"].items() if k in before["files"]},before["files"])
  text="\n".join(p.read_text(encoding="utf-8") for _,target,_ in ROWS for p in (self.root/target).rglob("*.md")); self.assertNotIn("KB-CANDIDATE-",text)
  for _,target,ids in ROWS:
   errors,_=validator.validate_asset(self.root/target,self.root,__import__("datetime").date(2026,9,17)); self.assertEqual(errors,[])
   self.assertTrue((self.root/target/validator.GOVERNANCE_DIR/"LANDING_RECEIPT.md").exists())
   self.assertEqual(landing.tree_digest(self.root/target),next(x["post_target_tree_sha256"] for x in a["targets"] if x["target_relative_path"]==target))
  self.assertEqual(self.cli("--apply")[0],1)
  # Equivalent isolated inputs produce byte-identical, path-free receipts.
  self.tmp.cleanup(); self.setUp(); b=landing.apply(self.root,self.candidates,self.spec_path,AUTH); self.assertEqual(a,b)
 def test_cli_prestate_and_schema_refusals(self):
  self.assertEqual(self.cli()[0],2); self.assertEqual(self.cli("--authorization-id","bad","--apply")[0],1)
  (self.candidates/"RECEIPT.json").write_text("drift",encoding="utf-8"); code,r=self.cli("--apply"); self.assertEqual(code,3); self.assertEqual(r["rollback_status"],"not_started")
  self.tmp.cleanup(); self.setUp(); self.spec["unknown"]=1; self.write_spec(); self.assertEqual(self.cli("--apply")[0],1)
  self.spec=self.make_spec(); self.spec["targets"][1]["target_relative_path"]=self.spec["targets"][0]["target_relative_path"]+"/nested"; self.write_spec(); self.assertEqual(self.cli("--apply")[0],1)
 def test_legacy_spec_and_current_selection_drift_exit_structured(self):
  (self.root/ROWS[0][0]/"kb"/"doc0.md").write_text("changed",encoding="utf-8"); code,r=self.cli("--apply"); self.assertEqual((code,r["rollback_status"]),(3,"not_started"))
  self.tmp.cleanup(); self.setUp(); (self.root/"CURRENT_SELECTION.md").write_text("not allowed",encoding="utf-8"); code,r=self.cli("--apply"); self.assertEqual(code,1)
 def test_id_boundary_and_missing_mapping_refuse(self):
  asset=self.candidates/ROWS[0][1]; doc=next((asset/validator.KNOWLEDGE_DIR).glob("*.md")); doc.write_text(doc.read_text(encoding="utf-8").replace("KB-CANDIDATE-65-AGENT-PROMPT-INTAKE-SOP","KB-CANDIDATE-65-AGENT-PROMPT-INTAKE-SOP-X"),encoding="utf-8")
  self.spec["expected_candidate_tree_sha256"]=landing.tree_digest(self.candidates); self.write_spec(); self.assertEqual(self.cli("--apply")[0],1)
 def test_second_and_third_move_failure_restore_full_root(self):
  before=self.state(); real=landing.rename_exclusive; calls={"n":0}
  for fail_at in (2,3):
   calls["n"]=0
   def fail(srcfd,src,dstfd,dst):
    calls["n"]+=1
    if calls["n"]==fail_at: raise OSError("injected")
    return real(srcfd,src,dstfd,dst)
   with mock.patch.object(landing,"rename_exclusive",side_effect=fail):
    with self.assertRaises(landing.TransactionFailure) as got: landing.apply(self.root,self.candidates,self.spec_path,AUTH)
   self.assertEqual(got.exception.receipt["rollback_status"],"complete"); self.assertEqual(self.state(),before)
 def test_pre_move_mkdir_rollback_rename_and_postcheck_failures_are_structured(self):
  before=self.state(); real_parent=landing.parent_fd; calls={"n":0}
  def fail_after_first_parent(*args,**kwargs):
   result=real_parent(*args,**kwargs)
   if kwargs.get("create"):
    calls["n"]+=1
    if calls["n"]==1: raise landing.LandingError("mkdir/open injected")
   return result
  with mock.patch.object(landing,"parent_fd",side_effect=fail_after_first_parent):
   with self.assertRaises(landing.TransactionFailure) as got: landing.apply(self.root,self.candidates,self.spec_path,AUTH)
  self.assertEqual(got.exception.receipt["rollback_status"],"complete"); self.assertEqual(self.state(),before)
  self.tmp.cleanup(); self.setUp(); before=self.state(); real=landing.rename_exclusive; calls["n"]=0
  def rollback_fails(srcfd,src,dstfd,dst):
   calls["n"]+=1
   if calls["n"] in (2,3): raise OSError("move then rollback injected")
   return real(srcfd,src,dstfd,dst)
  with mock.patch.object(landing,"rename_exclusive",side_effect=rollback_fails):
   with self.assertRaises(landing.TransactionFailure) as got: landing.apply(self.root,self.candidates,self.spec_path,AUTH)
  self.assertEqual(got.exception.receipt["rollback_status"],"partial_preserved"); self.assertTrue(got.exception.receipt["mutation_authority_consumed"])
  self.tmp.cleanup(); self.setUp(); before=self.state()
  with mock.patch.object(landing,"check_delta",side_effect=landing.LandingError("postcheck injected")):
   with self.assertRaises(landing.TransactionFailure) as got: landing.apply(self.root,self.candidates,self.spec_path,AUTH)
  self.assertEqual(got.exception.receipt["rollback_status"],"complete"); self.assertEqual(self.state(),before)
 def test_spec_read_drift_is_exit_three(self):
  with mock.patch.object(landing.candidate,"read_frozen",side_effect=landing.candidate.PrehashDrift("spec replaced")):
   code,r=self.cli("--apply")
  self.assertEqual(code,3); self.assertEqual(r["rollback_status"],"not_started")
 def test_stage_open_failure_lists_all_unrecovered_targets(self):
  real_open=landing.os.open; stage_opens={"n":0}
  def fail_rollback_stage(path,flags,*args,**kwargs):
   if isinstance(path,Path) and path.name.startswith(".landing-") and flags & landing.O_DIRECTORY:
    stage_opens["n"]+=1
    if stage_opens["n"]==2: raise OSError("rollback stage fd injected")
   return real_open(path,flags,*args,**kwargs)
  with mock.patch.object(landing,"check_delta",side_effect=landing.LandingError("post-move injected")),mock.patch.object(landing.os,"open",side_effect=fail_rollback_stage):
   with self.assertRaises(landing.TransactionFailure) as got: landing.apply(self.root,self.candidates,self.spec_path,AUTH)
  receipt=got.exception.receipt
  self.assertEqual(receipt["rollback_status"],"partial_preserved")
  self.assertEqual(receipt["remaining_landed_targets"],[row[1] for row in ROWS])
  self.assertTrue(Path(receipt["recovery_staging"]).exists())
 def test_leaf_no_replace_race_preserves_user_destination(self):
  real=landing.rename_exclusive; before=self.state(); user={}
  first=self.root/ROWS[0][1]; sentinel=b"concurrent user content\x00\xff\n"
  candidate_hash=landing.tree_digest(self.candidates)
  def create_user_leaf(srcfd,src,dstfd,dst):
   self.assertEqual(dst,first.name)
   os.mkdir(dst,dir_fd=dstfd)
   leaf_fd=os.open(dst,os.O_RDONLY|landing.O_DIRECTORY|landing.O_NOFOLLOW,dir_fd=dstfd)
   try:
    user["identity"]=landing.ident(os.fstat(leaf_fd))
    fd=os.open("user.txt",os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600,dir_fd=leaf_fd)
    with os.fdopen(fd,"wb") as stream: stream.write(sentinel)
    user["bytes"]=(first/"user.txt").read_bytes()
    user["dirs"]={p.relative_to(self.root).as_posix():landing.ident(p.stat()) for p in (first,first.parent,first.parent.parent)}
   finally: os.close(leaf_fd)
   # Exercise the real Darwin RENAME_EXCL rejection, not a mock exception.
   return real(srcfd,src,dstfd,dst)
  with mock.patch.object(landing,"rename_exclusive",side_effect=create_user_leaf) as raced_move:
   code,receipt=self.cli("--apply")
  raced_move.assert_called_once()
  self.assertTrue(first.is_dir()); self.assertFalse(first.is_symlink())
  self.assertEqual(landing.ident(first.stat()),user["identity"])
  self.assertEqual(user["bytes"],sentinel)
  self.assertEqual((first/"user.txt").read_bytes(),user["bytes"])
  self.assertEqual({p.name for p in first.iterdir()},{"user.txt"})
  self.assertFalse((first/"README.md").exists())
  for _,target,_ in ROWS[1:]: self.assertFalse((self.root/target).exists())
  after=self.state(); sentinel_path=(first/"user.txt").relative_to(self.root).as_posix()
  self.assertEqual({k:v for k,v in after["files"].items() if k!=sentinel_path},before["files"])
  self.assertEqual(after["dirs"],{**before["dirs"],**user["dirs"]})
  self.assertEqual(landing.tree_digest(self.candidates),candidate_hash)
  self.assertEqual(code,1)
  self.assertEqual(receipt["schema_version"],landing.FAILURE_SCHEMA)
  self.assertFalse(receipt["ok"]); self.assertEqual(receipt["authorization_id"],AUTH)
  self.assertEqual(receipt["primary_error"],"exclusive target appeared")
  self.assertEqual(receipt["moved_targets"],[])
  self.assertEqual(receipt["remaining_landed_targets"],[])
  self.assertEqual(receipt["rollback_status"],"partial_preserved")
  parents=[first.parent.relative_to(self.root).as_posix(),first.parent.parent.relative_to(self.root).as_posix()]
  self.assertEqual(receipt["rollback_errors"],[p+":"+str(OSError(errno.ENOTEMPTY,os.strerror(errno.ENOTEMPTY),Path(p).name)) for p in parents])
  recovery=Path(receipt["recovery_staging"])
  self.assertEqual(recovery.parent,self.base); self.assertTrue(recovery.is_dir())
  self.assertTrue(recovery.name.startswith(".landing-"))
  for _,target,_ in ROWS: self.assertTrue((recovery/target/"README.md").is_file())
  self.assertTrue(receipt["mutation_authority_consumed"])
  self.assertFalse(receipt["current_selection_changed"]); self.assertFalse(receipt["vector_changed"])
  self.assertEqual(receipt["tool_vector_provider_runtime_writes"],"not_called")
 def test_concurrent_landed_change_and_rollback_failure_are_preserved(self):
  real=landing.rename_exclusive; calls={"n":0}
  def conflict(srcfd,src,dstfd,dst):
   calls["n"]+=1
   if calls["n"]==2:
    first=self.root/ROWS[0][1]; (first/"user.txt").write_text("keep",encoding="utf-8"); raise OSError("stop after user write")
   return real(srcfd,src,dstfd,dst)
  with mock.patch.object(landing,"rename_exclusive",side_effect=conflict):
   with self.assertRaises(landing.TransactionFailure) as got: landing.apply(self.root,self.candidates,self.spec_path,AUTH)
  r=got.exception.receipt; self.assertEqual(r["rollback_status"],"partial_preserved"); self.assertTrue(Path(r["recovery_staging"]).exists()); self.assertEqual((self.root/ROWS[0][1]/"user.txt").read_text(),"keep")
  # A replacement directory is likewise not treated as a transaction asset.
  self.tmp.cleanup(); self.setUp(); calls["n"]=0
  def replace(srcfd,src,dstfd,dst):
   calls["n"]+=1
   if calls["n"]==2:
    first=self.root/ROWS[0][1]; shutil.rmtree(first); first.mkdir(); (first/"replacement.txt").write_text("user",encoding="utf-8"); raise OSError("stop after replacement")
   return real(srcfd,src,dstfd,dst)
  with mock.patch.object(landing,"rename_exclusive",side_effect=replace):
   with self.assertRaises(landing.TransactionFailure) as got: landing.apply(self.root,self.candidates,self.spec_path,AUTH)
  self.assertEqual((self.root/ROWS[0][1]/"replacement.txt").read_text(),"user")
 @unittest.skipUnless(hasattr(os,"symlink"),"symlink unsupported")
 def test_candidate_inside_root_and_parent_symlink_race_do_not_escape(self):
  inside=self.root/"inside"; inside.mkdir()
  with self.assertRaises(landing.LandingError): landing.apply(self.root,inside,self.spec_path,AUTH)
  outside=self.base/"outside"; outside.mkdir(); real=landing.rename_exclusive; calls={"n":0}
  def swap(srcfd,src,dstfd,dst):
   calls["n"]+=1
   if calls["n"]==1:
    parent=self.root/ROWS[0][1].rsplit("/",1)[0]
    # fd remains bound to the verified old directory; the replacement must not receive the asset.
    os.rmdir(parent); os.symlink(outside,parent)
   return real(srcfd,src,dstfd,dst)
  with mock.patch.object(landing,"rename_exclusive",side_effect=swap):
   with self.assertRaises(landing.LandingError): landing.apply(self.root,self.candidates,self.spec_path,AUTH)
  self.assertFalse(any(outside.iterdir()))

if __name__=="__main__": unittest.main()
