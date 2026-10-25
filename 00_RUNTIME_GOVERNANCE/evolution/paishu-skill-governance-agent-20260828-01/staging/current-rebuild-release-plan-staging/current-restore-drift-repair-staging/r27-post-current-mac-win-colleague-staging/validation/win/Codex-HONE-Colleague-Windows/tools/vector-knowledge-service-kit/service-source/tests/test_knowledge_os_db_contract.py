from contextlib import contextmanager
from datetime import date
import re
import unittest

from paihang_kb import db


class _Result:
    def __init__(self, *, one=None, many=None):
        self._one = one
        self._many = many or []

    def fetchone(self):
        return self._one

    def fetchall(self):
        return self._many


class _Connection:
    def __init__(self):
        self.search_sql = ""
        self.search_parameters = ()

    @contextmanager
    def transaction(self):
        yield

    def execute(self, statement, parameters=()):
        if "FROM kb_collections" in statement and "WHERE slug" in statement:
            return _Result(
                one={"id": "collection-id", "slug": "test", "embedding_model": "test", "embedding_dimensions": 3}
            )
        self.search_sql = statement
        self.search_parameters = parameters
        return _Result(many=[])


class KnowledgeOSDatabaseContractTests(unittest.TestCase):
    def test_all_retrieval_channels_build_a_bound_query(self):
        connection = _Connection()

        @contextmanager
        def fake_connection():
            yield connection

        original = db.connection
        db.connection = fake_connection
        try:
            results = db.search_chunks(
                collection_slug="test",
                query="FAQ-0042 和 SOP-0012 的关系",
                query_embedding=[0.1, 0.2, 0.3],
                retrieval_channels=["exact", "lexical", "semantic", "relationship"],
                top_k=5,
                access_tiers=["internal"],
                metadata_filter=None,
                knowledge_types=["fact", "action"],
                as_of=date(2026, 8, 12),
                actor="test",
            )
        finally:
            db.connection = original

        self.assertEqual(results, [])
        placeholders = re.findall(r"(?<!%)%s", connection.search_sql)
        self.assertEqual(len(placeholders), len(connection.search_parameters))
        self.assertIn("relationship_candidates", connection.search_sql)
        self.assertIn("retrieval_channels", connection.search_sql)
        self.assertIn("valid_from", connection.search_sql)
        self.assertIn("valid_until", connection.search_sql)

    def test_semantic_channel_requires_embedding(self):
        connection = _Connection()

        @contextmanager
        def fake_connection():
            yield connection

        original = db.connection
        db.connection = fake_connection
        try:
            with self.assertRaisesRegex(ValueError, "requires a query embedding"):
                db.search_chunks(
                    collection_slug="test",
                    query="自然语言问题",
                    query_embedding=None,
                    retrieval_channels=["semantic"],
                    top_k=5,
                    access_tiers=["internal"],
                    metadata_filter=None,
                    knowledge_types=None,
                    as_of=date(2026, 8, 12),
                    actor="test",
                )
        finally:
            db.connection = original


if __name__ == "__main__":
    unittest.main()
