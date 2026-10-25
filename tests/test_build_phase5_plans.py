import hashlib,json,unittest
from pathlib import Path

P=Path(__file__).resolve().parents[1]
B=P/'knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase5-governance'

class Phase5PlanTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.q=json.loads((B/'queue.json').read_text());cls.o=json.loads((B/'owner-review-plan.json').read_text());cls.m=json.loads((B/'local-governance-mutation-plan.json').read_text())
 def test_counts(self):
  self.assertEqual(21,self.q['next_wave_count']);self.assertEqual({'accept_active':13,'deprecate':1,'keep_review':2,'request_source':5},self.o['recommendation_counts']);self.assertEqual(14,self.m['mutated_count']);self.assertEqual(7,self.m['unchanged_count'])
 def test_access_boundary(self):
  self.assertEqual({'confidential':4,'internal':9},self.o['accepted_access_counts']);self.assertTrue(all(not r['vector_publishable'] for r in self.o['documents'] if r['recommendation']=='accept_active' and r['access_tier']=='confidential'))
 def test_mutation_digest(self):
  payload={'owner_plan_digest':self.m['owner_plan_digest'],'mutated':self.m['mutated'],'unchanged':self.m['unchanged'],'reviewed_at':self.m['reviewed_at'],'review_due_at':self.m['review_due_at']};actual=hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest();self.assertEqual(actual,self.m['plan_digest'])

if __name__=='__main__':unittest.main()
