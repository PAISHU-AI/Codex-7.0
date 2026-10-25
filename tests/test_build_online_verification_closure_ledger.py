import unittest

from scripts import build_online_verification_closure_ledger as subject


class OnlineVerificationClosureLedgerTests(unittest.TestCase):
    def test_closes_lead_and_no_lead_documents_without_activation(self):
        base = {"title": "T", "asset_path": "A", "document_path": "A/10_知识文档_KB/x.md", "access_tier": "internal"}
        workset = {
            "pending_documents": 3,
            "documents": [
                dict(base, knowledge_id="K1", online_leads_present=True),
                dict(base, knowledge_id="K2", online_leads_present=True),
                dict(base, knowledge_id="K3", online_leads_present=False),
            ],
        }
        queue = {"documents": [
            {"knowledge_id": "K1", "priority": "P1_official_authority"},
            {"knowledge_id": "K2", "priority": "P2_first_party"},
        ]}
        p1 = {"input_priority": "P1_official_authority", "document_count": 1, "disposition_complete": 1}
        p2 = {"input_priority": "P2_first_party", "document_count": 1, "disposition_complete": 1}
        result = subject.build(workset, queue, p1, p2, "2026-09-22")
        self.assertEqual(3, result["disposition_complete"])
        self.assertEqual({"keep_review": 3, "activate": 0}, result["decision_counts"])
        self.assertFalse(result["vector_changed"])

    def test_refuses_unclosed_manual_priority(self):
        workset = {"pending_documents": 1, "documents": [{
            "knowledge_id": "K1", "title": "T", "asset_path": "A",
            "document_path": "A/x.md", "access_tier": "internal", "online_leads_present": True,
        }]}
        queue = {"documents": [{"knowledge_id": "K1", "priority": "P1_official_authority"}]}
        p1 = {"input_priority": "P1_official_authority", "document_count": 1, "disposition_complete": 0}
        p2 = {"input_priority": "P2_first_party", "document_count": 0, "disposition_complete": 0}
        with self.assertRaisesRegex(ValueError, "P1 disposition is not closed"):
            subject.build(workset, queue, p1, p2, "2026-09-22")


if __name__ == "__main__":
    unittest.main()
