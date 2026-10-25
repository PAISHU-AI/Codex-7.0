import importlib.util,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
E=load("r1_test_executor",R/"exact1_live_successor_executor_r1.py");V=load("r1_test_eval",R/"evaluate_executor_r1.py")
class Tests(unittest.TestCase):
 def test_inspect(self):x=E.inspect();self.assertTrue(x["ok"]);self.assertFalse(x["mutation_performed"])
 def test_contract(self):d=json.loads((R/"IMMUTABLE-CONTRACT.json").read_text());seal=d.pop("contract_digest");self.assertEqual(seal,E.sha_bytes(E.canonical(d)));self.assertEqual(d["executor_sha256"],E.executor_sha256())
 def test_schema_template_key(self):s=json.loads((R/"schemas/authorization-v1.json").read_text());t=json.loads((R/"AUTHORIZATION-TEMPLATE.json").read_text());self.assertIn("pre_sha256",s["properties"]["bindings"]["items"]["required"]);self.assertNotIn("prestate",s["properties"]["bindings"]["items"]["required"]);self.assertIn("pre_sha256",t["bindings"][0])
 def test_cases(self):x=V.evaluate();self.assertEqual(x["passed"],48);self.assertEqual(x["failed"],0);self.assertTrue(all(y["executed"] and y["evidence"] for y in x["results"]))
 def test_case_floors(self):d=json.loads((R/"evals/frozen-cases.json").read_text());self.assertGreaterEqual(len(d["positive"]),6);self.assertGreaterEqual(len(d["negative"]),12);self.assertGreaterEqual(len(d["adversarial"]),10)
 def test_cli_failure(self):self.assertNotEqual(E.disposition("apply",{"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False}),0)
if __name__=="__main__":unittest.main()
