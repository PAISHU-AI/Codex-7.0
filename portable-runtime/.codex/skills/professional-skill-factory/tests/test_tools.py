"""Regression tests for the factory's local utilities; NOT LLM behavior tests."""
from __future__ import annotations

import hashlib
import importlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))


class ToolTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue((SCRIPTS / "validate_skill.py").is_file(),
                        "Structural validator is not implemented yet")
        self.assertTrue((SCRIPTS / "package_skill.py").is_file(),
                        "ZIP packager is not implemented yet")
        self.validator = importlib.import_module("validate_skill")
        self.packager = importlib.import_module("package_skill")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "demo-skill"
        self.root.mkdir()
        self.write_skill()

    def write_skill(self, front=None, body="# Demo\n\nRead the user's text and return a summary.\n"):
        front = front if front is not None else "name: demo-skill\ndescription: Summarizes text when a summary is requested.\n"
        (self.root / "SKILL.md").write_text("---\n" + front + "---\n\n" + body, encoding="utf-8")

    def check(self):
        return self.validator.validate_skill(self.root)

    def test_minimal_valid_skill(self):
        self.assertTrue(self.check()["ok"])

    def test_missing_skill_file(self):
        (self.root / "SKILL.md").unlink()
        self.assertFalse(self.check()["ok"])

    def test_invalid_names(self):
        for name in ["Demo", "a--b", "-demo", "demo-", "a" * 65, "bad_name"]:
            with self.subTest(name=name):
                self.write_skill(f"name: {name}\ndescription: Valid description.\n")
                self.assertFalse(self.check()["ok"])

    def test_folder_name_mismatch(self):
        self.write_skill("name: another-skill\ndescription: Valid description.\n")
        self.assertFalse(self.check()["ok"])

    def test_missing_description(self):
        self.write_skill("name: demo-skill\n")
        self.assertFalse(self.check()["ok"])

    def test_description_length_limit(self):
        self.write_skill("name: demo-skill\ndescription: " + "中" * 1024 + "\n")
        self.assertTrue(self.check()["ok"])
        self.write_skill("name: demo-skill\ndescription: " + "中" * 1025 + "\n")
        self.assertFalse(self.check()["ok"])

    def test_non_string_description(self):
        for value in ["true", "123", "[a, b]", "{}", "null", '"   "']:
            with self.subTest(value=value):
                self.write_skill(f"name: demo-skill\ndescription: {value}\n")
                self.assertFalse(self.check()["ok"])

    def test_duplicate_yaml_keys(self):
        self.write_skill("name: demo-skill\nname: hidden-name\ndescription: Test.\n")
        self.assertFalse(self.check()["ok"])

    def test_unsafe_yaml_tag(self):
        self.write_skill("name: demo-skill\ndescription: !!python/object:os.system {}\n")
        self.assertFalse(self.check()["ok"])

    def test_metadata_values_must_be_strings(self):
        self.write_skill('name: demo-skill\ndescription: Test.\nmetadata:\n  version: "1.0.0"\n')
        self.assertTrue(self.check()["ok"])
        self.write_skill("name: demo-skill\ndescription: Test.\nmetadata:\n  version: 1.0\n")
        self.assertFalse(self.check()["ok"])

    def test_compatibility_length(self):
        self.write_skill("name: demo-skill\ndescription: Test.\ncompatibility: " + "x" * 501 + "\n")
        self.assertFalse(self.check()["ok"])

    def test_unknown_field_is_warning(self):
        self.write_skill("name: demo-skill\ndescription: Test.\ncustom: extra\n")
        result = self.check()
        self.assertTrue(result["ok"])
        self.assertTrue(result["warnings"])

    def test_empty_body(self):
        self.write_skill(body="  \n")
        self.assertFalse(self.check()["ok"])

    def test_bom_rejected(self):
        path = self.root / "SKILL.md"
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
        self.assertFalse(self.check()["ok"])

    def test_invalid_utf8(self):
        (self.root / "SKILL.md").write_bytes(b"\xff\xfe")
        self.assertFalse(self.check()["ok"])

    def test_missing_linked_reference(self):
        self.write_skill(body="# Demo\nRead [rules](references/missing.md).\n")
        self.assertFalse(self.check()["ok"])

    def test_real_local_reference(self):
        (self.root / "references").mkdir()
        (self.root / "references" / "rules.md").write_text("# Rules\n", encoding="utf-8")
        self.write_skill(body="# Demo\nRead [rules](references/rules.md).\n")
        self.assertTrue(self.check()["ok"])

    def test_link_outside_root_rejected(self):
        (self.base / "outside.md").write_text("private", encoding="utf-8")
        self.write_skill(body="# Demo\nRead [outside](../outside.md).\n")
        self.assertFalse(self.check()["ok"])

    def test_fenced_template_links_are_not_resolved(self):
        self.write_skill(body="# Demo\n```markdown\n[template](not-created.md)\n```\n")
        self.assertTrue(self.check()["ok"])

    def test_json_syntax_checked(self):
        (self.root / "case.json").write_text("{broken", encoding="utf-8")
        self.assertFalse(self.check()["ok"])

    def test_python_syntax_checked_without_execution(self):
        (self.root / "broken.py").write_text("def broken(:\n", encoding="utf-8")
        self.assertFalse(self.check()["ok"])

    def test_python_is_not_executed(self):
        (self.root / "script.py").write_text('raise RuntimeError("must never execute")\n', encoding="utf-8")
        self.assertTrue(self.check()["ok"])

    def test_symlink_file_rejected(self):
        outside = self.base / "outside.txt"
        outside.write_text("private", encoding="utf-8")
        (self.root / "linked.txt").symlink_to(outside)
        self.assertFalse(self.check()["ok"])

    def test_case_collisions_rejected(self):
        (self.root / "Example.txt").write_text("a", encoding="utf-8")
        (self.root / "example.txt").write_text("b", encoding="utf-8")
        if (self.root / "Example.txt").samefile(self.root / "example.txt"):
            self.skipTest("case-insensitive filesystem cannot represent two colliding names")
        self.assertFalse(self.check()["ok"])

    def test_zip_single_root_crc_and_hash(self):
        out = self.base / "delivery.zip"
        result = self.packager.package_skill(self.root, out)
        self.assertTrue(out.is_file())
        self.assertEqual(result["sha256"], hashlib.sha256(out.read_bytes()).hexdigest())
        with zipfile.ZipFile(out) as archive:
            self.assertIsNone(archive.testzip())
            self.assertIn("demo-skill/SKILL.md", archive.namelist())
            self.assertTrue(all(n.startswith("demo-skill/") for n in archive.namelist()))
            archive.extractall(self.base / "extracted")
        self.assertTrue(self.validator.validate_skill(self.base / "extracted" / "demo-skill")["ok"])

    def test_package_excludes_local_and_secret_named_files(self):
        (self.root / ".env").write_text("TOKEN=synthetic-test", encoding="utf-8")
        (self.root / "credentials.json").write_text('{"fake":true}', encoding="utf-8")
        (self.root / ".git").mkdir()
        (self.root / ".git" / "config").write_text("private", encoding="utf-8")
        (self.root / "old.zip").write_bytes(b"not-a-real-archive")
        (self.root / "__pycache__").mkdir()
        (self.root / "__pycache__" / "test.pyc").write_bytes(b"cache")
        out = self.base / "clean.zip"
        result = self.packager.package_skill(self.root, out)
        with zipfile.ZipFile(out) as archive:
            self.assertEqual(archive.namelist(), ["demo-skill/SKILL.md"])
        self.assertTrue(result["excluded"])

    def test_invalid_skill_not_packaged(self):
        self.write_skill("name: Bad-Name\ndescription: Test.\n")
        out = self.base / "invalid.zip"
        with self.assertRaises(ValueError):
            self.packager.package_skill(self.root, out)
        self.assertFalse(out.exists())

    def test_refuses_overwrite(self):
        out = self.base / "existing.zip"
        out.write_bytes(b"keep-me")
        with self.assertRaises(FileExistsError):
            self.packager.package_skill(self.root, out)
        self.assertEqual(out.read_bytes(), b"keep-me")

    def test_refuses_output_inside_source(self):
        with self.assertRaises(ValueError):
            self.packager.package_skill(self.root, self.root / "nested.zip")
        self.assertFalse((self.root / "nested.zip").exists())

    def test_reproducible_zip_in_same_environment(self):
        a = self.packager.package_skill(self.root, self.base / "a.zip")
        b = self.packager.package_skill(self.root, self.base / "b.zip")
        self.assertEqual(a["sha256"], b["sha256"])

    def test_binary_assets_preserved(self):
        data = bytes(range(256))
        (self.root / "sample.bin").write_bytes(data)
        out = self.base / "binary.zip"
        self.packager.package_skill(self.root, out)
        with zipfile.ZipFile(out) as archive:
            self.assertEqual(archive.read("demo-skill/sample.bin"), data)


class TestMethodologyCompilerArchitecture(unittest.TestCase):
    def test_skill_declares_methodology_compiler_pipeline(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('方法论建模', text)
        self.assertIn('0→1', text)
        self.assertIn('1→100', text)
        self.assertIn('references/methodology-compiler.md', text)

    def test_entry_contains_methodology_gate_without_external_prompt(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('方法论门', text)
        self.assertIn('不得把结构完整当成方法论成立', text)

    def test_methodology_reference_exists_with_feedback_loop(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / 'references' / 'methodology-compiler.md').read_text(encoding='utf-8')
        for term in ['问题定义', '关键变量', '决策逻辑', '边界条件', '反馈闭环', '人类裁决点']:
            self.assertIn(term, text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
