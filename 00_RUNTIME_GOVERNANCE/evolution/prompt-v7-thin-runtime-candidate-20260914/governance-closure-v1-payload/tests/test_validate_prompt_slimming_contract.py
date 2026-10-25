#!/usr/bin/env python3
import importlib.util,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
PAYLOAD=Path(__file__).resolve().parents[1];ROOT=Path(os.environ.get("PAISHU_PROJECT_ROOT",PAYLOAD)).resolve()
def load(rel,name):
 s=importlib.util.spec_from_file_location(name,PAYLOAD/rel);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
class V4Tests(unittest.TestCase):
 def test_runtime_manifest(self):
  m=load("scripts/validate_runtime_manifest.py","v4_manifest");r=m.validate(ROOT,PAYLOAD);self.assertTrue(r["ok"],r)
 def test_version_identity_split(self):
  d=json.loads((ROOT/"00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text());self.assertEqual((d["runtime_version"],d["compatibility_version"],d["display_version"]),("7.0.0","6.0","7.0"));self.assertEqual(set(d["active_prompt_files"].values()),{"codex-prompt-v6.0-runtime.md","codex-prompt-v6.0-full.md"})
 def test_projected_runtime_validator(self):
  env=dict(os.environ,PAISHU_PROJECT_ROOT=str(ROOT));env.pop("PAISHU_V4_CANDIDATE_ROOT",None);p=subprocess.run([sys.executable,"-B",str(ROOT/"scripts/audit_runtime_version_contract.py")],env=env,text=True,capture_output=True);self.assertEqual(p.returncode,0,p.stdout+p.stderr)
 def test_negative_display_mismatch_is_guarded(self):
  text=(ROOT/"scripts/audit_runtime_version_contract.py").read_text();self.assertIn("display-version-invalid",text);self.assertIn("prompt-directory-not-current-only",text)
 def test_prompt_evidence_contract_is_manifest_owned(self):
  d=json.loads((PAYLOAD/"00_RUNTIME_GOVERNANCE/state/prompt-slimming-contract.json").read_text());e=d["prompt_evidence_contract"];self.assertEqual(e["authority"],"canonical-runtime-manifest");self.assertFalse(e["long_prompt_marker_checks_for_v7"])
 def test_stale_policy_hash_is_rejected(self):
  m=load("scripts/validate_runtime_manifest.py","stale_hash_manifest");d=json.loads((PAYLOAD/"portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json").read_text());d["source_evidence_sha256"]["scripts/validate_runtime_routing_controls.py"]="0"*64
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);p=root/"portable-runtime/.codex/skills/yonghu-preferences/references";p.mkdir(parents=True);(p/"runtime-manifest.json").write_text(json.dumps(d));r=m.validate(ROOT,root);self.assertTrue(any(x.startswith("source_evidence_hash:") for x in r["failures"]),r)
 def test_missing_policy_is_rejected(self):
  m=load("scripts/validate_runtime_manifest.py","missing_policy_manifest");d=json.loads((PAYLOAD/"portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json").read_text());old=d["gate_policy_entrypoints"]["CEO_SCOPE_V1"][0];new="portable-runtime/.codex/agents/paishu-ceo-agent/scripts/missing-policy.py";d["gate_policy_entrypoints"]["CEO_SCOPE_V1"]=[new];d["source_evidence_sha256"][new]=d["source_evidence_sha256"].pop(old)
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);p=root/"portable-runtime/.codex/skills/yonghu-preferences/references";p.mkdir(parents=True);(p/"runtime-manifest.json").write_text(json.dumps(d));r=m.validate(ROOT,root);self.assertIn("source_evidence_missing:"+new,r["failures"])
 def test_display_compatibility_mismatch_is_rejected(self):
  m=load("scripts/validate_runtime_manifest.py","identity_manifest");d=json.loads((PAYLOAD/"portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json").read_text());d["display_version"]="6.0"
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);p=root/"portable-runtime/.codex/skills/yonghu-preferences/references";p.mkdir(parents=True);(p/"runtime-manifest.json").write_text(json.dumps(d));r=m.validate(ROOT,root);self.assertIn("display_version",r["failures"])
 def test_source_only_role_audit_does_not_require_live_mirror(self):
  with tempfile.TemporaryDirectory() as td:
   env=dict(os.environ,HOME=td);p=subprocess.run([sys.executable,"-B",str(PAYLOAD/"scripts/audit_role_activation_contract.py"),"--source-only","--root",str(ROOT),"--candidate-root",str(PAYLOAD)],env=env,text=True,capture_output=True);self.assertEqual(p.returncode,0,p.stdout+p.stderr);d=json.loads(p.stdout);self.assertEqual(set(d["role_roots"]),{"portable"});self.assertTrue(d["ok"])
if __name__=="__main__":unittest.main()
