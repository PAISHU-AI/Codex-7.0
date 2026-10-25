from contextlib import contextmanager
from datetime import date
import json
import os
import unittest
from unittest.mock import patch

import psycopg
from psycopg.rows import dict_row

from paishu_kb import db
from paishu_kb.lexical import chinese_query_terms


class QueryTermTests(unittest.TestCase):
    def test_mixed_and_repeated_terms(self):
        self.assertEqual(chinese_query_terms("产品SKU 产品 sku"), ["产品", "sku"])
        self.assertEqual(chinese_query_terms("付款阻力"), ["付款", "款阻", "阻力"])

    def test_no_cross_punctuation_or_sql_wildcards(self):
        self.assertEqual(chinese_query_terms("产品'%; --参数_"), ["产品", "参数"])
        self.assertNotIn("品参", chinese_query_terms("产品，参数"))

    def test_empty_single_character_and_non_chinese(self):
        for text in ("", " ", "?%_", "字", "English words"):
            self.assertEqual(chinese_query_terms(text), [])

    def test_bounded_and_deterministic(self):
        text = "".join(chr(0x4E00 + i) for i in range(1000))
        self.assertEqual(len(chinese_query_terms(text)), 128)
        self.assertEqual(chinese_query_terms(text), chinese_query_terms(text))

    def test_temporal_frequency_aliases_are_bidirectional_and_deduplicated(self):
        self.assertEqual(chinese_query_terms("每周，每月，每季"),
                         ["每周", "每月", "每季", "周度", "月度", "季度"])
        self.assertEqual(chinese_query_terms("周度，月度，季度"),
                         ["周度", "月度", "季度", "每周", "每月", "每季"])
        self.assertEqual(chinese_query_terms("每周，周度"), ["每周", "周度"])
        self.assertEqual(chinese_query_terms("每，周；月；季"), [])

    def test_temporal_expansion_respects_original_term_budget(self):
        text = "每周" + "".join(chr(0x4E00 + i) for i in range(150))
        terms = chinese_query_terms(text)
        self.assertEqual(len(terms), 128)
        self.assertNotIn("周度", terms)


class _Result:
    def fetchone(self):
        return {"id": "selected-collection"}


