from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/build_owner_capsule.py"
SPEC = importlib.util.spec_from_file_location("build_owner_capsule", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def empty_spec() -> dict:
    return {
        "schema_version": MODULE.SPEC_SCHEMA,
        "authority_map": {"portable": "/portable", "live": "/live"},
        "assets": {category: [] for category in MODULE.CATEGORIES},
    }


def asset(path: Path, category: str, *, name: str | None = None) -> dict:
    restorable, archive_only, reprovision_only = MODULE.category_flags(category)
    value = {
        "path": str(path),
        "restorable": restorable,
        "archive_only": archive_only,
        "reprovision_only": reprovision_only,
    }
    if name is not None:
        value["name"] = name
    return value


def write_spec(root: Path, value: dict) -> tuple[Path, dict, str]:
    path = root / "capsule-spec.json"
    path.write_text(json.dumps(value), encoding="utf-8")
    loaded, digest = MODULE.read_spec(path)
    return path, loaded, digest


def approval(plan: dict) -> dict:
    return {
        "schema_version": MODULE.APPROVAL_SCHEMA,
        "approved": True,
        "action_class": "A4",
        "spec_digest": plan["spec_digest"],
        "plan_digest": plan["plan_digest"],
        "output_realpath": plan["output_realpath"],
        "data_leaves_device": False,
        "approval_digest": plan["required_approval_digest"],
    }


class BuildOwnerCapsuleTests(unittest.TestCase):
    def test_inventory_reports_required_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "runtime.txt"
            source.write_text("runtime-state", encoding="utf-8")
            value = empty_spec()
            value["assets"]["runtime_paths"] = [asset(source, "runtime_paths")]
            _, loaded, spec_digest = write_spec(root, value)

            inventory = MODULE.inventory_spec(loaded, spec_digest)
            item = inventory["assets"]["runtime_paths"][0]
            self.assertEqual(inventory["categories"], list(MODULE.CATEGORIES))
            self.assertEqual(item["realpath"], str(source.resolve()))
            self.assertTrue(item["exists"])
            self.assertEqual(item["type"], "file")
            self.assertEqual(item["size"], len(b"runtime-state"))
            self.assertRegex(item["sha256"], r"^sha256:[0-9a-f]{64}$")
            self.assertEqual(item["freshness"]["status"], "observed")
            self.assertTrue(item["restorable"])
            self.assertFalse(item["archive_only"])
            self.assertFalse(item["reprovision_only"])

    def test_plan_is_read_only_and_binds_exact_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "memory.md"
            source.write_text("durable memory", encoding="utf-8")
            value = empty_spec()
            value["assets"]["memories"] = [asset(source, "memories")]
            _, loaded, spec_digest = write_spec(root, value)
            output = root / "new-capsule"

            plan = MODULE.plan_spec(loaded, spec_digest, output)
            self.assertFalse(output.exists())
            self.assertEqual(plan["output_realpath"], str(output.parent.resolve() / output.name))
            self.assertEqual(plan["blocked_reasons"], [])
            self.assertRegex(plan["plan_digest"], r"^sha256:[0-9a-f]{64}$")
            self.assertRegex(plan["required_approval_digest"], r"^sha256:[0-9a-f]{64}$")

    def test_build_creates_all_layers_and_governance_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            value = empty_spec()
            for category in MODULE.CATEGORIES:
                source = root / f"source-{category}.txt"
                source.write_text(f"safe-{category}", encoding="utf-8")
                value["assets"][category] = [asset(source, category)]
            _, loaded, spec_digest = write_spec(root, value)
            output = root / "owner-capsule"
            plan = MODULE.plan_spec(loaded, spec_digest, output)

            result = MODULE.build_capsule(loaded, plan, approval(plan))
            self.assertTrue(result["ok"])
            self.assertEqual(result["asset_count"], len(MODULE.CATEGORIES))
            self.assertTrue((output / "personal-runtime/runtime_paths/source-runtime_paths.txt").is_file())
            self.assertTrue(
                (output / "conversation-archive/conversation_archive/source-conversation_archive.txt").is_file()
            )
            self.assertTrue((output / "reprovision/tools_reprovision/source-tools_reprovision.txt").is_file())
            for name in (
                "MANIFEST.json",
                "AUTHORITY-MAP.json",
                "EXCLUSIONS.json",
                "REPROVISION-MANIFEST.json",
                "RESTORE-AND-REAUTH.md",
                "SHA256SUMS",
            ):
                self.assertTrue((output / name).is_file(), name)
            manifest = json.loads((output / "MANIFEST.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["categories"], list(MODULE.CATEGORIES))
            self.assertEqual(len(manifest["assets"]), len(MODULE.CATEGORIES))

    def test_sha256sums_matches_every_listed_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "rules.md"
            source.write_text("safe rules", encoding="utf-8")
            value = empty_spec()
            value["assets"]["prompts_rules"] = [asset(source, "prompts_rules")]
            _, loaded, spec_digest = write_spec(root, value)
            output = root / "owner-capsule"
            plan = MODULE.plan_spec(loaded, spec_digest, output)
            MODULE.build_capsule(loaded, plan, approval(plan))

            lines = (output / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
            self.assertGreater(len(lines), 5)
            for line in lines:
                expected, relative = line.split("  ", 1)
                observed = hashlib.sha256((output / relative).read_bytes()).hexdigest()
                self.assertEqual(observed, expected, relative)

    def test_directory_hash_and_copy_are_stable(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "knowledge"
            source.mkdir()
            (source / "nested").mkdir()
            (source / "nested/source.md").write_text("knowledge", encoding="utf-8")
            value = empty_spec()
            value["assets"]["knowledge_evidence"] = [asset(source, "knowledge_evidence")]
            _, loaded, spec_digest = write_spec(root, value)
            output = root / "owner-capsule"
            plan = MODULE.plan_spec(loaded, spec_digest, output)
            expected = plan["assets"]["knowledge_evidence"][0]["sha256"]
            MODULE.build_capsule(loaded, plan, approval(plan))
            copied = output / "personal-runtime/knowledge_evidence/knowledge"
            self.assertEqual(MODULE.hash_directory(copied)[1], expected)

    def test_rejects_raw_codex_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / ".codex/sessions/thread.json"
            source.parent.mkdir(parents=True)
            source.write_text("visible text", encoding="utf-8")
            value = empty_spec()
            value["assets"]["conversation_archive"] = [asset(source, "conversation_archive")]
            _, loaded, spec_digest = write_spec(root, value)
            with self.assertRaisesRegex(MODULE.CapsuleError, "raw Codex sessions"):
                MODULE.inventory_spec(loaded, spec_digest)

    def test_rejects_secret_content(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "config.txt"
            source.write_text("api_key=" + "x" * 32, encoding="utf-8")
            value = empty_spec()
            value["assets"]["runtime_paths"] = [asset(source, "runtime_paths")]
            _, loaded, spec_digest = write_spec(root, value)
            with self.assertRaisesRegex(MODULE.CapsuleError, "secret material"):
                MODULE.inventory_spec(loaded, spec_digest)

    def test_rejects_plugin_cache_and_login_state_paths(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for forbidden in (root / "plugins/cache/item.json", root / "login_state/item.json"):
                forbidden.parent.mkdir(parents=True)
                forbidden.write_text("state", encoding="utf-8")
                value = empty_spec()
                value["assets"]["runtime_paths"] = [asset(forbidden, "runtime_paths")]
                _, loaded, spec_digest = write_spec(root, value)
                with self.assertRaisesRegex(MODULE.CapsuleError, "forbidden"):
                    MODULE.inventory_spec(loaded, spec_digest)

    def test_rejects_source_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source.txt"
            source.write_text("safe", encoding="utf-8")
            link = root / "linked.txt"
            link.symlink_to(source)
            value = empty_spec()
            value["assets"]["runtime_paths"] = [asset(link, "runtime_paths")]
            _, loaded, spec_digest = write_spec(root, value)
            with self.assertRaisesRegex(MODULE.CapsuleError, "symlink"):
                MODULE.inventory_spec(loaded, spec_digest)

    def test_rejects_relative_output_and_existing_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _, loaded, spec_digest = write_spec(root, empty_spec())
            with self.assertRaisesRegex(MODULE.CapsuleError, "absolute"):
                MODULE.plan_spec(loaded, spec_digest, Path("relative-capsule"))
            existing = root / "existing"
            existing.mkdir()
            with self.assertRaisesRegex(MODULE.CapsuleError, "brand-new"):
                MODULE.plan_spec(loaded, spec_digest, existing)

    def test_rejects_approval_mismatch_without_creating_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "runtime.txt"
            source.write_text("runtime", encoding="utf-8")
            value = empty_spec()
            value["assets"]["runtime_paths"] = [asset(source, "runtime_paths")]
            _, loaded, spec_digest = write_spec(root, value)
            output = root / "owner-capsule"
            plan = MODULE.plan_spec(loaded, spec_digest, output)
            wrong = approval(plan)
            wrong["approval_digest"] = "sha256:" + "0" * 64
            with self.assertRaisesRegex(MODULE.CapsuleError, "approval_digest mismatch"):
                MODULE.build_capsule(loaded, plan, wrong)
            self.assertFalse(output.exists())

    def test_failed_build_removes_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "runtime.txt"
            source.write_text("runtime", encoding="utf-8")
            value = empty_spec()
            value["assets"]["runtime_paths"] = [asset(source, "runtime_paths")]
            _, loaded, spec_digest = write_spec(root, value)
            output = root / "owner-capsule"
            plan = MODULE.plan_spec(loaded, spec_digest, output)
            source.write_text("changed-after-approval", encoding="utf-8")
            with self.assertRaisesRegex(MODULE.CapsuleError, "hash mismatched"):
                MODULE.build_capsule(loaded, plan, approval(plan))
            self.assertFalse(output.exists())

    def test_rejects_missing_category_and_wrong_flags(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            missing = empty_spec()
            missing["assets"].pop("dependencies")
            path = root / "missing.json"
            path.write_text(json.dumps(missing), encoding="utf-8")
            with self.assertRaisesRegex(MODULE.CapsuleError, "every required category"):
                MODULE.read_spec(path)

            source = root / "runtime.txt"
            source.write_text("runtime", encoding="utf-8")
            wrong = empty_spec()
            item = asset(source, "runtime_paths")
            item["archive_only"] = True
            wrong["assets"]["runtime_paths"] = [item]
            _, loaded, spec_digest = write_spec(root, wrong)
            with self.assertRaisesRegex(MODULE.CapsuleError, "asset flags"):
                MODULE.inventory_spec(loaded, spec_digest)


if __name__ == "__main__":
    unittest.main()
