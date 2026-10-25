from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class FinalReleasePackageResiduePolicyTests(unittest.TestCase):
    def test_release_boundary_tests_isolate_rights_policy_environment_only_locally(self):
        text = (ROOT / "scripts/final_release_check.sh").read_text(encoding="utf-8")
        self.assertIn(
            "env -u PAISHU_RIGHTS_SELECTION -u PAISHU_RIGHTS_SELECTION_SHA256 -u PAISHU_RIGHTS_SELECTION_SCOPE "
            "python3 -B -m unittest \\",
            text,
        )
        self.assertNotIn("unset PAISHU_RIGHTS_SELECTION", text)
        self.assertIn(
            'python3 scripts/generate_skill_source_review.py --check > "$SOURCE_REVIEW_JSON"',
            text,
        )

    def test_non_ds_store_residue_is_report_only(self) -> None:
        text = (ROOT / "scripts/final_release_check.sh").read_text(encoding="utf-8")
        self.assertIn("error_code=RESIDUE_NOT_DS_STORE", text)
        self.assertIn("package_non_ds_store_residue_report_only=1", text)
        self.assertIn("cleanup_continuation_requires_fresh_cleaner_scan=1", text)

    def test_real_package_ds_store_errors_still_fail_closed(self) -> None:
        text = (ROOT / "scripts/final_release_check.sh").read_text(encoding="utf-8")
        self.assertIn("--validate-package-excluded-ds-store", text)
        self.assertIn('fail "package-excluded .DS_Store residue gate blocked release"', text)
        self.assertNotIn("error_code=PACKAGE_CONTAINS_DS_STORE$' <<< \"$CLEAN_OUTPUT\"", text)


