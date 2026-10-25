#!/usr/bin/env python3
import importlib.util,json,os,subprocess,sys,unittest
from pathlib import Path
PAYLOAD=Path(__file__).resolve().parents[1];ROOT=Path(os.environ.get("PAISHU_PROJECT_ROOT",PAYLOAD)).resolve()
def load(rel,name):
 s=importlib.util.spec_from_file_location(name,PAYLOAD/rel);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
class V4Tests(unittest.TestCase):
 def test_runtime_manifest(self):
  m=load("scripts/validate_runtime_manifest.py","v4_manifest");r=m.validate(ROOT,PAYLOAD);self.assertTrue(r["ok"],r)
 def test_version_identity_split(self):
  d=json.loads((PAYLOAD/"00_RUNTIME_GOVERNANCE/state/runtime-version.json").read_text());self.assertEqual((d["runtime_version"],d["compatibility_version"],d["display_version"]),("7.0.0","6.0","7.0"));self.assertEqual(set(d["active_prompt_files"].values()),{"codex-prompt-v6.0-runtime.md","codex-prompt-v6.0-full.md"})
 def test_projected_runtime_validator(self):
  env=dict(os.environ,PAISHU_PROJECT_ROOT=str(ROOT),PAISHU_V4_CANDIDATE_ROOT=str(PAYLOAD));p=subprocess.run([sys.executable,"-B",str(PAYLOAD/"scripts/audit_runtime_version_contract.py")],env=env,text=True,capture_output=True);self.assertEqual(p.returncode,0,p.stdout+p.stderr)
 def test_negative_display_mismatch_is_guarded(self):
  text=(PAYLOAD/"scripts/audit_runtime_version_contract.py").read_text();self.assertIn("display-version-invalid",text);self.assertIn("prompt-directory-not-current-only",text)
if __name__=="__main__":unittest.main()
