import sys
import json
import tempfile
import unittest
import zipfile
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SCRIPTS = PROJECT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from current_package_contract import (  # noqa: E402
    COLLEAGUE_MAC_DELIVERY_DIR,
    COLLEAGUE_MAC_PACKAGE_NAME,
    COLLEAGUE_WINDOWS_DELIVERY_DIR,
    COLLEAGUE_WINDOWS_PACKAGE_NAME,
    CONDENSED_MEMORY_RELATIVE_PATH,
    CURRENT_PACKAGE_EXCLUDED_SOURCE_PREFIXES,
    CURRENT_DELIVERY_DIR,
    DELIVERY_SURFACE_EXPECTED_FILES,
    DELIVERY_SURFACE_RETENTION_POLICY,
    EXCLUDED_NAMES,
    PACKAGE_NAME,
    RETIRED_PACKAGE_BRAND_TOKENS,
    RETIRED_PACKAGE_STORAGE_DIRS,
    is_current_source_excluded,
    remove_delivery_surface_contents,
    render_condensed_runtime_memory,
    scrub_package_brand_bytes,
    scrub_package_brand_text,
    scrub_package_brand_tree,
    validate_delivery_package_brand_residue,
    validate_delivery_surfaces,
)
from audit_asset_pack_freshness import IGNORED_PARTS  # noqa: E402


