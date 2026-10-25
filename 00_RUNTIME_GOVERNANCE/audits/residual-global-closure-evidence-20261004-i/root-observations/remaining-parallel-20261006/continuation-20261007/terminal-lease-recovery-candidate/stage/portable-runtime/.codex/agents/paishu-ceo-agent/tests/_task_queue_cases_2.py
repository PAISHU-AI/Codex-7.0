from _task_queue_support import *

class QueueCaseTests2:
    def test_successor_from_terminated_cli_uses_the_official_entrypoint(self) -> None:
        predecessor = self.supersede_status_queue()
        successor_path = self.root / "cli-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120002"
        stdout = io.StringIO()
        with mock.patch("sys.stdout", stdout):
            status = QUEUE.main([
                "successor-from-terminated", "--predecessor", str(self.queue_path),
                "--catalog", str(CATALOG), "--project-root", str(self.project),
                "--output", str(successor_path), "--run-id", "run-cli-successor",
                "--audit-directory", str(audit_directory), "--summary",
            ])
        self.assertEqual(status, 0)
        receipt = json.loads(stdout.getvalue())
        self.assertEqual(receipt["operation"], "successor-from-terminated")
        self.assertEqual(receipt["queue_id"], predecessor["queue_id"])
        self.assertEqual(QUEUE.load_queue(successor_path)["target_mode"], "AUDIT")

    def test_successor_from_complete_audit_preserves_source_and_binds_lineage(self) -> None:
        predecessor = self.complete_audit_queue()
        predecessor_bytes = self.queue_path.read_bytes()
        successor_path = self.root / "complete-audit-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120020"

        successor = QUEUE.successor_from_complete_audit(
            self.queue_path, CATALOG, self.project, successor_path,
            "run-complete-audit-successor", audit_directory,
        )

        link = successor["predecessor"]
        self.assertEqual(link["schema_version"], QUEUE.COMPLETE_AUDIT_SUCCESSOR_LINK_SCHEMA)
        self.assertEqual(link["predecessor_queue_sha256"], QUEUE.sha256_file(self.queue_path))
        self.assertEqual(link["predecessor_revision"], predecessor["revision"])
        self.assertEqual(link["predecessor_audit_lineage"], predecessor["audit_lineage"])
        self.assertEqual(link["predecessor_finding_snapshot_sha256"], predecessor["finding_snapshot_sha256"])
        self.assertEqual(successor["queue_id"], predecessor["queue_id"])
        self.assertEqual(successor["run_id"], "run-complete-audit-successor")
        self.assertEqual(successor["target_mode"], "AUDIT")
        self.assertEqual(successor["revision"], 0)
        self.assertEqual(successor["events"][0]["event"], QUEUE.COMPLETE_AUDIT_SUCCESSOR_EVENT)
        self.assertEqual(self.queue_path.read_bytes(), predecessor_bytes)
        self.assertTrue(QUEUE.validate_queue_data(successor, path=successor_path)["ok"])

    def test_terminal_complete_audit_successor_accepts_its_bound_historical_engine(self) -> None:
        predecessor = self.complete_audit_queue()
        successor_path = self.root / "complete-audit-terminal-historical-engine.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120023"
        successor = QUEUE.successor_from_complete_audit(
            self.queue_path, CATALOG, self.project, successor_path,
            "run-complete-audit-terminal-historical-engine", audit_directory,
        )
        bound_engine = successor["predecessor"]["successor_engine_sha256"]
        evolved_engine = "a" * 64
        self.assertNotEqual(bound_engine, evolved_engine)

        # Active validation remains bound to the current engine after evolution.
        with mock.patch.object(QUEUE, "engine_sha256", return_value=evolved_engine):
            with self.assertRaisesRegex(
                QUEUE.QueueError, "complete-audit successor identity binding drifted",
            ):
                QUEUE.validate_queue_data(successor, path=successor_path)

            # Only the terminal supersede/cancel source path may validate the
            # frozen identity carried by the immutable successor link.
            QUEUE.validate_queue_termination_source(successor, successor_path)

            invalid = json.loads(json.dumps(successor))
            invalid["predecessor"]["successor_engine_sha256"] = "not-a-sha256"
            with self.assertRaisesRegex(QUEUE.QueueError, "successor engine override"):
                QUEUE.validate_queue_termination_source(invalid, successor_path)

            # The same bounded historical identity is used by terminal
            # publication.  It does not rehabilitate the active form above.
            QUEUE._termination_marker(
                successor, successor_path, QUEUE.sha256_file(successor_path),
                disposition="superseded",
                reason_code="test-terminal-engine-history",
                authorization_sha256="b" * 64,
                approval_evidence_sha256="c" * 64,
                preserved_successful_result_hashes=QUEUE.successful_result_hashes(successor),
            )
            published = QUEUE._write_terminated_queue(successor_path, successor)
            self.assertEqual(published["state"], "CANCELLED")
            fresh_path = self.root / "fresh-from-terminal-historical-engine.json"
            fresh_audit = self.root / "PAISHU-Codex-Global-Audit-20260726-120024"
            fresh = QUEUE.successor_from_terminated(
                successor_path, CATALOG, self.project, fresh_path,
                "run-fresh-from-terminal-historical-engine", fresh_audit,
            )
            self.assertEqual(fresh["target_mode"], "AUDIT")
            self.assertEqual(fresh["predecessor"]["predecessor_queue_path"], str(successor_path))

    def test_successor_from_complete_audit_rejects_incomplete_or_nonnew_targets(self) -> None:
        source = self.init("AUDIT")
        source_bytes = self.queue_path.read_bytes()
        successor_path = self.root / "rejected-complete-audit-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120021"
        with self.assertRaisesRegex(QUEUE.QueueError, "immutable COMPLETE AUDIT/CLOSEOUT source"):
            QUEUE.successor_from_complete_audit(
                self.queue_path, CATALOG, self.project, successor_path,
                "run-incomplete-audit-successor", audit_directory,
            )
        self.assertEqual(self.queue_path.read_bytes(), source_bytes)
        self.assertFalse(successor_path.exists())

        source = self.complete_audit_queue(queue=source, queue_path=self.queue_path)
        audit_directory.mkdir()
        with self.assertRaisesRegex(QUEUE.QueueError, "audit directory must be an absent canonical path"):
            QUEUE.successor_from_complete_audit(
                self.queue_path, CATALOG, self.project, successor_path,
                "run-existing-audit-directory", audit_directory,
            )
        self.assertEqual(QUEUE.load_queue(self.queue_path)["revision"], source["revision"])
        self.assertFalse(successor_path.exists())

    def test_successor_from_complete_audit_cli_uses_the_official_entrypoint(self) -> None:
        predecessor = self.complete_audit_queue()
        successor_path = self.root / "cli-complete-audit-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120022"
        stdout = io.StringIO()
        with mock.patch("sys.stdout", stdout):
            status = QUEUE.main([
                "successor-from-complete-audit", "--predecessor", str(self.queue_path),
                "--catalog", str(CATALOG), "--project-root", str(self.project),
                "--output", str(successor_path), "--run-id", "run-cli-complete-audit-successor",
                "--audit-directory", str(audit_directory), "--summary",
            ])
        self.assertEqual(status, 0)
        receipt = json.loads(stdout.getvalue())
        self.assertEqual(receipt["operation"], "successor-from-complete-audit")
        self.assertEqual(receipt["queue_id"], predecessor["queue_id"])
        self.assertEqual(QUEUE.load_queue(successor_path)["target_mode"], "AUDIT")

    def test_catalog_drift_successor_termination_is_hash_bound_and_restartable(self) -> None:
        self.supersede_status_queue()
        contracts = self.root / "contracts"; contracts.mkdir()
        catalog = contracts / "executable-task-catalog.json"
        registry = contracts / "internal-capability-registry.json"
        shutil.copy2(CATALOG, catalog); shutil.copy2(REGISTRY, registry)
        successor_path = self.root / "catalog-drift-successor.json"
        successor = QUEUE.successor_from_terminated(
            self.queue_path, catalog, self.project, successor_path,
            "run-catalog-drift", self.root / "PAISHU-Codex-Global-Audit-20260726-130000",
        )
        catalog.write_text(catalog.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        bindings = QUEUE.catalog_drift_successor_termination_bindings(successor, successor_path)
        summary = "Synthetic catalog-drift successor-only terminal authorization."
        authorization = {
            "schema_version": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_SCHEMA,
            "operation": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_OPERATION,
            "decision": "approved", "approver": "rule-governor-test",
            "rationale": "Catalog changed after successor initialization.",
            **bindings, "approval_evidence_summary": summary,
            "approval_evidence_sha256": hashlib.sha256(summary.encode()).hexdigest(),
            "issued_at": QUEUE.now(), "expires_on_drift": True,
            "external_side_effect": False, "data_leaves_device": False,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        authorization_path = self.root / "catalog-drift-authorization.json"
        dump(authorization_path, authorization); authorization_path.chmod(0o600)
        terminated = QUEUE.terminate_catalog_drift_successor(
            successor_path, authorization_path, successor["revision"],
            QUEUE.sha256_file(successor_path),
        )
        self.assertEqual(terminated["state"], "CANCELLED")
        self.assertEqual(terminated["termination"]["disposition"], "superseded")
        self.assertEqual(terminated["termination"]["reason_code"], "catalog-drift-successor")
        self.assertTrue(all(record["status"] in QUEUE.TERMINAL and record["lease"] is None for record in terminated["tasks"].values()))

        restarted = QUEUE.successor_from_terminated(
            successor_path, catalog, self.project, self.root / "catalog-drift-restarted.json",
            "run-catalog-drift-restarted", self.root / "PAISHU-Codex-Global-Audit-20260726-130001",
        )
        self.assertEqual(restarted["revision"], 0)
        self.assertTrue(all(record["result"] is None and record["approval"] is None for record in restarted["tasks"].values()))

    def test_catalog_drift_successor_chain_uses_terminal_marker_history(self) -> None:
        self.supersede_status_queue()
        contracts = self.root / "contracts"; contracts.mkdir()
        catalog = contracts / "executable-task-catalog.json"
        registry = contracts / "internal-capability-registry.json"
        shutil.copy2(CATALOG, catalog); shutil.copy2(REGISTRY, registry)

        first_path = self.root / "catalog-drift-chain-first.json"
        first = QUEUE.successor_from_terminated(
            self.queue_path, catalog, self.project, first_path,
            "run-catalog-drift-chain-first",
            self.root / "PAISHU-Codex-Global-Audit-20260726-130010",
        )
        catalog.write_text(catalog.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        first_bindings = QUEUE.catalog_drift_successor_termination_bindings(first, first_path)
        first_summary = "Synthetic first catalog-drift chain authorization."
        first_authorization = {
            "schema_version": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_SCHEMA,
            "operation": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_OPERATION,
            "decision": "approved", "approver": "rule-governor-test",
            "rationale": "Seal the first drifted successor.",
            **first_bindings, "approval_evidence_summary": first_summary,
            "approval_evidence_sha256": hashlib.sha256(first_summary.encode()).hexdigest(),
            "issued_at": QUEUE.now(), "expires_on_drift": True,
            "external_side_effect": False, "data_leaves_device": False,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        first_authorization_path = self.root / "catalog-drift-chain-first-authorization.json"
        dump(first_authorization_path, first_authorization); first_authorization_path.chmod(0o600)
        first = QUEUE.terminate_catalog_drift_successor(
            first_path, first_authorization_path, first["revision"],
            QUEUE.sha256_file(first_path),
        )

        second_path = self.root / "catalog-drift-chain-second.json"
        second = QUEUE.successor_from_terminated(
            first_path, catalog, self.project, second_path,
            "run-catalog-drift-chain-second",
            self.root / "PAISHU-Codex-Global-Audit-20260726-130011",
        )
        catalog.write_text(catalog.read_text(encoding="utf-8") + "\n", encoding="utf-8")

        original_link = json.loads(json.dumps(second["predecessor"]))
        original_event_detail = second["events"][0]["detail"]
        missing_marker_path = self.root / "catalog-drift-chain-missing-marker.json"
        missing_marker = json.loads(first_path.read_text(encoding="utf-8"))
        missing_marker.pop("termination")
        dump(missing_marker_path, missing_marker); missing_marker_path.chmod(0o600)
        second["predecessor"]["predecessor_queue_path"] = str(missing_marker_path)
        second["predecessor"]["predecessor_queue_sha256"] = QUEUE.sha256_file(missing_marker_path)
        second["predecessor"]["termination_marker"]["queue_path"] = str(missing_marker_path)
        second["events"][0]["detail"] = QUEUE.successor_link_detail(second["predecessor"])
        with self.assertRaisesRegex(QUEUE.QueueError, "terminal marker"):
            QUEUE.catalog_drift_successor_termination_bindings(second, second_path)
        second["predecessor"] = original_link
        second["events"][0]["detail"] = original_event_detail

        second_bindings = QUEUE.catalog_drift_successor_termination_bindings(second, second_path)
        second_summary = "Synthetic second catalog-drift chain authorization."
        second_authorization = {
            "schema_version": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_SCHEMA,
            "operation": QUEUE.CATALOG_DRIFT_SUCCESSOR_TERMINATION_OPERATION,
            "decision": "approved", "approver": "rule-governor-test",
            "rationale": "Seal the chained drifted successor.",
            **second_bindings, "approval_evidence_summary": second_summary,
            "approval_evidence_sha256": hashlib.sha256(second_summary.encode()).hexdigest(),
            "issued_at": QUEUE.now(), "expires_on_drift": True,
            "external_side_effect": False, "data_leaves_device": False,
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        second_authorization_path = self.root / "catalog-drift-chain-second-authorization.json"
        dump(second_authorization_path, second_authorization); second_authorization_path.chmod(0o600)
        terminated = QUEUE.terminate_catalog_drift_successor(
            second_path, second_authorization_path, second["revision"],
            QUEUE.sha256_file(second_path),
        )
        self.assertEqual(terminated["state"], "CANCELLED")
        self.assertEqual(terminated["termination"]["disposition"], "superseded")
        self.assertEqual(terminated["termination"]["reason_code"], "catalog-drift-successor")
        self.assertEqual(
            terminated["predecessor"]["termination_marker"]["authorization_sha256"],
            first["termination"]["authorization_sha256"],
        )
        self.assertTrue(all(
            record["lease"] is None
            and (record["result"] is None or record["result"]["runtime_mutation"] is False)
            for record in terminated["tasks"].values()
        ))

    def test_catalog_drift_successor_termination_rejects_ordinary_mutating_and_leased_queues(self) -> None:
        ordinary = self.init()
        catalog = CATALOG
        with self.assertRaisesRegex(QUEUE.QueueError, "ordinary Queue"):
            QUEUE.catalog_drift_successor_termination_bindings(ordinary, self.queue_path)
        self.queue_path.unlink()

        self.supersede_status_queue()
        contracts = self.root / "contracts"; contracts.mkdir()
        catalog = contracts / "executable-task-catalog.json"
        registry = contracts / "internal-capability-registry.json"
        shutil.copy2(CATALOG, catalog); shutil.copy2(REGISTRY, registry)
        successor_path = self.root / "candidate-successor.json"
        successor = QUEUE.successor_from_terminated(
            self.queue_path, catalog, self.project, successor_path,
            "run-candidate-successor", self.root / "PAISHU-Codex-Global-Audit-20260726-130002",
        )
        with self.assertRaisesRegex(QUEUE.QueueError, "hash mismatch"):
            QUEUE.catalog_drift_successor_termination_bindings(successor, successor_path)
        task_id = "STATUS-CAPABILITY-SURFACES"
        capability_script = self.root / "scripts/validate_capability_matrix.py"
        capability_script.parent.mkdir(parents=True, exist_ok=True)
        capability_script.write_text("# inert capability fixture\n", encoding="utf-8")
        receipt = {
            "schema_version": QUEUE.CAPABILITY_MATRIX_RECEIPT_SCHEMA,
            "ok": True, "task_id": task_id, "sensitive_data_included": False,
            "raw_session_content_included": False, "runtime_mutation": False,
        }
        completed = subprocess.CompletedProcess([sys.executable], 0, json.dumps(receipt).encode(), b"")
        with mock.patch.object(QUEUE, "run_capability_matrix_process", return_value=completed):
            successor = QUEUE.execute_task(successor_path, task_id, successor["revision"])
        catalog.write_text(catalog.read_text(encoding="utf-8") + "\n", encoding="utf-8")

        successor["tasks"][task_id]["result"]["runtime_mutation"] = True
        with self.assertRaisesRegex(QUEUE.QueueError, "Runtime mutation"):
            QUEUE.catalog_drift_successor_termination_bindings(successor, successor_path)
        successor["tasks"][task_id]["result"]["runtime_mutation"] = False
        successor["tasks"]["STATUS-AGENT-INTEGRITY"]["lease"] = {"token": "lease", "expires_at": "2099-01-01T00:00:00+00:00", "worker": "test"}
        with self.assertRaisesRegex(QUEUE.QueueError, "lease"):
            QUEUE.catalog_drift_successor_termination_bindings(successor, successor_path)

    def test_catalog_drift_receipts_admit_only_settled_manifest_and_exact_g15_current_slice(self) -> None:
        root = self.project
        targets = [str((root / relative).resolve()) for relative in QUEUE.CURRENT_PACKAGE_TARGETS]
        manifest_id = "REMEDIATE-REFRESH-MANIFESTS"
        slice_id = "REMEDIATE-SLICE-0123456789abcdef"
        verification = [
            f"{label}:{'a' * 64}" for label in sorted({
                "zip-sha256", "zip-sidecar-sha256", "installer-sha256",
                "installer-sidecar-sha256", "prompt-sha256", "prompt-sidecar-sha256",
            })
        ]
        queue = {
            "project_root": str(root),
            "tasks": {
                manifest_id: {
                    "status": "SUCCEEDED", "lease": None,
                    "definition": {"id": manifest_id, "kind": "command", "handler": "generate-runtime-governance-manifests"},
                    "result": result(manifest_id, mutation=True),
                },
                slice_id: {
                    "status": "SUCCEEDED", "lease": None,
                    "definition": {
                        "id": slice_id, "kind": "finding-remediation-slice", "action_class": "A4",
                        "phase_slice_binding": {
                            "phase": "A4", "user_action_class": "A2",
                            "parent_finding_id": "G15-CURRENT-PACKAGE-FRESHNESS",
                            "target_realpaths": targets,
                        },
                    },
                    "result": {**result(slice_id, mutation=True), "verification_evidence": verification},
                },
            },
        }
        self.assertEqual(len(QUEUE.catalog_drift_receipt_hashes(queue)), 2)
        mutations = (
            lambda q: q["tasks"][slice_id]["definition"]["phase_slice_binding"]["target_realpaths"].append("/tmp/extra"),
            lambda q: q["tasks"][slice_id]["definition"]["phase_slice_binding"].__setitem__("parent_finding_id", "G14-OTHER"),
            lambda q: q["tasks"][slice_id]["result"].pop("verification_evidence"),
            lambda q: q["tasks"][slice_id].__setitem__("lease", {"token": "active"}),
        )
        for mutate in mutations:
            rejected = json.loads(json.dumps(queue))
            mutate(rejected)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.catalog_drift_receipt_hashes(rejected)

    def test_successor_from_terminated_rejects_nonterminal_invalid_and_non_superseded_sources(self) -> None:
        ordinary = self.init()
        output = self.root / "rejected-successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120001"
        ordinary_bytes = self.queue_path.read_bytes()
        with self.assertRaisesRegex(QUEUE.QueueError, "superseded terminal Queue"):
            QUEUE.successor_from_terminated(
                self.queue_path, CATALOG, self.project, output,
                "run-successor", audit_directory,
            )
        self.assertEqual(self.queue_path.read_bytes(), ordinary_bytes)
        self.assertFalse(output.exists())

        cancelled = QUEUE.cancel(self.queue_path, ordinary["revision"])
        cancelled_bytes = self.queue_path.read_bytes()
        with self.assertRaisesRegex(QUEUE.QueueError, "superseded terminal Queue"):
            QUEUE.successor_from_terminated(
                self.queue_path, CATALOG, self.project, output,
                "run-successor", audit_directory,
            )
        self.assertEqual(self.queue_path.read_bytes(), cancelled_bytes)
        self.assertFalse(output.exists())

        invalid_path = self.root / "invalid-terminal.json"
        invalid_path.write_bytes(cancelled_bytes.replace(b'"CANCELLED"', b'"BROKEN"', 1))
        invalid_path.chmod(0o600)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.successor_from_terminated(
                invalid_path, CATALOG, self.project, output,
                "run-successor", audit_directory,
            )
        self.assertFalse(output.exists())

    def test_continue_to_remediate_preserves_prefix_and_adds_exact_boundary(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            source_tasks = json.loads(json.dumps(source["tasks"]))
            source_events = json.loads(json.dumps(source["events"]))
            source_stages = json.loads(json.dumps(source["stage_history"]))
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220001"
            approval = self.continuation_authorization(source, post_audit)
            continued = QUEUE.continue_to_remediate(
                self.queue_path, post_audit, approval, source["revision"]
            )

            self.assertEqual((len(source_tasks), len(continued["tasks"])), (52, 98))
            for task_id, record in source_tasks.items():
                self.assertEqual(continued["tasks"][task_id], record)
            self.assertEqual(continued["events"][:len(source_events)], source_events)
            self.assertEqual(continued["stage_history"][:len(source_stages)], source_stages)
            self.assertEqual(len(continued["events"]), len(source_events) + 1)
            self.assertEqual(len(continued["stage_history"]), len(source_stages) + 1)
            self.assertEqual(continued["revision"], source["revision"] + 1)
            self.assertEqual(continued["target_mode"], "REMEDIATE")
            self.assertEqual(continued["current_stage"], "REMEDIATE")
            self.assertEqual(continued["state"], "RUNNING")
            self.assertEqual(
                [item["task_id"] for item in QUEUE.next_tasks(continued)],
                ["REMEDIATE-INGEST-FINDINGS"],
            )
            self.assertIsNone(continued["plan_digest"])
            self.assertIsNone(continued["target_bindings_digest"])
            self.assertIsNone(continued["post_audit_lineage"])
            self.assertFalse(continued["continuation"]["remediation_authority"])
            self.assertFalse(post_audit.exists())
            for record in continued["tasks"].values():
                if record["definition"]["action_class"] in {"A3", "A4"}:
                    self.assertIsNone(record["approval"])
            self.assertTrue(QUEUE.validate_queue_data(continued, path=self.queue_path)["ok"])

            frozen = self.queue_path.read_bytes()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, continued["revision"]
                )
            self.assertEqual(self.queue_path.read_bytes(), frozen)

    def test_validated_partial_audit_continues_without_erasing_manual_checks(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue(closeout_outcome="MANUAL_CHECK")
            self.assertEqual(source["state"], "PARTIAL")
            self.assertEqual(source["tasks"]["AUDIT-VALIDATE-ARTIFACTS"]["status"], "SUCCEEDED")
            source_hash = QUEUE.sha256_file(self.queue_path)
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220001"
            approval = self.continuation_authorization(source, post_audit)
            continued = QUEUE.continue_to_remediate(
                self.queue_path, post_audit, approval, source["revision"]
            )
            self.assertEqual(continued["tasks"]["AUDIT-CLOSEOUT"]["status"], "MANUAL_CHECK")
            self.assertEqual(continued["continuation"]["queue_prefix_sha256"], source_hash)
            self.assertFalse(continued["continuation"]["remediation_authority"])
            self.assertEqual([r["task_id"] for r in QUEUE.next_tasks(continued)],
                             ["REMEDIATE-INGEST-FINDINGS"])
            self.assertTrue(QUEUE.validate_queue_data(continued, path=self.queue_path)["ok"])

    def test_continuation_replays_audit_prefix_after_remediate_failure_summary(self) -> None:
        """A derived REMEDIATE failure summary must not alter the AUDIT prefix."""
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220013"
            approval = self.continuation_authorization(source, post_audit)
            continued = QUEUE.continue_to_remediate(
                self.queue_path, post_audit, approval, source["revision"],
            )

            task_id = "REMEDIATE-REFRESH-MANIFESTS"
            record = continued["tasks"][task_id]
            record["status"] = "FAILED"
            record["attempts"] = 1
            record["lease"] = None
            empty_hash = QUEUE.sha256_bytes(b"")
            record["command_evidence"] = {
                "handler": record["definition"]["handler"],
                "exit_code": 1,
                "stdout_bytes": 0,
                "stderr_bytes": 0,
                "stdout_sha256": empty_hash,
                "stderr_sha256": empty_hash,
                "error_class": "command",
                "error_code": "COMMAND_EXIT_1",
            }
            record["result"] = {
                "schema_version": QUEUE.RESULT_SCHEMA,
                "task_id": task_id,
                "outcome": "FAILED",
                "redacted_summary": "Synthetic redacted command failure.",
                "evidence_refs": [],
                "sensitive_data_included": False,
                "raw_session_content_included": False,
                "runtime_mutation": False,
            }
            QUEUE.append_event(continued, "TASK_COMPLETED", task_id, "outcome=FAILED")
            QUEUE.refresh(continued)

            self.assertIn("failure_summary", continued)
            self.assertEqual(
                continued["failure_summary"]["last_failed_task"], task_id,
            )
            self.assertTrue(
                QUEUE.validate_queue_data(continued, path=self.queue_path)["ok"]
            )

    def test_continuation_authorization_tampering_fails_without_ledger_mutation(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220002"
            approval = self.continuation_authorization(source, post_audit)
            baseline = json.loads(approval.read_text(encoding="utf-8"))
            bad_values = {
                "decision": "denied",
                "queue_id": "queue-wrong",
                "run_id": "run-wrong",
                "queue_path": str(self.root / "wrong-queue.json"),
                "binding_revision": source["revision"] + 1,
                "source_target_mode": "STATUS",
                "target_mode": "AUDIT",
                "audit_id": "audit-wrong",
                "audit_artifact_set_sha256": "f" * 64,
                "finding_snapshot_sha256": "e" * 64,
                "queue_prefix_sha256": "d" * 64,
                "event_prefix_sha256": "c" * 64,
                "engine_sha256": "b" * 64,
                "idempotency_key": "a" * 64,
                "remediation_authority": True,
                "expires_on_drift": False,
                "plan_digest": "a" * 64,
            }
            frozen = self.queue_path.read_bytes()
            for field, bad in bad_values.items():
                with self.subTest(field=field):
                    value = json.loads(json.dumps(baseline))
                    value[field] = bad
                    dump(approval, value)
                    approval.chmod(0o600)
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.continue_to_remediate(
                            self.queue_path, post_audit, approval, source["revision"]
                        )
                    self.assertEqual(self.queue_path.read_bytes(), frozen)
                    self.assertFalse(post_audit.exists())

            missing = json.loads(json.dumps(baseline))
            missing.pop("idempotency_key")
            dump(approval, missing)
            approval.chmod(0o600)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, source["revision"]
                )
            self.assertEqual(self.queue_path.read_bytes(), frozen)

    def test_continuation_rejects_unsafe_paths_and_drift_without_mutation(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220003"
            approval = self.continuation_authorization(source, post_audit)
            frozen = self.queue_path.read_bytes()

            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, Path("relative-post-audit"), approval, source["revision"]
                )
            existing = self.root / "PAISHU-Codex-Global-Audit-20260718-220004"
            existing.mkdir()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, existing, approval, source["revision"]
                )
            linked = self.root / "PAISHU-Codex-Global-Audit-20260718-220005"
            linked.symlink_to(existing, target_is_directory=True)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, linked, approval, source["revision"]
                )
            nested = self.root / "nested"
            nested.mkdir()
            noncanonical = nested / ".." / "PAISHU-Codex-Global-Audit-20260718-220008"
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, noncanonical, approval, source["revision"]
                )
            real_parent = self.root / "real-audit-parent"
            real_parent.mkdir()
            linked_parent = self.root / "linked-audit-parent"
            linked_parent.symlink_to(real_parent, target_is_directory=True)
            ancestor_linked = linked_parent / "PAISHU-Codex-Global-Audit-20260718-220009"
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, ancestor_linked, approval, source["revision"]
                )
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path,
                    Path(source["audit_directory"]),
                    approval,
                    source["revision"],
                )
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, source["revision"] + 1
                )

            approval.chmod(0o644)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, source["revision"]
                )
            approval.chmod(0o600)
            approval_link = self.root / "approval-link.json"
            approval_link.symlink_to(approval)
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval_link, source["revision"]
                )
            self.assertEqual(self.queue_path.read_bytes(), frozen)
            self.assertFalse(post_audit.exists())

    def test_continuation_rejects_prefix_artifact_registry_and_engine_drift(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220006"
            approval = self.continuation_authorization(source, post_audit)
            source_bytes = self.queue_path.read_bytes()

            variants = []
            event_drift = json.loads(json.dumps(source))
            event_drift["events"][0]["detail"] += ";tampered"
            variants.append(("event-prefix", event_drift))
            stage_drift = json.loads(json.dumps(source))
            stage_drift["stage_history"][0]["entered_at"] = "2026-01-01T00:00:00+00:00"
            variants.append(("stage-prefix", stage_drift))
            task_drift = json.loads(json.dumps(source))
            task_drift["tasks"]["AUDIT-CLOSEOUT"]["result"]["redacted_summary"] += " drift"
            variants.append(("task-prefix", task_drift))
            missing_task = json.loads(json.dumps(source))
            missing_task["tasks"].pop("AUDIT-CLOSEOUT-CANDIDATE-HANDOFF")
            missing_task["counts"]["SKIPPED"] -= 1
            variants.append(("missing-fixed-task", missing_task))
            for name, variant in variants:
                with self.subTest(name=name):
                    QUEUE.atomic_write(self.queue_path, variant)
                    before = self.queue_path.read_bytes()
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.continue_to_remediate(
                            self.queue_path, post_audit, approval, source["revision"]
                        )
                    self.assertEqual(self.queue_path.read_bytes(), before)
                    QUEUE.atomic_write(self.queue_path, source)

            findings = Path(source["audit_directory"]) / "FINDINGS.jsonl"
            original_findings = findings.read_bytes()
            findings.write_bytes(original_findings + b"\n")
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    self.queue_path, post_audit, approval, source["revision"]
                )
            findings.write_bytes(original_findings)
            self.assertEqual(self.queue_path.read_bytes(), source_bytes)

            with mock.patch.object(QUEUE, "engine_sha256", return_value="f" * 64):
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.continue_to_remediate(
                        self.queue_path, post_audit, approval, source["revision"]
                    )
            with mock.patch.object(
                QUEUE, "capability_registry_sha256", return_value="e" * 64
            ):
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.continue_to_remediate(
                        self.queue_path, post_audit, approval, source["revision"]
                    )
            self.assertEqual(self.queue_path.read_bytes(), source_bytes)
            self.assertFalse(post_audit.exists())

    def test_continuation_rejects_nonterminal_cancelled_leased_and_extra_task_sources(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220007"
            approval = self.continuation_authorization(source, post_audit)
            catalog, _, summary = QUEUE.load_catalog(CATALOG)

            nonterminal = json.loads(json.dumps(source))
            closeout = nonterminal["tasks"]["AUDIT-CLOSEOUT"]
            closeout["status"] = "PENDING"
            closeout["attempts"] = 0
            closeout["result"] = None
            QUEUE.refresh(nonterminal)

            cancelled = json.loads(json.dumps(source))
            cancelled["cancel_requested"] = True
            QUEUE.refresh(cancelled)

            leased = json.loads(json.dumps(source))
            leased["tasks"]["AUDIT-CLOSEOUT"]["lease"] = {
                "worker": "stale-worker",
                "token": "a" * 32,
                "claimed_at": QUEUE.now(),
                "expires_at": "2099-01-01T00:00:00+00:00",
            }

            extra = json.loads(json.dumps(source))
            raw = next(
                task for task in catalog["tasks"]
                if task["id"] == "REMEDIATE-INGEST-FINDINGS"
            )
            definition = QUEUE.effective_task(raw, catalog["default_task_policy"])
            extra["tasks"][definition["id"]] = QUEUE.task_record(definition)
            QUEUE.refresh(extra)

            for name, variant in (
                ("nonterminal", nonterminal),
                ("cancelled", cancelled),
                ("leased", leased),
                ("unexpected-fixed", extra),
            ):
                with self.subTest(name=name):
                    QUEUE.atomic_write(self.queue_path, variant)
                    before = self.queue_path.read_bytes()
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.continue_to_remediate(
                            self.queue_path, post_audit, approval, source["revision"]
                        )
                    self.assertEqual(self.queue_path.read_bytes(), before)
                    QUEUE.atomic_write(self.queue_path, source)
            self.assertFalse(post_audit.exists())

    def test_continuation_rejects_source_shape_carryover_and_replay(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            source = self.complete_audit_queue()
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220010"
            approval = self.continuation_authorization(source, post_audit)

            variants: list[tuple[str, dict]] = []
            non_audit = json.loads(json.dumps(source))
            non_audit["target_mode"] = "STATUS"
            variants.append(("non-audit", non_audit))
            non_complete = json.loads(json.dumps(source))
            non_complete["state"] = "RUNNING"
            variants.append(("non-complete", non_complete))
            non_closeout = json.loads(json.dumps(source))
            non_closeout["current_stage"] = "AUDIT"
            variants.append(("non-closeout", non_closeout))
            dynamic = json.loads(json.dumps(source))
            dynamic["tasks"]["AUDIT-CLOSEOUT"]["definition"]["dynamic"] = True
            variants.append(("dynamic", dynamic))
            old_plan = json.loads(json.dumps(source))
            old_plan["plan_digest"] = "a" * 64
            variants.append(("old-plan", old_plan))
            old_bindings = json.loads(json.dumps(source))
            old_bindings["target_bindings_digest"] = "b" * 64
            variants.append(("old-target-bindings", old_bindings))
            old_approval = json.loads(json.dumps(source))
            old_approval["tasks"]["AUDIT-CLOSEOUT"]["approval"] = {
                "schema_version": QUEUE.APPROVAL_SCHEMA,
                "task_id": "AUDIT-CLOSEOUT",
                "sensitive_data_included": False,
                "raw_session_content_included": False,
            }
            variants.append(("old-task-approval", old_approval))

            for name, variant in variants:
                with self.subTest(name=name):
                    QUEUE.atomic_write(self.queue_path, variant)
                    before = self.queue_path.read_bytes()
                    with self.assertRaises(QUEUE.QueueError):
                        QUEUE.continue_to_remediate(
                            self.queue_path, post_audit, approval, source["revision"]
                        )
                    self.assertEqual(self.queue_path.read_bytes(), before)
                    QUEUE.atomic_write(self.queue_path, source)

            clone_path = self.root / "cloned-audit-queue.json"
            shutil.copyfile(self.queue_path, clone_path)
            clone_path.chmod(0o600)
            clone_before = clone_path.read_bytes()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    clone_path, post_audit, approval, source["revision"]
                )
            self.assertEqual(clone_path.read_bytes(), clone_before)

    def test_continuation_rejects_a_real_status_queue_with_a_controlled_error(self) -> None:
        queue = self.init("STATUS")
        post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-220012"
        missing_authorization = self.root / "missing-continuation-authorization.json"
        frozen = self.queue_path.read_bytes()

        with self.assertRaisesRegex(
            QUEUE.QueueError,
            "only a validated terminal AUDIT/CLOSEOUT queue may continue",
        ):
            QUEUE.continue_to_remediate(
                self.queue_path,
                post_audit,
                missing_authorization,
                queue["revision"],
            )

        self.assertEqual(self.queue_path.read_bytes(), frozen)
        self.assertFalse(post_audit.exists())
