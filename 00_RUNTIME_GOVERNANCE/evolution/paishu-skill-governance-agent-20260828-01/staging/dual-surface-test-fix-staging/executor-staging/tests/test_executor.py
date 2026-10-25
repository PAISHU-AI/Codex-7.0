import hashlib,importlib.util,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module
E=load("dual_executor_test",ROOT/"exact1_dual_surface_executor.py");V=load("dual_evaluator_test",ROOT/"evaluate_executor.py")
class ExecutorTests(unittest.TestCase):
 def test_real_inspect_zero_write(self):
  result=E.inspect();self.assertTrue(result["ok"]);self.assertEqual(result["target_count"],1);self.assertFalse(result["mutation_performed"])
 def test_real_contract_digest_and_schema(self):
  value=json.loads((ROOT/"IMMUTABLE-CONTRACT.json").read_text());digest=value.pop("contract_digest");self.assertEqual(digest,E.sha_bytes(E.canonical(value)));self.assertEqual(value["schema_version"],E.CONTRACT_SCHEMA)
 def test_all_cases_actual_and_green(self):
  result=V.evaluate();self.assertEqual(result["passed"],43);self.assertEqual(result["failed"],0);self.assertTrue(all(row["executed"] and row["evidence"] for row in result["results"]));self.assertEqual(len({row["id"] for row in result["results"]}),43)
 def test_case_floors(self):
  value=json.loads((ROOT/"evals/frozen-cases.json").read_text());self.assertGreaterEqual(len(value["positive"]),6);self.assertGreaterEqual(len(value["negative"]),12);self.assertGreaterEqual(len(value["adversarial"]),10)
 def test_no_placeholder_or_dead_multitarget_code(self):
  text=(ROOT/"evaluate_executor.py").read_text();self.assertNotIn('return {"ok":True',text);source=(ROOT/"exact1_dual_surface_executor.py").read_text();self.assertNotIn("exact17",source);self.assertNotIn("create_absent",source);self.assertNotIn("directory_bindings",source)
 def test_cli_failure_nonzero(self):self.assertNotEqual(E.disposition("apply",{"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False}),0)
if __name__=="__main__":unittest.main()