@unittest.skipUnless(os.environ.get("PAISHU_KB_TEST_DSN"), "set read-only PostgreSQL test DSN")
class ReadOnlySQLRecallTests(unittest.TestCase):
    """Execute production SQL over CTE fixtures; no schema/table/data writes."""

    def setUp(self):
        self.conn = psycopg.connect(
            os.environ["PAISHU_KB_TEST_DSN"], row_factory=dict_row,
            options="-c default_transaction_read_only=on -c statement_timeout=15000",
        )
        self.addCleanup(self.conn.close)
        self.docs = []
        self.chunks = []

    def add(self, name, *, title="退款争议处理", content=None, **overrides):
        doc = dict(id=name, external_id=name, title=title, source_uri="fixture://" + name,
                   metadata={"knowledge_type": "fact"}, access_tier="internal", owner="test",
                   last_reviewed_at="2026-09-30", updated_at="2026-09-30",
                   collection_id="selected-collection", status="active", enabled=True, content_hash="fixture-hash")
        chunk_active = overrides.pop("chunk_active", True)
        doc.update(overrides)
        self.docs.append(doc)
        self.chunks.append(dict(id=name, document_id=name, chunk_index=0,
                                content=content or ("背景材料。" * 500 + "退款争议需要核对付款记录。"),
                                active=chunk_active))

    def search(self, query, **kwargs):
        outer = self

        class FixtureConnection:
            def transaction(self):
                return outer.conn.transaction()

            def execute(self, statement, parameters=()):
                if "FROM kb_collections" in statement:
                    return _Result()
                prefix = """WITH kb_documents AS (
                  SELECT * FROM jsonb_to_recordset(%s::jsonb) AS d(
                    id text, external_id text, title text, source_uri text, metadata jsonb,
                    access_tier text, owner text, last_reviewed_at date, updated_at timestamptz,
                    collection_id text, status text, enabled boolean, content_hash text)
                ), kb_chunks AS (
                  SELECT c.*, NULL::vector AS embedding FROM jsonb_to_recordset(%s::jsonb) AS c(
                    id text, document_id text, chunk_index integer, content text, active boolean)
                ), eligible AS ("""
                assert statement.count("WITH eligible AS (") == 1
                statement = statement.replace("WITH eligible AS (", prefix, 1)
                return outer.conn.execute(statement, (json.dumps(outer.docs), json.dumps(outer.chunks), *parameters))

        @contextmanager
        def connection():
            yield FixtureConnection()

        with patch.object(db, "connection", connection):
            return db.search_chunks(
                collection_slug="fixture", query=query, query_embedding=None,
                retrieval_channels=kwargs.get("channels", ["lexical"]),
                top_k=kwargs.get("top_k", 5), access_tiers=["internal"],
                metadata_filter=kwargs.get("metadata_filter"),
                knowledge_types=kwargs.get("knowledge_types"),
                as_of=date(2026, 9, 30), actor="read-only-test",
            )

    def test_long_answer_recalled_and_unrelated_rejected(self):
        self.add("answer")
        self.add("other", title="天文观测", content="恒星光谱与星系距离")
        hits = self.search("客户发生退款争议，需要核对哪些付款记录？")
        self.assertEqual([r["external_id"] for r in hits], ["answer"])
        self.assertEqual(self.search("量子纠缠实验"), [])

    def test_security_state_collection_and_time_filters(self):
        self.add("allowed", metadata={"valid_from": "2026-09-30", "valid_until": "2026-09-30"})
        for name, change in (
            ("private", {"access_tier": "confidential"}),
            ("review", {"status": "review"}),
            ("disabled", {"enabled": False}),
            ("inactive-chunk", {"chunk_active": False}),
            ("other-collection", {"collection_id": "elsewhere"}),
            ("future", {"metadata": {"valid_from": "2026-10-01"}}),
            ("expired", {"metadata": {"valid_until": "2026-09-29"}}),
            ("nested-future", {"metadata": {"asset_metadata": {"valid_from": "2026-10-01"}}}),
            ("nested-expired", {"metadata": {"asset_metadata": {"valid_until": "2026-09-29"}}}),
        ):
            self.add(name, **change)
        self.assertEqual([r["external_id"] for r in self.search("退款争议")], ["allowed"])

    def test_metadata_and_type_filters(self):
        self.add("allowed", metadata={"knowledge_type": "fact", "topic": "billing"})
        self.add("wrong-type", metadata={"knowledge_type": "action", "topic": "billing"})
        self.add("wrong-topic", metadata={"knowledge_type": "fact", "topic": "other"})
        hits = self.search("退款争议", metadata_filter={"topic": "billing"}, knowledge_types=["fact"])
        self.assertEqual([r["external_id"] for r in hits], ["allowed"])

    def test_short_terms_empty_and_literal_special_characters(self):
        self.add("answer", content="核对付款记录。")
        self.assertEqual([r["external_id"] for r in self.search("退款")], ["answer"])
        for query in ("", " ", "%_", "字", "不存在' OR 1=1 --"):
            self.assertEqual(self.search(query), [], query)

    def test_english_trigram_unchanged(self):
        self.add("english", title="refund dispute", content="refund dispute")
        self.assertEqual([r["external_id"] for r in self.search("refund dispute")], ["english"])

    def test_exact_and_relationship_ties_have_stable_top_k(self):
        for name in ('z', 'c', 'b', 'a'):
            self.add(name)
        for channels in (["exact"], ["relationship"], ["exact", "relationship"]):
            with self.subTest(channels=channels):
                first = self.search("退款争议处理", channels=channels, top_k=2)
                second = self.search("退款争议处理", channels=channels, top_k=2)
                self.assertEqual([r['external_id'] for r in first], ['a', 'b'])
                self.assertEqual([r['external_id'] for r in second], ['a', 'b'])


if __name__ == "__main__":
    unittest.main()
