from __future__ import annotations
import hashlib, importlib.util, json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);assert spec and spec.loader;m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
E=load("exact17_test",ROOT/"exact17_portable_promoter.py")
V=load("exact17_eval_test",ROOT/"evaluate_executor.py")
class ExecutorTests(unittest.TestCase):
 def test_frozen_case_floors(self):
  c=json.loads((ROOT/"evals/frozen-cases.json").read_text());self.assertGreaterEqual(len(c["positive"]),6);self.assertGreaterEqual(len(c["negative"]),10);self.assertGreaterEqual(len(c["adversarial"]),8)
 def test_all_synthetic_cases_pass(self):
  r=V.evaluate();self.assertEqual(r["passed"],59);self.assertEqual(r["failed"],0);self.assertFalse(r["runtime_target_mutation"])
 def test_real_inspect_is_zero_write(self):
  r=E.inspect();self.assertTrue(r["ok"]);self.assertEqual(r["target_count"],17);self.assertFalse(r["mutation_performed"]);self.assertFalse(r["platform_permission_verified"])
 def test_contract_digest_and_schemas(self):
  c=json.loads((ROOT/"IMMUTABLE-APPLY-CONTRACT.json").read_text());d=c.pop("contract_digest");self.assertEqual(d,E.sha_bytes(E.canonical(c)))
  for p in (ROOT/"schemas").glob("*.json"):self.assertFalse(json.loads(p.read_text())["additionalProperties"])
if __name__=="__main__":unittest.main()
