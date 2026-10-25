import re
import unittest

from paishu_kb.chunking import chunk_text, normalize_text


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
        for size, overlap in ((127, 0), (128, -1), (128, 128), (128, 129)):
            with self.subTest(size=size, overlap=overlap), self.assertRaises(ValueError):
                chunk_text("内容", max_chars=size, overlap_chars=overlap)

    def test_long_sentence_after_short_sentence_is_bounded_and_preserved(self):
        source = "甲" * 200 + "。" + "乙" * 3000
        for overlap in (0, 180):
            with self.subTest(overlap=overlap):
                chunks = chunk_text(source, max_chars=1400, overlap_chars=overlap)
                self.assertTrue(all(len(c.content) <= 1400 for c in chunks))
                self.assertEqual(chunks[0].content, source[:201])
                if overlap == 0:
                    self.assertEqual("".join(c.content for c in chunks), source)

    def test_overlap_never_overflows_or_discards_the_next_unit(self):
        # Unique characters let suffix/prefix overlap be removed unambiguously.
        original = "".join(chr(0x4E00 + i) for i in range(1600))
        source = "\n\n".join(original[i:i + 240] for i in range(0, len(original), 240))
        for overlap in (0, 40, 239):
            with self.subTest(overlap=overlap):
                chunks = chunk_text(source, max_chars=240, overlap_chars=overlap)
                restored = ""
                for chunk in chunks:
                    self.assertLessEqual(len(chunk.content), 240)
                    text = re.sub(r"\s+", "", chunk.content)
                    shared = max((n for n in range(1, min(len(restored), len(text), overlap) + 1)
                                  if restored.endswith(text[:n])), default=0)
                    restored += text[shared:]
                self.assertEqual(restored, original)
                self.assertEqual(chunks, chunk_text(source, max_chars=240, overlap_chars=overlap))

    def test_long_unpunctuated_and_mixed_text_preserve_nonwhitespace(self):
        for source in ("连续正文" * 1300, "开头。" + "LongSentence" * 300 + "!尾段。",
                       "甲\n\n\n" + "乙" * 2500 + "\r\n\r\n末尾"):
            with self.subTest(length=len(source)):
                chunks = chunk_text(source, max_chars=128, overlap_chars=0)
                self.assertTrue(all(0 < len(c.content) <= 128 for c in chunks))
                self.assertEqual(re.sub(r"\s+", "", "".join(c.content for c in chunks)),
                                 re.sub(r"\s+", "", source))


if __name__ == "__main__":
    unittest.main()
