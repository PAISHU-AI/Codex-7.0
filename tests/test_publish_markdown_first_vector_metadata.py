from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts import publish_markdown_first_vector_metadata as publish


class PublishMarkdownFirstVectorMetadataTests(unittest.TestCase):
    def test_reads_frontmatter(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "one.md"
            path.write_text("---\ntitle: One\nknowledge_types: [fact]\n---\nBody\n", encoding="utf-8")
            self.assertEqual("One", publish.frontmatter(path)["title"])

    def test_rejects_missing_frontmatter(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "one.md"
            path.write_text("Body\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                publish.frontmatter(path)


if __name__ == "__main__":
    unittest.main()
