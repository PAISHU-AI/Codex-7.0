from _queue_e2e_support import *

class QueueE2ECases2:
    def test_phase_slices_partition_mixed_a3_a4_targets_and_rebind_approval(self) -> None:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        findings_path = self.write_audit([
            self.finding("G02-MIXED-PHASE", "approval_required"),
        ])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(self.queue_path, findings_path, queue["revision"])
        self.complete("REMEDIATE-PLAN")

        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.claim_task(
            self.queue_path, "REMEDIATE-TARGET-BINDINGS", "e2e-worker", 60,
            queue["revision"],
        )
        row = json.loads((self.audit / "FINDINGS.jsonl").read_text(encoding="utf-8").splitlines()[0])
        portable = row["target_realpaths"][0]
        live = (self.root / "simulated-live-target.txt").resolve()
        live.write_text("simulated live target\n", encoding="utf-8")
        all_targets = [portable, str(live)]
        all_hashes = {
            portable: row["current_pre_hashes"][portable],
            str(live): QUEUE.sha256_file(live),
        }
        target_result = packet("REMEDIATE-TARGET-BINDINGS")
        target_result["finding_bindings"] = [{
            "finding_id": row["id"], "target_realpaths": all_targets,
            "current_pre_hashes": all_hashes,
            "compensation_scope": row["compensation_scope"],
        }]
        result_path = self.root / "mixed-phase-bindings.json"
        dump(result_path, target_result)
        queue = QUEUE.complete_task(
            self.queue_path, "REMEDIATE-TARGET-BINDINGS", result_path,
            QUEUE.load_queue(self.queue_path)["revision"],
        )
        queue = self.bind_phase_slices(queue, row["id"], [
            {"phase": "A3", "target_realpaths": [portable]},
            {"phase": "A4", "target_realpaths": [str(live)]},
        ])
        parent = "REMEDIATE-FINDING-G02-MIXED-PHASE"
        phase_slices = {item["phase"]: item for item in queue["phase_slice_bindings"] if item["parent_finding_id"] == "G02-MIXED-PHASE"}
        a3_task = QUEUE.phase_slice_task_id("G02-MIXED-PHASE", phase_slices["A3"]["slice_id"])
        a4_task = QUEUE.phase_slice_task_id("G02-MIXED-PHASE", phase_slices["A4"]["slice_id"])
        self.assertEqual(queue["tasks"][parent]["status"], "SKIPPED")
        self.assertEqual(set(queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]), {a3_task, a4_task})
        self.assertIsNotNone(queue["phase_slices_digest"])

        stale_gate = self.approval(queue, "REMEDIATE-APPROVAL-GATE")
        stale_value = json.loads(stale_gate.read_text(encoding="utf-8"))
        stale_value.pop("phase_slice_bindings_digest")
        dump(stale_gate, stale_value)
        with self.assertRaisesRegex(QUEUE.QueueError, "approval fields mismatch"):
            QUEUE.approve_task(self.queue_path, "REMEDIATE-APPROVAL-GATE", stale_gate, queue["revision"])

        fresh_gate = self.approval(queue, "REMEDIATE-APPROVAL-GATE")
        queue = QUEUE.approve_task(self.queue_path, "REMEDIATE-APPROVAL-GATE", fresh_gate, queue["revision"])
        self.complete("REMEDIATE-PREHASH-CHECK")
        queue = QUEUE.load_queue(self.queue_path)
        self.assertEqual(queue["tasks"][a3_task]["status"], "WAITING_APPROVAL")
        self.assertEqual(queue["tasks"][a4_task]["status"], "WAITING_APPROVAL")
        self.assertEqual(queue["tasks"][a3_task]["definition"]["action_class"], "A3")
        self.assertEqual(queue["tasks"][a4_task]["definition"]["action_class"], "A4")

        tampered = self.approval(queue, a3_task)
        tampered_value = json.loads(tampered.read_text(encoding="utf-8"))
        tampered_value["target_realpaths"] = [str(live)]
        tampered_value["current_pre_hashes"] = {str(live): all_hashes[str(live)]}
        dump(tampered, tampered_value)
        with self.assertRaisesRegex(QUEUE.QueueError, "phase slice target or digest mismatch"):
            QUEUE.approve_task(self.queue_path, a3_task, tampered, queue["revision"])

        queue = QUEUE.approve_task(self.queue_path, a3_task, self.approval(queue, a3_task), queue["revision"])
        self.assertEqual(queue["tasks"][a3_task]["status"], "READY")
        self.assertEqual(queue["tasks"][a4_task]["status"], "WAITING_APPROVAL")

    def test_remediate_gate_accepts_partial_phase_slice_scope(self) -> None:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        first = self.finding("G02-PARTIAL-ONE", "approval_required")
        second = self.finding("G03-PARTIAL-TWO", "approval_required")
        findings = self.write_audit([first, second])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(self.queue_path, findings, queue["revision"])
        self.complete("REMEDIATE-PLAN")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.claim_task(
            self.queue_path, "REMEDIATE-TARGET-BINDINGS", "partial-scope-worker", 60,
            queue["revision"],
        )
        target_result = packet("REMEDIATE-TARGET-BINDINGS")
        rows = [
            json.loads(line)
            for line in (self.audit / "FINDINGS.jsonl").read_text(encoding="utf-8").splitlines()
            if line
        ]
        target_result["finding_bindings"] = [{
            "finding_id": row["id"],
            "target_realpaths": row["target_realpaths"],
            "current_pre_hashes": row["current_pre_hashes"],
            "compensation_scope": row["compensation_scope"],
        } for row in rows]
        target_result_path = self.root / "partial-scope-bindings.json"
        dump(target_result_path, target_result)
        QUEUE.complete_task(
            self.queue_path, "REMEDIATE-TARGET-BINDINGS", target_result_path,
            QUEUE.load_queue(self.queue_path)["revision"],
        )
        queue = QUEUE.load_queue(self.queue_path)
        queue = self.bind_phase_slices(queue, first["id"], [{
            "phase": "A3",
            "target_realpaths": first["target_realpaths"],
        }])
        scoped_task_ids = [
            QUEUE.phase_slice_task_id(binding["parent_finding_id"], binding["slice_id"])
            for binding in queue["phase_slice_bindings"]
            if binding["parent_finding_id"] == first["id"]
        ]
        partial_scope = {
            "schema_version": QUEUE.PARTIAL_REMEDIATION_SCOPE_SCHEMA,
            "finding_ids": [first["id"]],
            "phase_slice_task_ids": scoped_task_ids,
        }
        gate_approval = self.approval(
            queue, "REMEDIATE-APPROVAL-GATE", partial_scope=partial_scope,
        )
        queue = QUEUE.approve_task(
            self.queue_path, "REMEDIATE-APPROVAL-GATE", gate_approval,
            queue["revision"],
        )
        self.complete("REMEDIATE-PREHASH-CHECK")
        queue = QUEUE.load_queue(self.queue_path)
        self.assertEqual(
            queue["tasks"]["REMEDIATE-APPROVAL-GATE"]["approval"]["partial_remediation_scope"],
            partial_scope,
        )
        self.assertEqual(queue["tasks"][scoped_task_ids[0]]["status"], "WAITING_APPROVAL")
        self.assertEqual(
            queue["tasks"][f"REMEDIATE-FINDING-{second['id']}"]["status"],
            "WAITING_APPROVAL",
        )

    def test_no_findings_skips_mutation_stages_and_still_closes(self) -> None:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS"); findings = self.write_audit([]); self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.enqueue_findings(self.queue_path, findings, queue["revision"])
        for task_id in ("REMEDIATE-PLAN", "REMEDIATE-APPROVAL-GATE", "REMEDIATE-PREHASH-CHECK", "REMEDIATE-APPLY-BARRIER"):
            self.assertEqual(queue["tasks"][task_id]["status"], "SKIPPED")
        while queue["state"] != "COMPLETE":
            available = QUEUE.next_tasks(queue); ready = [item["task_id"] for item in available if item["status"] == "READY"]; waiting = [item["task_id"] for item in available if item["status"] == "WAITING_APPROVAL"]
            self.assertTrue(ready or waiting)
            self.complete((ready or waiting)[0]); queue = QUEUE.load_queue(self.queue_path)
        self.assertEqual(queue["tasks"]["REMEDIATE-CLOSEOUT"]["status"], "SUCCEEDED")

    def test_a3_approval_requires_a_persisted_exact_bundle_before_queue_write(self) -> None:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        findings = self.write_audit([self.finding("G02-BUNDLE-APPROVAL", "approval_required")])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(self.queue_path, findings, queue["revision"])
        self.complete("REMEDIATE-PLAN")
        self.complete("REMEDIATE-TARGET-BINDINGS")
        queue = QUEUE.load_queue(self.queue_path)
        gate = "REMEDIATE-APPROVAL-GATE"
        baseline = self.queue_path.read_bytes()

        missing_bundle = self.approval(queue, gate)
        missing_value = json.loads(missing_bundle.read_text(encoding="utf-8"))
        missing_value.pop("plan_authorization_bundle_path")
        dump(missing_bundle, missing_value)
        with self.assertRaisesRegex(QUEUE.QueueError, "approval fields mismatch"):
            QUEUE.approve_task(self.queue_path, gate, missing_bundle, queue["revision"])
        self.assertEqual(self.queue_path.read_bytes(), baseline)

        absent_bundle = self.approval(queue, gate)
        absent_value = json.loads(absent_bundle.read_text(encoding="utf-8"))
        absent_value["plan_authorization_bundle_path"] = str(self.root / "missing-bundle.json")
        dump(absent_bundle, absent_value)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.approve_task(self.queue_path, gate, absent_bundle, queue["revision"])
        self.assertEqual(self.queue_path.read_bytes(), baseline)

        prehash_drift = self.approval(queue, gate)
        drift_value = json.loads(prehash_drift.read_text(encoding="utf-8"))
        bundle_path = Path(drift_value["plan_authorization_bundle_path"])
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        bundle["plan"]["targets"][0]["pre_sha256"] = "0" * 64
        dump(bundle_path, bundle)
        bundle_path.chmod(0o600)
        drift_value["plan_authorization_bundle_sha256"] = QUEUE.sha256_file(bundle_path)
        dump(prehash_drift, drift_value)
        with self.assertRaisesRegex(QUEUE.QueueError, "target pre-hash or mode drifted"):
            QUEUE.approve_task(self.queue_path, gate, prehash_drift, queue["revision"])
        self.assertEqual(self.queue_path.read_bytes(), baseline)

        queue_binding_drift = self.approval(queue, gate)
        binding_value = json.loads(queue_binding_drift.read_text(encoding="utf-8"))
        bundle_path = Path(binding_value["plan_authorization_bundle_path"])
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        bundle["plan"]["queue_binding"]["queue_revision"] += 1
        dump(bundle_path, bundle)
        bundle_path.chmod(0o600)
        binding_value["plan_authorization_bundle_sha256"] = QUEUE.sha256_file(bundle_path)
        dump(queue_binding_drift, binding_value)
        with self.assertRaisesRegex(QUEUE.QueueError, "queue binding drifted"):
            QUEUE.approve_task(self.queue_path, gate, queue_binding_drift, queue["revision"])
        self.assertEqual(self.queue_path.read_bytes(), baseline)

        accepted = QUEUE.approve_task(
            self.queue_path, gate, self.approval(queue, gate), queue["revision"],
        )
        stored = accepted["tasks"][gate]["approval"]
        self.assertEqual(accepted["tasks"][gate]["status"], "SUCCEEDED")
        self.assertIn("plan_authorization_bundle_path", stored)
        self.assertRegex(stored["plan_authorization_bundle_sha256"], r"^[0-9a-f]{64}$")

    def test_supersede_replays_source_with_persisted_approval_bundle(self) -> None:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        findings = self.write_audit([self.finding("G02-BUNDLE-SUPERSEDE", "approval_required")])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(self.queue_path, findings, queue["revision"])
        self.complete("REMEDIATE-PLAN")
        self.complete("REMEDIATE-TARGET-BINDINGS")
        queue = QUEUE.load_queue(self.queue_path)
        gate = "REMEDIATE-APPROVAL-GATE"
        queue = QUEUE.approve_task(
            self.queue_path, gate, self.approval(queue, gate), queue["revision"],
        )
        self.assertIn(
            "plan_authorization_bundle_path", queue["tasks"][gate]["approval"],
        )
        bundle_path = Path(queue["tasks"][gate]["approval"]["plan_authorization_bundle_path"])
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        approved_target = Path(bundle["plan"]["targets"][0]["realpath"])
        approved_target.write_text("# synthetic target drift after approval\n", encoding="utf-8")

        before = QUEUE.sha256_file(self.queue_path)
        repaired_engine = "b" * 64
        with mock.patch.object(QUEUE, "engine_sha256", return_value=repaired_engine):
            bindings = QUEUE.supersede_authorization_bindings(queue, self.queue_path)
            self.assertEqual(bindings["engine_sha256"], repaired_engine)
            summary = "Synthetic supersede for persisted bundle replay."
            authorization = {
                "schema_version": QUEUE.SUPERSEDE_AUTH_SCHEMA,
                "operation": QUEUE.SUPERSEDE_OPERATION,
                "decision": "approved",
                "approver": "rule-governor-test",
                "rationale": "Hash-bound synthetic regression only.",
                **bindings,
                "approval_evidence_summary": summary,
                "approval_evidence_sha256": hashlib.sha256(summary.encode()).hexdigest(),
                "issued_at": QUEUE.now(),
                "expires_on_drift": True,
                "external_side_effect": False,
                "data_leaves_device": False,
                "sensitive_data_included": False,
                "raw_session_content_included": False,
            }
            auth_path = self.root / "supersede-persisted-bundle-authorization.json"
            dump(auth_path, authorization)
            auth_path.chmod(0o600)

            superseded = QUEUE.supersede(
                self.queue_path, auth_path, queue["revision"], before,
            )
            self.assertEqual(superseded["state"], "CANCELLED")
            self.assertEqual(superseded["termination"]["disposition"], "superseded")
            self.assertEqual(superseded["termination"]["engine_sha256"], repaired_engine)
            self.assertEqual(superseded["events"][-1]["event"], QUEUE.SUPERSEDE_EVENT)
            QUEUE.validate_queue_data(superseded, path=self.queue_path)

    def test_a3_expired_lease_needs_reapproval_then_blocks_at_exhaustion(self) -> None:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS"); findings = self.write_audit([self.finding("G02-LEASE-APPROVAL", "approval_required")]); self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path); QUEUE.enqueue_findings(self.queue_path, findings, queue["revision"])
        self.complete("REMEDIATE-PLAN")
        self.complete("REMEDIATE-TARGET-BINDINGS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.approve_task(self.queue_path, "REMEDIATE-APPROVAL-GATE", self.approval(queue, "REMEDIATE-APPROVAL-GATE"), queue["revision"])
        self.complete("REMEDIATE-PREHASH-CHECK")
        phase_slice = next(item for item in QUEUE.load_queue(self.queue_path)["phase_slice_bindings"] if item["parent_finding_id"] == "G02-LEASE-APPROVAL")
        task_id = QUEUE.phase_slice_task_id("G02-LEASE-APPROVAL", phase_slice["slice_id"])
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.approve_task(self.queue_path, task_id, self.approval(queue, task_id), queue["revision"])
        queue = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        queue["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        QUEUE.atomic_write(self.queue_path, queue)
        queue = QUEUE.reconcile(self.queue_path, queue["revision"])
        self.assertEqual(queue["tasks"][task_id]["status"], "WAITING_APPROVAL")
        queue = QUEUE.approve_task(self.queue_path, task_id, self.approval(queue, task_id), queue["revision"])
        queue = QUEUE.claim_task(self.queue_path, task_id, "worker", 30, queue["revision"])
        queue["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        QUEUE.atomic_write(self.queue_path, queue)
        queue = QUEUE.reconcile(self.queue_path, queue["revision"])
        self.assertEqual(queue["tasks"][task_id]["status"], "BLOCKED")

    def test_invalid_expired_a3_lease_termination_is_hash_bound_and_terminal_only(self) -> None:
        queue, task_id, _ = self.prepare_missing_a3_slice("G02-INVALID-LEASE")
        queue = QUEUE.claim_task(self.queue_path, task_id, "expired-worker", 30, queue["revision"])
        queue["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        queue["tasks"][task_id]["lease"]["a3_no_overwrite_claim"]["lease_token_sha256"] = "0" * 64
        QUEUE.atomic_write(self.queue_path, queue)

        with self.assertRaises(QUEUE.QueueError):
            QUEUE.load_queue(self.queue_path)
        raw = QUEUE.read_json(self.queue_path)
        bindings = QUEUE.invalid_lease_supersede_authorization_bindings(raw, self.queue_path)
        summary = "Synthetic invalid-ledger termination authorization."
        authorization = {
            "schema_version": QUEUE.INVALID_LEASE_SUPERSEDE_AUTH_SCHEMA,
            "operation": QUEUE.INVALID_LEASE_SUPERSEDE_OPERATION,
            "decision": "approved",
            "approver": "rule-governor-test",
            "rationale": "Terminate only the hash-bound invalid test ledger.",
            **bindings,
            "approval_evidence_summary": summary,
            "approval_evidence_sha256": hashlib.sha256(summary.encode()).hexdigest(),
            "issued_at": QUEUE.now(),
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        authorization_path = self.root / "invalid-lease-termination.json"
        dump(authorization_path, authorization)
        authorization_path.chmod(0o600)
        before = self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_invalid_expired_a3_lease(
                self.queue_path, self.root / "missing-authorization.json",
                raw["revision"], QUEUE.sha256_file(self.queue_path),
            )
        self.assertEqual(self.queue_path.read_bytes(), before)
        bad_authorization = dict(authorization)
        bad_authorization["invalid_lease_token_sha256"] = "0" * 64
        dump(authorization_path, bad_authorization)
        authorization_path.chmod(0o600)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_invalid_expired_a3_lease(
                self.queue_path, authorization_path, raw["revision"],
                QUEUE.sha256_file(self.queue_path),
            )
        self.assertEqual(self.queue_path.read_bytes(), before)
        dump(authorization_path, authorization)
        authorization_path.chmod(0o644)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_invalid_expired_a3_lease(
                self.queue_path, authorization_path, raw["revision"],
                QUEUE.sha256_file(self.queue_path),
            )
        self.assertEqual(self.queue_path.read_bytes(), before)
        authorization_path.chmod(0o600)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_invalid_expired_a3_lease(
                self.queue_path, authorization_path, raw["revision"], "0" * 64,
            )
        self.assertEqual(self.queue_path.read_bytes(), before)

        unexpired = json.loads(json.dumps(raw))
        unexpired["tasks"][task_id]["lease"]["expires_at"] = "2099-01-01T00:00:00+00:00"
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.invalid_lease_termination_contract(unexpired, self.queue_path)

        ordinary_validate = QUEUE.validate_queue_data

        def reject_invalid_terminal(value, *args, **kwargs):
            if isinstance(value, dict) and value.get("termination") is not None:
                raise QUEUE.QueueError(
                    "A3 no-overwrite completion lacks a post-hash receipt",
                )
            return ordinary_validate(value, *args, **kwargs)

        with mock.patch.object(
            QUEUE, "validate_queue_data", side_effect=reject_invalid_terminal,
        ):
            terminated = QUEUE.terminate_invalid_expired_a3_lease(
                self.queue_path, authorization_path, raw["revision"],
                QUEUE.sha256_file(self.queue_path),
            )
        self.assertEqual(terminated["state"], "CANCELLED")
        self.assertEqual(terminated["termination"]["disposition"], "superseded")
        self.assertEqual(terminated["termination"]["reason_code"], QUEUE.INVALID_LEASE_SUPERSEDE_REASON)
        self.assertEqual(terminated["termination"]["invalid_termination_task_id"], task_id)
        self.assertEqual(terminated["tasks"][task_id]["status"], "CANCELLED")
        self.assertIsNone(terminated["tasks"][task_id]["lease"])
        self.assertEqual(terminated["events"][-1]["event"], QUEUE.SUPERSEDE_EVENT)
        QUEUE.load_queue(self.queue_path)

        valid_path = self.root / "valid-queue.json"
        valid = QUEUE.init_queue(CATALOG, self.project, valid_path, "run-valid", "STATUS", None, None)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.invalid_lease_supersede_authorization_bindings(valid, valid_path)

    def test_double_expired_a3_terminal_supersede_is_terminal_only_and_successor_safe(self) -> None:
        raw, task_ids, paths = self.prepare_double_expired_a3_terminal_source()
        authorization, authorization_path = (
            self.double_expired_terminal_authorization(raw)
        )
        before_queue = self.queue_path.read_bytes()
        before_tasks = json.loads(json.dumps(raw["tasks"]))
        before_target_hashes = {
            name: QUEUE.sha256_path(path)
            for name, path in paths.items()
        }
        before_events = list(raw["events"])
        before_stages = list(raw["stage_history"])
        expected_sha256 = QUEUE.sha256_file(self.queue_path)

        terminated = (
            QUEUE.terminate_double_expired_a3_terminal_supersede_v1(
                self.queue_path, authorization_path, raw["revision"],
                expected_sha256,
            )
        )
        self.assertNotEqual(self.queue_path.read_bytes(), before_queue)
        self.assertEqual(terminated["revision"], raw["revision"] + 1)
        self.assertEqual(terminated["state"], "CANCELLED")
        self.assertEqual(terminated["current_stage"], "CLOSEOUT")
        self.assertTrue(terminated["cancel_requested"])
        self.assertEqual(terminated["events"][:-1], before_events)
        self.assertEqual(terminated["events"][-1]["event"], QUEUE.SUPERSEDE_EVENT)
        self.assertEqual(len(terminated["stage_history"]), len(before_stages) + 1)
        marker = terminated["termination"]
        self.assertEqual(
            marker["invalid_termination_contract"],
            QUEUE.DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT,
        )
        self.assertFalse(marker["verification_completed"])
        self.assertFalse(marker["closeout_completed"])
        self.assertTrue(marker["successor_required"])
        evidence = marker["double_expired_a3_terminal_evidence"]
        self.assertEqual(len(evidence["expired_a3_claims"]), 2)
        self.assertEqual(len(evidence["current_post_state_groups"]), 2)
        self.assertEqual(
            evidence["successful_result_count"],
            len(QUEUE.successful_result_hashes(raw)),
        )
        self.assertEqual(
            evidence["successful_result_set_digest"],
            QUEUE.sha256_bytes(
                QUEUE.canonical_json(QUEUE.successful_result_hashes(raw))
            ),
        )
        for task_id, before in before_tasks.items():
            after = terminated["tasks"][task_id]
            for field in (
                "definition", "attempts", "approval", "result",
                "command_evidence", "dynamic_depends_on",
            ):
                self.assertEqual(after[field], before[field])
            if before["status"] in QUEUE.TERMINAL:
                self.assertEqual(after["status"], before["status"])
            else:
                self.assertEqual(after["status"], "CANCELLED")
            self.assertIsNone(after["lease"])
        self.assertEqual(
            {
                name: QUEUE.sha256_path(path)
                for name, path in paths.items()
            },
            before_target_hashes,
        )
        loaded = QUEUE.load_queue(self.queue_path)
        self.assertEqual(loaded["termination"], marker)

        terminal_bytes = self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_double_expired_a3_terminal_supersede_v1(
                self.queue_path, authorization_path, raw["revision"],
                expected_sha256,
            )
        self.assertEqual(self.queue_path.read_bytes(), terminal_bytes)

        successor_path = self.root / "double-expired-successor.json"
        successor_audit = (
            self.root / "PAISHU-Codex-Global-Audit-20260718-220000"
        )
        successor = QUEUE.successor_from_terminated(
            self.queue_path, CATALOG, self.project, successor_path,
            "run-double-expired-successor", successor_audit,
        )
        self.assertEqual(self.queue_path.read_bytes(), terminal_bytes)
        self.assertEqual(successor["queue_id"], terminated["queue_id"])
        self.assertEqual(successor["target_mode"], "AUDIT")
        self.assertEqual(successor["revision"], 0)
        self.assertIsNone(successor.get("plan_digest"))
        self.assertIsNone(successor.get("target_bindings_digest"))
        self.assertEqual(successor["phase_slice_bindings"], [])
        self.assertTrue(QUEUE.validate_queue_data(
            successor, path=successor_path,
        )["ok"])

    def test_double_expired_a3_terminal_supersede_rejects_drift_with_zero_queue_write(self) -> None:
        raw, task_ids, paths = self.prepare_double_expired_a3_terminal_source()
        authorization, authorization_path = (
            self.double_expired_terminal_authorization(raw)
        )
        source_bytes = self.queue_path.read_bytes()
        source_sha256 = QUEUE.sha256_file(self.queue_path)

        def restore_source() -> None:
            self.queue_path.write_bytes(source_bytes)
            self.queue_path.chmod(0o600)
            dump(authorization_path, authorization)
            authorization_path.chmod(0o600)

        def assert_auth_rejected(mutator) -> None:
            restore_source()
            candidate = json.loads(json.dumps(authorization))
            mutator(candidate)
            dump(authorization_path, candidate)
            authorization_path.chmod(0o600)
            before = self.queue_path.read_bytes()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.terminate_double_expired_a3_terminal_supersede_v1(
                    self.queue_path, authorization_path, raw["revision"],
                    source_sha256,
                )
            self.assertEqual(self.queue_path.read_bytes(), before)

        for label, mutator in (
            ("queue-id", lambda value: value.__setitem__("queue_id", "queue-drift")),
            ("queue-path", lambda value: value.__setitem__("queue_path", str(self.root / "other.json"))),
            ("binding-revision", lambda value: value.__setitem__("binding_revision", raw["revision"] - 1)),
            ("catalog", lambda value: value.__setitem__("catalog_sha256", "0" * 64)),
            ("plan", lambda value: value.__setitem__("plan_digest", "0" * 64)),
            ("target", lambda value: value.__setitem__("target_bindings_digest", "0" * 64)),
            ("slice", lambda value: value.__setitem__("phase_slice_bindings_digest", "0" * 64)),
            ("phase-slices", lambda value: value.__setitem__("phase_slices_digest", "0" * 64)),
            ("result-set", lambda value: value.__setitem__("successful_result_set_digest", "0" * 64)),
            ("result-count", lambda value: value.__setitem__("successful_result_count", 25)),
            ("stale-parent", lambda value: value["ready_a3_stale_parent"].__setitem__("approval_queue_sha256", "0" * 64)),
            ("extra-field", lambda value: value.__setitem__("unexpected", False)),
        ):
            with self.subTest(label=label):
                assert_auth_rejected(mutator)

        restore_source()
        before = self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_double_expired_a3_terminal_supersede_v1(
                self.queue_path, authorization_path, raw["revision"] - 1,
                source_sha256,
            )
        self.assertEqual(self.queue_path.read_bytes(), before)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_double_expired_a3_terminal_supersede_v1(
                self.queue_path, authorization_path, raw["revision"],
                "0" * 64,
            )
        self.assertEqual(self.queue_path.read_bytes(), before)

        authorization_path.chmod(0o644)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_double_expired_a3_terminal_supersede_v1(
                self.queue_path, authorization_path, raw["revision"],
                source_sha256,
            )
        self.assertEqual(self.queue_path.read_bytes(), before)
        authorization_path.chmod(0o600)
        auth_symlink = self.root / "double-expired-auth-link.json"
        auth_symlink.symlink_to(authorization_path)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_double_expired_a3_terminal_supersede_v1(
                self.queue_path, auth_symlink, raw["revision"], source_sha256,
            )
        self.assertEqual(self.queue_path.read_bytes(), before)

        base = json.loads(json.dumps(raw))

        def assert_source_rejected(mutator) -> None:
            restore_source()
            candidate = json.loads(json.dumps(base))
            mutator(candidate)
            QUEUE.atomic_write(self.queue_path, candidate)
            candidate_sha256 = QUEUE.sha256_file(self.queue_path)
            queue_before = self.queue_path.read_bytes()
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.terminate_double_expired_a3_terminal_supersede_v1(
                    self.queue_path, authorization_path,
                    candidate["revision"], candidate_sha256,
                )
            self.assertEqual(self.queue_path.read_bytes(), queue_before)

        running_ids = [task_ids["quality"], task_ids["fde"]]
        assert_source_rejected(lambda value: (
            value["tasks"][running_ids[0]].__setitem__("status", "READY"),
            value["tasks"][running_ids[0]].__setitem__("lease", None),
        ))
        assert_source_rejected(lambda value: value["tasks"][running_ids[0]]["lease"].__setitem__(
            "expires_at", "2099-01-01T00:00:00+00:00",
        ))
        assert_source_rejected(lambda value: value["tasks"][running_ids[0]]["definition"].__setitem__(
            "action_class", "A4",
        ))

        def add_third_running(value) -> None:
            record = value["tasks"][task_ids["ai"]]
            record["status"] = "RUNNING"
            record["lease"] = json.loads(json.dumps(
                value["tasks"][running_ids[0]]["lease"]
            ))

        assert_source_rejected(add_third_running)

        def add_extra_lease(value) -> None:
            pending_task = next(
                record for record in value["tasks"].values()
                if record["status"] == "PENDING"
            )
            pending_task["lease"] = json.loads(json.dumps(
                value["tasks"][running_ids[0]]["lease"]
            ))

        assert_source_rejected(add_extra_lease)

        def stale_parent_no_longer_stale(value) -> None:
            record = value["tasks"][task_ids["ai"]]
            record["approval"]["binding_revision"] = value["revision"]

        assert_source_rejected(stale_parent_no_longer_stale)

        restore_source()
        quality_before = paths["quality"].read_bytes()
        paths["quality"].write_text("post-hash drift\n", encoding="utf-8")
        queue_before = self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.terminate_double_expired_a3_terminal_supersede_v1(
                self.queue_path, authorization_path, raw["revision"],
                source_sha256,
            )
        self.assertEqual(self.queue_path.read_bytes(), queue_before)
        paths["quality"].write_bytes(quality_before)

    def test_verified_legacy_invalid_a3_terminal_skips_only_its_historical_receipt(self) -> None:
        relative = Path(
            "00_RUNTIME_GOVERNANCE/queues/"
            "queue-20260726-170100-realtime-drift-successor.json"
        )
        queue_path = None
        queue = None
        for root in (AGENT, *AGENT.parents):
            candidate = (root / relative).resolve()
            if not candidate.is_file():
                continue
            value = QUEUE.read_json(candidate)
            if (value.get("termination") or {}).get("queue_path") == str(candidate):
                queue_path = candidate
                queue = value
                break
        if queue_path is None or queue is None:
            self.skipTest("canonical historical terminal predecessor is unavailable")

        QUEUE.validate_marker_bound_historical_terminal_predecessor(queue, queue_path)

        for field, value in (
            ("source_queue_pre_sha256", "0" * 64),
            ("source_revision", 103),
            ("authorization_sha256", "0" * 64),
            ("engine_sha256", "0" * 64),
            ("invalid_termination_lease_token_sha256", "0" * 64),
            ("reason_code", "ordinary-cancel"),
        ):
            tampered = json.loads(json.dumps(queue))
            tampered["termination"][field] = value
            with self.assertRaises(QUEUE.QueueError):
                QUEUE.validate_queue_data(tampered, path=queue_path)