class CurrentPackageContractTests(unittest.TestCase):
    def test_deliverable_surfaces_are_the_three_permanent_workspace_faces(self) -> None:
        self.assertEqual(CURRENT_DELIVERY_DIR.as_posix(), "输出/资产包工作区/Current")
        self.assertEqual(COLLEAGUE_MAC_DELIVERY_DIR.as_posix(), "输出/资产包工作区/Mac")
        self.assertEqual(COLLEAGUE_WINDOWS_DELIVERY_DIR.as_posix(), "输出/资产包工作区/Win")
        self.assertEqual(
            tuple(path.as_posix() for path in RETIRED_PACKAGE_STORAGE_DIRS),
            (
                "输出/资产包工作区/colleague",
                "输出/资产包工作区/colleague-whitelabel",
            ),
        )

    def test_deliverable_surfaces_allow_one_current_version_per_face(self) -> None:
        self.assertIn("single-version delivery surfaces", DELIVERY_SURFACE_RETENTION_POLICY)
        self.assertIn("old packages", DELIVERY_SURFACE_RETENTION_POLICY)
        self.assertEqual(
            DELIVERY_SURFACE_EXPECTED_FILES[CURRENT_DELIVERY_DIR],
            (
                f"{PACKAGE_NAME}.zip",
                f"{PACKAGE_NAME}.SHA256.txt",
                f"{PACKAGE_NAME}.install.sh",
                f"{PACKAGE_NAME}.install.sh.SHA256.txt",
                f"{PACKAGE_NAME}.system-prompt-runtime.txt",
                f"{PACKAGE_NAME}.system-prompt-runtime.txt.SHA256.txt",
            ),
        )
        self.assertEqual(
            DELIVERY_SURFACE_EXPECTED_FILES[COLLEAGUE_MAC_DELIVERY_DIR][0],
            f"{COLLEAGUE_MAC_PACKAGE_NAME}.zip",
        )
        self.assertEqual(
            DELIVERY_SURFACE_EXPECTED_FILES[COLLEAGUE_WINDOWS_DELIVERY_DIR][0],
            f"{COLLEAGUE_WINDOWS_PACKAGE_NAME}.zip",
        )
        for files in DELIVERY_SURFACE_EXPECTED_FILES.values():
            self.assertEqual(sum(name.endswith(".zip") for name in files), 1)

    def test_delivery_surface_cleanup_deletes_old_package_residue_before_publish(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            surface = Path(tmp) / "Current"
            surface.mkdir()
            for name in (
                "old-package.zip",
                "old-package.zip.SHA256.txt",
                "previous.system-prompt-runtime.txt",
                "previous.install.sh",
            ):
                (surface / name).write_text("stale\n", encoding="utf-8")
            (surface / "previous-expanded-payload").mkdir()
            (surface / "previous-expanded-payload" / "README.md").write_text(
                "stale\n",
                encoding="utf-8",
            )
            (surface / ".DS_Store").write_text("ignored\n", encoding="utf-8")

            remove_delivery_surface_contents(surface)

            self.assertEqual(
                sorted(path.name for path in surface.iterdir()),
                [".DS_Store"],
            )

    def test_package_brand_scrub_replaces_retired_tokens(self) -> None:
        self.assertEqual(
            scrub_package_brand_text("SHENLAN shenlan 深澜智能 深澜"),
            "PAIHANG PAIHANG PAIHANG PAIHANG",
        )
        self.assertEqual(scrub_package_brand_bytes(b"binary\0SHENLAN"), b"binary\0SHENLAN")

    def test_package_brand_tree_scrubs_text_files_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = root / "notes.md"
            text.write_text("SHENLAN shenlan 深澜智能 深澜\n", encoding="utf-8")
            binary = root / "binary.dat"
            binary.write_bytes(b"\0SHENLAN")

            changed = scrub_package_brand_tree(root)

            self.assertEqual(changed, ["notes.md"])
            self.assertEqual(text.read_text(encoding="utf-8"), "PAIHANG PAIHANG PAIHANG PAIHANG\n")
            self.assertEqual(binary.read_bytes(), b"\0SHENLAN")

    def test_delivery_brand_residue_validation_rejects_zip_members(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            zip_path = project / CURRENT_DELIVERY_DIR / f"{PACKAGE_NAME}.zip"
            zip_path.parent.mkdir(parents=True)
            with zipfile.ZipFile(zip_path, "w") as bundle:
                bundle.writestr(f"{PACKAGE_NAME}/notes.md", "contains SHENLAN and 深澜")

            errors = validate_delivery_package_brand_residue(project)

            self.assertEqual(len(errors), 1)
            self.assertIn(str(RETIRED_PACKAGE_BRAND_TOKENS[0]), errors[0])
            self.assertIn(f"{PACKAGE_NAME}/notes.md", errors[0])

    def test_current_workspace_delivery_surfaces_are_unique(self) -> None:
        self.assertEqual(validate_delivery_surfaces(PROJECT), [])

    def test_retired_package_storage_paths_fail_delivery_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            for surface, files in DELIVERY_SURFACE_EXPECTED_FILES.items():
                directory = project / surface
                directory.mkdir(parents=True)
                for name in files:
                    (directory / name).write_text("placeholder\n", encoding="utf-8")
            retired = project / RETIRED_PACKAGE_STORAGE_DIRS[0]
            retired.mkdir(parents=True)

            self.assertEqual(
                validate_delivery_surfaces(project),
                [
                    "retired package storage path must be absent: "
                    f"{RETIRED_PACKAGE_STORAGE_DIRS[0].as_posix()}"
                ],
            )

    def test_transient_test_cache_is_excluded(self) -> None:
        self.assertIn(".pytest_cache", EXCLUDED_NAMES)

    def test_freshness_auditor_uses_package_exclusions(self) -> None:
        self.assertTrue(EXCLUDED_NAMES <= IGNORED_PARTS)

    def test_mutable_execution_records_are_exactly_excluded(self) -> None:
        self.assertEqual(
            CURRENT_PACKAGE_EXCLUDED_SOURCE_PREFIXES,
            (
                ("00_RUNTIME_GOVERNANCE", "queues"),
                ("00_RUNTIME_GOVERNANCE", "audits"),
                ("00_RUNTIME_GOVERNANCE", "evolution"),
            ),
        )
        for parts in (
            ("00_RUNTIME_GOVERNANCE", "queues"),
            ("00_RUNTIME_GOVERNANCE", "queues", "queue.json"),
            ("00_RUNTIME_GOVERNANCE", "queues", "authorizations", "a.json"),
            ("00_RUNTIME_GOVERNANCE", "queues", "results", "run", "task.json"),
            ("00_RUNTIME_GOVERNANCE", "audits"),
            ("00_RUNTIME_GOVERNANCE", "audits", "audit-20260721", "artifact.json"),
            ("00_RUNTIME_GOVERNANCE", "evolution"),
            ("00_RUNTIME_GOVERNANCE", "evolution", "transaction", "receipt.json"),
        ):
            self.assertTrue(is_current_source_excluded(parts), parts)

    def test_durable_governance_and_portable_queue_engine_stay_in_scope(self) -> None:
        for parts in (
            ("00_RUNTIME_GOVERNANCE", "queues-notes.md"),
            ("00_RUNTIME_GOVERNANCE", "state", "runtime-version.json"),
            ("00_RUNTIME_GOVERNANCE", "manifests", "runtime-governance-manifest.json"),
            ("docs", "queues", "README.md"),
            ("portable-runtime", ".codex", "agents", "paishu-ceo-agent", "scripts", "task_queue.py"),
        ):
            self.assertFalse(is_current_source_excluded(parts), parts)
        self.assertNotIn("queues", EXCLUDED_NAMES)

    def test_condensed_memory_renderer_is_deterministic_and_exactly_scoped(self) -> None:
        runtime = {
            "counts": {
                "portable_codex_skills": 279,
                "portable_custom_agents": 2,
                "portable_agent_skills": 1,
            }
        }
        first = render_condensed_runtime_memory(runtime)
        second = render_condensed_runtime_memory(json.loads(json.dumps(runtime)))
        self.assertEqual(first, second)
        self.assertEqual(
            CONDENSED_MEMORY_RELATIVE_PATH,
            "portable-runtime/.codex/memories/CURRENT_PACKAGE_RUNTIME.md",
        )
        self.assertIn("User-managed Codex Skills: 279", first)
        self.assertIn("Personal custom Agents: 2", first)
        self.assertIn("Agent-Skill adapters: 1", first)
        self.assertTrue(first.endswith("plugin caches are excluded.\n"))


if __name__ == "__main__":
    unittest.main()
