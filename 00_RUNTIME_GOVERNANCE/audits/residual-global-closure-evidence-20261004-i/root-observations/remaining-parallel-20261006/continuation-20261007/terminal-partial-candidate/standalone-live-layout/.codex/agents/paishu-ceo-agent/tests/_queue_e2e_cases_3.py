from _queue_e2e_support import *

class QueueE2ECases3:
    def test_cloned_complete_audit_continues_same_queue_id_through_closeout(self) -> None:
        source_queue = self.root / "audit-source.json"
        clone_queue = self.root / "audit-clone.json"
        source_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-230000"
        post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-230001"
        self.queue_path = source_queue
        self.audit = source_audit
        self.post_audit = post_audit
        QUEUE.init_queue(
            CATALOG,
            self.project,
            source_queue,
            "run-continuation-e2e",
            "AUDIT",
            source_audit,
        )
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        findings_path = self.write_audit([
            self.finding("G02-CONTINUED-APPROVAL", "approval_required"),
        ])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(source_queue)
        while queue["state"] != "COMPLETE":
            available = QUEUE.next_tasks(queue)
            ready = [item["task_id"] for item in available if item["status"] == "READY"]
            self.assertTrue(ready, f"AUDIT closeout stalled: {available}")
            self.complete(ready[0])
            queue = QUEUE.load_queue(source_queue)
        self.assertEqual(len(queue["tasks"]), 52)
        self.assertEqual(len(queue["events"]), 103)
        source_bytes = source_queue.read_bytes()
        source_queue_id = queue["queue_id"]

        shutil.copyfile(source_queue, clone_queue)
        clone_queue.chmod(0o600)
        self.queue_path = clone_queue
        clone = QUEUE.load_queue(clone_queue)
        bindings = QUEUE.continuation_authorization_bindings(
            clone, post_audit, clone_queue,
        )
        authorization = {
            "schema_version": QUEUE.CONTINUATION_AUTH_SCHEMA,
            "operation": QUEUE.CONTINUATION_OPERATION,
            "decision": "approved",
            "approver": "e2e-rule-governor",
            "rationale": "Synthetic same-ledger continuation approval.",
            **bindings,
            "remediation_authority": False,
            "plan_digest": None,
            "target_bindings_digest": None,
            "issued_at": QUEUE.now(),
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        authorization_path = self.root / "continuation-authorization.json"
        dump(authorization_path, authorization)
        authorization_path.chmod(0o600)
        queue = QUEUE.continue_to_remediate(
            clone_queue, post_audit, authorization_path, clone["revision"]
        )
        self.assertEqual(queue["queue_id"], source_queue_id)
        self.assertEqual(queue["run_id"], "run-continuation-e2e")
        self.assertEqual(len(queue["tasks"]), 98)
        self.assertEqual(len(queue["events"]), 104)
        self.assertEqual(
            [entry["stage"] for entry in queue["stage_history"]],
            ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE"],
        )
        self.assertFalse(post_audit.exists())
        self.assertEqual(source_queue.read_bytes(), source_bytes)

        raw, raw_hash = VALIDATOR.load_strict_promoted_queue(str(clone_queue))
        marker = raw["continuation"]
        prefixed = lambda value: "sha256:" + value
        summary = {
            "queue_id": raw["queue_id"],
            "run_id": raw["run_id"],
            "target_mode": raw["target_mode"],
            "revision": raw["revision"],
            "catalog_path": raw["catalog_path"],
            "catalog_hash": prefixed(raw["catalog_sha256"]),
            "queue_state_hash": raw_hash,
            "current_stage": raw["current_stage"],
            "state": raw["state"],
            "status_counts": raw["counts"],
            "next_tasks": [
                task_id for task_id, record in raw["tasks"].items()
                if record["status"] in {"READY", "WAITING_APPROVAL"}
            ],
            "stage_history": [entry["stage"] for entry in raw["stage_history"]],
            "audit_lineage": {
                "audit_id": raw["audit_lineage"]["audit_id"],
                "origin": "validated-source",
                "catalog_hash": prefixed(raw["catalog_sha256"]),
                "artifact_set_hash": prefixed(
                    raw["audit_lineage"]["artifact_set_sha256"]
                ),
                "artifact_hashes": {
                    name: prefixed(value)
                    for name, value in raw["audit_lineage"]["artifact_hashes"].items()
                },
                "finding_snapshot_hash": prefixed(raw["finding_snapshot_sha256"]),
                "finding_ids": ["G02-CONTINUED-APPROVAL"],
            },
            "continuation": {
                "schema_version": VALIDATOR.QUEUE_CONTINUATION_SCHEMA,
                "operation": marker["operation"],
                "source_target_mode": marker["source_target_mode"],
                "target_mode": marker["target_mode"],
                "queue_id": marker["queue_id"],
                "run_id": marker["run_id"],
                "queue_path": marker["queue_path"],
                "source_revision": marker["source_revision"],
                "continuation_revision": marker["continuation_revision"],
                "source_task_count": marker["source_task_count"],
                "source_event_count": marker["source_event_count"],
                "source_stage_count": marker["source_stage_count"],
                "queue_prefix_hash": prefixed(marker["queue_prefix_sha256"]),
                "task_prefix_hash": prefixed(marker["task_prefix_sha256"]),
                "event_prefix_hash": prefixed(marker["event_prefix_sha256"]),
                "stage_prefix_hash": prefixed(marker["stage_prefix_sha256"]),
                "catalog_hash": prefixed(marker["catalog_sha256"]),
                "capability_registry_hash": prefixed(
                    marker["capability_registry_sha256"]
                ),
                "audit_id": marker["audit_id"],
                "audit_artifact_set_hash": prefixed(
                    marker["audit_artifact_set_sha256"]
                ),
                "finding_snapshot_hash": prefixed(
                    marker["finding_snapshot_sha256"]
                ),
                "post_audit_directory": marker["post_audit_directory"],
                "engine_hash": prefixed(marker["engine_sha256"]),
                "authorization_hash": prefixed(marker["authorization_sha256"]),
                "idempotency_key": prefixed(marker["idempotency_key"]),
                "remediation_authority": marker["remediation_authority"],
            },
        }
        continuation_errors: list[str] = []
        VALIDATOR.validate_queue_continuation_summary(summary, continuation_errors)
        self.assertEqual(continuation_errors, [])

        queue = QUEUE.enqueue_findings(
            clone_queue, findings_path, queue["revision"]
        )
        while queue["state"] != "COMPLETE":
            available = QUEUE.next_tasks(queue)
            ready = [item["task_id"] for item in available if item["status"] == "READY"]
            waiting = [
                item["task_id"] for item in available
                if item["status"] == "WAITING_APPROVAL"
            ]
            self.assertTrue(ready or waiting, f"continued queue stalled: {available}")
            self.complete((ready or waiting)[0])
            queue = QUEUE.load_queue(clone_queue)
        self.assertEqual(queue["queue_id"], source_queue_id)
        self.assertEqual(
            [entry["stage"] for entry in queue["stage_history"]],
            ["STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "VERIFY", "CLOSEOUT"],
        )
        self.assertEqual(queue["tasks"]["REMEDIATE-CLOSEOUT"]["status"], "SUCCEEDED")
        self.assertTrue(QUEUE.validate_queue_data(queue, path=clone_queue)["ok"])
        self.assertEqual(source_queue.read_bytes(), source_bytes)


    def _self_contained_partial_successor(self) -> tuple[dict, Path]:
        audit = self.root / "PAISHU-Codex-Global-Audit-20260824-010000"
        findings = [
            self.finding("G08-DURABLE-MEMORY-PARITY", "approval_required"),
            self.finding("G15-CURRENT-PACKAGE-FRESHNESS", "approval_required"),
        ]
        self.write_artifact_set(audit, "audit-self-contained", findings)
        lineage = QUEUE._audit_lineage(audit)
        queue_id = "queue-self-contained-partial"
        catalog, catalog_sha, _ = QUEUE.load_catalog(CATALOG)

        def binding(row: dict, *, targets: list[str], hashes: dict[str, str], scope: str | None = None) -> dict:
            value = {
                "audit_id": lineage["audit_id"],
                "artifact_set_sha256": lineage["artifact_set_sha256"],
                "finding_snapshot_sha256": lineage["artifact_hashes"]["FINDINGS.jsonl"],
                "finding_id": row["id"], "domain": row["domain"],
                "severity": row["severity"], "owner": "ceo-runtime-asset-governance",
                "root_cause": row["root_cause"],
                "recommended_fix": row["recommended_fix"],
                "finding_action": "approval_required",
                "verification": row["verification"],
                "target_realpaths": targets, "current_pre_hashes": hashes,
                "compensation_scope": "self-contained exact fixture",
                "targets_bound": bool(targets),
            }
            if scope is not None:
                value["scope_disposition"] = scope
            value["finding_plan_digest"] = QUEUE.sha256_bytes(
                QUEUE.canonical_json(QUEUE.finding_plan_payload(value))
            )
            value["prehash_digest"] = QUEUE.sha256_bytes(
                QUEUE.canonical_json(QUEUE.binding_prehash_payload(value))
            )
            value["idempotency_key"] = QUEUE.sha256_bytes(QUEUE.canonical_json([
                queue_id, value["finding_id"], catalog_sha,
                value["finding_snapshot_sha256"],
            ]))
            return value

        g08 = binding(findings[0], targets=[], hashes={}, scope="report_only_unbound")
        targets = sorted(
            str((self.project / relative).resolve())
            for relative in QUEUE.MANIFEST_EXACT14_RELATIVE_TARGETS
        )
        hashes = {target: QUEUE.sha256_file(Path(target)) for target in targets}
        g15 = binding(findings[1], targets=targets, hashes=hashes)

        def parent_definition(value: dict, required: bool) -> dict:
            task_id = f"REMEDIATE-FINDING-{value['finding_id']}"
            return {
                "id": task_id, "title": f"Remediate {value['finding_id']}",
                "stage": "REMEDIATE", "applies_to": ["REMEDIATE"],
                "kind": "finding-remediation", "owner": value["owner"],
                "action_class": "A3", "depends_on": ["REMEDIATE-PREHASH-CHECK"],
                "domains": [value["domain"]], "handler": None,
                "required": required, "timeout_seconds": 180, "max_attempts": 2,
                "failure_policy": "block_dependents", "output_contract": "redacted-evidence-v1",
                "dynamic": True, "finding_binding": value,
            }

        parent_task_id = "REMEDIATE-FINDING-G15-CURRENT-PACKAGE-FRESHNESS"
        parent_digest = QUEUE.parent_finding_binding_digest(g15)
        slice_id = QUEUE.stable_phase_slice_id(
            g15["finding_id"], parent_digest, "A3", targets,
        )
        phase = {
            "schema_version": QUEUE.PHASE_SLICE_SCHEMA,
            "queue_id": queue_id, "catalog_sha256": catalog_sha,
            "parent_finding_id": g15["finding_id"],
            "parent_task_id": parent_task_id, "slice_id": slice_id,
            "phase": "A3", "user_action_class": "A1",
            "target_realpaths": targets, "current_pre_hashes": hashes,
            "compensation_scope": g15["compensation_scope"],
            "parent_binding_digest": parent_digest,
            "slice_plan_digest": "", "slice_prehash_digest": "",
            "idempotency_key": "", "audit_id": lineage["audit_id"],
            "artifact_set_sha256": lineage["artifact_set_sha256"],
            "finding_snapshot_sha256": lineage["artifact_hashes"]["FINDINGS.jsonl"],
            "created_at": QUEUE.now(),
        }
        phase["slice_plan_digest"] = QUEUE.phase_slice_plan_digest(phase)
        phase["slice_prehash_digest"] = QUEUE.sha256_bytes(
            QUEUE.canonical_json(hashes)
        )
        phase["idempotency_key"] = QUEUE.phase_slice_idempotency_key(phase)
        slice_task_id = QUEUE.phase_slice_task_id(g15["finding_id"], slice_id)
        slice_definition = {
            "id": slice_task_id, "title": "Self-contained G15 exact14 slice",
            "stage": "REMEDIATE", "applies_to": ["REMEDIATE"],
            "kind": "finding-remediation-slice", "owner": g15["owner"],
            "action_class": "A3", "depends_on": ["REMEDIATE-PREHASH-CHECK"],
            "domains": ["G15"], "handler": None, "required": True,
            "timeout_seconds": 180, "max_attempts": 2,
            "failure_policy": "block_dependents", "output_contract": "redacted-evidence-v1",
            "dynamic": True, "phase_slice_binding": phase,
        }
        g08_definition = parent_definition(g08, False)
        g15_definition = parent_definition(g15, True)
        source = {
            "queue_id": queue_id, "run_id": "run-self-contained-source",
            "revision": 117, "state": "PARTIAL", "current_stage": "CLOSEOUT",
            "cancel_requested": False, "catalog_path": str(CATALOG.resolve()),
            "catalog_sha256": catalog_sha, "audit_directory": str(audit),
            "audit_lineage": lineage,
            "finding_snapshot_sha256": lineage["artifact_hashes"]["FINDINGS.jsonl"],
            "plan_digest": "d" * 64,
            "target_bindings_digest": QUEUE.sha256_bytes(QUEUE.canonical_json([{
                "finding_id": g15["finding_id"], "target_realpaths": targets,
                "current_pre_hashes": hashes,
                "compensation_scope": g15["compensation_scope"],
            }])),
            "phase_slice_bindings": [phase],
            "phase_slice_bindings_digest": QUEUE.sha256_bytes(QUEUE.canonical_json([phase])),
            "phase_slices_digest": QUEUE.sha256_bytes(QUEUE.canonical_json([phase])),
            "tasks": {},
        }
        source_path = self.root / "self-contained-partial-source.json"
        source_path.write_text(json.dumps(source), encoding="utf-8")
        source_path.chmod(0o600)
        patcher = mock.patch.object(
            QUEUE, "validate_partial_closeout_successor_source",
            return_value=(g08_definition, g15_definition, slice_definition),
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        output = self.root / "self-contained-partial-successor.json"
        queue = QUEUE.create_remediation_successor_from_partial_closeout(
            source_path, CATALOG, self.project, output,
            "run-self-contained-successor",
            self.root / "PAISHU-Codex-Global-Audit-20260824-010001",
        )
        return queue, output

