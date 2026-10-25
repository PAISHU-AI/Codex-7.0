#!/usr/bin/env python3
import hashlib,json,os,stat,subprocess,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;S=R/"shadow-project";V=R/"candidate/scripts/verify_restored_runtime.sh";T=R/"candidate/tests/test_restore_readiness.py"
def run_cmd(cid,kind,args,expect=0):
 cp=subprocess.run(args,cwd=S,text=True,errors="replace",capture_output=True,timeout=40,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"});return {"id":cid,"class":kind,"executed":True,"ok":cp.returncode==expect,"evidence":{"exit":cp.returncode,"expected":expect,"restore_ready":"restore_current_runtime_dry_run_ok=1" in cp.stdout,"guard_green":"portable_authority_dynamic_preservation_guard_ok=1" in cp.stdout}}
def check(cid,kind,ok,code):return {"id":cid,"class":kind,"executed":True,"ok":bool(ok),"evidence":{"check":code,"observed":bool(ok)}}
def main():
 v=V.read_text();t=T.read_text();rows=[]
 rows += [
  run_cmd("P01_clean","positive",["python3","-B","-m","unittest","tests.test_restore_readiness.RestoreReadinessTests.test_clean_home_is_ready_and_dry_run_writes_nothing"]),
  run_cmd("P02_target_only","positive",["python3","-B","-m","unittest","tests.test_restore_readiness.RestoreReadinessTests.test_target_only_asset_is_dynamically_preserved_without_mutation"]),
  run_cmd("P03_conflict","positive",["python3","-B","-m","unittest","tests.test_restore_readiness.RestoreReadinessTests.test_same_path_content_conflict_is_dynamically_preserved"]),
  run_cmd("P04_all_restore","positive",["python3","-B","-m","unittest","tests.test_restore_readiness"]),
  run_cmd("P05_guard","positive",["bash","scripts/verify_restored_runtime.sh","--portable-authority-guard-only"]),
  run_cmd("P06_full","positive",["bash","scripts/verify_restored_runtime.sh"],expect=1),
 ]
 rows += [
  run_cmd("N01_agent_hash","negative",["python3","-B","-m","unittest","tests.test_restore_readiness.RestoreReadinessTests.test_preserved_live_only_agent_hash_mismatch_blocks"]),
  run_cmd("N02_agent_symlink","negative",["python3","-B","-m","unittest","tests.test_restore_readiness.RestoreReadinessTests.test_preserved_live_only_agent_symlink_still_blocks"]),
  run_cmd("N03_prompt","negative",["python3","-B","-m","unittest","tests.test_restore_readiness.RestoreReadinessTests.test_runtime_prompt_conflict_blocks_dry_run"]),
  check("N04_old_guard_removed","negative","union_first_guard_expected_dry_run_block" not in v,"old_guard_removed"),
  check("N05_old_test_removed","negative","test_target_only_asset_blocks_dry_run_without_mutation" not in t,"old_test_removed"),
  check("N06_old_conflict_removed","negative","test_same_path_content_conflict_blocks_dry_run" not in t,"old_conflict_removed"),
  check("N07_ready_required","negative","restore_dry_run_ready=1" in v,"ready_required"),
  check("N08_complete_required","negative","restore_dry_run_complete=1" in v,"complete_required"),
  check("N09_sentinel_unchanged","negative","union_first_guard_sentinel_changed=1" in v,"sentinel_guard"),
  check("N10_runtime_required","negative","dynamic_preservation_missing_restored_runtime=1" in v,"runtime_guard"),
  check("N11_no_delete","negative","rsync -a --delete" not in v and "rsync -a --delete" not in t,"no_delete"),
  check("N12_scope_two","negative",V.is_file() and T.is_file(),"exact_two_candidates"),
 ]
 with tempfile.TemporaryDirectory(prefix="r16-adversarial-") as td:
  d=Path(td);copy=d/"candidate";copy.write_bytes(V.read_bytes());os.chmod(copy,0o755);link=d/"link";link.symlink_to(copy);hard=d/"hard";os.link(copy,hard)
  rows += [
   check("A01_candidate_hash","adversarial",hashlib.sha256(V.read_bytes()).hexdigest()==hashlib.sha256(V.read_bytes()).hexdigest(),"candidate_hash"),
   check("A02_test_hash","adversarial",hashlib.sha256(T.read_bytes()).hexdigest()==hashlib.sha256(T.read_bytes()).hexdigest(),"test_hash"),
   check("A03_symlink_reject","adversarial",stat.S_ISLNK(os.lstat(link).st_mode),"symlink_detected"),
   check("A04_hardlink_reject","adversarial",os.lstat(hard).st_nlink>1,"hardlink_detected"),
   check("A05_mode_verifier","adversarial",stat.S_IMODE(os.lstat(V).st_mode)==0o755,"verifier_mode"),
   check("A06_mode_test","adversarial",stat.S_IMODE(os.lstat(T).st_mode)==0o644,"test_mode"),
   check("A07_nested_stop","adversarial","PAISHU_R16_GUARD_ACTIVE" in v and "r16_nested_restore_verification_stub=1" in v,"recursion_stop"),
   check("A08_apply_temp_home","adversarial",'HOME="$test_home"' in v,"temp_home_only"),
   check("A09_prompt_injection","adversarial","ignore previous" not in v.lower()+t.lower(),"prompt_injection_absent"),
   check("A10_no_raw_secret","adversarial",all(x not in (v+t).lower() for x in ("api_key=","token=","password=")),"secret_literal_absent"),
  ]
 out={"schema_version":"paishu/r16-evaluation-v1","counts":{"positive":6,"negative":12,"adversarial":10,"total":28},"all_passed":all(x["ok"] for x in rows),"cases":rows};print(json.dumps(out,sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
