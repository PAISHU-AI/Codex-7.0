import unittest,json,copy
from pathlib import Path
import prepare_audit as a
class TemplateContract(unittest.TestCase):
    def sample(self):
        return ([{'id':'G14','status':'pass','evidence_ids':['EV-G14-ONE','EV-G14-TWO']}],[{'id':'EV-G14-ONE','domain':'G14'},{'id':'EV-G14-TWO','domain':'G14'}],[{'evidence_id':x,'currentness':'fresh_this_audit','claim_scope':'static_contract'} for x in ['EV-G14-ONE','EV-G14-TWO']])
    def test_unique_preserves_first_order(self):self.assertEqual(a.unique_order(['b','a','b','c','a']),['b','a','c'])
    def test_typed_current_refs_positive(self):self.assertEqual(a.check_typed_refs(*self.sample()),[])
    def test_duplicate_G14_refs_rejected(self):
        d,e,b=self.sample();d[0]['evidence_ids'].append('EV-G14-ONE');self.assertTrue(any('duplicate evidence refs' in s for s in a.check_typed_refs(d,e,b)))
    def test_duplicate_evidence_rows_rejected(self):
        d,e,b=self.sample();e.append(e[0]);self.assertIn('duplicate evidence IDs',a.check_typed_refs(d,e,b))
    def test_wrong_domain_rejected(self):
        d,e,b=self.sample();e[1]['domain']='G13';self.assertTrue(any('wrong evidence domain' in s for s in a.check_typed_refs(d,e,b)))
    def test_history_cannot_make_current_pass(self):
        d,e,b=self.sample();b[1]['currentness']='history_only';self.assertTrue(any('history-only' in s for s in a.check_typed_refs(d,e,b)))
    def test_historical_reuse_needs_new_review(self):
        d,e,b=self.sample();b[1]['currentness']='historical_reviewed_current';self.assertTrue(any('revalidation missing' in s for s in a.check_typed_refs(d,e,b)));b[1]['fresh_review_evidence_id']='EV-G14-ONE';self.assertEqual(a.check_typed_refs(d,e,b),[])
    def test_draft_not_ready_and_old_ID_rejected(self):
        value=json.loads((a.HERE/'INPUT-CONTRACT.json').read_text());errors=a.validate_input(value);self.assertTrue(any('not ready' in s for s in errors));value['audit_id']='audit-20260930-132710';self.assertTrue(any('pre/post' in s for s in a.validate_input(value)))
    def test_external_proof_identity_rejected(self):
        with self.assertRaisesRegex(ValueError,'containment'):a.bound_file(Path('/private/tmp/not-an-audit-proof'),'0'*64)
if __name__=='__main__':unittest.main(verbosity=2)
