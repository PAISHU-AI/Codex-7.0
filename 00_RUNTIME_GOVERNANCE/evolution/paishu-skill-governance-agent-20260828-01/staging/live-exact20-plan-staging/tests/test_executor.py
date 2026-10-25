import importlib.util,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
E=load("live20test",R/"live_exact20_executor.py");V=load("live20evaltest",R/"evaluate_executor.py")
class Tests(unittest.TestCase):
 def test_inspect(self):r=E.inspect();self.assertEqual((r["target_count"],r["directory_carrier_count"],r["mutation_performed"]),(20,6,False));self.assertEqual([x["kind"] for x in r["targets"][:6]],["replace"]*6);self.assertEqual([x["kind"] for x in r["targets"][6:]],["create"]*14)
 def test_eval(self):r=V.evaluate();self.assertEqual((r["executed"],r["passed"],r["failed"]),(51,51,0));self.assertTrue(all(x["evidence"] for x in r["results"]))
 def test_source_no_exact17(self):t=(R/"live_exact20_executor.py").read_text();self.assertNotIn("exact17",t);self.assertNotIn("target_count\":17",t)
 def test_terminal(self):r=E.inspect();self.assertTrue(r["targets"][-1]["target"].endswith("test_frozen_evaluation.py"))
 def test_schema_contract(self):self.assertEqual(json.loads((R/"IMMUTABLE-CONTRACT.json").read_text())["schema_version"],E.CONTRACT_SCHEMA);self.assertEqual(json.loads((R/"schemas/authorization-v1.json").read_text())["$id"],E.AUTH_SCHEMA)
 def test_template_keys_match_executor_allowed(self):
  keys=set(json.loads((R/"AUTHORIZATION-TEMPLATE.json").read_text()));expected={"schema_version","approved","platform_permission_verified","executor_sha256","apply_contract_sha256","apply_contract_digest","plan_sha256","plan_digest","authorization_schema_sha256","receipt_schema_sha256","portable_receipt_sha256","source_set_digest","target_bindings_sha256","target_binding_digest","directory_bindings_sha256","directory_binding_digest","bindings","directory_bindings","approval_text_path","approval_text_sha256"};self.assertEqual(keys,expected)
if __name__=="__main__":unittest.main()
