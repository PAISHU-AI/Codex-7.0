import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/promote_portable_skill_tree.py"
SPEC = importlib.util.spec_from_file_location("handler", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class TreePromotionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.candidate = self.root / "candidate"
        (self.candidate / "agents").mkdir(parents=True)
        (self.candidate / "references").mkdir()
        (self.candidate / "scripts").mkdir()
        (self.candidate / "assets").mkdir()
        (self.candidate / "tests").mkdir()
        files = {
            "SKILL.md": "---\nname: demo-skill\ndescription: Explicit demo.\n---\n",
            "agents/openai.yaml": "policy:\n  allow_implicit_invocation: false\n",
            "references/schema.json": "{}\n",
            "scripts/diagnose.py": "print('ok')\n",
        }
        for relative, content in files.items():
            path = self.candidate / relative
            path.write_text(content)
            path.chmod(0o644)
        self.rows = MODULE.inventory(self.candidate)
        self.manifest = self.root / "manifest.json"
        self.manifest.write_text(json.dumps({
            "rights_scope": "personal-only",
            "mutation_authority": False,
            "tree_digest": MODULE.tree_digest(self.rows),
            "files": self.rows,
        }))
        self.target = self.root / "target"

    def tearDown(self):
        self.temporary.cleanup()

    def plan(self):
        return MODULE.build_plan(self.candidate, self.target, self.manifest)

    def plan_file(self):
        plan = self.plan()
        path = self.root / "plan.json"
        path.write_text(json.dumps(plan))
        return plan, path

    def authorization(self, plan, plan_file):
        path = self.root / "authorization.json"
        path.write_text(json.dumps({
            "schema_version": MODULE.AUTH_SCHEMA,
            "approved": True,
            "plan_id": plan["plan_id"],
            "plan_sha256": MODULE.fsha(plan_file),
            "target_root": str(self.target),
            "rights_scope": "personal-only",
        }))
        path.chmod(0o600)
        return path

    def test_manifest_defined_script_tree_is_ready(self):
        plan = self.plan()
        self.assertEqual(MODULE.validate_plan(plan), "ready")
        self.assertIn("scripts", plan["directories"])
        self.assertIn("scripts/diagnose.py", {row["path"] for row in plan["files"]})

    def test_user_approved_rich_web_skill_types_are_inventory_safe(self):
        files = {
            "assets/template.html": "<!doctype html><title>demo</title>\n",
            "assets/runtime.js": "globalThis.demo = true;\n",
            "scripts/build.mjs": "export const build = () => true;\n",
            "assets/theme.css": ":root { color-scheme: light; }\n",
            "tests/runtime_test.mjs": "if (!true) throw new Error('unreachable');\n",
        }
        for relative, content in files.items():
            path = self.candidate / relative
            path.write_text(content)
            path.chmod(0o644)
        rows = MODULE.inventory(self.candidate)
        observed = {row["path"] for row in rows}
        self.assertTrue(set(files).issubset(observed))

    def test_manifest_order_is_stable_for_nested_directory_and_sibling_file(self):
        (self.candidate / "assets/vendor").mkdir()
        (self.candidate / "assets/vendor/library.js").write_text("globalThis.library = true;\n")
        (self.candidate / "assets/vendor-manifest.json").write_text("{}\n")
        rows = MODULE.inventory(self.candidate)
        manifest = {
            "rights_scope": "personal-only",
            "mutation_authority": False,
            "tree_digest": MODULE.tree_digest(rows),
            "files": rows,
        }
        self.assertEqual(MODULE.validate_manifest(manifest, self.candidate), rows)

    def test_apply_parity_without_overwrite(self):
        plan, plan_file = self.plan_file()
        authorization = self.authorization(plan, plan_file)
        with mock.patch.object(MODULE, "_publish", lambda source, target: os.rename(source, target)):
            result = MODULE.apply(plan_file, authorization)
        self.assertEqual(result["file_count"], 4)
        self.assertEqual(MODULE.tree_digest(MODULE.inventory(self.target)), plan["candidate_tree_digest"])
        self.assertFalse(result["preexisting_deleted"])

    def test_plan_is_deterministic(self):
        self.assertEqual(self.plan()["plan_digest"], self.plan()["plan_digest"])

    def test_existing_target_and_target_symlink_are_rejected(self):
        self.target.mkdir()
        with self.assertRaises(MODULE.PromotionError):
            self.plan()
        self.target.rmdir()
        self.target.symlink_to(self.candidate, target_is_directory=True)
        with self.assertRaises(MODULE.PromotionError):
            self.plan()

    def test_extra_missing_and_hash_drift_are_rejected(self):
        extra = self.candidate / "references/extra.json"
        extra.write_text("{}")
        with self.assertRaises(MODULE.PromotionError):
            self.plan()
        extra.unlink()
        (self.candidate / "SKILL.md").unlink()
        with self.assertRaises(MODULE.PromotionError):
            MODULE.inventory(self.candidate)

    def test_source_symlink_is_rejected(self):
        source = self.candidate / "SKILL.md"
        source.unlink()
        source.symlink_to(self.candidate / "references/schema.json")
        with self.assertRaises(MODULE.PromotionError):
            MODULE.inventory(self.candidate)

    def test_path_escape_hidden_secret_and_unsafe_dir_are_rejected(self):
        for value in ("../x", ".hidden", "scripts/.cache.py", "scripts/api-token.py", "private/run.py", "scripts/run.sh"):
            with self.subTest(value=value), self.assertRaises(MODULE.PromotionError):
                MODULE._rel(value)

    def test_manifest_hash_drift_is_rejected(self):
        manifest = json.loads(self.manifest.read_text())
        manifest["files"][0]["sha256"] = "0" * 64
        self.manifest.write_text(json.dumps(manifest))
        with self.assertRaises(MODULE.PromotionError):
            self.plan()

    def test_special_file_and_case_conflict_are_rejected(self):
        fifo = self.candidate / "references/fifo.txt"
        os.mkfifo(fifo)
        try:
            with self.assertRaises(MODULE.PromotionError):
                MODULE.inventory(self.candidate)
        finally:
            fifo.unlink()
        manifest = json.loads(self.manifest.read_text())
        duplicate = dict(manifest["files"][1])
        duplicate["path"] = duplicate["path"].swapcase()
        manifest["files"].append(duplicate)
        with self.assertRaises(MODULE.PromotionError):
            MODULE.validate_manifest(manifest, self.candidate)

    def test_publish_race_never_overwrites(self):
        plan, plan_file = self.plan_file()
        authorization = self.authorization(plan, plan_file)

        def race(source, target):
            target.mkdir()
            raise FileExistsError()

        with mock.patch.object(MODULE, "_publish", race), self.assertRaises(OSError):
            MODULE.apply(plan_file, authorization)
        self.assertTrue(self.target.exists())

    def test_publish_failure_cleans_only_current_stage(self):
        plan, plan_file = self.plan_file()
        authorization = self.authorization(plan, plan_file)
        with mock.patch.object(MODULE, "_publish", side_effect=OSError("fail")), self.assertRaises(OSError):
            MODULE.apply(plan_file, authorization)
        self.assertFalse(self.target.exists())
        self.assertFalse(any(path.name.startswith(".tree-promotion-") for path in self.root.iterdir()))

    def test_rights_and_authorization_mode_are_enforced(self):
        manifest = json.loads(self.manifest.read_text())
        manifest["rights_scope"] = "public"
        self.manifest.write_text(json.dumps(manifest))
        with self.assertRaises(MODULE.PromotionError):
            self.plan()


if __name__ == "__main__":
    unittest.main()
