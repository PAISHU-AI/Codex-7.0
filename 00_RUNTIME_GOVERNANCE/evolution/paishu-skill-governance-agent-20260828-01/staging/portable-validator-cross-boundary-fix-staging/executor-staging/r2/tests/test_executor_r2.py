from __future__ import annotations
import importlib.util,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
E=load("e3",ROOT/"exact1_validator_fix_executor_r2.py");V=load("v3",ROOT/"evaluate_executor_r2.py")
class Tests(unittest.TestCase):
 def test_inspect_zero_write(self):r=E.inspect();self.assertEqual(r["target_count"],1);self.assertFalse(r["mutation_performed"]);self.assertEqual(r["partial_full_validator_lineage"],"sealed_legacy_errors=2,candidate_errors=0")
 def test_cases(self):
  r=V.evaluate();self.assertEqual(r["executed_count"],36);self.assertEqual(r["passed"],36);self.assertEqual(r["failed"],0);self.assertTrue(all(x["executed"] and x.get("evidence") for x in r["results"]));self.assertEqual(len({x["id"] for x in r["results"]}),36)
 def test_terminal_t1(self):self.assertTrue(str(E.ORDERED_TARGETS[-1]).endswith("test_progressive_routing.py"))
 def test_cli_failure_nonzero(self):self.assertNotEqual(E.disposition("apply",{"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False}),0)
 def test_executor_source_has_no_exact17_or_dead_create_code(self):
  text=(ROOT/"exact1_validator_fix_executor_r2.py").read_text();
  for marker in ("exact3","DIRECTORY_SUFFIXES","directory_bindings","create_bound_directories","create_absent","publish_no_overwrite","ctypes"):self.assertNotIn(marker,text)
 def test_no_placeholder_ok_true_branch(self):self.assertNotIn("elif cls==",(ROOT/"evaluate_executor_r2.py").read_text())
if __name__=="__main__":unittest.main()
