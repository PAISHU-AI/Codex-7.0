import unittest

from paihang_kb.chunking import chunk_text, normalize_text


class ChunkingTests(unittest.TestCase):
    def test_normalizes_whitespace(self):
        self.assertEqual(normalize_text("a  b\r\n\r\n\r\nc"), "a b\n\nc")

    def test_chunks_keep_text_and_overlap(self):
        source = "\n\n".join(f"第 {index} 段内容，包含可检索的完整语义。" * 12 for index in range(10))
        chunks = chunk_text(source, max_chars=240, overlap_chars=40)
        self.assertGreater(len(chunks), 1)
        self.assertEqual(chunks[0].index, 0)
        self.assertEqual(chunks[-1].index, len(chunks) - 1)
        self.assertTrue(all(chunk.approximate_tokens > 0 for chunk in chunks))
        self.assertIn("可检索", " ".join(chunk.content for chunk in chunks))

    def test_rejects_invalid_chunk_config(self):
        with self.assertRaises(ValueError):
            chunk_text("内容", max_chars=128, overlap_chars=128)


if __name__ == "__main__":
    unittest.main()
