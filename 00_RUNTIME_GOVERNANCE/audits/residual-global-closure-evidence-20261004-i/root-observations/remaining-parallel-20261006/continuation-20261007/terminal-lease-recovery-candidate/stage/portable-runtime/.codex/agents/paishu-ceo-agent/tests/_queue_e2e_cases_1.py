from _queue_e2e_support import *

class QueueE2ECases1:
    def test_partial_closeout_successor_rebuilds_104_and_only_g15_exact14(self) -> None:
        queue, output = self.create_partial_closeout_successor()
        fixed = {
            task_id: record for task_id, record in queue["tasks"].items()
            if record["definition"].get("dynamic") is not True
        }
        dynamic = {
            task_id: record for task_id, record in queue["tasks"].items()
            if record["definition"].get("dynamic") is True
        }
        phase_slice_task_id = self.unique_phase_slice_task_id(queue)
        not_applicable = {
            task_id for task_id, record in fixed.items()
            if isinstance(record.get("not_applicable_receipt"), dict)
        }
        self.assertEqual(len(fixed), 104)
        self.assertEqual(
            set(dynamic),
            {
                "REMEDIATE-FINDING-G08-DURABLE-MEMORY-PARITY",
                "REMEDIATE-FINDING-G15-CURRENT-PACKAGE-FRESHNESS",
                phase_slice_task_id,
            },
        )
        self.assertEqual(queue["queue_id"], "queue-6b1f72a1c5752c433a764046")
        self.assertEqual(queue["revision"], 0)
        self.assertEqual(queue["current_stage"], "REMEDIATE")
        self.assertEqual(queue["tasks"]["REMEDIATE-PLAN"]["status"], "READY")
        self.assertEqual(
            queue["tasks"]["REMEDIATE-FINDING-G08-DURABLE-MEMORY-PARITY"]
            ["definition"]["finding_binding"]["scope_disposition"],
            "report_only_unbound",
        )
        self.assertEqual(
            len(queue["phase_slice_bindings"][0]["target_realpaths"]), 14,
        )
        self.assertTrue(not_applicable)
        self.assertTrue(all(fixed[task_id]["status"] == "SKIPPED" for task_id in not_applicable))
        self.assertTrue(QUEUE.validate_queue_data(queue, path=output)["ok"])
        self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)

    def test_partial_closeout_successor_negative_contract_matrix(self) -> None:
        queue, _ = self.create_partial_closeout_successor()
        not_applicable_id = next(
            task_id for task_id, record in queue["tasks"].items()
            if isinstance(record.get("not_applicable_receipt"), dict)
        )
        phase_slice_task_id = self.unique_phase_slice_task_id(queue)

        def inject_stale_approval(value: dict) -> None:
            approval = json.loads(json.dumps(
                value["tasks"][phase_slice_task_id]["approval"],
            ))
            if not isinstance(approval, dict):
                approval = {}
            approval["slice_id"] = "slice-stale-binding"
            value["tasks"][phase_slice_task_id]["approval"] = approval

        mutations = {
            "queue-id": lambda value: value.__setitem__("queue_id", "queue-drifted"),
            "predecessor-sha": lambda value: value["predecessor"].__setitem__(
                "predecessor_queue_sha256", "0" * 64,
            ),
            "fake-success": lambda value: value["tasks"][not_applicable_id].__setitem__(
                "status", "SUCCEEDED",
            ),
            "receipt-drop": lambda value: value["tasks"][not_applicable_id].pop(
                "not_applicable_receipt",
            ),
            "old-approval": inject_stale_approval,
            "extra-dynamic": lambda value: value["tasks"].__setitem__(
                "REMEDIATE-FINDING-G14-EXTRA",
                json.loads(json.dumps(value["tasks"][
                    "REMEDIATE-FINDING-G08-DURABLE-MEMORY-PARITY"
                ])),
            ),
            "barrier-expansion": lambda value: value["tasks"][
                "REMEDIATE-APPLY-BARRIER"
            ]["dynamic_depends_on"].append(
                "REMEDIATE-FINDING-G08-DURABLE-MEMORY-PARITY"
            ),
        }
        for label, mutate in mutations.items():
            with self.subTest(label=label):
                candidate = json.loads(json.dumps(queue))
                mutate(candidate)
                path = self.root / f"negative-{label}.json"
                QUEUE.atomic_write(path, candidate, create=True)
                with self.assertRaises(QUEUE.QueueError):
                    QUEUE.validate_queue_data(candidate, path=path)

    def test_partial_closeout_successor_accepts_fresh_plan_target_and_phase_receipts(self) -> None:
        queue, path = self._self_contained_partial_successor()
        plan_task = "REMEDIATE-PLAN"
        queue = QUEUE.claim_task(path, plan_task, "lineage-test", 60, queue["revision"])
        plan_result = packet(plan_task)
        plan_result["runtime_mutation"] = False
        result_path = self.root / "successor-plan-result.json"
        dump(result_path, plan_result)
        queue = QUEUE.complete_task(path, plan_task, result_path, queue["revision"])
        self.assertNotEqual(
            queue["plan_digest"],
            queue["predecessor"]["predecessor_plan_digest"],
        )
        self.assertTrue(QUEUE.validate_queue_data(queue, path=path)["ok"])

        tampered = json.loads(json.dumps(queue))
        tampered["plan_digest"] = tampered["predecessor"]["predecessor_plan_digest"]
        with self.assertRaisesRegex(QUEUE.QueueError, "fresh plan receipt drifted"):
            QUEUE.validate_queue_data(tampered)

        target_task = "REMEDIATE-TARGET-BINDINGS"
        queue = QUEUE.claim_task(path, target_task, "lineage-test", 60, queue["revision"])
        parent = queue["tasks"][
            "REMEDIATE-FINDING-G15-CURRENT-PACKAGE-FRESHNESS"
        ]["definition"]["finding_binding"]
        target_result = packet(target_task)
        target_result["runtime_mutation"] = False
        target_result["finding_bindings"] = [{
            "finding_id": parent["finding_id"],
            "target_realpaths": parent["target_realpaths"],
            "current_pre_hashes": parent["current_pre_hashes"],
            "compensation_scope": parent["compensation_scope"],
        }]
        target_path = self.root / "successor-target-result.json"
        dump(target_path, target_result)
        queue = QUEUE.complete_task(
            path, target_task, target_path, queue["revision"],
        )
        self.assertEqual(queue["phase_slice_bindings"], [])
        self.assertIsNone(queue["phase_slices_digest"])
        self.assertEqual(
            queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"],
            ["REMEDIATE-FINDING-G15-CURRENT-PACKAGE-FRESHNESS"],
        )
        self.assertTrue(QUEUE.validate_queue_data(queue, path=path)["ok"])

        parent_record = queue["tasks"][
            "REMEDIATE-FINDING-G15-CURRENT-PACKAGE-FRESHNESS"
        ]
        parent = parent_record["definition"]["finding_binding"]
        request = {
            "schema_version": QUEUE.PHASE_SLICE_REQUEST_SCHEMA,
            "queue_id": queue["queue_id"],
            "parent_finding_id": parent["finding_id"],
            "parent_binding_digest": QUEUE.parent_finding_binding_digest(parent),
            "plan_digest": queue["plan_digest"],
            "target_bindings_digest": queue["target_bindings_digest"],
            "binding_revision": queue["revision"],
            "engine_sha256": QUEUE.engine_sha256(),
            "creator": "lineage-test",
            "rationale": "Fresh successor exact14 partition.",
            "issued_at": QUEUE.now(),
            "remediation_authority": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "slices": [{
                "phase": "A3",
                "user_action_class": "A1",
                "target_realpaths": parent["target_realpaths"],
            }],
        }
        request_path = self.root / "successor-fresh-phase-request.json"
        dump(request_path, request)
        request_path.chmod(0o600)
        queue, bindings = QUEUE.bind_phase_slices(
            path, request_path, queue["revision"],
        )
        self.assertEqual(len(bindings), 1)
        self.assertEqual(len(queue["phase_slice_bindings"]), 1)
        self.assertEqual(
            queue["phase_slice_bindings_digest"],
            QUEUE.sha256_bytes(QUEUE.canonical_json(queue["phase_slice_bindings"])),
        )
        self.assertTrue(QUEUE.validate_queue_data(queue, path=path)["ok"])

        terminal = json.loads(json.dumps(queue))
        for record in terminal["tasks"].values():
            if record["status"] not in QUEUE.TERMINAL:
                record["status"] = "BLOCKED"
                record["lease"] = None
                record["approval"] = None
        base_revision = terminal["revision"]
        terminal["revision"] = base_revision + 2
        terminal["stage_history"].extend([
            {"stage": "VERIFY", "entered_at": QUEUE.now(), "revision": base_revision + 1},
            {"stage": "CLOSEOUT", "entered_at": QUEUE.now(), "revision": base_revision + 2},
        ])
        QUEUE.refresh(terminal)
        self.assertEqual(terminal["current_stage"], "CLOSEOUT")
        self.assertEqual(terminal["state"], "PARTIAL")
        self.assertTrue(QUEUE.validate_queue_data(terminal)["ok"])

    def test_existing_partial_closeout_successor_survives_engine_promotion(self) -> None:
        queue, queue_path = self._self_contained_partial_successor()
        historical_engine = queue["predecessor"]["successor_engine_sha256"]
        promoted_engine = "e" * 64
        with (
            mock.patch.object(QUEUE, "engine_sha256", return_value=promoted_engine),
            mock.patch.object(
                QUEUE,
                "PARTIAL_CLOSEOUT_SUCCESSOR_ENGINE_PREDECESSORS",
                {historical_engine},
            ),
        ):
            self.assertNotEqual(historical_engine, QUEUE.engine_sha256())
            self.assertTrue(
                QUEUE.validate_queue_data(queue, path=queue_path)["ok"]
            )

    def test_partial_successor_claimed_cleanup_completes_into_verify(self) -> None:
        relative = Path(
            "00_RUNTIME_GOVERNANCE/queues/"
            "queue-20260823-partial-closeout-remediation-successor.json"
        )
        source = next(
            (
                (root / relative).resolve()
                for root in (AGENT, *AGENT.parents)
                if (root / relative).is_file()
            ),
            None,
        )
        if source is None:
            self.skipTest("claimed cleanup recovery fixture is unavailable")
        raw = QUEUE.read_private_json_with_sha(source)[0]
        record = raw["tasks"].get("REMEDIATE-SAFE-CLEANUP", {})
        if raw.get("revision") != 20 or record.get("status") != "RUNNING":
            self.skipTest("claimed cleanup recovery fixture is not rev20 RUNNING")
        queue_path = self.root / "claimed-cleanup-successor.json"
        queue_path.write_bytes(source.read_bytes())
        queue_path.chmod(0o600)
        result_path = self.root / "claimed-cleanup-result.json"
        dump(result_path, {
            "schema_version": QUEUE.RESULT_SCHEMA,
            "task_id": "REMEDIATE-SAFE-CLEANUP",
            "outcome": "SUCCEEDED",
            "redacted_summary": "No-action cleanup disposition completed.",
            "evidence_refs": ["cleanup-disposition:no-action"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        })
        completed = QUEUE.complete_task(
            queue_path, "REMEDIATE-SAFE-CLEANUP", result_path, 20,
        )
        cleanup = completed["tasks"]["REMEDIATE-SAFE-CLEANUP"]
        self.assertEqual(cleanup["status"], "SUCCEEDED")
        self.assertIsNone(cleanup["lease"])
        self.assertEqual(completed["current_stage"], "VERIFY")
        self.assertEqual(
            [entry["stage"] for entry in completed["stage_history"]],
            ["REMEDIATE", "VERIFY"],
        )
        self.assertTrue(QUEUE.validate_queue_data(completed, path=queue_path)["ok"])

    def test_ordinary_remediate_stage_progression_is_unchanged(self) -> None:
        queue = {
            "target_mode": "REMEDIATE", "continuation": None,
            "predecessor": None, "current_stage": "VERIFY", "revision": 3,
            "stage_history": [
                {"stage": "STATUS", "entered_at": QUEUE.now(), "revision": 0},
                {"stage": "AUDIT", "entered_at": QUEUE.now(), "revision": 1},
                {"stage": "REMEDIATE", "entered_at": QUEUE.now(), "revision": 2},
            ],
        }
        self.assertEqual(
            QUEUE.record_stage_progression(queue, "REMEDIATE", QUEUE.now()),
            1,
        )
        self.assertEqual(
            [entry["stage"] for entry in queue["stage_history"]],
            ["STATUS", "AUDIT", "REMEDIATE", "VERIFY"],
        )
        self.assertEqual(
            QUEUE.record_stage_progression(queue, "VERIFY", QUEUE.now()),
            0,
        )

    def test_a3_bundle_allows_only_missing_absent_target(self) -> None:
        queue = QUEUE.load_queue(self.queue_path)
        target = self.project / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/approval-target.py"
        bundle_path, bundle_sha256 = self.approval_bundle(queue, missing_target=True)

        QUEUE.validate_persisted_plan_bundle(bundle_path, bundle_sha256, queue, self.queue_path)
        self.assertFalse(target.exists())

        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("unexpected existing target\n", encoding="utf-8")
        with self.assertRaisesRegex(QUEUE.QueueError, "target pre-hash or mode drifted"):
            QUEUE.validate_persisted_plan_bundle(bundle_path, bundle_sha256, queue, self.queue_path)

    def test_a3_bundle_allows_one_bound_missing_parent(self) -> None:
        queue = QUEUE.load_queue(self.queue_path)
        bundle_path, bundle_sha256 = self.approval_bundle(
            queue, missing_target=True, missing_parent=True,
        )
        QUEUE.validate_persisted_plan_bundle(bundle_path, bundle_sha256, queue, self.queue_path)

    def test_a3_bundle_rejects_non_sha_or_missing_for_existing_target(self) -> None:
        queue = QUEUE.load_queue(self.queue_path)

        for pre_sha256 in ("missing", "absent", "0" * 63):
            with self.subTest(pre_sha256=pre_sha256):
                bundle_path, bundle_sha256 = self.approval_bundle(
                    queue,
                    pre_sha256=pre_sha256,
                )
                with self.assertRaisesRegex(QUEUE.QueueError, "target is invalid"):
                    QUEUE.validate_persisted_plan_bundle(
                        bundle_path, bundle_sha256, queue, self.queue_path,
                    )

    def test_a4_bundle_rejects_missing_target_sentinel(self) -> None:
        queue = QUEUE.load_queue(self.queue_path)
        bundle_path, _ = self.approval_bundle(queue, missing_target=True)
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        bundle["plan"]["action_class"] = "A4"
        dump(bundle_path, bundle)
        bundle_path.chmod(0o600)

        with self.assertRaisesRegex(QUEUE.QueueError, "plan or authorization is invalid"):
            QUEUE.validate_persisted_plan_bundle(
                bundle_path, QUEUE.sha256_file(bundle_path), queue, self.queue_path,
            )

    def test_a3_approval_gate_with_missing_target_needs_no_post_hash(self) -> None:
        queue, _, _ = self.prepare_missing_a3_slice("G02-A3-APPROVAL-GATE")
        self.assertEqual(
            queue["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"],
            "SUCCEEDED",
        )
        QUEUE.validate_queue_data(queue, path=self.queue_path)

    def test_claimed_a3_missing_target_settles_through_post_hash_receipt(self) -> None:
        queue, task_id, target = self.prepare_missing_a3_slice("G02-A3-MISSING")
        claimed = QUEUE.claim_task(
            self.queue_path, task_id, "missing-target-worker", 60, queue["revision"],
        )
        target.write_text("created by claimed A3 operation\n", encoding="utf-8")
        self.assertEqual(QUEUE.load_queue(self.queue_path)["tasks"][task_id]["status"], "RUNNING")
        claim = claimed["tasks"][task_id]["lease"]["a3_no_overwrite_claim"]
        value = packet(task_id, finding=True)
        missing_receipt = self.root / "a3-missing-receipt.json"
        dump(missing_receipt, value)
        with self.assertRaisesRegex(QUEUE.QueueError, "lacks a post-hash receipt"):
            QUEUE.complete_task(
                self.queue_path, task_id, missing_receipt, claimed["revision"],
            )
        self.assertEqual(QUEUE.load_queue(self.queue_path)["tasks"][task_id]["status"], "RUNNING")
        value["a3_no_overwrite_post_hash_receipt"] = {
            "schema_version": QUEUE.A3_NO_OVERWRITE_POST_HASH_RECEIPT_SCHEMA,
            "queue_id": claimed["queue_id"],
            "task_id": task_id,
            "approval_bundle_sha256": claim["approval_bundle_sha256"],
            "prehash_digest": claim["prehash_digest"],
            "lease_token_sha256": claim["lease_token_sha256"],
            "post_hashes": {str(target): QUEUE.sha256_path(target)},
        }
        result_path = self.root / "a3-missing-target-result.json"
        dump(result_path, value)
        finished = QUEUE.complete_task(
            self.queue_path, task_id, result_path, claimed["revision"],
        )
        self.assertEqual(finished["tasks"][task_id]["status"], "SUCCEEDED")
        self.assertIsNone(finished["tasks"][task_id]["lease"])
        self.assertEqual(
            finished["tasks"][task_id]["result"]["a3_no_overwrite_post_hash_receipt"]["post_hashes"][str(target)],
            QUEUE.sha256_path(target),
        )

    def test_claimed_a3_missing_parent_settles_through_safe_receipt(self) -> None:
        queue, task_id, target = self.prepare_missing_a3_slice(
            "G02-A3-MISSING-PARENT", missing_parent=True,
        )
        claimed = QUEUE.claim_task(
            self.queue_path, task_id, "missing-parent-worker", 60, queue["revision"],
        )
        target.parent.mkdir(mode=0o755)
        target.parent.chmod(0o755)
        target.write_text("created by claimed A3 operation\n", encoding="utf-8")
        running = QUEUE.load_queue(self.queue_path)
        self.assertEqual(running["tasks"][task_id]["status"], "RUNNING")
        claim = claimed["tasks"][task_id]["lease"]["a3_no_overwrite_claim"]
        value = packet(task_id, finding=True)
        value["a3_no_overwrite_post_hash_receipt"] = {
            "schema_version": QUEUE.A3_NO_OVERWRITE_POST_HASH_RECEIPT_SCHEMA,
            "queue_id": claimed["queue_id"],
            "task_id": task_id,
            "approval_bundle_sha256": claim["approval_bundle_sha256"],
            "prehash_digest": claim["prehash_digest"],
            "lease_token_sha256": claim["lease_token_sha256"],
            "post_hashes": {str(target): QUEUE.sha256_path(target)},
        }
        result_path = self.root / "a3-missing-parent-result.json"
        dump(result_path, value)
        finished = QUEUE.complete_task(
            self.queue_path, task_id, result_path, claimed["revision"],
        )
        self.assertEqual(finished["tasks"][task_id]["status"], "SUCCEEDED")

    def test_supersede_authorization_accepts_settled_a3_missing_parent(self) -> None:
        queue, task_id, target = self.prepare_missing_a3_slice(
            "G02-A3-SUPERSEDE-SETTLED-PARENT", missing_parent=True,
        )
        claimed = QUEUE.claim_task(
            self.queue_path, task_id, "supersede-parent-worker", 60, queue["revision"],
        )
        target.parent.mkdir(mode=0o755)
        target.parent.chmod(0o755)
        target.write_text("created by settled A3 operation\n", encoding="utf-8")
        claim = claimed["tasks"][task_id]["lease"]["a3_no_overwrite_claim"]
        value = packet(task_id, finding=True)
        value["a3_no_overwrite_post_hash_receipt"] = {
            "schema_version": QUEUE.A3_NO_OVERWRITE_POST_HASH_RECEIPT_SCHEMA,
            "queue_id": claimed["queue_id"],
            "task_id": task_id,
            "approval_bundle_sha256": claim["approval_bundle_sha256"],
            "prehash_digest": claim["prehash_digest"],
            "lease_token_sha256": claim["lease_token_sha256"],
            "post_hashes": {str(target): QUEUE.sha256_path(target)},
        }
        result_path = self.root / "a3-supersede-settled-parent-result.json"
        dump(result_path, value)
        finished = QUEUE.complete_task(
            self.queue_path, task_id, result_path, claimed["revision"],
        )

        bindings = QUEUE.supersede_authorization_bindings(finished, self.queue_path)
        self.assertEqual(bindings["queue_pre_sha256"], QUEUE.sha256_file(self.queue_path))
        self.assertTrue(bindings["preserved_successful_result_hashes"])

    def test_claimed_a3_existing_target_overwrite_settles_through_post_hash_receipt(self) -> None:
        queue, task_id, target = self.prepare_existing_a3_slice("G02-A3-OVERWRITE")
        claimed = QUEUE.claim_task(
            self.queue_path, task_id, "overwrite-worker", 60, queue["revision"],
        )
        target.write_text("overwritten by claimed A3 operation\n", encoding="utf-8")
        target.chmod(0o600)
        value = packet(task_id, finding=True)
        missing_receipt = self.root / "a3-overwrite-missing-receipt.json"
        dump(missing_receipt, value)
        with self.assertRaisesRegex(QUEUE.QueueError, "lacks a post-hash receipt"):
            QUEUE.complete_task(
                self.queue_path, task_id, missing_receipt, claimed["revision"],
            )
        self.assertEqual(QUEUE.load_queue(self.queue_path)["tasks"][task_id]["status"], "RUNNING")

        claim = claimed["tasks"][task_id]["lease"]["a3_no_overwrite_claim"]
        prehashes = claimed["tasks"][task_id]["approval"]["current_pre_hashes"]
        changed = {str(target): prehashes[str(target)]}
        value["a3_no_overwrite_post_hash_receipt"] = {
            "schema_version": QUEUE.A3_NO_OVERWRITE_POST_HASH_RECEIPT_SCHEMA,
            "queue_id": claimed["queue_id"],
            "task_id": task_id,
            "approval_bundle_sha256": claim["approval_bundle_sha256"],
            "prehash_digest": QUEUE.sha256_bytes(QUEUE.canonical_json(changed)),
            "lease_token_sha256": claim["lease_token_sha256"],
            "post_hashes": {str(target): QUEUE.sha256_path(target)},
        }
        result_path = self.root / "a3-existing-target-result.json"
        dump(result_path, value)
        finished = QUEUE.complete_task(
            self.queue_path, task_id, result_path, claimed["revision"],
        )
        self.assertEqual(finished["tasks"][task_id]["status"], "SUCCEEDED")
        self.assertEqual(
            finished["tasks"][task_id]["result"]["a3_no_overwrite_post_hash_receipt"]["post_hashes"][str(target)],
            QUEUE.sha256_path(target),
        )

    def test_exact_legacy_a3_unclaimed_lease_reclaims_once_with_post_hashes(self) -> None:
        queue, task_id, target = self.prepare_legacy_unclaimed_a3_reclaim(
            exact_allowlist=True,
        )
        self.assertEqual(
            QUEUE.LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_ID,
            "queue-be2bb4d859475f4cd027ad66",
        )
        self.assertEqual(
            QUEUE.LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID,
            "REMEDIATE-SLICE-9f807c20544d41b976f8aa9be224b4bf",
        )
        self.assertEqual(
            queue["revision"], QUEUE.LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION,
        )
        self.assertEqual(
            QUEUE.LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256,
            "3ed153eb4eb6005b4b8a83b2d32b004fd812e3604af154cd8ac99ed372e82adc",
        )
        queue["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        token_sha256 = QUEUE.sha256_bytes(
            queue["tasks"][task_id]["lease"]["token"].encode("utf-8")
        )
        QUEUE.atomic_write(self.queue_path, queue)
        original_task_id = QUEUE.phase_slice_task_id

        def exact_task_id(finding_id: str, slice_id: str) -> str:
            if finding_id == "G02-A3-LEGACY-RECLAIM":
                return QUEUE.LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID
            return original_task_id(finding_id, slice_id)

        with (
            mock.patch.object(QUEUE, "phase_slice_task_id", side_effect=exact_task_id),
            mock.patch.object(
                QUEUE, "LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256", token_sha256,
            ),
        ):
            result_path = self.root / "legacy-a3-reclaim.json"
            dump(result_path, packet(task_id, finding=True))
            completed = QUEUE.complete_task(
                self.queue_path, task_id, result_path, queue["revision"],
            )
        record = completed["tasks"][task_id]
        reclaim = record["result"]["legacy_a3_no_overwrite_reclaim"]
        self.assertEqual(record["status"], "SUCCEEDED")
        self.assertIsNone(record["lease"])
        self.assertEqual(reclaim["task_id"], task_id)
        self.assertEqual(reclaim["lease_queue_revision"], 104)
        self.assertIs(reclaim["expired_lease_recovery"], True)
        self.assertEqual(reclaim["post_hashes"], {str(target): QUEUE.sha256_path(target)})
        self.assertTrue(any(
            event["event"] == "TASK_COMPLETED" and event["task_id"] == task_id
            for event in completed["events"]
        ))

    def test_legacy_a3_reclaim_rejects_other_task_or_expired_lease_token(self) -> None:
        queue, task_id, _ = self.prepare_legacy_unclaimed_a3_reclaim(
            exact_allowlist=True,
        )
        record = queue["tasks"][task_id]
        self.assertIsNone(
            QUEUE.legacy_a3_no_overwrite_reclaim_record(
                queue, "REMEDIATE-SLICE-adjacent", record, self.queue_path,
            )
        )
        record["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        with self.assertRaisesRegex(QUEUE.QueueError, "not allowlisted"):
            QUEUE.legacy_a3_no_overwrite_reclaim_record(
                queue, task_id, record, self.queue_path,
            )
        record["definition"] = dict(record["definition"], action_class="A4")
        with self.assertRaisesRegex(QUEUE.QueueError, "binding is invalid"):
            QUEUE.legacy_a3_no_overwrite_reclaim_record(
                queue, task_id, record, self.queue_path,
            )

    def test_legacy_a3_reclaim_rejects_same_task_unexpired_lease(self) -> None:
        queue, task_id, _ = self.prepare_legacy_unclaimed_a3_reclaim(
            exact_allowlist=True,
        )
        record = queue["tasks"][task_id]
        record["lease"]["expires_at"] = "2099-01-01T00:00:00+00:00"
        token_sha256 = QUEUE.sha256_bytes(record["lease"]["token"].encode("utf-8"))
        with mock.patch.object(
            QUEUE, "LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256", token_sha256,
        ):
            with self.assertRaisesRegex(QUEUE.QueueError, "requires an expired lease"):
                QUEUE.legacy_a3_no_overwrite_reclaim_record(
                    queue, task_id, record, self.queue_path,
                )

    def test_legacy_a3_reclaim_rejects_same_queue_a4_even_with_allowlisted_token(self) -> None:
        queue, task_id, _ = self.prepare_legacy_unclaimed_a3_reclaim(
            exact_allowlist=True,
        )
        record = queue["tasks"][task_id]
        record["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        record["definition"] = dict(record["definition"], action_class="A4")
        token_sha256 = QUEUE.sha256_bytes(record["lease"]["token"].encode("utf-8"))
        with mock.patch.object(
            QUEUE, "LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256", token_sha256,
        ):
            with self.assertRaisesRegex(QUEUE.QueueError, "binding is invalid"):
                QUEUE.legacy_a3_no_overwrite_reclaim_record(
                    queue, task_id, record, self.queue_path,
                )

    def test_legacy_a3_pre_mutation_allowlist_rejects_adjacent_states(self) -> None:
        queue, task_id, _ = self.prepare_legacy_unclaimed_a3_reclaim(
            exact_allowlist=True,
        )
        queue["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
        token_sha256 = QUEUE.sha256_bytes(
            queue["tasks"][task_id]["lease"]["token"].encode("utf-8")
        )

        adjacent = json.loads(json.dumps(queue))
        adjacent["tasks"][task_id]["definition"]["action_class"] = "A4"

        with mock.patch.object(
            QUEUE, "LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256", token_sha256,
        ):
            self.assertTrue(
                QUEUE.legacy_a3_no_overwrite_reclaim_pre_mutation_allowed(
                    queue, task_id, queue["tasks"][task_id], self.queue_path,
                )
            )
            self.assertFalse(
                QUEUE.legacy_a3_no_overwrite_reclaim_pre_mutation_allowed(
                    adjacent, task_id, adjacent["tasks"][task_id], self.queue_path,
                )
            )

        hash_drift = json.loads(json.dumps(queue))
        bundle_path = Path(
            hash_drift["tasks"][task_id]["approval"]["plan_authorization_bundle_path"]
        )
        original_bundle = bundle_path.read_bytes()
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        bundle["plan"]["targets"][0]["pre_sha256"] = "0" * 64
        bundle_path.write_text(json.dumps(bundle), encoding="utf-8")
        try:
            with mock.patch.object(
                QUEUE, "LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256", token_sha256,
            ):
                self.assertFalse(
                    QUEUE.legacy_a3_no_overwrite_reclaim_pre_mutation_allowed(
                        hash_drift, task_id, hash_drift["tasks"][task_id], self.queue_path,
                    )
                )
        finally:
            bundle_path.write_bytes(original_bundle)

    def test_unclaimed_a3_missing_parent_rejects_existing_directory(self) -> None:
        _, _, target = self.prepare_missing_a3_slice(
            "G02-A3-UNCLAIMED-PARENT", missing_parent=True,
        )
        target.parent.mkdir(mode=0o755)
        target.parent.chmod(0o755)
        with self.assertRaisesRegex(QUEUE.QueueError, "target parent is invalid"):
            QUEUE.load_queue(self.queue_path)

    def test_claimed_a3_missing_parent_rejects_unsafe_mode(self) -> None:
        queue, task_id, target = self.prepare_missing_a3_slice(
            "G02-A3-MISSING-PARENT-MODE", missing_parent=True,
        )
        QUEUE.claim_task(
            self.queue_path, task_id, "missing-parent-worker", 60, queue["revision"],
        )
        target.parent.mkdir(mode=0o700)
        target.parent.chmod(0o700)
        with self.assertRaisesRegex(QUEUE.QueueError, "target parent is invalid"):
            QUEUE.load_queue(self.queue_path)

    def test_unclaimed_a3_missing_target_still_requires_missing_prehash(self) -> None:
        queue, task_id, target = self.prepare_missing_a3_slice("G02-A3-UNCLAIMED")
        self.assertEqual(queue["tasks"][task_id]["status"], "READY")
        target.write_text("created before claim\n", encoding="utf-8")
        with self.assertRaisesRegex(QUEUE.QueueError, "target pre-hash or mode drifted"):
            QUEUE.load_queue(self.queue_path)

    def test_new_v1_settlement_complete_is_persistent_zero_write(self) -> None:
        queue = self.prepare_no_finding_verify_queue()
        task_id = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
        self.assertEqual(queue["tasks"][task_id]["status"], "READY")
        claimed = QUEUE.claim_task(
            self.queue_path, task_id, "e2e-worker", 60, queue["revision"]
        )
        result_path = self.root / "legacy-settlement.json"
        dump(result_path, self.legacy_settlement_packet())
        before_bytes = self.queue_path.read_bytes()
        before_revision = claimed["revision"]
        before_record = claimed["tasks"][task_id]
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.complete_task(
                self.queue_path, task_id, result_path, before_revision
            )
        self.assertEqual(self.queue_path.read_bytes(), before_bytes)
        unchanged = QUEUE.load_queue(self.queue_path)
        self.assertEqual(unchanged["revision"], before_revision)
        self.assertEqual(unchanged["tasks"][task_id], before_record)
        self.assertEqual(unchanged["tasks"][task_id]["status"], "RUNNING")

    def test_current_claim_with_v1_settlement_is_persistent_zero_write(self) -> None:
        self.prepare_no_finding_verify_queue()
        settlement_id = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
        build_id = "VERIFY-BUILD-CURRENT-PACKAGE"
        self.complete(settlement_id)
        queue = self.advance_until(build_id)
        self.assertEqual(queue["tasks"][build_id]["status"], "WAITING_APPROVAL")
        queue = QUEUE.approve_task(
            self.queue_path,
            build_id,
            self.approval(queue, build_id),
            queue["revision"],
        )
        self.assertEqual(queue["tasks"][build_id]["status"], "READY")
        queue["tasks"][settlement_id]["result"] = self.legacy_settlement_packet()
        QUEUE.validate_queue_data(queue, path=self.queue_path)
        dump(self.queue_path, queue)
        queue = QUEUE.load_queue(self.queue_path)
        before_bytes = self.queue_path.read_bytes()
        before_revision = queue["revision"]
        before_record = dict(queue["tasks"][build_id])
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.claim_task(
                self.queue_path, build_id, "e2e-worker", 60, before_revision
            )
        self.assertEqual(self.queue_path.read_bytes(), before_bytes)
        unchanged = QUEUE.load_queue(self.queue_path)
        self.assertEqual(unchanged["revision"], before_revision)
        self.assertEqual(unchanged["tasks"][build_id], before_record)
        self.assertEqual(unchanged["tasks"][build_id]["attempts"], 0)
        self.assertIsNone(unchanged["tasks"][build_id]["lease"])

    def test_full_status_audit_remediate_verify_closeout_with_finding_lifecycle(self) -> None:
        queue = self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        self.assertTrue(all(queue["tasks"][task]["status"] == "SUCCEEDED" for task in ("STATUS-NEXT-TASK", "AUDIT-SYNTHESIZE", "AUDIT-GENERATE-ARTIFACTS")))
        findings_path = self.write_audit([
            self.finding("G01-AUTO-FIX", "auto_fix_safe"),
            self.finding("G02-NEEDS-APPROVAL", "approval_required"),
            self.finding("G03-MANUAL", "manual_only", "manual_check"),
            self.finding("G04-ACCEPTED", "accepted_risk", "accepted_risk"),
        ])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.enqueue_findings(self.queue_path, findings_path, queue["revision"])
        self.assertEqual(len([item for item in queue["tasks"] if item.startswith("REMEDIATE-FINDING-")]), 4)
        # Reingestion is idempotent and never creates duplicate tasks.
        queue = QUEUE.enqueue_findings(self.queue_path, findings_path, queue["revision"])
        self.assertEqual(len([item for item in queue["tasks"] if item.startswith("REMEDIATE-FINDING-")]), 4)
        self.complete("REMEDIATE-PLAN")
        self.complete("REMEDIATE-TARGET-BINDINGS")
        queue = QUEUE.load_queue(self.queue_path)
        self.assertEqual(queue["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"], "WAITING_APPROVAL")
        queue = QUEUE.approve_task(self.queue_path, "REMEDIATE-APPROVAL-GATE", self.approval(queue, "REMEDIATE-APPROVAL-GATE"), queue["revision"])
        self.complete("REMEDIATE-PREHASH-CHECK")
        queue = QUEUE.load_queue(self.queue_path)
        required_slice = next(item for item in queue["phase_slice_bindings"] if item["parent_finding_id"] == "G02-NEEDS-APPROVAL")
        auto = "REMEDIATE-FINDING-G01-AUTO-FIX"; required = QUEUE.phase_slice_task_id("G02-NEEDS-APPROVAL", required_slice["slice_id"]); manual = "REMEDIATE-FINDING-G03-MANUAL"; accepted = "REMEDIATE-FINDING-G04-ACCEPTED"
        self.assertEqual(queue["tasks"]["REMEDIATE-FINDING-G02-NEEDS-APPROVAL"]["status"], "SKIPPED")
        self.assertEqual(queue["tasks"][auto]["status"], "READY")
        self.assertEqual(queue["tasks"][required]["status"], "WAITING_APPROVAL")
        self.assertEqual(queue["tasks"][manual]["status"], "MANUAL_CHECK")
        self.assertEqual(queue["tasks"][accepted]["status"], "WAITING_APPROVAL")
        self.complete(auto)
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.approve_task(self.queue_path, required, self.approval(queue, required), queue["revision"])
        self.complete(required)
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.approve_task(self.queue_path, accepted, self.approval(queue, accepted, "accepted_risk"), queue["revision"])
        self.assertEqual(queue["tasks"][accepted]["status"], "SKIPPED")
        # Apply barrier, focused verification, post-audit, parity, restore,
        # package, checksum, release, final status, and closeout all execute in
        # the same lineage.
        while queue["state"] != "COMPLETE":
            available = QUEUE.next_tasks(queue)
            ready = [item["task_id"] for item in available if item["status"] == "READY"]
            waiting = [item["task_id"] for item in available if item["status"] == "WAITING_APPROVAL"]
            self.assertTrue(ready or waiting, f"queue stalled: {available}")
            self.complete((ready or waiting)[0])
            queue = QUEUE.load_queue(self.queue_path)
        self.assertEqual(queue["current_stage"], "CLOSEOUT")
        self.assertEqual(queue["tasks"]["REMEDIATE-CLOSEOUT"]["status"], "SUCCEEDED")
        self.assertEqual(queue["audit_lineage"]["audit_id"], "audit-20260718-210000")
        self.assertEqual([entry["stage"] for entry in queue["stage_history"]], ["STATUS", "AUDIT", "REMEDIATE", "VERIFY", "CLOSEOUT"])
        self.assertTrue(QUEUE.validate_queue_data(queue, path=self.queue_path)["ok"])