class CurrentProfileReleaseTests(unittest.TestCase):
    def setUp(self):
        import importlib.util
        import os
        self.script = Path(os.environ.get("PAISHU_RELEASE_SCRIPT_UNDER_TEST", ROOT / "scripts/final_release_check.sh"))
        self.text = self.script.read_text()
        guard = self.text.split("# BEGIN CURRENT PROFILE RELEASE GUARD", 1)[1].split("# END CURRENT PROFILE RELEASE GUARD", 1)[0]
        namespace = {"Path": Path}
        exec(guard, namespace)
        self.guard = namespace["release_current_profile"]
        path = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py"
        spec = importlib.util.spec_from_file_location("release_v3_support", path)
        self.support = importlib.util.module_from_spec(spec); spec.loader.exec_module(self.support)
        self.engine = self.support.QUEUE
        self.fixture = self.support.CurrentProfileMemoryV3Tests("test_v3_preserves_raw_drift_and_unknown_actor_without_memory_mutation")
        # Keep the isolated support profile internally coherent using the real renderer.
        # This writes only the temporary fixture manifest, never the project's manifest.
        import shutil, json, hashlib
        from unittest.mock import patch
        original_copy = shutil.copy2
        def fixture_copy(source, target, *args, **kwargs):
            result = original_copy(source, target, *args, **kwargs)
            target = Path(target)
            if target.name == "runtime-governance-manifest.json":
                project = self.fixture.project
                namespace = {"__name__": "isolated_profile_renderer"}
                exec((project / "scripts/current_package_contract.py").read_text(), namespace)
                rendered = namespace["render_condensed_runtime_memory"](json.loads(target.read_text())).encode()
                manifest_path = project / "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
                manifest = json.loads(manifest_path.read_text())
                manifest["rows"][0]["size"] = len(rendered)
                manifest["rows"][0]["sha256"] = hashlib.sha256(rendered).hexdigest()
                manifest["inventory_digest"] = hashlib.sha256(json.dumps(manifest["rows"],sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
                manifest_path.write_text(json.dumps(manifest))
            return result
        with patch.object(shutil, "copy2", side_effect=fixture_copy):
            self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.project = self.fixture.project
        self.queue_path = self.project / "00_RUNTIME_GOVERNANCE/queues/queue-release-fixture.json"
        self.queue_path.parent.mkdir(parents=True, exist_ok=True)
        self.queue_path.write_text("{}"); self.queue_path.chmod(0o600)
        self.fixture.write_zip()
        import datetime as dt
        now = dt.datetime.now(dt.timezone.utc)
        success = lambda: {"status": "SUCCEEDED", "result": {"outcome": "SUCCEEDED"}}
        self.queue = {"queue_id": "fixture-release", "project_root": str(self.project), "target_mode": "REMEDIATE", "current_stage": "VERIFY", "tasks": {
            "VERIFY-RELEASE": {"status": "RUNNING", "lease": {"worker": "queue-engine", "token": "fixture-token", "claimed_at": (now-dt.timedelta(seconds=5)).isoformat(), "expires_at": (now+dt.timedelta(minutes=2)).isoformat()}},
            "VERIFY-RUNTIME-PARITY": success(), "VERIFY-BUILD-CURRENT-PACKAGE": success(),
            "VERIFY-POST-FRESH-MEMORY-SETTLEMENT": {"status": "SUCCEEDED", "result": {"outcome": "SUCCEEDED", "memory_settlement": self.fixture.value}}}}

    def scoped(self):
        from unittest.mock import patch
        # Queue lifecycle seam only; real fixed engine scans actual roots and ZIP.
        with patch.object(self.engine, "load_queue", return_value=self.queue):
            return self.guard(self.project, self.queue_path, "PAISHU-Codex-Current", self.engine)

    def test_scoped_real_memory_zip_pass_keeps_raw_divergence(self):
        result = self.scoped()
        self.assertTrue(result["managed_memory_parity"])
        self.assertFalse(result["raw_memory_parity"])
        self.assertEqual(result["raw_difference_count"], 1)
        self.assertEqual(len(result["raw_memory_diff"]), 1)
        self.assertFalse(result["memory_mutation_authority"])

    def test_v5_schema_uses_selected_profile_scope(self):
        from types import SimpleNamespace

        value = dict(self.fixture.value)
        value["schema_version"] = "fixture-v5"
        self.queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]["memory_settlement"] = value
        engine = SimpleNamespace(
            FRESH_MEMORY_SETTLEMENT_SCHEMA_V3="fixture-v3",
            FRESH_MEMORY_SETTLEMENT_SCHEMA_V4="fixture-v4",
            FRESH_MEMORY_SETTLEMENT_SCHEMA_V5="fixture-v5",
            FRESH_MEMORY_SETTLEMENT_SCHEMA_V6="fixture-v6",
            FRESH_MEMORY_SETTLEMENT_SCHEMA_V7="fixture-v7",
            FRESH_MEMORY_SETTLEMENT_SCHEMA_V8="fixture-v8",
            load_queue=lambda _path: self.queue,
            parse_time=self.engine.parse_time,
            validate_current_profile_live_binding=lambda _queue, _value: None,
            validate_current_profile_zip=lambda _queue, _value: {"ok": True},
            selected_exit_fields=lambda _queue, _value: {
                "source_selection_sha256": "a" * 64,
            },
        )

        result = self.guard(
            self.project, self.queue_path, "PAISHU-Codex-Current", engine,
        )

        self.assertEqual(result["scope"], "current-profile-v5")
        self.assertEqual(result["source_selection_sha256"], "a" * 64)

    def test_v8_dispatch_keeps_strict_binding_and_zip_validation(self):
        from types import SimpleNamespace
        value = dict(self.fixture.value)
        value["schema_version"] = "fixture-v8"
        self.queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]["memory_settlement"] = value
        observed = []
        engine = SimpleNamespace(
            **{f"FRESH_MEMORY_SETTLEMENT_SCHEMA_V{n}": f"fixture-v{n}" for n in range(3, 9)},
            load_queue=lambda _path: self.queue,
            parse_time=self.engine.parse_time,
            validate_current_profile_live_binding=lambda _q, _v: observed.append("live"),
            validate_current_profile_zip=lambda _q, _v: observed.append("zip") or {"ok": True},
            selected_exit_fields=lambda _q, _v: {},
        )
        result = self.guard(self.project, self.queue_path, "PAISHU-Codex-Current", engine)
        self.assertEqual(result["scope"], "current-profile-v8")
        self.assertEqual(observed, ["live", "zip"])
        self.assertFalse(result["raw_memory_parity"])
        self.assertFalse(result["memory_mutation_authority"])
        self.queue["tasks"]["VERIFY-RUNTIME-PARITY"]["status"] = "MANUAL_CHECK"
        with self.assertRaisesRegex(ValueError, "prerequisite_not_succeeded"):
            self.guard(self.project, self.queue_path, "PAISHU-Codex-Current", engine)

    def test_historical_catalog_rejected_and_owned_current_queue_loads(self):
        # Real daily ledgers are optional observations, never migration assets.
        # The mandatory positive/negative cases use an owned native Queue.
        import hashlib, json
        historical = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260930-sol-global-closure-successor.json"
        if historical.is_file():
            with self.assertRaisesRegex(ValueError, "catalog hash drift"):
                self.guard(ROOT, historical, "PAISHU-Codex-Current")
        catalog = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json"
        owned = self.project / "00_RUNTIME_GOVERNANCE/queues/queue-release-current-catalog-owned.json"
        self.engine.init_queue(catalog, self.project, owned, "release-current-catalog-owned", "STATUS", None)
        loaded = self.engine.load_queue(owned)
        self.assertEqual(loaded["catalog_sha256"], hashlib.sha256(catalog.read_bytes()).hexdigest())
        self.assertEqual(loaded["run_id"], "release-current-catalog-owned")
        historical_catalog = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/tests/fixtures/catalog-fc769a2166a2.json"
        stale = json.loads(owned.read_text())
        stale["catalog_sha256"] = hashlib.sha256(historical_catalog.read_bytes()).hexdigest()
        self.assertNotEqual(stale["catalog_sha256"], loaded["catalog_sha256"])
        owned.write_text(json.dumps(stale))
        with self.assertRaisesRegex(ValueError, "catalog hash drift"):
            self.engine.load_queue(owned)

    def test_wrong_queue_stage_and_missing_or_expired_lease_rejected(self):
        import copy
        original = copy.deepcopy(self.queue)
        for kind in ("stage", "lease", "expired", "future", "project"):
            self.queue = copy.deepcopy(original)
            if kind == "stage": self.queue["current_stage"] = "REMEDIATE"
            elif kind == "project": self.queue["project_root"] = "/wrong-project"
            elif kind == "lease": self.queue["tasks"]["VERIFY-RELEASE"]["lease"] = None
            elif kind == "expired": self.queue["tasks"]["VERIFY-RELEASE"]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
            else: self.queue["tasks"]["VERIFY-RELEASE"]["lease"]["claimed_at"] = "2999-01-01T00:00:00+00:00"
            with self.assertRaises((ValueError, self.engine.QueueError)): self.scoped()

    def test_parity_build_settlement_and_old_schema_rejected(self):
        import copy
        original = copy.deepcopy(self.queue)
        for task in ("VERIFY-RUNTIME-PARITY", "VERIFY-BUILD-CURRENT-PACKAGE", "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"):
            self.queue = copy.deepcopy(original); self.queue["tasks"][task]["status"] = "MANUAL_CHECK"
            with self.assertRaises(ValueError): self.scoped()
        for schema in (self.engine.FRESH_MEMORY_SETTLEMENT_SCHEMA, self.engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2):
            self.queue = copy.deepcopy(original); self.queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"]["memory_settlement"]["schema_version"] = schema
            with self.assertRaises(ValueError): self.scoped()

    def test_real_note_and_unknown_memory_diff_rejected(self):
        for relative in ("extensions/ad_hoc/notes/approved.md", "unknown.md"):
            path = self.fixture.live / relative; old = path.read_bytes() if path.exists() else None; path.write_text("drift")
            with self.assertRaises(self.engine.QueueError): self.scoped()
            if old is None: path.unlink()
            else: path.write_bytes(old)

    def test_real_private_memory_copied_into_zip_rejected(self):
        self.fixture.write_zip([("other/copied.txt", (self.fixture.live / "MEMORY.md").read_bytes())])
        with self.assertRaises(self.engine.QueueError): self.scoped()

    def test_wrong_path_and_symlink_queue_rejected(self):
        original = self.queue_path
        self.queue_path = self.project / "outside-queue.json"
        with self.assertRaises(ValueError): self.scoped()
        self.queue_path = original.with_name("queue-alias.json"); self.queue_path.symlink_to(original)
        with self.assertRaises(ValueError): self.scoped()

    def test_actual_strict_loader_rejects_missing_or_invalid_queue(self):
        import shutil
        target = self.project / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
        target.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(self.engine.__file__, target)
        for absent in (False, True):
            if absent: self.queue_path.unlink()
            with self.assertRaises(Exception): self.guard(self.project, self.queue_path, "PAISHU-Codex-Current")

    def test_default_shell_raw_failure_still_stops(self):
        import os, subprocess, tempfile
        start = self.text.index('if [[ -n "${PAISHU_CURRENT_PROFILE_QUEUE:-}" ]]; then')
        block = self.text[start:self.text.index('\nfi', start)+3]
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ); env.pop("PAISHU_CURRENT_PROFILE_QUEUE", None); env["AUDIT_JSON"] = str(Path(tmp)/"raw.json")
            code = 'set -e\npython3(){ echo \'{"ok":false,"raw_difference_count":107}\'; return 1; }\nfail(){ exit 1; }\n'+block
            result = subprocess.run(["bash","-c",code],env=env,capture_output=True)
            self.assertEqual(result.returncode,1)
            self.assertIn('"ok":false',Path(env["AUDIT_JSON"]).read_text())

    def test_nonmemory_diff_never_exempted_and_pin_updated(self):
        import ast
        block = self.text.split('python3 - "$AUDIT_JSON" "$PACKAGE_NAME" <<\'PY\'\n',1)[1].split('\nPY',1)[0]
        tree=ast.parse(block); loop=next(n for n in tree.body if isinstance(n,ast.For) and ast.unparse(n.target)=='(name, diff_lines)')
        for scope in (None,{"scope":"current-profile-v3"}):
            env={"data":{"diffs":{"codex_memories":["raw"],"codex_skills":["drift"]}},"errors":[],"current_profile":scope}
            exec(compile(ast.Module(body=[loop],type_ignores=[]),'release-diff-guard','exec'),env)
            self.assertIn('runtime diff is not empty: codex_skills',env['errors'])
            self.assertEqual('runtime diff is not empty: codex_memories' in env['errors'],scope is None)
        contract_sha256 = __import__('hashlib').sha256((ROOT / 'scripts/current_package_contract.py').read_bytes()).hexdigest()
        self.assertIn('--package-contract-sha256 ' + contract_sha256, self.text)
        self.assertNotIn('ab2be0a0232a65ec0f5da754afd068ce5bbcc1d8268d9989bd1526a82482a5cb',self.text)

    def test_v5_selected_profile_exempts_only_selected_skill_and_memory_diffs(self):
        import ast
        block = self.text.split('python3 - "$AUDIT_JSON" "$PACKAGE_NAME" <<\'PY\'\n',1)[1].split('\nPY',1)[0]
        tree = ast.parse(block)
        loop = next(n for n in tree.body if isinstance(n, ast.For) and ast.unparse(n.target) == '(name, diff_lines)')
        env = {
            "data": {"diffs": {"codex_memories": ["raw"], "codex_skills": ["selected"], "codex_agents": ["drift"]}},
            "errors": [],
            "current_profile": {"scope": "current-profile-v5"},
        }
        exec(compile(ast.Module(body=[loop], type_ignores=[]), "release-v5-diff-guard", "exec"), env)
        self.assertEqual(env["errors"], ["runtime diff is not empty: codex_agents"])


if __name__ == "__main__":
    unittest.main()
