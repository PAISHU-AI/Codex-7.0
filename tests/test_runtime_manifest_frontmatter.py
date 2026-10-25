import importlib.util
from pathlib import Path
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("manifest_generator_under_test", PROJECT / "scripts/generate_runtime_governance_manifests.py")
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)

class ManifestFrontmatterTests(unittest.TestCase):
    def parse(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "SKILL.md"
            path.write_text(text, encoding="utf-8")
            return generator.frontmatter(path)

    def test_actual_kba_description_comes_from_current_source(self):
        path = PROJECT / "portable-runtime/.codex/skills/knowledge-base-architect/SKILL.md"
        source = path.read_text()
        expected = " ".join(line.strip() for line in source.split("description: >-\n", 1)[1].split("\nmetadata:", 1)[0].splitlines())
        result = generator.frontmatter(path)
        self.assertEqual(result["description"], expected)
        self.assertIn("增量更新先检索现有索引与来源", result["description"])
        self.assertIn("不自动写库、删除、发布", result["description"])
        self.assertNotEqual(result["description"], ">-")

    def test_actual_content_strategy_plain_multiline_is_complete(self):
        path = PROJECT / "portable-runtime/.codex/skills/content-strategy-master/SKILL.md"
        source = path.read_text()
        body = source.split("description: ", 1)[1].split("\nmetadata:", 1)[0]
        expected = " ".join(line.strip() for line in body.splitlines())
        self.assertEqual(generator.frontmatter(path)["description"], expected)
        self.assertTrue(expected.endswith("writing、naming、social media"))

    def test_plain_continuation_stops_at_top_level_mapping(self):
        result = self.parse("---\nname: demo\ndescription: first\n  second\nmetadata:\n  description: nested\n---\n")
        self.assertEqual(result["description"], "first second")

    def test_folded_scalar_joins_real_lines_and_preserves_colons(self):
        result = self.parse("---\nname: demo\ndescription: >-\n  第一行: 保留冒号。\n  第二行。\nmetadata:\n  description: shadow\n---\nBody\n")
        self.assertEqual(result["description"], "第一行: 保留冒号。 第二行。")

    def test_literal_scalar_preserves_line_breaks(self):
        result = self.parse("---\nname: demo\ndescription: |-\n  one\n  two\n---\n")
        self.assertEqual(result["description"], "one\ntwo")

    def test_nested_metadata_cannot_supply_or_shadow_description(self):
        result = self.parse("---\nname: demo\nmetadata:\n  description: not-top-level\n---\ndescription: body-only\n")
        self.assertNotIn("description", result)

    def test_empty_folded_scalar_rejected_instead_of_marker_output(self):
        with self.assertRaisesRegex(ValueError, "Empty frontmatter block"):
            self.parse("---\nname: demo\ndescription: >-\nmetadata:\n  version: v1\n---\n")

    def test_missing_frontmatter_never_parses_body(self):
        self.assertEqual(self.parse("# Demo\ndescription: body-only\n"), {})

    def test_quoted_description_and_crlf(self):
        result = self.parse("---\r\nname: demo\r\ndescription: \"完整: quoted\"\r\n---\r\n")
        self.assertEqual(result["description"], "完整: quoted")

if __name__ == "__main__":
    unittest.main()
