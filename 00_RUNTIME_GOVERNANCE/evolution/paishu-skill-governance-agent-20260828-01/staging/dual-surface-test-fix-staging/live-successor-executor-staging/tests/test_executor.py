import hashlib,importlib.util,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
E=load("live_executor_test",R/"exact1_live_successor_executor.py");V=load("live_eval_test",R/"evaluate_executor.py")
class Tests(unittest.TestCase):
 def test_inspect(self):x=E.inspect();self.assertTrue(x["ok"]);self.assertFalse(x["mutation_performed"]);self.assertEqual(x["target_count"],1)
 def test_contract(self):d=json.loads((R/"IMMUTABLE-CONTRACT.json").read_text());seal=d.pop("contract_digest");self.assertEqual(seal,E.sha_bytes(E.canonical(d)));self.assertEqual(d["executor_sha256"],E.executor_sha256())
 def test_cases(self):x=V.evaluate();self.assertEqual(x["passed"],43);self.assertEqual(x["failed"],0);self.assertTrue(all(y["executed"] and y["evidence"] for y in x["results"]))
 def test_floors(self):d=json.loads((R/"evals/frozen-cases.json").read_text());self.assertGreaterEqual(len(d["positive"]),6);self.assertGreaterEqual(len(d["negative"]),12);self.assertGreaterEqual(len(d["adversarial"]),10)
 def test_engine_bound(self):self.assertEqual(E.ENGINE_SHA,"sha256:3914d44b5bc5fbb6be15f745c93f8820e2648549fa25df61bafc23814bee71c7")
 def test_cli_failure(self):self.assertNotEqual(E.disposition("apply",{"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False}),0)
if __name__=="__main__":unittest.main()
