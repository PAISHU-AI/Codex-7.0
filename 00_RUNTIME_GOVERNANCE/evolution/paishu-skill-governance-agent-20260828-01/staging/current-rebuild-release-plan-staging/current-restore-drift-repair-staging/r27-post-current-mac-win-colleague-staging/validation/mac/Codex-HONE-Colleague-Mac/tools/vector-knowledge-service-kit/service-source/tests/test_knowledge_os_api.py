from datetime import date
import unittest
from unittest.mock import Mock, patch

from paihang_kb import main


class KnowledgeOSAPITests(unittest.TestCase):
    def setUp(self):
        self.row = {
            "score": 0.02,
            "title": "退款政策",
            "source_uri": "file:///source/policy.md",
            "owner": "售后负责人",
            "last_reviewed_at": date(2026, 8, 1),
            "content": "退款按原支付渠道退回。",
            "retrieval_channels": ["exact"],
            "document_metadata": {
                "source_ref": ["source/policy.md"],
                "knowledge_types": ["fact", "action"],
            },
        }

    @patch.object(main.db, "record_read_event")
    @patch.object(main.db, "search_chunks")
    @patch.object(main, "get_embedding_engine")
    def test_exact_route_does_not_call_embedding(self, embedding, search_chunks, _record):
        search_chunks.return_value = [self.row]
        payload = main.SearchRequest(query="FAQ-0042", retrieval_mode="auto")

        response = main._execute_search(payload, "test")

        embedding.assert_not_called()
        self.assertEqual(response["query_route"]["resolved_mode"], "exact")
        self.assertEqual(search_chunks.call_args.kwargs["retrieval_channels"], ["exact", "lexical"])

    @patch.object(main.db, "record_read_event")
    @patch.object(main.db, "search_chunks")
    @patch.object(main, "get_embedding_engine")
    def test_auto_hybrid_reports_embedding_fallback(self, embedding, search_chunks, _record):
        engine = Mock()
        engine.query.side_effect = RuntimeError("provider unavailable")
        embedding.return_value = engine
        search_chunks.return_value = [self.row]
        payload = main.SearchRequest(query="客户退款应该怎么办", retrieval_mode="auto")

        response = main._execute_search(payload, "test")

        self.assertTrue(response["fallback"]["applied"])
        self.assertNotIn("semantic", search_chunks.call_args.kwargs["retrieval_channels"])

    @patch.object(main.db, "record_read_event")
    @patch.object(main, "get_embedding_engine")
    def test_explicit_semantic_failure_is_not_hidden(self, embedding, _record):
        engine = Mock()
        engine.query.side_effect = RuntimeError("provider unavailable")
        embedding.return_value = engine
        payload = main.SearchRequest(query="自然语言问题", retrieval_mode="semantic")

        with self.assertRaisesRegex(RuntimeError, "provider unavailable"):
            main._execute_search(payload, "test")

    @patch.object(main, "_execute_search")
    def test_context_endpoint_compiles_typed_pack(self, execute):
        execute.return_value = {"fallback": None, "results": [self.row]}
        payload = main.ContextCompileRequest(
            query="退款多久",
            task="回答客服问题",
            consumer_profile="qa",
            as_of=date(2026, 8, 12),
        )

        response = main.compile_context(payload, "test")

        self.assertEqual(response["schema_version"], "paihang-context-pack/v1")
        self.assertFalse(response["constraints"]["execution_authority"])
        self.assertEqual(response["citations"][0]["source_uri"], "file:///source/policy.md")


if __name__ == "__main__":
    unittest.main()
