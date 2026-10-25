from datetime import date
import unittest

from paihang_kb.knowledge_os import (
    build_context_pack,
    governance_rerank,
    route_query,
    route_without_semantic,
)


def _row(**overrides):
    value = {
        "score": 0.02,
        "title": "退款时效",
        "source_uri": "file:///knowledge/source/policy.md",
        "owner": "售后负责人",
        "last_reviewed_at": date(2026, 8, 1),
        "content": "退款审核通过后按支付渠道原路退回。",
        "retrieval_channels": ["lexical"],
        "document_metadata": {
            "id": "FAQ-0042",
            "source_ref": ["source/policy.md"],
            "knowledge_types": ["fact", "action"],
            "valid_from": "2026-01-01",
            "valid_until": "2026-12-31",
        },
    }
    value.update(overrides)
    return value


class KnowledgeOSTests(unittest.TestCase):
    def test_auto_router_preserves_identifier_precision(self):
        route = route_query("请查 FAQ-0042")

        self.assertEqual(route.resolved_mode, "exact")
        self.assertEqual(route.channels, ("exact", "lexical"))
        self.assertFalse(route.requires_embedding)

    def test_auto_router_detects_relationship_question(self):
        route = route_query("退款政策和售后 SOP 有什么关联？")

        self.assertEqual(route.resolved_mode, "relationship")
        self.assertEqual(route.channels[0], "relationship")
        self.assertTrue(route.requires_embedding)

    def test_embedding_fallback_keeps_local_channels(self):
        route = route_without_semantic(
            route_query("客户退款应该怎么处理"), "embedding_unavailable"
        )

        self.assertNotIn("semantic", route.channels)
        self.assertIn("lexical", route.channels)
        self.assertIn("embedding_unavailable", route.reasons)

    def test_governance_rerank_marks_expired_source_ineligible(self):
        expired = _row(
            title="旧政策",
            document_metadata={
                "source_ref": ["source/old.md"],
                "knowledge_types": ["fact"],
                "valid_until": "2025-12-31",
            },
        )

        ranked = governance_rerank([expired, _row()], as_of=date(2026, 8, 12))

        self.assertEqual(ranked[0]["title"], "退款时效")
        self.assertFalse(ranked[1]["governance_eligible"])
        self.assertIn("expired", ranked[1]["verification_issues"])

    def test_context_pack_is_bounded_cited_and_non_executing(self):
        ranked = governance_rerank([_row()], as_of=date(2026, 8, 12))

        pack = build_context_pack(
            query="退款多久",
            task="回答客服问题",
            route=route_query("退款多久"),
            results=ranked,
            consumer_profile="digital_employee",
            max_context_chars=1000,
            as_of=date(2026, 8, 12),
        )

        self.assertEqual(pack["schema_version"], "paihang-context-pack/v1")
        self.assertFalse(pack["authority"]["retrieval_projection_is_authority"])
        self.assertEqual(pack["context_items"][0]["citation_id"], "S1")
        self.assertTrue(pack["citations"][0]["source_uri"].endswith("policy.md"))
        self.assertFalse(pack["constraints"]["execution_authority"])
        self.assertTrue(pack["constraints"]["human_approval_required"])
        self.assertTrue(pack["review"]["required"])

    def test_context_pack_rejects_unknown_consumer(self):
        with self.assertRaisesRegex(ValueError, "unsupported consumer"):
            build_context_pack(
                query="退款多久",
                task="回答",
                route=route_query("退款多久"),
                results=[],
                consumer_profile="unbounded-agent",
            )


if __name__ == "__main__":
    unittest.main()
