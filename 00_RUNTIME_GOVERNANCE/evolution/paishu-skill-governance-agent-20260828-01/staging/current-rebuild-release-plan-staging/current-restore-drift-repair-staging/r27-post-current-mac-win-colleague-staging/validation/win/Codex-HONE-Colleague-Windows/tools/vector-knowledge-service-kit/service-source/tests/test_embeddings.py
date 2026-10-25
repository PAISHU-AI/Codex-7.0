import json
import unittest

from paihang_kb.config import Settings
from paihang_kb.embeddings import EmbeddingEngine


def _settings(**overrides):
    values = {
        "database_url": "postgresql://user:pass@127.0.0.1:5432/db",
        "api_token": "token",
        "host": "127.0.0.1",
        "port": 8765,
        "default_collection": "paihang-global-v4-siliconflow-qwen3-text06b",
        "embedding_provider": "siliconflow",
        "embedding_model": "Qwen/Qwen3-Embedding-0.6B",
        "embedding_dimensions": 3,
        "embedding_device": "cpu",
        "embedding_local_files_only": False,
        "embedding_query_prefix": "",
        "embedding_passage_prefix": "",
        "embedding_api_url": "https://api.siliconflow.cn/v1/embeddings",
        "embedding_api_key": "sf-test-key",
        "embedding_request_timeout_seconds": 120,
    }
    values.update(overrides)
    return Settings(**values)


class _Response:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class SiliconFlowEmbeddingTests(unittest.TestCase):
    def test_siliconflow_embeddings_are_ordered_and_dimension_checked(self):
        captured = {}

        def fake_urlopen(request, timeout):
            captured["url"] = request.full_url
            captured["timeout"] = timeout
            captured["headers"] = dict(request.header_items())
            captured["payload"] = json.loads(request.data.decode("utf-8"))
            return _Response(
                {
                    "object": "list",
                    "model": "Qwen/Qwen3-Embedding-0.6B",
                    "data": [
                        {"object": "embedding", "embedding": [4, 5, 6], "index": 1},
                        {"object": "embedding", "embedding": [1, 2, 3], "index": 0},
                    ],
                    "usage": {"total_tokens": 8},
                }
            )

        import paihang_kb.embeddings as embedding_module

        original_urlopen = embedding_module.urlopen
        embedding_module.urlopen = fake_urlopen
        try:
            engine = EmbeddingEngine(_settings())
            vectors = engine.passages(["first", "second"])
        finally:
            embedding_module.urlopen = original_urlopen

        self.assertEqual(vectors, [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
        self.assertEqual(captured["url"], "https://api.siliconflow.cn/v1/embeddings")
        self.assertEqual(captured["timeout"], 120)
        self.assertEqual(captured["headers"]["Authorization"], "Bearer sf-test-key")
        self.assertEqual(
            captured["payload"],
            {
                "model": "Qwen/Qwen3-Embedding-0.6B",
                "input": ["first", "second"],
                "encoding_format": "float",
                "dimensions": 3,
            },
        )

    def test_siliconflow_requires_api_key(self):
        engine = EmbeddingEngine(_settings(embedding_api_key=None))

        with self.assertRaisesRegex(RuntimeError, "EMBEDDING_API_KEY"):
            engine.query("hello")


if __name__ == "__main__":
    unittest.main()
