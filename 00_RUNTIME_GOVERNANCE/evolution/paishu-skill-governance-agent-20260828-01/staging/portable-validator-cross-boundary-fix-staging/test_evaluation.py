import hashlib,importlib.util,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parent
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
E=load("cross_eval_tests",R/"evaluate.py")
class Tests(unittest.TestCase):
 def test_case_floor_unique(self):c=json.loads((R/"evals/cases.json").read_text());self.assertGreaterEqual(len(c["positive"]),6);self.assertGreaterEqual(len(c["negative"]),8);self.assertGreaterEqual(len(c["adversarial"]),6);ids=sum(c.values(),[]);self.assertEqual(len(ids),len(set(ids)))
 def test_all_executed_evidence(self):r=E.evaluate();self.assertEqual((r["executed"],r["passed"],r["failed"]),(28,28,0));self.assertTrue(all(x["executed"] and x["evidence"] for x in r["results"]))
 def test_no_placeholder(self):self.assertNotIn('"ok":True,"executed":True,"evidence":{"check"',(R/"evaluate.py").read_text())
 def test_candidate_and_real_unchanged(self):self.assertEqual(hashlib.sha256((R/"candidate/test_progressive_routing.py").read_bytes()).hexdigest(),"1a67212b2d00fafbb4def402b28d299b8253d986b36307486d12cd992d1907c2");self.assertEqual(hashlib.sha256(Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_progressive_routing.py").read_bytes()).hexdigest(),"868fe73ad9c33dbe22edb1a2a259dba669c0b75568f742332d222a13d789e451")
if __name__=="__main__":unittest.main()
