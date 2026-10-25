from _task_queue_support import *

class QueueCaseTests1:
    def test_canonical_catalog_is_complete(self) -> None:
        data, digest, summary = QUEUE.load_catalog(CATALOG)
        self.assertEqual(data["catalog_version"], "1.4.0")
        self.assertEqual(data["stage_order"], list(QUEUE.STAGES))
        self.assertEqual(summary["task_count"], 104)
        self.assertEqual(summary["domain_owner_count"], 15)
        self.assertRegex(digest, r"^[0-9a-f]{64}$")

    def test_new_remediate_ledgers_require_persisted_a3_bundle_consumption(self) -> None:
        queue = self.init("REMEDIATE")
        self.assertEqual(queue["approval_contract_version"], QUEUE.APPROVAL_CONTRACT_CURRENT)
        self.assertEqual(QUEUE.APPROVAL_CONTRACT_CURRENT, 3)
        self.assertTrue(QUEUE.approval_requires_persisted_plan_bundle(
            queue, {"action_class": "A3", "kind": "finding-remediation-slice"},
        ))
        self.assertFalse(QUEUE.approval_requires_persisted_plan_bundle(
            queue, {"action_class": "A3", "kind": "queue-operation"},
        ))
        self.assertFalse(QUEUE.approval_requires_persisted_plan_bundle(
            queue, {"action_class": "A4", "kind": "finding-remediation-slice"},
        ))
        queue["approval_contract_version"] = QUEUE.APPROVAL_CONTRACT_PHASE_SLICES
        self.assertFalse(QUEUE.approval_requires_persisted_plan_bundle(
            queue, {"action_class": "A3", "kind": "finding-remediation-slice"},
        ))

    def test_user_facing_phase_mapping_is_deterministic(self) -> None:
        self.assertEqual(QUEUE.legacy_phase_for_user_facing_action("A1"), "A3")
        self.assertEqual(QUEUE.legacy_phase_for_user_facing_action("A2"), "A4")
        self.assertEqual(QUEUE.user_facing_action_for_legacy_phase("A3"), "A1")
        self.assertEqual(QUEUE.user_facing_action_for_legacy_phase("A4"), "A2")

    def test_legacy_a3_a4_bindings_remain_acceptable(self) -> None:
        for phase in ("A3", "A4"):
            with self.subTest(phase=phase):
                queue, parent, binding = self.phase_slice_fixture(
                    phase=phase, include_user_action=False,
                )
                QUEUE.validate_phase_slice_binding_v1(
                    queue, binding["parent_task_id"], parent, binding,
                )

    def test_inconsistent_mixed_phase_slice_actions_fail_closed(self) -> None:
        raw = {
            "phase": "A3", "user_action_class": "A2",
            "target_realpaths": [str((self.project / "target").resolve())],
        }
        with self.assertRaisesRegex(QUEUE.QueueError, "conflicts"):
            QUEUE.normalize_phase_slice_request_action(raw, label="test slice")

    def test_phase_slice_approval_requires_translated_user_action(self) -> None:
        queue, parent, binding = self.phase_slice_fixture(phase="A4", include_user_action=True)
        task_id = QUEUE.phase_slice_task_id(binding["parent_finding_id"], binding["slice_id"])
        queue.update({
            "target_mode": "REMEDIATE", "revision": 7, "plan_digest": "1" * 64,
            "target_bindings_digest": "2" * 64,
            "approval_contract_version": QUEUE.APPROVAL_CONTRACT_CURRENT,
            "phase_slice_bindings_digest": "3" * 64,
            "tasks": {task_id: {"definition": {"action_class": "A4", "phase_slice_binding": binding}}},
        })
        approval = {
            "schema_version": QUEUE.APPROVAL_SCHEMA, "task_id": task_id,
            "decision": "approved", "approver": "test-governor", "rationale": "exact A2 Live slice",
            "queue_id": queue["queue_id"], "catalog_sha256": queue["catalog_sha256"],
            "target_mode": "REMEDIATE", "binding_revision": queue["revision"],
            "plan_digest": queue["plan_digest"], "target_bindings_digest": queue["target_bindings_digest"],
            "issued_at": QUEUE.now(), "sensitive_data_included": False,
            "raw_session_content_included": False, "audit_id": binding["audit_id"],
            "artifact_set_sha256": binding["artifact_set_sha256"],
            "finding_snapshot_sha256": binding["finding_snapshot_sha256"],
            "idempotency_key": binding["idempotency_key"], "parent_finding_id": binding["parent_finding_id"],
            "slice_id": binding["slice_id"], "phase": "A4",
            "user_action_class": "A2", "parent_binding_digest": binding["parent_binding_digest"],
            "slice_plan_digest": binding["slice_plan_digest"],
            "slice_prehash_digest": binding["slice_prehash_digest"],
            "target_realpaths": binding["target_realpaths"],
            "current_pre_hashes": binding["current_pre_hashes"],
            "engine_sha256": QUEUE.engine_sha256(),
            "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        }
        with mock.patch.object(QUEUE, "validate_current_lineage"), mock.patch.object(QUEUE, "validate_current_prehashes"):
            self.assertEqual(QUEUE.validate_approval(approval, queue, task_id)["user_action_class"], "A2")
            inconsistent = dict(approval); inconsistent["user_action_class"] = "A1"
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_approval(inconsistent, queue, task_id)

    def test_bind_phase_slice_request_normalizes_user_facing_a2_to_a4(self) -> None:
        raw = {
            "user_action_class": "A2",
            "target_realpaths": [str((self.project / "live-target").resolve())],
        }
        self.assertEqual(
            QUEUE.normalize_phase_slice_request_action(raw, label="test slice"),
            ("A4", "A2"),
        )

    def test_status_direct_evidence_and_collector_semantics(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}
        for task_id in ("STATUS-USER-PREFERENCES", "STATUS-RESTORE-READINESS", "STATUS-PACKAGE-FRESHNESS"):
            self.assertIn(task_id, tasks["STATUS-AUTHORITY-DRIFT-FRESHNESS"]["depends_on"])
        for task in tasks.values():
            if task["kind"] == "command" and task["stage"] in {"STATUS", "AUDIT"}:
                if task["id"] == "AUDIT-VALIDATE-ARTIFACTS":
                    self.assertEqual((task["command_semantics"], task["accepted_exit_codes"]), ("gate", [0]))
                else:
                    self.assertEqual((task["command_semantics"], task["accepted_exit_codes"]), ("collector", [0, 1]))

    def test_privacy_handler_and_target_binding_order(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}
        self.assertEqual(tasks["AUDIT-PRIVACY"]["handler"], "audit-portable-runtime")
        self.assertEqual(tasks["AUDIT-COMMERCIAL-CONTENT"]["handler"], "audit-commercial-content")
        self.assertEqual(tasks["REMEDIATE-APPROVAL-GATE"]["depends_on"], ["REMEDIATE-TARGET-BINDINGS"])

    def test_strict_post_audit_has_distinct_directory_and_fifteen_domains(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}
        ids = {f"VERIFY-POST-AUDIT-G{index:02d}" for index in range(1, 16)}
        self.assertTrue(ids.issubset(tasks))
        self.assertEqual(tasks["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]["handler"], "validate-post-audit-artifacts")
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.init_queue(CATALOG, self.project, self.queue_path, "run-post", "REMEDIATE", self.root / "PAISHU-Codex-Global-Audit-20260718-204000", self.root / "PAISHU-Codex-Global-Audit-20260718-204000")

    def test_strict_validator_handlers_use_the_declared_directory_flag(self) -> None:
        queue = self.init("REMEDIATE")
        audit_argv = QUEUE.handler_argv(queue, "AUDIT-VALIDATE-ARTIFACTS")
        post_argv = QUEUE.handler_argv(queue, "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS")
        self.assertEqual(audit_argv[-2:], ["--directory", queue["audit_directory"]])
        self.assertEqual(post_argv[-2:], ["--directory", queue["post_audit_directory"]])

    def test_fresh_memory_settlement_precedes_exact_target_current_build(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}; build = tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
        settlement = tasks["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
        self.assertEqual((settlement["action_class"], settlement["kind"], settlement["handler"]), ("A1", "agent-inspection", None))
        self.assertEqual(settlement["depends_on"], ["VERIFY-REGISTRY-DISCOVERY"])
        self.assertTrue({"G08", "G11", "G14", "G15"}.issubset(set(settlement["domains"])))
        self.assertEqual((build["action_class"], build["kind"], build["handler"]), ("A4", "queue-operation", None))
        self.assertEqual(build["exact_project_targets"], QUEUE.CURRENT_PACKAGE_TARGETS)
        self.assertEqual(
            QUEUE.CURRENT_PACKAGE_TARGETS,
            [
                "输出/资产包工作区/Current/PAISHU-Codex-Current.zip",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh.SHA256.txt",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt",
                "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt",
            ],
        )
        self.assertEqual(build["depends_on"], [settlement["id"]])
        self.assertEqual(tasks["VERIFY-PACKAGE-FRESHNESS"]["depends_on"], ["VERIFY-BUILD-CURRENT-PACKAGE"])

    def test_remediation_pipeline_refreshes_manifests_and_closeout_chains(self) -> None:
        data, _, _ = QUEUE.load_catalog(CATALOG); tasks = {item["id"]: item for item in data["tasks"]}
        refresh = tasks["REMEDIATE-REFRESH-MANIFESTS"]
        self.assertEqual((refresh["kind"], refresh["handler"], refresh["command_semantics"]), ("command", "generate-runtime-governance-manifests", "gate"))
        for mode in QUEUE.TARGETS:
            prefix = f"{mode}-CLOSEOUT"
            chain = [f"{prefix}-FINGERPRINT", f"{prefix}-REPETITION-RECORD", f"{prefix}-REPETITION-QUERY", f"{prefix}-ITERATION-ROUTE", f"{prefix}-CANDIDATE-HANDOFF", prefix]
            for previous, current in zip(chain, chain[1:]):
                self.assertEqual(tasks[current]["depends_on"], [previous])

    def test_iteration_route_and_handoff_result_contract(self) -> None:
        route = {"definition": {"required": True, "action_class": "A1"}}
        good = result("STATUS-CLOSEOUT-ITERATION-ROUTE"); good["iteration_route"] = "new-skill"
        self.assertEqual(QUEUE.validate_result(good, good["task_id"], route)["iteration_route"], "new-skill")
        bad = dict(good); bad["iteration_route"] = "self-promote"
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_result(bad, bad["task_id"], route)
        handoff = {"definition": {"required": False, "action_class": "A2"}}
        good = result("STATUS-CLOSEOUT-CANDIDATE-HANDOFF"); good["handoff_mode"] = "SKILL_FACTORY"
        self.assertEqual(QUEUE.validate_result(good, good["task_id"], handoff)["handoff_mode"], "SKILL_FACTORY")
        skipped = result("STATUS-CLOSEOUT-CANDIDATE-HANDOFF", "SKIPPED")
        self.assertEqual(QUEUE.validate_result(skipped, skipped["task_id"], handoff)["outcome"], "SKIPPED")

    def test_catalog_rejects_unknown_handler_cycle_domain_gap_and_unsafe_command(self) -> None:
        source = json.loads(CATALOG.read_text(encoding="utf-8"))
        cases = []
        unknown = json.loads(json.dumps(source)); unknown["tasks"][1]["handler"] = "shell"; cases.append(unknown)
        cycle = json.loads(json.dumps(source)); cycle["tasks"][8]["depends_on"].append("STATUS-NEXT-TASK"); cases.append(cycle)
        owner = json.loads(json.dumps(source)); next(item for item in owner["tasks"] if item["id"] == "AUDIT-G15")["domain_owner"] = False; cases.append(owner)
        gap = json.loads(json.dumps(source)); next(item for item in gap["tasks"] if item["id"] == "STATUS-AGENT-INTEGRITY")["applies_to"] = ["STATUS"]; cases.append(gap)
        unsafe = json.loads(json.dumps(source)); unsafe["tasks"][1]["action_class"] = "A3"; cases.append(unsafe)
        unsafe_codes = json.loads(json.dumps(source)); unsafe_codes["tasks"][1]["accepted_exit_codes"] = [0, 2]; unsafe_codes["tasks"][1]["command_semantics"] = "collector"; cases.append(unsafe_codes)
        for catalog in cases:
            with self.subTest(case=cases.index(catalog)), self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_catalog_data(catalog)

    def test_strict_json_rejects_duplicates_and_nonfinite(self) -> None:
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.strict_json_text('{"a":1,"a":2}', "duplicate")
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.strict_json_text('{"a":NaN}', "nan")

    def test_canonical_finding_intake_does_not_require_remediation_targets(self) -> None:
        path = self.root / "FINDINGS.jsonl"
        row = {
            "id": "G01-CANONICAL", "domain": "G01", "severity": "high", "status": "open",
            "scope": "global-runtime", "evidence": ["EV-1"], "risk": "risk",
            "root_cause": "root cause", "recommended_fix": "plan the fix",
            "action_class": "approval_required", "owner": "runtime-owner", "verification": "verify",
        }
        path.write_text(json.dumps(row) + "\n", encoding="utf-8")
        self.assertEqual(QUEUE._read_findings(path)[0]["id"], "G01-CANONICAL")

    def test_a3_phase_target_stays_in_project_and_excludes_current_delivery(self) -> None:
        portable_target = self.project / "portable-target.txt"
        portable_target.write_text("portable\n", encoding="utf-8")
        QUEUE.validate_a3_project_target(self.project, str(portable_target.resolve()))

        live_target = self.root / "simulated-live-target.txt"
        live_target.write_text("live\n", encoding="utf-8")
        with self.assertRaisesRegex(QUEUE.QueueError, "outside the project root"):
            QUEUE.validate_a3_project_target(self.project, str(live_target.resolve()))

        current_target = self.project / "PAISHU-Codex-Current"
        current_target.mkdir()
        with self.assertRaisesRegex(QUEUE.QueueError, "Current delivery target"):
            QUEUE.validate_a3_project_target(self.project, str(current_target.resolve()))

    def test_init_filters_target_is_0600_and_never_overwrites(self) -> None:
        queue = self.init("STATUS")
        self.assertEqual(queue["tasks"]["QUEUE-INIT"]["status"], "SUCCEEDED")
        self.assertIn("STATUS-CLOSEOUT", queue["tasks"])
        self.assertNotIn("AUDIT-PREFLIGHT", queue["tasks"])
        self.assertEqual(stat.S_IMODE(self.queue_path.stat().st_mode), 0o600)
        self.assertTrue(QUEUE.next_tasks(queue))
        with self.assertRaises(QUEUE.QueueError):
            self.init("STATUS")

    def test_queue_and_lock_symlinks_are_rejected(self) -> None:
        target = self.root / "real.json"; target.write_text("{}\n", encoding="utf-8")
        queue_link = self.root / "queue-link.json"; queue_link.symlink_to(target)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.load_queue(queue_link)
        queue = self.init()
        lock_link = self.queue_path.with_name(self.queue_path.name + ".lock")
        lock_link.symlink_to(target)
        with self.assertRaises(OSError):
            QUEUE.cancel(self.queue_path, queue["revision"])

    def test_audit_and_remediate_always_include_status_prefix(self) -> None:
        for target, expected_closeout in (("AUDIT", "AUDIT-CLOSEOUT"), ("REMEDIATE", "REMEDIATE-CLOSEOUT")):
            with self.subTest(target=target):
                path = self.root / f"{target}.json"
                audit = self.root / f"PAISHU-Codex-Global-Audit-20260718-{'201000' if target == 'AUDIT' else '202000'}"
                post = self.root / "PAISHU-Codex-Global-Audit-20260718-202001" if target == "REMEDIATE" else None
                queue = QUEUE.init_queue(CATALOG, self.project, path, "run-chain", target, audit, post)
                self.assertIn("STATUS-AGENT-INTEGRITY", queue["tasks"])
                self.assertIn("STATUS-NEXT-TASK", queue["tasks"])
                self.assertIn("AUDIT-PREFLIGHT", queue["tasks"])
                self.assertIn(expected_closeout, queue["tasks"])

    def test_claim_complete_and_revision_cas(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        claimed = QUEUE.claim_task(self.queue_path, task_id, "worker-1", 30, queue["revision"])
        self.assertEqual(claimed["tasks"][task_id]["status"], "RUNNING")
        self.assertEqual(claimed["tasks"][task_id]["attempts"], 1)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.cancel(self.queue_path, queue["revision"], task_id)
        packet = self.root / "result.json"; dump(packet, result(task_id))
        finished = QUEUE.complete_task(self.queue_path, task_id, packet, claimed["revision"])
        self.assertEqual(finished["tasks"][task_id]["status"], "SUCCEEDED")

    def test_capability_surface_inspection_protocol_is_bound(self) -> None:
        queue = self.init()
        definition = queue["tasks"]["STATUS-CAPABILITY-SURFACES"]["definition"]
        self.assertEqual(definition["kind"], "agent-inspection")
        self.assertEqual(definition["domains"], ["G11", "G12"])
        self.assertEqual(
            definition["inspection_protocol"]["empty_stdout_error_code"],
            "CAPABILITY_MATRIX_EMPTY_OUTPUT",
        )

    def test_capability_inspection_persists_validator_receipts(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        passed = {
            "schema_version": QUEUE.CAPABILITY_MATRIX_RECEIPT_SCHEMA,
            "ok": True,
            "task_id": task_id,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        completed = subprocess.CompletedProcess(
            [sys.executable], 0, json.dumps(passed).encode(), b"validator stderr",
        )
        with mock.patch.object(QUEUE, "run_capability_matrix_process", return_value=completed):
            finished = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        record = finished["tasks"][task_id]
        self.assertEqual(record["status"], "SUCCEEDED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["exit_code"], 0)
        self.assertGreater(record["command_evidence"]["stdout_bytes"], 0)
        self.assertGreater(record["command_evidence"]["stderr_bytes"], 0)

    def test_capability_inspection_empty_stdout_fails_closed(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        completed = subprocess.CompletedProcess([sys.executable], 0, b"", b"wrapper stderr")
        with mock.patch.object(QUEUE, "run_capability_matrix_process", return_value=completed):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        record = failed["tasks"][task_id]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["exit_code"], 3)
        self.assertEqual(record["command_evidence"]["error_code"], "CAPABILITY_MATRIX_EMPTY_OUTPUT")

    def test_capability_inspection_controlled_failure_persists_receipt(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        failed_receipt = {
            "schema_version": QUEUE.CAPABILITY_MATRIX_RECEIPT_SCHEMA,
            "ok": False,
            "task_id": task_id,
            "error_class": "validation",
            "error_code": "CAPABILITY_MATRIX_STATUS_TASK_DRIFT",
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        completed = subprocess.CompletedProcess(
            [sys.executable], 1, json.dumps(failed_receipt).encode(), b"",
        )
        with mock.patch.object(QUEUE, "run_capability_matrix_process", return_value=completed):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        record = failed["tasks"][task_id]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["exit_code"], 1)
        self.assertEqual(record["command_evidence"]["error_code"], "CAPABILITY_MATRIX_STATUS_TASK_DRIFT")

    def test_capability_inspection_timeout_persists_receipt_and_releases_lease(self) -> None:
        queue = self.init()
        task_id = "STATUS-CAPABILITY-SURFACES"
        timeout = subprocess.TimeoutExpired(
            [sys.executable], 1, output=b"partial", stderr=b"timeout",
        )
        with mock.patch.object(QUEUE, "run_capability_matrix_process", side_effect=timeout):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        record = failed["tasks"][task_id]
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["command_evidence"]["exit_code"], 124)
        self.assertEqual(record["command_evidence"]["error_class"], "timeout")
        self.assertEqual(record["command_evidence"]["error_code"], "COMMAND_TIMEOUT")

    def test_result_rejects_raw_content_and_a1_mutation(self) -> None:
        queue = self.init(); task_id = "STATUS-CAPABILITY-SURFACES"
        claimed = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        for field, value in (("raw_session_content_included", True), ("runtime_mutation", True)):
            packet = result(task_id); packet[field] = value
            path = self.root / f"{field}.json"; dump(path, packet)
            with self.subTest(field=field), self.assertRaises(QUEUE.QueueError):
                QUEUE.complete_task(self.queue_path, task_id, path, claimed["revision"])

    def test_result_cannot_skip_or_bypass_command_executor(self) -> None:
        queue = self.init()
        inspection = "STATUS-CAPABILITY-SURFACES"
        claimed = QUEUE.claim_task(self.queue_path, inspection, "worker", 30, queue["revision"])
        path = self.root / "skip.json"; dump(path, result(inspection, "SKIPPED"))
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.complete_task(self.queue_path, inspection, path, claimed["revision"])
        # Use a fresh queue because the rejected completion correctly leaves
        # the original inspection lease intact.
        other = self.root / "command-queue.json"
        queue = QUEUE.init_queue(CATALOG, self.project, other, "run-command", "STATUS", None)
        task_id = "STATUS-AGENT-INTEGRITY"
        claimed = QUEUE.claim_task(other, task_id, "worker", 30, queue["revision"])
        path = self.root / "command-result.json"; dump(path, result(task_id))
        with self.assertRaisesRegex(QUEUE.QueueError, "only by execute"):
            QUEUE.complete_task(other, task_id, path, claimed["revision"])

    def test_only_optional_task_result_may_skip(self) -> None:
        required = {"definition": {"required": True, "action_class": "A1"}}
        optional = {"definition": {"required": False, "action_class": "A1"}}
        packet = result("OPTIONAL", "SKIPPED")
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.validate_result(packet, "OPTIONAL", required)
        self.assertEqual(QUEUE.validate_result(packet, "OPTIONAL", optional)["outcome"], "SKIPPED")

    def test_execute_hashes_output_without_persisting_it(self) -> None:
        queue = self.init(); task_id = "STATUS-AGENT-INTEGRITY"
        secret = "RAW-SENTINEL-MUST-NOT-PERSIST"
        probe = self.project / "probe.py"
        probe.write_text(f"import sys\nprint({secret!r})\nprint('err', file=sys.stderr)\n", encoding="utf-8")
        builder = lambda project, state: [sys.executable, str(probe)]
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS, {"validate-ceo-agent": builder}):
            finished = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        evidence = finished["tasks"][task_id]["command_evidence"]
        self.assertEqual(evidence["exit_code"], 0)
        self.assertGreater(evidence["stdout_bytes"], 0)
        self.assertRegex(evidence["stdout_sha256"], r"^[0-9a-f]{64}$")
        self.assertNotIn(secret, self.queue_path.read_text(encoding="utf-8"))

    def test_execute_lease_safely_merges_unrelated_revision(self) -> None:
        queue = self.init(); command = "STATUS-AGENT-INTEGRITY"; other = "STATUS-CAPABILITY-SURFACES"
        def concurrent_run(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess:
            current = QUEUE.load_queue(self.queue_path)
            QUEUE.claim_task(self.queue_path, other, "other-worker", 60, current["revision"])
            current = QUEUE.load_queue(self.queue_path)
            path = self.root / "other-result.json"; dump(path, result(other))
            QUEUE.complete_task(self.queue_path, other, path, current["revision"])
            return subprocess.CompletedProcess(argv, 0, b"ok\n", b"")
        import subprocess
        with mock.patch.object(QUEUE.subprocess, "run", side_effect=concurrent_run):
            finished = QUEUE.execute_task(self.queue_path, command, queue["revision"])
        self.assertEqual(finished["tasks"][command]["status"], "SUCCEEDED")
        self.assertEqual(finished["tasks"][other]["status"], "SUCCEEDED")
        self.assertEqual(finished["revision"], 4)

    def test_execute_empty_finalization_return_fails_closed_with_receipt(self) -> None:
        queue = self.init()
        task_id = "STATUS-AGENT-INTEGRITY"
        original = QUEUE.mutate_owned_lease
        calls = 0

        def empty_once(*args: object, **kwargs: object) -> tuple[dict, None]:
            nonlocal calls
            calls += 1
            if calls == 1:
                return {}, None
            return original(*args, **kwargs)

        with mock.patch.object(QUEUE, "mutate_owned_lease", side_effect=empty_once):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])

        record = failed["tasks"][task_id]
        self.assertEqual(calls, 2)
        self.assertEqual(record["status"], "FAILED")
        self.assertIsNone(record["lease"])
        self.assertEqual(record["result"]["outcome"], "FAILED")
        self.assertEqual(record["command_evidence"]["error_class"], "validator")
        self.assertEqual(record["command_evidence"]["error_code"], "COMMAND_FINALIZATION_INVALID")
        self.assertNotIn("argv", record["command_evidence"])
        self.assertEqual(record["command_evidence"]["stdout_bytes"], 0)
        self.assertEqual(record["command_evidence"]["stderr_bytes"], 0)
        self.assertEqual(QUEUE.load_queue(self.queue_path)["tasks"][task_id]["lease"], None)

    def test_execute_exception_or_empty_command_result_fails_closed(self) -> None:
        for mode in ("raises", "empty"):
            with self.subTest(mode=mode):
                if self.queue_path.exists():
                    self.queue_path.unlink()
                queue = self.init()
                task_id = "STATUS-AGENT-INTEGRITY"
                run = (
                    mock.patch.object(QUEUE.subprocess, "run", side_effect=RuntimeError("synthetic"))
                    if mode == "raises"
                    else mock.patch.object(QUEUE.subprocess, "run", return_value=None)
                )
                with run:
                    failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])

                record = failed["tasks"][task_id]
                self.assertEqual(record["status"], "FAILED")
                self.assertIsNone(record["lease"])
                self.assertEqual(record["result"]["outcome"], "FAILED")
                self.assertEqual(record["command_evidence"]["error_class"], "internal")
                self.assertEqual(record["command_evidence"]["error_code"], "COMMAND_INTERNAL_ERROR")
                self.assertNotIn("argv", record["command_evidence"])

    def test_collector_exit_one_records_manual_check_and_audit_remains_reachable(self) -> None:
        catalog_value = json.loads(CATALOG.read_text(encoding="utf-8"))
        collector = next(item for item in catalog_value["tasks"] if item["id"] == "STATUS-AGENT-INTEGRITY")
        collector["command_semantics"] = "collector"
        collector["accepted_exit_codes"] = [0, 1]
        catalog_dir = self.root / "contracts"
        catalog_dir.mkdir()
        catalog = catalog_dir / "collector-catalog.json"; dump(catalog, catalog_value)
        (catalog_dir / REGISTRY.name).write_bytes(REGISTRY.read_bytes())
        queue_path = self.root / "collector-queue.json"
        audit = self.root / "PAISHU-Codex-Global-Audit-20260718-203000"
        queue = QUEUE.init_queue(catalog, self.project, queue_path, "run-collector", "AUDIT", audit)
        builder = lambda p, q: [sys.executable, "-c", "pass"]
        patch_map = {name: builder for name in QUEUE.HANDLER_BUILDERS}
        patch_map["validate-ceo-agent"] = lambda p, q: [sys.executable, "-c", "raise SystemExit(1)"]
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS, patch_map):
            queue = QUEUE.execute_task(queue_path, "STATUS-AGENT-INTEGRITY", queue["revision"])
            record = queue["tasks"]["STATUS-AGENT-INTEGRITY"]
            self.assertEqual(record["status"], "MANUAL_CHECK")
            self.assertEqual(record["command_evidence"]["exit_code"], 1)
            self.assertTrue(record["command_evidence"]["finding_signal"])
            self.assertTrue(QUEUE.validate_queue_data(queue, path=queue_path)["ok"])
            pseudo_success = json.loads(json.dumps(queue))
            pseudo = pseudo_success["tasks"]["STATUS-AGENT-INTEGRITY"]
            pseudo["status"] = "SUCCEEDED"
            pseudo["result"]["outcome"] = "SUCCEEDED"
            with self.assertRaisesRegex(QUEUE.QueueError, "successful command has nonzero exit code"):
                QUEUE.validate_queue_data(pseudo_success, path=queue_path)
            dump(queue_path, pseudo_success)
            stderr = io.StringIO()
            relative_queue = os.path.relpath(queue_path, Path.cwd())
            self.assertFalse(Path(relative_queue).is_absolute())
            with mock.patch("sys.stderr", stderr):
                self.assertEqual(
                    QUEUE.main(["validate-queue", "--queue", relative_queue]),
                    2,
                )
            self.assertEqual(
                json.loads(stderr.getvalue())["error_code"],
                "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS",
            )
            dump(queue_path, queue)
            self.assertEqual(
                QUEUE.classify_queue_validation_error(
                    QUEUE.QueueError("successful command has nonzero exit code: STATUS-AGENT-INTEGRITY")
                ),
                ("validation", "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS"),
            )
            receipt = QUEUE.error_receipt(
                argparse.Namespace(command="validate-queue"),
                QUEUE.QueueError("successful command has nonzero exit code: STATUS-AGENT-INTEGRITY"),
            )
            self.assertEqual(receipt["error_code"], "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS")
            # Complete the remaining STATUS prefix synthetically. Command
            # handlers remain allowlisted; implementations are isolated from
            # project-wide audits for this queue-only test.
            while True:
                queue = QUEUE.load_queue(queue_path)
                if queue["tasks"]["AUDIT-PREFLIGHT"]["status"] == "READY":
                    break
                ready = [item["task_id"] for item in QUEUE.next_tasks(queue) if item["status"] == "READY"]
                self.assertTrue(ready)
                task_id = ready[0]
                if queue["tasks"][task_id]["definition"]["kind"] == "command":
                    QUEUE.execute_task(queue_path, task_id, queue["revision"])
                else:
                    QUEUE.claim_task(queue_path, task_id, "worker", 30, queue["revision"])
                    queue = QUEUE.load_queue(queue_path); result_path = self.root / "collector-result.json"; dump(result_path, result(task_id))
                    QUEUE.complete_task(queue_path, task_id, result_path, queue["revision"])
            self.assertEqual(queue["tasks"]["AUDIT-PREFLIGHT"]["status"], "READY")

    def test_cli_relative_path_reports_nonzero_pseudosuccess(self) -> None:
        queue_path = self.root / "cli-pseudosuccess.json"
        queue = QUEUE.init_queue(
            CATALOG, self.project, queue_path, "run-cli-pseudosuccess", "STATUS", None,
        )
        task_id = "STATUS-RUNTIME-VERSION"
        record = queue["tasks"][task_id]
        empty_hash = QUEUE.sha256_bytes(b"")
        record["status"] = "SUCCEEDED"
        record["attempts"] = 1
        record["lease"] = None
        record["command_evidence"] = {
            "handler": record["definition"]["handler"],
            "exit_code": 1,
            "stdout_bytes": 0,
            "stderr_bytes": 0,
            "stdout_sha256": empty_hash,
            "stderr_sha256": empty_hash,
            "argv": QUEUE.handler_argv(queue, task_id),
            "finding_signal": True,
        }
        record["result"] = {
            "schema_version": QUEUE.RESULT_SCHEMA,
            "task_id": task_id,
            "outcome": "SUCCEEDED",
            "redacted_summary": "Synthetic nonzero pseudo-success receipt.",
            "evidence_refs": [],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        QUEUE.append_event(
            queue, "COMMAND_COMPLETED", task_id,
            f"handler={record['definition']['handler']}; exit_code=1; outcome=SUCCEEDED",
        )
        QUEUE.refresh(queue)
        QUEUE.atomic_write(queue_path, queue)
        before = queue_path.read_bytes()
        relative_queue = os.path.relpath(queue_path, Path.cwd())
        completed = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT), "validate-queue",
                "--queue", relative_queue,
            ],
            cwd=Path.cwd(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(
            json.loads(completed.stderr)["error_code"],
            "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS",
        )
        self.assertEqual(queue_path.read_bytes(), before)

    def test_catalog_hash_drift_blocks_queue(self) -> None:
        catalog_dir = self.root / "contracts"
        catalog_dir.mkdir()
        copied = catalog_dir / "catalog.json"
        copied.write_text(CATALOG.read_text(encoding="utf-8"), encoding="utf-8")
        (catalog_dir / REGISTRY.name).write_bytes(REGISTRY.read_bytes())
        QUEUE.init_queue(copied, self.project, self.queue_path, "run-drift", "STATUS", None)
        payload = json.loads(copied.read_text(encoding="utf-8")); payload["queue_name"] = "STATUS-AUDIT-REMEDIATE-DRIFT"; dump(copied, payload)
        with self.assertRaisesRegex(QUEUE.QueueError, "catalog hash drift"):
            QUEUE.load_queue(self.queue_path)

    def test_expired_lease_reconciles_then_exhaustion_blocks(self) -> None:
        queue = self.init(); task_id = "STATUS-CAPABILITY-SURFACES"
        claimed = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        claimed["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        QUEUE.atomic_write(self.queue_path, claimed)
        reconciled = QUEUE.reconcile(self.queue_path, claimed["revision"], dt.datetime.now(dt.timezone.utc))
        self.assertEqual(reconciled["tasks"][task_id]["status"], "READY")
        claimed = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, reconciled["revision"])
        claimed["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        QUEUE.atomic_write(self.queue_path, claimed)
        reconciled = QUEUE.reconcile(self.queue_path, claimed["revision"], dt.datetime.now(dt.timezone.utc))
        self.assertEqual(reconciled["tasks"][task_id]["status"], "BLOCKED")

    def test_retry_and_cancel(self) -> None:
        queue = self.init(); task_id = "STATUS-CAPABILITY-SURFACES"
        QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        current = QUEUE.load_queue(self.queue_path); packet = self.root / "failed.json"; dump(packet, result(task_id, "FAILED"))
        failed = QUEUE.complete_task(self.queue_path, task_id, packet, current["revision"])
        retried = QUEUE.retry_task(self.queue_path, task_id, failed["revision"])
        self.assertEqual(retried["tasks"][task_id]["status"], "READY")
        cancelled = QUEUE.cancel(self.queue_path, retried["revision"], task_id)
        self.assertEqual(cancelled["tasks"][task_id]["status"], "CANCELLED")

    def test_retry_unblocks_transitive_dependency_failures(self) -> None:
        queue = self.init()
        task_id = "STATUS-AGENT-INTEGRITY"
        builder = lambda project, state: [sys.executable, "-c", "raise SystemExit(2)"]
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS, {"validate-ceo-agent": builder}):
            failed = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        self.assertEqual(failed["tasks"][task_id]["status"], "FAILED")
        self.assertEqual(
            failed["tasks"]["STATUS-AUTHORITY-DRIFT-FRESHNESS"]["status"],
            "BLOCKED",
        )
        self.assertEqual(failed["tasks"]["STATUS-NEXT-TASK"]["status"], "BLOCKED")

        retried = QUEUE.retry_task(self.queue_path, task_id, failed["revision"])
        self.assertEqual(retried["tasks"][task_id]["status"], "READY")
        self.assertEqual(
            retried["tasks"]["STATUS-AUTHORITY-DRIFT-FRESHNESS"]["status"],
            "PENDING",
        )
        self.assertEqual(retried["tasks"]["STATUS-NEXT-TASK"]["status"], "PENDING")

    def test_retry_rewinds_promoted_closeout_stage_after_verify_failure(self) -> None:
        queue = {
            "target_mode": "REMEDIATE",
            "continuation": {"source": "synthetic"},
            "current_stage": "VERIFY",
            "revision": 100,
            "stage_history": [
                {"stage": "STATUS", "entered_at": "t", "revision": 1},
                {"stage": "AUDIT", "entered_at": "t", "revision": 2},
                {"stage": "CLOSEOUT", "entered_at": "t", "revision": 3},
                {"stage": "REMEDIATE", "entered_at": "t", "revision": 4},
                {"stage": "VERIFY", "entered_at": "t", "revision": 5},
                {"stage": "CLOSEOUT", "entered_at": "t", "revision": 6},
            ],
        }
        crossed = QUEUE.record_stage_progression(queue, "CLOSEOUT", "now")
        self.assertEqual(crossed, 0)
        self.assertEqual(
            [entry["stage"] for entry in queue["stage_history"]],
            ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "VERIFY"],
        )

    def test_promoted_forward_closeout_does_not_rewind_to_audit_closeout(self) -> None:
        queue = {
            "target_mode": "REMEDIATE",
            "continuation": {"source": "synthetic"},
            "current_stage": "CLOSEOUT",
            "revision": 100,
            "stage_history": [
                {"stage": "STATUS", "entered_at": "t", "revision": 1},
                {"stage": "AUDIT", "entered_at": "t", "revision": 2},
                {"stage": "CLOSEOUT", "entered_at": "t", "revision": 3},
                {"stage": "REMEDIATE", "entered_at": "t", "revision": 4},
            ],
        }
        crossed = QUEUE.record_stage_progression(queue, "REMEDIATE", "now")
        self.assertEqual(crossed, 2)
        self.assertEqual(
            [entry["stage"] for entry in queue["stage_history"]],
            ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "VERIFY", "CLOSEOUT"],
        )

    def test_global_cancel_is_terminal_and_durable(self) -> None:
        queue = self.init()
        cancelled = QUEUE.cancel(self.queue_path, queue["revision"])
        self.assertEqual(cancelled["state"], "CANCELLED")
        self.assertTrue(all(record["status"] in QUEUE.TERMINAL for record in cancelled["tasks"].values()))
        self.assertEqual(QUEUE.load_queue(self.queue_path)["state"], "CANCELLED")

    def test_successor_from_terminated_restarts_status_audit_without_carryover(self) -> None:
        predecessor = self.supersede_status_queue()
        predecessor_bytes = self.queue_path.read_bytes()
        successor_path = self.root / "successor.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120000"

        successor = QUEUE.successor_from_terminated(
            self.queue_path, CATALOG, self.project, successor_path,
            "run-successor", audit_directory,
        )

        self.assertEqual(successor["queue_id"], predecessor["queue_id"])
        self.assertEqual(successor["run_id"], "run-successor")
        self.assertEqual(successor["target_mode"], "AUDIT")
        self.assertEqual(successor["revision"], 0)
        self.assertEqual(successor["current_stage"], "STATUS")
        self.assertEqual(successor["state"], "RUNNING")
        self.assertEqual(successor["predecessor"]["predecessor_queue_path"], str(self.queue_path))
        self.assertEqual(successor["predecessor"]["predecessor_queue_sha256"], QUEUE.sha256_file(self.queue_path))
        self.assertEqual(successor["predecessor"]["predecessor_revision"], predecessor["revision"])
        self.assertEqual(successor["predecessor"]["termination_marker"], predecessor["termination"])
        self.assertEqual(successor["events"][0]["event"], QUEUE.SUCCESSOR_EVENT)
        self.assertEqual(self.queue_path.read_bytes(), predecessor_bytes)
        self.assertTrue(QUEUE.validate_queue_data(successor, path=successor_path)["ok"])
        self.assertIsNone(successor["plan_digest"])
        self.assertIsNone(successor["target_bindings_digest"])
        self.assertEqual(successor["phase_slice_bindings"], [])
        for task_id, record in successor["tasks"].items():
            self.assertIsNone(record["approval"])
            self.assertIsNone(record["lease"])
            self.assertIsNone(record["result"])
            self.assertIsNone(record["command_evidence"])
            self.assertEqual(record["attempts"], 0)
            self.assertEqual(
                record["status"],
                "SUCCEEDED" if task_id == "QUEUE-INIT" else "READY"
                if record["definition"]["depends_on"] == ["QUEUE-INIT"] else "PENDING",
            )

    def test_successor_reaches_remediate_only_after_bound_continuation(self) -> None:
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        with mock.patch.dict(
            QUEUE.HANDLER_BUILDERS,
            {name: builder for name in QUEUE.HANDLER_BUILDERS},
        ):
            predecessor = self.supersede_status_queue()
            successor_path = self.root / "successor-continuation.json"
            successor = QUEUE.successor_from_terminated(
                self.queue_path,
                CATALOG,
                self.project,
                successor_path,
                "run-successor-continuation",
                self.root / "PAISHU-Codex-Global-Audit-20260726-120001",
            )
            self.assertEqual(successor["target_mode"], "AUDIT")
            self.assertEqual(successor["predecessor"]["predecessor_revision"], predecessor["revision"])

            unmarked = json.loads(json.dumps(successor))
            unmarked["target_mode"] = "REMEDIATE"
            unmarked["post_audit_directory"] = str(
                self.root / "PAISHU-Codex-Global-Audit-20260726-120002"
            )
            with self.assertRaisesRegex(
                QUEUE.QueueError,
                "successor REMEDIATE Queue requires a continuation marker",
            ):
                QUEUE.validate_queue_data(unmarked)

            successor = self.complete_audit_queue(
                queue=successor,
                queue_path=successor_path,
            )
            post_audit = self.root / "PAISHU-Codex-Global-Audit-20260726-120003"
            frozen = successor_path.read_bytes()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.continue_to_remediate(
                    successor_path,
                    post_audit,
                    self.root / "missing-continuation-authorization.json",
                    successor["revision"],
                )
            self.assertEqual(successor_path.read_bytes(), frozen)
            self.assertFalse(post_audit.exists())

            authorization = self.continuation_authorization(successor, post_audit)
            continued = QUEUE.continue_to_remediate(
                successor_path, post_audit, authorization, successor["revision"],
            )
            self.assertEqual(continued["target_mode"], "REMEDIATE")
            self.assertEqual(continued["continuation"]["source_target_mode"], "AUDIT")
            self.assertTrue(QUEUE.validate_queue_data(continued, path=successor_path)["ok"])

            predecessor_drift = json.loads(json.dumps(continued))
            predecessor_drift["predecessor"]["predecessor_revision"] += 1
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_queue_data(predecessor_drift)

            catalog_drift = json.loads(json.dumps(continued))
            catalog_drift["continuation"]["catalog_sha256"] = "0" * 64
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_queue_data(catalog_drift)

    def test_successor_from_terminated_runs_status_before_audit(self) -> None:
        self.supersede_status_queue()
        successor_path = self.root / "successor-status-audit.json"
        audit_directory = self.root / "PAISHU-Codex-Global-Audit-20260726-120003"
        successor = QUEUE.successor_from_terminated(
            self.queue_path, CATALOG, self.project, successor_path,
            "run-successor-status-audit", audit_directory,
        )

        first_status_handler = "STATUS-AGENT-INTEGRITY"
        builder = lambda project, state: [sys.executable, "-c", "pass"]
        builders = {name: builder for name in QUEUE.HANDLER_BUILDERS}
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS, builders):
            successor = QUEUE.execute_task(
                successor_path, first_status_handler, successor["revision"],
            )
            self.assertEqual(successor["current_stage"], "STATUS")
            self.assertEqual(successor["tasks"][first_status_handler]["status"], "SUCCEEDED")

            while successor["current_stage"] == "STATUS":
                ready = [
                    item["task_id"] for item in QUEUE.next_tasks(successor)
                    if item["status"] == "READY"
                    and successor["tasks"][item["task_id"]]["definition"]["stage"] == "STATUS"
                ]
                self.assertTrue(ready, "STATUS prefix stalled before AUDIT")
                task_id = ready[0]
                record = successor["tasks"][task_id]
                if record["definition"]["kind"] == "command":
                    successor = QUEUE.execute_task(
                        successor_path, task_id, successor["revision"],
                    )
                    continue
                successor = QUEUE.claim_task(
                    successor_path, task_id, "successor-test", 60, successor["revision"],
                )
                packet = self.root / f"{task_id}.json"
                dump(packet, result(task_id))
                successor = QUEUE.complete_task(
                    successor_path, task_id, packet, successor["revision"],
                )

            self.assertEqual(successor["current_stage"], "AUDIT")
            self.assertIn(
                "AUDIT-PREFLIGHT",
                [item["task_id"] for item in QUEUE.next_tasks(successor)],
            )
            self.assertTrue(QUEUE.validate_queue_data(successor, path=successor_path)["ok"])

