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
    bind_restore_source_manifest_hash,
    validate_delivery_package_brand_residue,
    validate_delivery_surfaces,
)
from audit_asset_pack_freshness import IGNORED_PARTS  # noqa: E402


class CurrentPackageContractTests(unittest.TestCase):
    def test_rights_selector_excludes_only_declared_live_runtime_state(self) -> None:
        from rights_source_selection import live_runtime_state

        self.assertTrue(live_runtime_state("quarkclouddrive/codex"))
        self.assertTrue(live_runtime_state("quarkclouddrive/codex/index.db"))
        self.assertFalse(live_runtime_state("quarkclouddrive/SKILL.md"))
        self.assertFalse(live_runtime_state("other-skill/codex/index.db"))

    def test_packaged_restore_binds_exact_source_manifest_hash(self) -> None:
        script = (
            b'if [[ -f "$PROJECT_ROOT/Current.system-prompt-runtime.md" ]]; then\n'
            b'  PAISHU_DEFAULT_PACKAGE_SOURCE_SHA256="' + b"0" * 64 + b'"\n'
            b'else\n'
            b'  PAISHU_DEFAULT_PACKAGE_SOURCE_SHA256="' + b"1" * 64 + b'"\n'
            b'fi\n'
        )
        manifest = b'{"schema_version":"fixture"}\n'
        expected = __import__("hashlib").sha256(manifest).hexdigest().encode("ascii")

        bound = bind_restore_source_manifest_hash(script, manifest)

        self.assertIn(expected, bound)
        self.assertNotIn(b"0" * 64, bound)
        self.assertIn(b"1" * 64, bound)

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



