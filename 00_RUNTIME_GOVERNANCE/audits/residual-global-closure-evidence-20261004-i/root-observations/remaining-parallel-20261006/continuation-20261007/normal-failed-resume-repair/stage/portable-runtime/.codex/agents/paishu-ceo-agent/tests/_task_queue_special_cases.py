from _task_queue_support import *

class TypedResourceCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.config = root / "service.env"
        self.config.write_text(
            "DATABASE_URL=postgresql://paishu_kb:private@127.0.0.1:5432/paishu_knowledge\n",
            encoding="utf-8",
        )
        self.migration = root / "003_knowledge_os_2.sql"
        self.migration.write_text("-- frozen test migration identity\n", encoding="utf-8")
        self.test_home = root.resolve() / "home"
        runtime_target = root / "python-runtime"
        runtime_target.write_bytes(b"#!/bin/sh\nexit 0\n")
        runtime_target.chmod(0o700)
        self.runtime = self.test_home / "Library/Application Support/PAISHU/knowledge-service/venv/bin/python"
        self.runtime.parent.mkdir(parents=True)
        self.runtime.symlink_to(runtime_target)
        resolved = self.runtime.resolve(strict=True)
        state = QUEUE._typed_resource_module()
        self.pg = {
            "schema_version": state.SCHEMA, "resource_id": "paishu-knowledge-schema",
            "resource_type": "postgresql_schema",
            "identity": {
                "config_realpath": str(self.config.resolve()),
                "runtime_python_path": str(self.runtime),
                "runtime_python_resolved_realpath": str(resolved),
                "runtime_python_target_sha256": hashlib.sha256(resolved.read_bytes()).hexdigest(),
                "database_name": "paishu_knowledge", "schema_name": "public",
                "migration_table": "schema_migrations",
                "migration_source_realpath": str(self.migration.resolve()),
                "migration_source_sha256": hashlib.sha256(self.migration.read_bytes()).hexdigest(),
                "tracked_tables": ["kb_chunks", "kb_documents", "schema_migrations"],
                "tracked_indexes": ["kb_documents_external_id_idx", "kb_documents_metadata_relationship_idx"],
                "expected_document_count": 1323,
                "expected_enabled_document_count": 91,
                "expected_active_chunk_count": 24577,
            },
            "current_state_hash": "a" * 64,
        }

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_typed_postgresql_identity_rejects_sql(self) -> None:
        state = QUEUE._typed_resource_module()
        state.validate_binding(self.pg, trusted_home=self.test_home)
        bad = json.loads(json.dumps(self.pg))
        bad["identity"]["sql"] = "DROP TABLE kb_documents"
        with self.assertRaises(state.ResourceStateError):
            state.validate_binding(bad, trusted_home=self.test_home)

    def test_typed_receipt_excludes_secret_and_raw_output(self) -> None:
        state = QUEUE._typed_resource_module()
        normalized = {
            "database_name": "paishu_knowledge", "schema_name": "public",
            "migrations": ["001_initial.sql"], "columns": [], "indexes": [],
            "document_count": 1323, "enabled_document_count": 91,
            "active_chunk_count": 24577,
        }
        with (
            mock.patch("pathlib.Path.home", return_value=self.test_home),
            mock.patch.object(state, "_postgres_state", return_value=normalized),
        ):
            receipt = state.sample_binding(self.pg)
        self.assertNotIn("private", json.dumps(receipt, sort_keys=True))
        self.assertFalse(receipt["sensitive_data_included"])
        self.assertFalse(receipt["raw_output_included"])

    def test_typed_precondition_rejects_resource_drift(self) -> None:
        state = QUEUE._typed_resource_module()
        with (
            mock.patch("pathlib.Path.home", return_value=self.test_home),
            mock.patch.object(state, "sample_binding", return_value={"state_hash": "b" * 64}),
        ):
            with self.assertRaises(state.ResourceStateError):
                state.validate_bindings([self.pg], sample_current=True)

    def launchd_fixture(self, pid: int = 35782) -> tuple[dict, dict]:
        state = QUEUE._typed_resource_module()
        plist_path = self.test_home / "Library/LaunchAgents/com.paishu.vector-knowledge-service.plist"
        plist_path.parent.mkdir(parents=True, exist_ok=True)
        args = ["/usr/bin/true", "--serve"]
        plist_path.write_bytes(plistlib.dumps({
            "Label": "com.paishu.vector-knowledge-service", "ProgramArguments": args,
        }))
        binding = {
            "schema_version": state.SCHEMA, "resource_id": "launchd-service",
            "resource_type": "launchd_service",
            "identity": {
                "domain": f"gui/{os.getuid()}", "label": "com.paishu.vector-knowledge-service",
                "plist_realpath": str(plist_path.resolve()),
                "expected_plist_sha256": hashlib.sha256(plist_path.read_bytes()).hexdigest(),
                "expected_program_arguments_sha256": QUEUE._typed_sha(args),
            },
            "current_state_hash": "0" * 64,
        }
        summary = {
            "domain": binding["identity"]["domain"], "label": binding["identity"]["label"],
            "state": "running", "pid": pid,
            "plist_sha256": binding["identity"]["expected_plist_sha256"],
            "program_arguments_sha256": binding["identity"]["expected_program_arguments_sha256"],
            "launchctl_path_sha256": hashlib.sha256(b"service-path").hexdigest(),
            "launchctl_program_sha256": hashlib.sha256(b"service-program").hexdigest(),
        }
        identity_hash = QUEUE._typed_sha(binding["identity"])
        receipt = {
            "schema_version": state.RECEIPT_SCHEMA, "resource_id": binding["resource_id"],
            "resource_type": binding["resource_type"], "identity_sha256": identity_hash,
            "state_hash": QUEUE._typed_sha({
                "resource_id": binding["resource_id"], "resource_type": binding["resource_type"],
                "identity_sha256": identity_hash, "state": summary,
            }),
            "state_summary": summary, "sensitive_data_included": False,
            "raw_output_included": False,
        }
        binding["current_state_hash"] = receipt["state_hash"]
        return binding, receipt

    def test_typed_precondition_accepts_launchd_pid_only_drift(self) -> None:
        state = QUEUE._typed_resource_module()
        binding, _ = self.launchd_fixture(pid=35782)
        _, current = self.launchd_fixture(pid=1267)
        with (
            mock.patch("pathlib.Path.home", return_value=self.test_home),
            mock.patch.object(state, "sample_binding", return_value=current),
        ):
            self.assertEqual(state.validate_bindings([binding], sample_current=True), [binding])

    def test_typed_precondition_rejects_launchd_stable_field_drift(self) -> None:
        state = QUEUE._typed_resource_module()
        binding, _ = self.launchd_fixture(pid=35782)
        cases = {
            "domain": "gui/999", "label": "com.paishu.changed-service",
            "state": "waiting", "plist_sha256": "1" * 64,
            "program_arguments_sha256": "2" * 64,
            "launchctl_path_sha256": "3" * 64,
            "launchctl_program_sha256": "4" * 64,
        }
        for field, changed in cases.items():
            with self.subTest(field=field):
                _, current = self.launchd_fixture(pid=1267)
                current["state_summary"][field] = changed
                current["state_hash"] = QUEUE._typed_sha({
                    "resource_id": current["resource_id"],
                    "resource_type": current["resource_type"],
                    "identity_sha256": current["identity_sha256"],
                    "state": current["state_summary"],
                })
                with (
                    mock.patch("pathlib.Path.home", return_value=self.test_home),
                    mock.patch.object(state, "sample_binding", return_value=current),
                ):
                    with self.assertRaises(state.ResourceStateError):
                        state.validate_bindings([binding], sample_current=True)

    def test_typed_precondition_rejects_unbounded_launchd_pid(self) -> None:
        state = QUEUE._typed_resource_module()
        binding, _ = self.launchd_fixture(pid=35782)
        _, current = self.launchd_fixture(pid=state.LAUNCHD_PID_MAX + 1)
        with (
            mock.patch("pathlib.Path.home", return_value=self.test_home),
            mock.patch.object(state, "sample_binding", return_value=current),
        ):
            with self.assertRaises(state.ResourceStateError):
                state.validate_bindings([binding], sample_current=True)

    def test_typed_postcondition_allows_controlled_hash_change(self) -> None:
        state = QUEUE._typed_resource_module()
        post = {
            "schema_version": state.RECEIPT_SCHEMA, "resource_id": self.pg["resource_id"],
            "resource_type": self.pg["resource_type"], "identity_sha256": "c" * 64,
            "state_hash": "d" * 64,
            "state_summary": {
                "database_name": "paishu_knowledge", "schema_name": "public",
                "migrations": ["001_initial.sql", "003_knowledge_os_2.sql"], "columns": [],
                "indexes": [
                    {"name": "kb_documents_external_id_idx", "definition_sha256": "e" * 64},
                    {"name": "kb_documents_metadata_relationship_idx", "definition_sha256": "f" * 64},
                ],
                "document_count": 1323, "enabled_document_count": 91,
                "active_chunk_count": 24577,
            },
            "sensitive_data_included": False, "raw_output_included": False,
        }
        with mock.patch.object(QUEUE, "_typed_resource_module") as module:
            module.return_value.validate_bindings.side_effect = lambda values, sample_current: values
            module.return_value.sample_binding.return_value = post
            QUEUE.validate_resource_postconditions([self.pg], [post])

    def test_typed_postcondition_requires_003(self) -> None:
        state = QUEUE._typed_resource_module()
        post = {
            "schema_version": state.RECEIPT_SCHEMA, "resource_id": self.pg["resource_id"],
            "resource_type": self.pg["resource_type"], "identity_sha256": "c" * 64,
            "state_hash": "d" * 64,
            "state_summary": {
                "migrations": ["001_initial.sql"], "indexes": [],
                "document_count": 1323, "enabled_document_count": 91,
                "active_chunk_count": 24577,
            },
            "sensitive_data_included": False, "raw_output_included": False,
        }
        with mock.patch.object(QUEUE, "_typed_resource_module") as module:
            module.return_value.validate_bindings.side_effect = lambda values, sample_current: values
            module.return_value.sample_binding.return_value = post
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_resource_postconditions([self.pg], [post])

    def test_typed_launchd_rejects_arbitrary_identity(self) -> None:
        state = QUEUE._typed_resource_module()
        binding = {
            "schema_version": state.SCHEMA, "resource_id": "launchd-service",
            "resource_type": "launchd_service",
            "identity": {"domain": f"gui/{os.getuid()}", "label": "evil.service", "plist_realpath": str(self.config.resolve())},
            "current_state_hash": "a" * 64,
        }
        with self.assertRaises(state.ResourceStateError):
            state.validate_binding(binding, trusted_home=self.test_home)

    def test_typed_launchd_postcondition_binds_plist_and_program_but_not_pid(self) -> None:
        state = QUEUE._typed_resource_module()
        plist_path = self.test_home / "Library/LaunchAgents/com.paishu.vector-knowledge-service.plist"
        plist_path.parent.mkdir(parents=True)
        args = ["/usr/bin/true", "--serve"]
        plist_path.write_bytes(plistlib.dumps({
            "Label": "com.paishu.vector-knowledge-service", "ProgramArguments": args,
        }))
        binding = {
            "schema_version": state.SCHEMA, "resource_id": "launchd-service",
            "resource_type": "launchd_service",
            "identity": {
                "domain": f"gui/{os.getuid()}", "label": "com.paishu.vector-knowledge-service",
                "plist_realpath": str(plist_path.resolve()),
                "expected_plist_sha256": hashlib.sha256(plist_path.read_bytes()).hexdigest(),
                "expected_program_arguments_sha256": QUEUE._typed_sha(args),
            },
            "current_state_hash": "a" * 64,
        }
        state.validate_binding(binding, trusted_home=self.test_home)
        receipt = {
            "schema_version": state.RECEIPT_SCHEMA, "resource_id": "launchd-service",
            "resource_type": "launchd_service", "identity_sha256": "b" * 64,
            "state_hash": "c" * 64,
            "state_summary": {
                "domain": binding["identity"]["domain"], "label": binding["identity"]["label"],
                "state": "running", "pid": 9999,
                "plist_sha256": binding["identity"]["expected_plist_sha256"],
                "program_arguments_sha256": binding["identity"]["expected_program_arguments_sha256"],
                "launchctl_path_sha256": "d" * 64, "launchctl_program_sha256": "e" * 64,
            },
            "sensitive_data_included": False, "raw_output_included": False,
        }
        with mock.patch.object(QUEUE, "_typed_resource_module") as module:
            module.return_value.validate_bindings.side_effect = lambda values, sample_current: values
            module.return_value.sample_binding.return_value = receipt
            QUEUE.validate_resource_postconditions([binding], [receipt])
            drifted = json.loads(json.dumps(receipt))
            drifted["state_summary"]["plist_sha256"] = "f" * 64
            module.return_value.sample_binding.return_value = drifted
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_resource_postconditions([binding], [drifted])

    def test_engine_resume_exclusions_are_fail_closed(self) -> None:
        self.assertEqual(QUEUE.ENGINE_RESUME_EXCLUSIONS, sorted(QUEUE.ENGINE_RESUME_EXCLUSIONS))
        self.assertEqual(
            set(QUEUE.ENGINE_RESUME_EXCLUSIONS),
            {"cleanup", "current", "external_embedding", "legacy_auto_reclassification", "provider_reindex"},
        )

    def test_compatible_resume_preserves_queue_lineage(self) -> None:
        queue_path = Path(self.temp.name) / "queue.json"
        queue_path.write_text("{}\n", encoding="utf-8")
        queue_hash = QUEUE.sha256_file(queue_path)
        original = {
            "queue_id": "queue-d443fa523502d1c2a5f6142e", "revision": 93,
            "catalog_sha256": "8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe",
            "audit_lineage": {"audit_id": "audit-20260812-205758"},
            "finding_snapshot_sha256": "795b28a9ef825f6cd40554e3a7de320cd0a56b0bcf11a6a43ca962b7f0667206",
            "plan_digest": "57dd83069caac9b32f8666e413c817dbb6bb6822e86ca5beaa348f15341f20e3",
            "target_mode": "REMEDIATE", "current_stage": "REMEDIATE",
            "tasks": {"REMEDIATE-TARGET-BINDINGS": {"status": "READY", "lease": None, "approval": None}},
            "events": [],
        }
        authorization = {
            "schema_version": QUEUE.ENGINE_RESUME_SCHEMA, "operation": "compatible-resume",
            "decision": "approved", "approver": "user", "rationale": "exact A2 extension",
            "queue_id": original["queue_id"], "queue_path": str(queue_path.resolve()),
            "queue_revision": 93, "queue_pre_sha256": queue_hash,
            "catalog_sha256": original["catalog_sha256"],
            "audit_id": original["audit_lineage"]["audit_id"],
            "finding_snapshot_sha256": original["finding_snapshot_sha256"],
            "plan_digest": original["plan_digest"],
            "old_engine_sha256": next(iter(QUEUE.COMPATIBLE_ENGINE_PREDECESSORS)),
            "new_engine_sha256": QUEUE.engine_sha256(), "approval_evidence_sha256": "e" * 64,
            "excluded_actions": QUEUE.ENGINE_RESUME_EXCLUSIONS,
            "issued_at": "2026-08-12T12:00:00+00:00", "expires_on_drift": True,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        authorization_path = Path(self.temp.name) / "authorization.json"
        authorization_path.write_text(json.dumps(authorization), encoding="utf-8")
        authorization_path.chmod(0o600)

        def fake_mutate(path, revision, operation, **kwargs):
            self.assertEqual(revision, 93)
            operation(original)
            original["revision"] += 1
            return original, None

        with mock.patch.object(QUEUE, "mutate", side_effect=fake_mutate):
            resumed = QUEUE.compatible_resume_engine(queue_path, authorization_path, 93, queue_hash)
        self.assertEqual(resumed["queue_id"], authorization["queue_id"])
        self.assertEqual(resumed["catalog_sha256"], authorization["catalog_sha256"])
        self.assertEqual(resumed["finding_snapshot_sha256"], authorization["finding_snapshot_sha256"])
        self.assertEqual(resumed["plan_digest"], authorization["plan_digest"])
        self.assertEqual(resumed["engine_transitions"][0]["old_engine_sha256"], authorization["old_engine_sha256"])
        self.assertEqual(resumed["engine_transitions"][0]["new_engine_sha256"], authorization["new_engine_sha256"])

    def pid_recovery_fixture(self) -> tuple[Path, Path, dict, dict, dict]:
        state = QUEUE._typed_resource_module()
        launchd, _ = self.launchd_fixture(pid=35782)
        _, launchd_current = self.launchd_fixture(pid=1267)
        postgres = json.loads(json.dumps(self.pg))
        postgres["current_state_hash"] = "8" * 64
        postgres_current = {
            "schema_version": state.RECEIPT_SCHEMA,
            "resource_id": postgres["resource_id"],
            "resource_type": postgres["resource_type"],
            "identity_sha256": QUEUE._typed_sha(postgres["identity"]),
            "state_hash": postgres["current_state_hash"],
            "state_summary": {}, "sensitive_data_included": False,
            "raw_output_included": False,
        }
        old_engine = "37b8be6a8210e058b6222fde2b1ecd558b6612a00d814f2cf88d7a1f901f3bbc"
        prior = {
            "schema_version": QUEUE.ENGINE_RESUME_SCHEMA,
            "new_engine_sha256": old_engine,
        }
        queue_path = Path(self.temp.name).resolve() / "queue-rev101.json"
        queue = {
            "schema_version": QUEUE.QUEUE_SCHEMA,
            "queue_id": "queue-d443fa523502d1c2a5f6142e", "run_id": "run-shadow",
            "target_mode": "REMEDIATE", "project_root": str(Path(self.temp.name).resolve()),
            "catalog_path": str(CATALOG.resolve()), "catalog_sha256": "a" * 64,
            "audit_directory": str(Path(self.temp.name).resolve() / "PAISHU-Codex-Global-Audit-20260812-205758"),
            "post_audit_directory": str(Path(self.temp.name).resolve() / "PAISHU-Codex-Global-Audit-20260812-205759"),
            "audit_lineage": {"audit_id": "audit-20260812-205758"},
            "finding_snapshot_sha256": "b" * 64, "findings": [],
            "plan_digest": "c" * 64, "finding_bindings": [],
            "target_bindings_digest": "d" * 64,
            "phase_slices_digest": "e" * 64, "phase_slice_bindings": [],
            "phase_slice_bindings_digest": "f" * 64,
            "approval_contract_version": QUEUE.APPROVAL_CONTRACT_CURRENT,
            "revision": 101, "state": "PARTIAL", "current_stage": "CLOSEOUT",
            "cancel_requested": False, "events": [],
            "engine_transitions": [prior],
            "stage_history": [
                {"stage": "STATUS", "entered_at": "2026-08-12T12:00:00+00:00", "revision": 0},
                {"stage": "AUDIT", "entered_at": "2026-08-12T12:01:00+00:00", "revision": 24},
                {"stage": "REMEDIATE", "entered_at": "2026-08-12T12:02:00+00:00", "revision": 90},
                {"stage": "VERIFY", "entered_at": "2026-08-12T12:03:00+00:00", "revision": 100},
                {"stage": "CLOSEOUT", "entered_at": "2026-08-12T12:03:00+00:00", "revision": 101},
            ],
            "tasks": {}, "counts": {},
        }
        def record(task_id, status, depends, action="A1", result_value=None, approval=None):
            return {
                "definition": {
                    "id": task_id, "stage": "REMEDIATE", "depends_on": depends,
                    "action_class": action,
                },
                "status": status, "attempts": 1 if task_id == "REMEDIATE-PREHASH-CHECK" else 0,
                "lease": None, "approval": approval, "result": result_value,
                "command_evidence": None, "dynamic_depends_on": [],
            }
        target_result = result("REMEDIATE-TARGET-BINDINGS")
        target_result["finding_bindings"] = [{"resource_bindings": [launchd, postgres]}]
        gate_result = result("REMEDIATE-APPROVAL-GATE")
        failure_result = result("REMEDIATE-PREHASH-CHECK", "FAILED")
        failure_result["redacted_summary"] = "PID-only prehash drift; no runtime mutation."
        failure_result["evidence_refs"] = [
            f"launchd-expected-state-sha256:{launchd['current_state_hash']}",
            f"launchd-current-state-sha256:{launchd_current['state_hash']}",
            f"postgresql-current-state-sha256:{postgres_current['state_hash']}",
            "audit-evidence:EV-GLOBAL-KNOWLEDGE-OS-2-PREHASH",
        ]
        queue["tasks"] = {
            "REMEDIATE-TARGET-BINDINGS": record("REMEDIATE-TARGET-BINDINGS", "SUCCEEDED", [], result_value=target_result),
            "REMEDIATE-APPROVAL-GATE": record(
                "REMEDIATE-APPROVAL-GATE", "SUCCEEDED", ["REMEDIATE-TARGET-BINDINGS"],
                action="A4", result_value=gate_result, approval={"engine_sha256": old_engine},
            ),
            "REMEDIATE-PREHASH-CHECK": record(
                "REMEDIATE-PREHASH-CHECK", "FAILED", ["REMEDIATE-APPROVAL-GATE"],
                result_value=failure_result,
            ),
            "REMEDIATE-APPLY-BARRIER": record(
                "REMEDIATE-APPLY-BARRIER", "BLOCKED", ["REMEDIATE-PREHASH-CHECK"],
            ),
        }
        queue["counts"] = {
            state: sum(record["status"] == state for record in queue["tasks"].values())
            for state in sorted(QUEUE.TASK_STATES)
        }
        queue_path.write_bytes(QUEUE.canonical_json(queue))
        queue_path.chmod(0o600)
        queue_hash = QUEUE.sha256_file(queue_path)
        preserved = QUEUE.sha256_bytes(QUEUE.canonical_json(QUEUE._pid_recovery_preserved_prefix(queue)))
        authorization = {
            "schema_version": QUEUE.PID_PREHASH_ENGINE_RECOVERY_SCHEMA,
            "operation": "recover-pid-prehash-engine", "decision": "approved",
            "approver": "user", "rationale": "Exact A2 PID-only engine recovery.",
            "queue_id": queue["queue_id"], "queue_path": str(queue_path),
            "queue_revision": 101, "queue_pre_sha256": queue_hash,
            "catalog_sha256": queue["catalog_sha256"],
            "audit_id": queue["audit_lineage"]["audit_id"],
            "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
            "plan_digest": queue["plan_digest"],
            "target_bindings_digest": queue["target_bindings_digest"],
            "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
            "old_engine_sha256": old_engine, "new_engine_sha256": QUEUE.engine_sha256(),
            "prior_transition_sha256": QUEUE.sha256_bytes(QUEUE.canonical_json(prior)),
            "preserved_prefix_sha256": preserved,
            "failed_task_id": "REMEDIATE-PREHASH-CHECK",
            "expected_launchd_state_sha256": launchd["current_state_hash"],
            "current_launchd_state_sha256": launchd_current["state_hash"],
            "postgresql_state_sha256": postgres_current["state_hash"],
            "approval_evidence_sha256": "9" * 64,
            "excluded_actions": QUEUE.ENGINE_RESUME_EXCLUSIONS,
            "issued_at": "2026-08-12T15:00:00+00:00", "expires_on_drift": True,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        authorization_path = Path(self.temp.name).resolve() / "authorization.json"
        dump(authorization_path, authorization)
        authorization_path.chmod(0o600)
        receipts = {"launchd_service": launchd_current, "postgresql_schema": postgres_current}
        return queue_path, authorization_path, queue, authorization, receipts

    def test_pid_prehash_engine_recovery_positive(self) -> None:
        queue_path, authorization_path, source, authorization, receipts = self.pid_recovery_fixture()
        with (
            mock.patch.object(QUEUE, "validate_queue_data", return_value={"ok": True}),
            mock.patch.object(QUEUE, "validate_resource_bindings", side_effect=lambda values, sample_current: values),
            mock.patch.object(
                QUEUE._TYPED_RESOURCE_STATE, "sample_binding",
                side_effect=lambda binding: receipts[binding["resource_type"]],
            ),
        ):
            recovered = QUEUE.recover_pid_prehash_engine(
                queue_path, authorization_path, 101, QUEUE.sha256_file(queue_path),
            )
        self.assertEqual(recovered["queue_id"], source["queue_id"])
        self.assertEqual(recovered["revision"], 102)
        self.assertEqual(recovered["current_stage"], "REMEDIATE")
        self.assertEqual(recovered["state"], "WAITING_APPROVAL")
        self.assertEqual(recovered["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"], "WAITING_APPROVAL")
        self.assertIsNone(recovered["tasks"]["REMEDIATE-APPROVAL-GATE"]["approval"])
        self.assertIsNone(recovered["tasks"]["REMEDIATE-APPROVAL-GATE"]["result"])
        self.assertEqual(recovered["tasks"]["REMEDIATE-PREHASH-CHECK"]["status"], "PENDING")
        self.assertEqual(len(recovered["engine_transitions"]), 2)
        self.assertEqual(recovered["engine_transitions"][1]["old_engine_sha256"], authorization["old_engine_sha256"])
        self.assertEqual(recovered["engine_transitions"][1]["new_engine_sha256"], authorization["new_engine_sha256"])

    def test_pid_prehash_engine_recovery_rev101_shadow(self) -> None:
        queue_path, authorization_path, source, _authorization, receipts = self.pid_recovery_fixture()
        source_hash = QUEUE.sha256_file(queue_path)
        with (
            mock.patch.object(QUEUE, "validate_queue_data", return_value={"ok": True}),
            mock.patch.object(QUEUE, "validate_resource_bindings", side_effect=lambda values, sample_current: values),
            mock.patch.object(
                QUEUE._TYPED_RESOURCE_STATE, "sample_binding",
                side_effect=lambda binding: receipts[binding["resource_type"]],
            ),
        ):
            recovered = QUEUE.recover_pid_prehash_engine(
                queue_path, authorization_path, 101, source_hash,
            )
        for field in (
            "queue_id", "catalog_sha256", "audit_lineage", "finding_snapshot_sha256",
            "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest",
        ):
            self.assertEqual(recovered[field], source[field])
        self.assertEqual(recovered["tasks"]["REMEDIATE-TARGET-BINDINGS"], source["tasks"]["REMEDIATE-TARGET-BINDINGS"])

    def test_pid_prehash_engine_recovery_rejects(self) -> None:
        cases = {
            "scope": lambda q, a, r: a.update(excluded_actions=[]),
            "engine": lambda q, a, r: a.update(old_engine_sha256="7" * 64),
            "second-transition": lambda q, a, r: q["engine_transitions"].append(dict(q["engine_transitions"][0])),
            "additional-failure": lambda q, a, r: q["tasks"]["REMEDIATE-APPLY-BARRIER"].update(status="FAILED"),
            "lease": lambda q, a, r: q["tasks"]["REMEDIATE-PREHASH-CHECK"].update(lease={"token": "x"}),
            "runtime-mutation": lambda q, a, r: q["tasks"]["REMEDIATE-PREHASH-CHECK"]["result"].update(runtime_mutation=True),
            "postgres-drift": lambda q, a, r: r["postgresql_schema"].update(state_hash="6" * 64),
            "launchd-stable-drift": lambda q, a, r: r["launchd_service"]["state_summary"].update(label="changed.service"),
        }
        for name, mutate_case in cases.items():
            with self.subTest(name=name):
                queue_path, authorization_path, queue, authorization, receipts = self.pid_recovery_fixture()
                mutate_case(queue, authorization, receipts)
                queue_path.write_bytes(QUEUE.canonical_json(queue))
                queue_path.chmod(0o600)
                authorization["queue_pre_sha256"] = QUEUE.sha256_file(queue_path)
                authorization["queue_revision"] = queue["revision"]
                authorization["preserved_prefix_sha256"] = QUEUE.sha256_bytes(
                    QUEUE.canonical_json(QUEUE._pid_recovery_preserved_prefix(queue)),
                )
                dump(authorization_path, authorization)
                authorization_path.chmod(0o600)
                before = queue_path.read_bytes()
                with (
                    mock.patch.object(QUEUE, "validate_queue_data", return_value={"ok": True}),
                    mock.patch.object(QUEUE, "validate_resource_bindings", side_effect=lambda values, sample_current: values),
                    mock.patch.object(
                        QUEUE._TYPED_RESOURCE_STATE, "sample_binding",
                        side_effect=lambda binding: receipts[binding["resource_type"]],
                    ),
                ):
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.recover_pid_prehash_engine(
                            queue_path, authorization_path, queue["revision"],
                            QUEUE.sha256_file(queue_path),
                        )
                self.assertEqual(queue_path.read_bytes(), before)


class CurrentProfileMemoryV3Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name).resolve()
        self.portable = self.project / "portable-runtime/.codex/memories"
        self.live = self.project / "live/memories"
        for root in (self.portable, self.live):
            (root / "extensions/ad_hoc/notes").mkdir(parents=True)
            (root / "extensions/ad_hoc/notes/approved.md").write_text("governed note\n")
        (self.portable / "MEMORY.md").write_text("portable aggregate bytes\n")
        (self.live / "MEMORY.md").write_text("live aggregate bytes\n")
        self.env = mock.patch.dict(os.environ, {"CODEX_HOME": str(self.live.parent)})
        self.env.start(); self.addCleanup(self.env.stop)
        source_project = AGENT.parents[3]
        for relative in ("scripts/current_package_contract.py", "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json", "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"):
            target = self.project / relative; target.parent.mkdir(parents=True, exist_ok=True)
            source = Path(os.environ["PAISHU_CURRENT_PROFILE_TEST_SOURCE"]) if relative == "scripts/current_package_contract.py" and os.environ.get("PAISHU_CURRENT_PROFILE_TEST_SOURCE") else source_project / relative
            shutil.copy2(source, target)
        self.queue = {"project_root": str(self.project)}
        self.snapshot = QUEUE.current_profile_memory_snapshot(self.queue)
        self.value = {"schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,
            "agent_runtime_mutation": False, "observed_changes": False, "actor_attribution": "unknown",
            "before": self.snapshot, "after": self.snapshot, "settlement_status": "current_profile_ready",
            "successor_required": False, "durable_memory_union_authorized": False,
            "audit_evidence_refs": ["before-proof", "after-proof"],
            "profile_binding": QUEUE.current_memory_profile_binding(self.project)}

    def write_zip(self, extra=None):
        import zipfile
        namespace = {"__name__": "profile_for_test"}
        exec((self.project / "scripts/current_package_contract.py").read_text(), namespace)
        runtime = json.loads((self.project / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json").read_text())
        note = namespace["render_condensed_runtime_memory"](runtime)
        archive = self.project / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
        archive.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive, "w") as bundle:
            bundle.writestr("PAISHU-Codex-Current/" + QUEUE.CURRENT_MEMORY_NOTE, note)
            for name, content in extra or []:
                bundle.writestr("PAISHU-Codex-Current/" + name, content)
        return archive

    def test_v3_preserves_raw_drift_and_unknown_actor_without_memory_mutation(self):
        before = {p: p.read_bytes() for root in (self.portable, self.live) for p in root.rglob("*") if p.is_file()}
        QUEUE.validate_fresh_memory_settlement(self.value, "SUCCEEDED")
        QUEUE.validate_current_settlement_snapshot(self.queue, self.value, "SUCCEEDED")
        self.assertFalse(self.value["after"]["raw_memory_parity"])
        self.assertEqual(self.value["after"]["raw_difference_count"], 1)
        self.assertEqual(self.value["actor_attribution"], "unknown")
        self.assertEqual(before, {p: p.read_bytes() for root in (self.portable, self.live) for p in root.rglob("*") if p.is_file()})

    def test_v3_note_change_delete_and_new_unknown_diff_rejected(self):
        for operation in ("change", "delete", "unknown"):
            target = self.live / ("unknown.md" if operation == "unknown" else "extensions/ad_hoc/notes/approved.md")
            original = target.read_bytes() if target.exists() else None
            if operation == "delete": target.unlink()
            else: target.write_text("changed\n")
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_current_settlement_snapshot(self.queue, self.value, "SUCCEEDED")
            if original is None: target.unlink()
            else: target.write_bytes(original)

    def test_v3_same_note_change_on_both_sides_still_requires_new_evidence(self):
        for root in (self.portable, self.live): (root / "extensions/ad_hoc/notes/approved.md").write_text("both changed\n")
        current = QUEUE.current_profile_memory_snapshot(self.queue)
        changed = dict(self.value, after=current, observed_changes=True)
        with self.assertRaisesRegex(QUEUE.QueueError, "non-protected"): QUEUE.validate_fresh_memory_settlement(changed, "SUCCEEDED")

    def test_v3_symlink_and_parent_symlink_rejected(self):
        path = self.live / "rollout_summaries"; path.symlink_to(self.portable, target_is_directory=True)
        with self.assertRaises(QUEUE.QueueError): QUEUE.current_profile_memory_snapshot(self.queue)
        path.unlink(); alias = self.project / "alias"; alias.symlink_to(self.live.parent, target_is_directory=True)
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(alias)}), self.assertRaises(QUEUE.QueueError): QUEUE.current_profile_memory_snapshot(self.queue)

    def test_v3_raw_count_zero_or_omitted_line_is_rejected(self):
        import copy
        for rewrite_hash in (False, True):
            value = copy.deepcopy(self.value)
            for name in ("before", "after"):
                value[name]["raw_diff"] = []; value[name]["raw_difference_count"] = 0
                if rewrite_hash: value[name]["raw_diff_sha256"] = QUEUE.sha256_bytes(QUEUE.canonical_json([]))
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_fresh_memory_settlement(value, "SUCCEEDED")

    def test_v3_before_build_ignores_missing_or_stale_old_zip(self):
        QUEUE.validate_current_profile_live_binding(self.queue, self.value)
        archive = self.write_zip([("nested/MEMORY.md", "old history")])
        QUEUE.validate_current_profile_live_binding(self.queue, self.value)
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_current_profile_zip(self.queue, self.value)
        self.assertTrue(archive.exists())

    def test_v3_after_build_checks_exact_current_member_and_relocated_history(self):
        self.write_zip(); self.assertEqual(QUEUE.validate_current_profile_zip(self.queue, self.value)["memory_members"], ["PAISHU-Codex-Current/" + QUEUE.CURRENT_MEMORY_NOTE])
        for extra in [[("nested/MEMORY.md", "history")], [("other/copied-data.txt", (self.live / "MEMORY.md").read_bytes())], [("other/rollout_summaries/a.md", "history")], [("portable-runtime/.codex/memories/extra.md", "history")], [("nested/.codex/memories/CURRENT_PACKAGE_RUNTIME.md", "forged")]]:
            self.write_zip(extra)
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_current_profile_zip(self.queue, self.value)

    def test_v3_profile_code_or_manifest_drift_rejected(self):
        for relative in ("scripts/current_package_contract.py", "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"):
            path = self.project / relative; original = path.read_bytes(); path.write_bytes(original + b"\n")
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_current_profile_live_binding(self.queue, self.value)
            path.write_bytes(original)

    def test_v3_host_attribution_and_union_authorization_rejected(self):
        for field, value in [("actor_attribution", "Host"), ("durable_memory_union_authorized", True), ("agent_runtime_mutation", True)]:
            with self.assertRaises(QUEUE.QueueError): QUEUE.validate_fresh_memory_settlement(dict(self.value, **{field: value}), "SUCCEEDED")

    def test_v3_explicit_runtime_gate_requires_actual_running_queue(self):
        queue = dict(self.queue, current_stage="VERIFY", tasks={})
        path = self.project / "queue.json"
        with mock.patch.object(QUEUE, "load_queue", return_value=queue), self.assertRaises(QUEUE.QueueError): QUEUE.current_profile_exit_gate(path, self.project)

    def test_v3_default_handler_unchanged_and_explicit_v3_adds_only_bound_flag(self):
        queue = {"project_root": str(self.project), "tasks": {"VERIFY-RUNTIME-PARITY": {"definition": {"kind": "command", "handler": "audit-portable-runtime"}}}}
        raw = QUEUE.handler_argv(queue, "VERIFY-RUNTIME-PARITY")
        self.assertNotIn("--current-memory-profile-queue", raw)
        queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"] = {"result": {"memory_settlement": self.value}}
        path = self.project / "queue.json"
        self.assertEqual(QUEUE.handler_argv(queue, "VERIFY-RUNTIME-PARITY", path), raw + ["--current-memory-profile-queue", str(path)])
        with self.assertRaises(QUEUE.QueueError): QUEUE.handler_argv(queue, "VERIFY-RUNTIME-PARITY")

    def build_fixture(self, schema):
        targets = [str(self.project / rel) for rel in QUEUE.CURRENT_PACKAGE_TARGETS]
        queue = dict(self.queue, current_stage="VERIFY", revision=50, queue_id="q", catalog_sha256="catalog", target_mode="REMEDIATE", plan_digest="plan", target_bindings_digest="bindings")
        approval = {key: queue[key] for key in ("queue_id", "catalog_sha256", "target_mode", "plan_digest", "target_bindings_digest")}
        approval.update(decision="approved", task_id="VERIFY-BUILD-CURRENT-PACKAGE", target_realpaths=targets, current_pre_hashes={p: "missing" for p in targets})
        queue["tasks"] = {"VERIFY-BUILD-CURRENT-PACKAGE": {"status": "RUNNING", "lease": {"token": "fixture"}, "definition": {"action_class": "A4"}, "approval": approval}, "VERIFY-POST-FRESH-MEMORY-SETTLEMENT": {"status": "SUCCEEDED", "result": {"memory_settlement": {"schema_version": schema}}}}
        return queue

    def test_current_build_helper_returns_approved_map_without_recapturing(self):
        for schema in (QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2, QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3):
            queue = self.build_fixture(schema)
            with tempfile.TemporaryDirectory() as tmp, mock.patch.object(QUEUE, "load_queue", return_value=queue), mock.patch.object(QUEUE, "sha256_path", side_effect=AssertionError("must not recapture authorization")):
                target = Path(tmp).resolve() / "approved-map.json"
                result = QUEUE.current_build_invocation(self.project / "queue.json", target)
                self.assertEqual(result["expected_prestate"], queue["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]["approval"]["current_pre_hashes"])
                self.assertEqual(result["argv"][-2:], ["--expected-prestate", str(target)])
                self.assertFalse(target.exists()); self.assertFalse(result["execute_performed"])

    def test_current_build_helper_rejects_missing_map_and_nonrunning_task(self):
        for change in ("missing_map", "not_running", "not_approved"):
            queue = self.build_fixture(QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3)
            record = queue["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]
            if change == "missing_map": record["approval"]["current_pre_hashes"] = {}
            elif change == "not_running": record["status"] = "READY"
            else: record["approval"]["decision"] = "not_applicable"
            with tempfile.TemporaryDirectory() as tmp, mock.patch.object(QUEUE, "load_queue", return_value=queue), self.assertRaises(QUEUE.QueueError):
                QUEUE.current_build_invocation(self.project / "queue.json", Path(tmp).resolve() / "map.json")