class CurrentPrivacyPrepublishTests(unittest.TestCase):
    def setUp(self):
        import current_package_contract as contract
        import build_current_package as builder
        self.contract = contract
        self.builder = builder
        self.runtime = b'{"counts":{"portable_codex_skills":1}}'

    def make_zip(self, path, extra=(), note=None, manifest=None):
        c = self.contract
        with zipfile.ZipFile(path, "w") as bundle:
            bundle.writestr(f"{PACKAGE_NAME}/{c.CURRENT_RUNTIME_MANIFEST}", self.runtime if manifest is None else manifest)
            bundle.writestr(f"{PACKAGE_NAME}/{CONDENSED_MEMORY_RELATIVE_PATH}", note or render_condensed_runtime_memory(json.loads(self.runtime)))
            for name, value in extra:
                bundle.writestr(name, value)

    def check_zip(self, path, denied=frozenset()):
        return self.contract.validate_current_archive(path, forbidden_payload_hashes=denied, expected_runtime_manifest=self.runtime)

    def test_exact_nine_history_prefixes_three_files_and_neighbors(self):
        c = self.contract
        self.assertEqual(len(c.CURRENT_HISTORY_EXCLUDED_PREFIXES), 9)
        self.assertEqual(len(c.CURRENT_HISTORY_EXCLUDED_FILES), 3)
        for prefix in c.CURRENT_HISTORY_EXCLUDED_PREFIXES:
            self.assertTrue(is_current_source_excluded(prefix))
            self.assertTrue(is_current_source_excluded((*prefix, "renamed.bin")))
            self.assertFalse(is_current_source_excluded((*prefix[:-1], prefix[-1] + "-neighbor", "receipt.json")))
        for parts in c.CURRENT_HISTORY_EXCLUDED_FILES:
            self.assertTrue(is_current_source_excluded(parts))
            self.assertFalse(is_current_source_excluded((*parts[:-1], "FROZEN-REVIEW.json")))

    def test_reviewed_policy_exact_bytes_pass_and_near_matches_fail(self):
        import hashlib
        c = self.contract
        self.assertEqual(len(c.CURRENT_POLICY_DOCUMENT_SHA256), 4)
        for rel, digest in c.CURRENT_POLICY_DOCUMENT_SHA256.items():
            data = scrub_package_brand_bytes((PROJECT / rel).read_bytes())
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
            cases = [(rel, data, None), ("elsewhere/" + Path(rel).name, data, "host_history"),
                     (rel, data + b"x", "host_history"),
                     (rel, b"private historical payload", "host_history"),
                     (rel, b"thread_id: x\nupdated_at: x\ncwd: x\nrollout_path: x\n", "embedded_history")]
            for path, payload, error in cases:
                with self.subTest(path=path, error=error), tempfile.TemporaryDirectory() as d:
                    archive = Path(d) / "policy.zip"
                    self.make_zip(archive, [(f"{PACKAGE_NAME}/{path}", payload)])
                    if error:
                        with self.assertRaisesRegex(ValueError, error):
                            self.check_zip(archive)
                    else:
                        self.assertEqual(self.check_zip(archive)["condensed_notes"], 1)
                        with self.assertRaisesRegex(ValueError, "relocated_private_payload"):
                            self.check_zip(archive, frozenset({digest}))

    def test_policy_exception_cannot_bypass_embedded_guard_even_if_identity_matches(self):
        import hashlib
        from unittest.mock import patch
        rel = next(iter(self.contract.CURRENT_POLICY_DOCUMENT_SHA256))
        data = b"thread_id: x\nupdated_at: x\ncwd: x\nrollout_path: x\n"
        with tempfile.TemporaryDirectory() as d, patch.dict(
            self.contract.CURRENT_POLICY_DOCUMENT_SHA256, {rel: hashlib.sha256(data).hexdigest()}
        ):
            archive = Path(d) / "policy.zip"
            self.make_zip(archive, [(f"{PACKAGE_NAME}/{rel}", data)])
            with self.assertRaisesRegex(ValueError, "embedded_history"):
                self.check_zip(archive)

    def test_actual_zip_accepts_exact_condensed_note(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "new.zip"
            self.make_zip(p)
            self.assertEqual(self.check_zip(p)["condensed_notes"], 1)

    def test_actual_zip_rejects_host_history_anywhere(self):
        for rel in ("elsewhere/MEMORY.md", "notes/raw_memories.md", "nested/rollout_summaries/a.md", "nested/.codex/memories/a.md", "notes/MEMORY.candidate-v2.md"):
            with self.subTest(rel=rel), tempfile.TemporaryDirectory() as d:
                p = Path(d) / "new.zip"
                self.make_zip(p, [(f"{PACKAGE_NAME}/{rel}", "private")])
                with self.assertRaisesRegex(ValueError, "host_history"):
                    self.check_zip(p)

    def test_actual_zip_rejects_excluded_subtree_with_innocent_filename(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "new.zip"
            rel = "/".join((*self.contract.CURRENT_HISTORY_EXCLUDED_PREFIXES[0], "readme.txt"))
            self.make_zip(p, [(f"{PACKAGE_NAME}/{rel}", "content")])
            with self.assertRaisesRegex(ValueError, "excluded_source"):
                self.check_zip(p)

    def test_actual_zip_rejects_relocated_private_hash(self):
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "new.zip"
            data = b"private historical payload"
            self.make_zip(p, [(f"{PACKAGE_NAME}/docs/innocent.txt", data)])
            with self.assertRaisesRegex(ValueError, "relocated_private"):
                self.check_zip(p, frozenset({hashlib.sha256(data).hexdigest()}))

    def test_actual_zip_rejects_rewritten_thread_structure(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "new.zip"
            self.make_zip(p, [(f"{PACKAGE_NAME}/other.md", "thread_id: x\nupdated_at: x\ncwd: x\nrollout_path: x\n")])
            with self.assertRaisesRegex(ValueError, "embedded_history"):
                self.check_zip(p)

    def test_actual_zip_rejects_note_or_manifest_tampering(self):
        for kwargs in ({"note": "wrong note"}, {"manifest": b'{"counts":{}}'}):
            with self.subTest(kwargs=kwargs), tempfile.TemporaryDirectory() as d:
                p = Path(d) / "new.zip"
                self.make_zip(p, **kwargs)
                with self.assertRaisesRegex(ValueError, "mismatch"):
                    self.check_zip(p)

    def test_actual_zip_rejects_traversal_backslash_wrong_root_and_duplicate(self):
        names = [f"{PACKAGE_NAME}/../a", f"{PACKAGE_NAME}//a", f"{PACKAGE_NAME}/a\\b", "elsewhere/a", f"{PACKAGE_NAME}/docs/./a", f"{PACKAGE_NAME}/{CONDENSED_MEMORY_RELATIVE_PATH}"]
        for name in names:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                p = Path(d) / "new.zip"
                self.make_zip(p, [(name, "x")])
                with self.assertRaisesRegex(ValueError, "member_invalid"):
                    self.check_zip(p)

    def test_actual_zip_rejects_symlink(self):
        import stat
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "new.zip"
            self.make_zip(p)
            with zipfile.ZipFile(p, "a") as bundle:
                info = zipfile.ZipInfo(f"{PACKAGE_NAME}/docs/link")
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                bundle.writestr(info, "target")
            with self.assertRaisesRegex(ValueError, "member_invalid"):
                self.check_zip(p)

    def test_denied_hashes_include_scrubbed_source_and_symlink_refusal(self):
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            sub = root.joinpath(*self.contract.CURRENT_HISTORY_EXCLUDED_PREFIXES[0])
            sub.mkdir(parents=True)
            (sub / "x.md").write_bytes(b"historical SHENLAN")
            hashes = self.contract.current_private_payload_hashes(root)
            self.assertIn(hashlib.sha256(b"historical PAIHANG").hexdigest(), hashes)
            (sub / "link").symlink_to(sub / "x.md")
            with self.assertRaisesRegex(ValueError, "symlink"):
                self.contract.current_private_payload_hashes(root)

    def fixture_project(self, root):
        b = self.builder
        for name in b.INCLUDED_PATHS:
            target = root / name
            if Path(name).suffix or name.startswith("."):
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("fixture\n")
            else:
                target.mkdir(parents=True, exist_ok=True)
        runtime = root / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
        runtime.parent.mkdir(parents=True, exist_ok=True)
        runtime.write_text(json.dumps({"active_prompt_files": {"runtime": "codex-prompt-v7.0-runtime.md", "full": "codex-prompt-v7.0-full.md"}}))
        for suffix in ("runtime", "full"):
            (root / f"skill_system/codex/codex-prompt-v7.0-{suffix}.md").write_text("fixture prompt\n")
        manifest = root / self.contract.CURRENT_RUNTIME_MANIFEST
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_bytes(self.runtime)
        memory = root.joinpath(*self.contract.CONDENSED_MEMORY_PREFIX)
        memory.mkdir(parents=True)
        (memory / "MEMORY.md").write_text("historical fixture private")
        delivery = root / CURRENT_DELIVERY_DIR
        delivery.mkdir(parents=True)
        for name in DELIVERY_SURFACE_EXPECTED_FILES[CURRENT_DELIVERY_DIR]:
            (delivery / name).write_text("old dirty package fixture\n")
        (delivery / ".DS_Store").write_bytes(b"keep")
        return delivery

    def run_fixture(self, root, expected_override=None):
        from unittest.mock import patch
        b = self.builder
        with patch.object(b, "PROJECT", root), patch.object(b, "RUNTIME_CONTRACT", root / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"), patch.object(b, "RUNTIME_PROMPT", root / "skill_system/codex/codex-prompt-v7.0-runtime.md"):
            import hashlib
            delivery = root / CURRENT_DELIVERY_DIR
            expected = {str(delivery / name): hashlib.sha256((delivery / name).read_bytes()).hexdigest()
                        for name in DELIVERY_SURFACE_EXPECTED_FILES[CURRENT_DELIVERY_DIR]}
            b.main(expected_prestate=expected if expected_override is None else expected_override)

    def snapshot(self, directory):
        return {p.name: p.read_bytes() for p in directory.iterdir() if p.is_file() and not p.is_symlink()}

    def test_builder_publishes_six_staged_artifacts_despite_dirty_old_zip(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            delivery = self.fixture_project(root)
            self.run_fixture(root)
            self.assertEqual(len(list(delivery.iterdir())), 7)
            self.assertEqual((delivery / ".DS_Store").read_bytes(), b"keep")
            self.check_zip(delivery / f"{PACKAGE_NAME}.zip")
            self.assertEqual((root.joinpath(*self.contract.CONDENSED_MEMORY_PREFIX) / "MEMORY.md").read_text(), "historical fixture private")

    def test_builder_sidecar_failure_keeps_old_surface_unchanged(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            delivery = self.fixture_project(root)
            before = self.snapshot(delivery)
            with patch.object(self.builder, "write_external_runtime_prompt", side_effect=OSError("fixture failure")):
                with self.assertRaises(OSError):
                    self.run_fixture(root)
            self.assertEqual(self.snapshot(delivery), before)

    def test_builder_actual_zip_private_injection_keeps_old_surface_unchanged(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            delivery = self.fixture_project(root)
            before = self.snapshot(delivery)
            original = self.builder.write_archive
            def inject(payload, archive):
                original(payload, archive)
                with zipfile.ZipFile(archive, "a") as bundle:
                    bundle.writestr(f"{PACKAGE_NAME}/somewhere/MEMORY.md", "sensitive fixture")
            with patch.object(self.builder, "write_archive", side_effect=inject):
                with self.assertRaisesRegex(ValueError, "host_history"):
                    self.run_fixture(root)
            self.assertEqual(self.snapshot(delivery), before)

    def test_builder_unknown_or_symlink_surface_refuses_without_deletion(self):
        for mode in ("unknown", "symlink"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                root = Path(d).resolve()
                delivery = self.fixture_project(root)
                if mode == "unknown":
                    (delivery / "unowned.txt").write_text("retain")
                else:
                    (delivery / ".DS_Store").unlink()
                    (delivery / ".DS_Store").symlink_to(root / "README.md")
                before = self.snapshot(delivery)
                with self.assertRaisesRegex(ValueError, "current_surface"):
                    self.run_fixture(root)
                self.assertEqual(self.snapshot(delivery), before)
                if mode == "symlink":
                    self.assertTrue((delivery / ".DS_Store").is_symlink())

    def test_builder_rejects_corrupt_sidecar_before_surface_mutation(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            delivery = self.fixture_project(root)
            before = self.snapshot(delivery)
            original = self.builder.write_external_installer
            def corrupt(stage):
                original(stage)
                (stage / f"{PACKAGE_NAME}.install.sh.SHA256.txt").write_text("wrong\n")
            with patch.object(self.builder, "write_external_installer", side_effect=corrupt):
                with self.assertRaisesRegex(ValueError, "checksum"):
                    self.run_fixture(root)
            self.assertEqual(self.snapshot(delivery), before)


    def test_builder_zip_prompt_mismatch_preserves_old_surface(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            delivery = self.fixture_project(root)
            before = self.snapshot(delivery)
            original = self.builder.write_packaged_system_prompts
            def corrupt(payload):
                original(payload)
                (payload / "Current.system-prompt-runtime.md").write_text("corrupt")
            with patch.object(self.builder, "write_packaged_system_prompts", side_effect=corrupt):
                with self.assertRaisesRegex(ValueError, "runtime_prompt_mismatch"):
                    self.run_fixture(root)
            self.assertEqual(self.snapshot(delivery), before)

    def test_builder_source_prompt_changes_preserve_old_surface(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            delivery = self.fixture_project(root)
            before = self.snapshot(delivery)
            original = self.builder.validate_staged_delivery
            def change(*args, **kwargs):
                result = original(*args, **kwargs)
                (root / "skill_system/codex/codex-prompt-v7.0-runtime.md").write_text("changed by fixture")
                return result
            with patch.object(self.builder, "validate_staged_delivery", side_effect=change):
                with self.assertRaisesRegex(ValueError, "source_changed"):
                    self.run_fixture(root)
            self.assertEqual(self.snapshot(delivery), before)

    def test_builder_surface_change_before_publish_is_not_deleted(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            delivery = self.fixture_project(root)
            before = self.snapshot(delivery)
            original = self.builder.validate_staged_delivery
            def change(*args, **kwargs):
                result = original(*args, **kwargs)
                (delivery / ".DS_Store").write_bytes(b"external-change")
                return result
            with patch.object(self.builder, "validate_staged_delivery", side_effect=change):
                with self.assertRaisesRegex(ValueError, "surface_changed"):
                    self.run_fixture(root)
            after = self.snapshot(delivery)
            self.assertEqual(after.pop(".DS_Store"), b"external-change")
            before.pop(".DS_Store")
            self.assertEqual(after, before)

    def test_all_six_staged_files_validate_before_removal(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            self.fixture_project(root)
            calls = []
            validate = self.builder.validate_staged_delivery
            remove = self.builder.remove_delivery_surface_contents
            def checked(stage, **kwargs):
                self.assertEqual(set(p.name for p in stage.iterdir()), set(DELIVERY_SURFACE_EXPECTED_FILES[CURRENT_DELIVERY_DIR]))
                result = validate(stage, **kwargs)
                calls.append("validated_six_and_zip")
                return result
            def removed(directory, **kwargs):
                self.assertEqual(calls, ["validated_six_and_zip"])
                calls.append("remove")
                return remove(directory, **kwargs)
            with patch.object(self.builder, "validate_staged_delivery", side_effect=checked), patch.object(self.builder, "remove_delivery_surface_contents", side_effect=removed):
                self.run_fixture(root)
            self.assertEqual(calls, ["validated_six_and_zip", "remove"])


    def test_missing_or_wrong_approved_prestate_refuses_before_mutation(self):
        for expected in ({}, {"unrelated": "missing"}):
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as d:
                root = Path(d).resolve()
                delivery = self.fixture_project(root)
                before = self.snapshot(delivery)
                with self.assertRaisesRegex(ValueError, "expected_prestate_exact_six"):
                    self.run_fixture(root, expected_override=expected)
                self.assertEqual(self.snapshot(delivery), before)

    def test_stale_approved_hash_refuses_before_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            delivery = self.fixture_project(root)
            before = self.snapshot(delivery)
            expected = {str(delivery / name): "0" * 64 for name in DELIVERY_SURFACE_EXPECTED_FILES[CURRENT_DELIVERY_DIR]}
            with self.assertRaisesRegex(ValueError, "approved_prestate_mismatch"):
                self.run_fixture(root, expected_override=expected)
            self.assertEqual(self.snapshot(delivery), before)


    def test_builder_source_symlink_refuses_without_following_target(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            delivery = self.fixture_project(root)
            before = self.snapshot(delivery)
            (root / "docs" / "alias.md").symlink_to(root / "README.md")
            with self.assertRaisesRegex(ValueError, "source_symlink"):
                self.run_fixture(root)
            self.assertEqual(self.snapshot(delivery), before)


if __name__ == "__main__":
    unittest.main()
