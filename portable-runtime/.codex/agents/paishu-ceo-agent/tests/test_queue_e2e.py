from _queue_e2e_support import *
from _historical_catalog_fixture import materialize_historical_catalog, historical_catalog_io

TEST_DIR = str(Path(__file__).resolve().parent)
if TEST_DIR not in sys.path:
    sys.path.insert(0, TEST_DIR)
from _queue_e2e_cases_1 import QueueE2ECases1
from _queue_e2e_cases_2 import QueueE2ECases2
from _queue_e2e_cases_3 import QueueE2ECases3

class UnifiedQueueE2E(QueueE2ECases1, QueueE2ECases2, QueueE2ECases3, unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"; self.project.mkdir()
        self.portable_memories = self.project / "portable-runtime/.codex/memories"
        self.live_codex = self.root / "live-codex"
        self.live_memories = self.live_codex / "memories"
        self.portable_memories.mkdir(parents=True)
        self.live_memories.mkdir(parents=True)
        (self.portable_memories / "common.md").write_text("same\n", encoding="utf-8")
        (self.live_memories / "common.md").write_text("same\n", encoding="utf-8")
        self.environment_patch = mock.patch.dict(
            os.environ, {"CODEX_HOME": str(self.live_codex)}
        )
        self.environment_patch.start()
        self.install_preflight_fixture_files()
        self.queue_path = self.root / "queue.json"
        self.audit = self.root / "PAISHU-Codex-Global-Audit-20260718-210000"
        self.post_audit = self.root / "PAISHU-Codex-Global-Audit-20260718-210001"
        self.real_subprocess_run = QUEUE.subprocess.run
        self.runner_patch = mock.patch.object(
            QUEUE.subprocess,
            "run",
            return_value=mock.Mock(returncode=0, stdout=b"", stderr=b""),
        )
        self.runner_patch.start()
        QUEUE.init_queue(CATALOG, self.project, self.queue_path, "run-e2e", "REMEDIATE", self.audit, self.post_audit)

    def install_preflight_fixture_files(self) -> None:
        relatives = {
            "scripts/validate_paishu_ceo_agent.py",
            "scripts/audit_runtime_version_contract.py",
            "scripts/audit_portable_runtime.py",
            "scripts/audit_role_activation_contract.py",
            "scripts/audit_skill_lifecycle.py",
            "scripts/audit_project_memory_evidence.py",
            "scripts/audit_skill_execution_tiers.py",
            "scripts/audit_skill_frontmatter_yaml.py",
            "scripts/generate_skill_source_review.py",
            "scripts/audit_commercial_pack_content.py",
            "scripts/restore_on_new_mac.sh",
            "scripts/verify_restored_runtime.sh",
            "scripts/audit_asset_pack_freshness.py",
            "scripts/generate_runtime_governance_manifests.py",
            "scripts/verify_colleague_pack_checksum.sh",
            "scripts/final_release_check.sh",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs",
            "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        }
        for relative in relatives:
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# inert preflight fixture\n", encoding="utf-8")
        (self.project / "AGENTS.md").write_text("fixture\n", encoding="utf-8")
        (self.project / "00_RUNTIME_GOVERNANCE").mkdir(exist_ok=True)
        for relative in sorted(QUEUE.MANIFEST_EXACT14_RELATIVE_TARGETS):
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                path.write_text("old:" + relative, encoding="utf-8")
            path.chmod(0o644)
        generator = self.project / "scripts/generate_runtime_governance_manifests.py"
        lines = ["from pathlib import Path", "OUT=Path('.')", "def main():"]
        for relative in sorted(QUEUE.MANIFEST_EXACT14_RELATIVE_TARGETS):
            output = relative.removeprefix("00_RUNTIME_GOVERNANCE/")
            content = "{}" if relative.endswith(".json") else "generated:" + relative
            lines.append(
                f" p=OUT/{output!r};p.parent.mkdir(parents=True,exist_ok=True);p.write_text({content!r})"
            )
        generator.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def prepare_exact14_manifest_authorization(self, queue: dict) -> None:
        generator = self.project / "scripts/generate_runtime_governance_manifests.py"
        targets = []
        for relative in sorted(QUEUE.MANIFEST_EXACT14_RELATIVE_TARGETS):
            path = self.project / relative
            targets.append({
                "relative_path": relative,
                "pre_sha256": QUEUE.sha256_file(path),
                "pre_mode": stat.S_IMODE(path.stat().st_mode),
            })
        binding = {
            "queue_id": queue["queue_id"],
            "queue_path": str(self.queue_path),
            "binding_revision": queue["revision"],
            "queue_sha256": QUEUE.sha256_file(self.queue_path),
            "catalog_sha256": queue["catalog_sha256"],
            "engine_sha256": QUEUE.engine_sha256(),
            "audit_id": queue["audit_lineage"]["audit_id"],
            "artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
            "task_id": "REMEDIATE-REFRESH-MANIFESTS",
            "target_set_digest": QUEUE.sha256_bytes(QUEUE.canonical_json(targets)),
        }
        plan = EXACT14.make_plan(
            self.project, generator, targets, EXACT14.fsha(generator), binding,
        )
        plan_path, authorization_path = QUEUE._exact14_manifest_paths(self.project, queue)
        plan_path.parent.mkdir(parents=True, exist_ok=True)
        plan_path.write_text(json.dumps(plan), encoding="utf-8")
        plan_path.chmod(0o600)
        authorization = {
            "schema_version": EXACT14.AUTH,
            "approved": True,
            "plan_id": plan["plan_id"],
            "plan_sha256": EXACT14.fsha(plan_path),
            "queue_binding": plan["queue_binding"],
            "target_realpaths": [
                str(self.project / row["relative_path"]) for row in plan["targets"]
            ],
        }
        authorization_path.write_text(json.dumps(authorization), encoding="utf-8")
        authorization_path.chmod(0o600)

    def tearDown(self) -> None:
        self.runner_patch.stop()
        self.environment_patch.stop()
        self.temp.cleanup()

    def complete(self, task_id: str) -> dict:
        queue = QUEUE.load_queue(self.queue_path)
        record = queue["tasks"][task_id]
        if record["status"] == "WAITING_APPROVAL":
            decision = "not_applicable" if record["definition"].get("required") is False else "approved"
            queue = QUEUE.approve_task(self.queue_path, task_id, self.approval(queue, task_id, decision), queue["revision"])
            if queue["tasks"][task_id]["status"] in QUEUE.TERMINAL:
                return queue
            return self.complete(task_id)
        if queue["tasks"][task_id]["definition"]["kind"] == "command":
            handler = queue["tasks"][task_id]["definition"].get("handler")
            if handler == "validate-post-audit-artifacts":
                self.write_artifact_set(self.post_audit, "audit-post-20260718-210001", [])
            if handler == "generate-runtime-governance-manifests":
                self.prepare_exact14_manifest_authorization(queue)
                with mock.patch.object(
                    QUEUE.subprocess, "run", side_effect=self.real_subprocess_run,
                ):
                    return QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
            return QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
        QUEUE.claim_task(self.queue_path, task_id, "e2e-worker", 60, queue["revision"])
        queue = QUEUE.load_queue(self.queue_path)
        value = packet(task_id, finding=isinstance(QUEUE.remediation_binding(record["definition"]), dict))
        if task_id == "VERIFY-POST-FRESH-MEMORY-SETTLEMENT":
            snapshot = QUEUE.snapshot_fresh_memory_roots(
                self.portable_memories.resolve(), self.live_memories.resolve()
            )
            value["memory_settlement"] = {
                "schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,
                "agent_runtime_mutation": False,
                "host_side_effect_observed": False,
                "before": dict(snapshot),
                "after": dict(snapshot),
                "settlement_status": "parity",
                "successor_required": False,
                "durable_memory_union_authorized": False,
                "audit_evidence_refs": [
                    "e2e:memory-before",
                    "e2e:memory-after",
                ],
            }
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
            value["runtime_mutation"] = True
        if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE"):
            value["iteration_route"] = "reject"
        if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF"):
            value["outcome"] = "SKIPPED"
        if task_id == "REMEDIATE-TARGET-BINDINGS":
            rows = [json.loads(line) for line in (self.audit / "FINDINGS.jsonl").read_text(encoding="utf-8").splitlines() if line]
            bindings = []
            for row in rows:
                if row["status"] == "fixed" or row["action_class"] not in {"auto_fix_safe", "approval_required"}:
                    continue
                binding = {
                    "finding_id": row["id"], "target_realpaths": row["target_realpaths"],
                    "current_pre_hashes": row["current_pre_hashes"],
                    "compensation_scope": row["compensation_scope"],
                }
                bindings.append(binding)
            value["finding_bindings"] = bindings
        path = self.root / "result.json"; dump(path, value)
        queue = QUEUE.complete_task(self.queue_path, task_id, path, queue["revision"])
        if task_id == "REMEDIATE-TARGET-BINDINGS":
            return self.bind_default_phase_slices(queue)
        return queue

    def prepare_no_finding_verify_queue(self) -> dict:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        findings_path = self.write_audit([])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(self.queue_path, findings_path, queue["revision"])
        return self.advance_until("VERIFY-POST-FRESH-MEMORY-SETTLEMENT")

    def legacy_settlement_packet(self) -> dict:
        digest = "sha256:" + "a" * 64
        snapshot = {
            "portable_digest": digest,
            "live_digest": digest,
            "difference_count": 0,
        }
        value = packet("VERIFY-POST-FRESH-MEMORY-SETTLEMENT")
        value["memory_settlement"] = {
            "schema_version": QUEUE.FRESH_MEMORY_SETTLEMENT_SCHEMA,
            "agent_runtime_mutation": False,
            "host_side_effect_observed": False,
            "before": dict(snapshot),
            "after": dict(snapshot),
            "settlement_status": "parity",
            "successor_required": False,
            "durable_memory_union_authorized": False,
            "audit_evidence_refs": ["history:before", "history:after"],
        }
        return value

    def advance_until(self, stop: str) -> dict:
        while True:
            queue = QUEUE.load_queue(self.queue_path)
            if queue["tasks"][stop]["status"] in {"READY", "WAITING_APPROVAL", "SUCCEEDED"}:
                return queue
            ready = [item["task_id"] for item in QUEUE.next_tasks(queue) if item["status"] == "READY"]
            self.assertTrue(ready, f"queue stalled before {stop}: {QUEUE.next_tasks(queue)}")
            self.complete(ready[0])

    def write_artifact_set(self, directory: Path, audit_id: str, findings: list[dict]) -> Path:
        directory.mkdir()
        for name in QUEUE.EXPECTED_AUDIT_FILES:
            path = directory / name
            if name == "G01-G15-STATUS.json":
                dump(path, {"audit_id": audit_id})
            elif name == "FINDINGS.jsonl":
                path.write_text("".join(json.dumps(row, separators=(",", ":")) + "\n" for row in findings), encoding="utf-8")
            elif name.endswith(".json"):
                dump(path, {})
            else:
                path.write_text("redacted synthetic artifact\n", encoding="utf-8")
        return directory / "FINDINGS.jsonl"

    def write_audit(self, findings: list[dict]) -> Path:
        return self.write_artifact_set(self.audit, "audit-20260718-210000", findings)

    def bind_phase_slices(self, queue: dict, finding_id: str, slices: list[dict]) -> dict:
        parent = queue["tasks"][f"REMEDIATE-FINDING-{finding_id}"]["definition"]["finding_binding"]
        request = {
            "schema_version": QUEUE.PHASE_SLICE_REQUEST_SCHEMA,
            "queue_id": queue["queue_id"],
            "parent_finding_id": finding_id,
            "parent_binding_digest": QUEUE.parent_finding_binding_digest(parent),
            "plan_digest": queue["plan_digest"],
            "target_bindings_digest": queue["target_bindings_digest"],
            "binding_revision": queue["revision"],
            "engine_sha256": QUEUE.engine_sha256(),
            "creator": "test-owner",
            "rationale": "Synthetic immutable phase-slice partition.",
            "issued_at": QUEUE.now(),
            "remediation_authority": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "slices": slices,
        }
        path = self.root / f"phase-slices-{finding_id}.json"
        dump(path, request)
        path.chmod(0o600)
        return QUEUE.bind_phase_slices(self.queue_path, path, queue["revision"])[0]

    def bind_default_phase_slices(self, queue: dict) -> dict:
        for task_id, record in list(queue["tasks"].items()):
            binding = record["definition"].get("finding_binding")
            if not isinstance(binding, dict) or binding.get("finding_action") != "approval_required":
                continue
            queue = self.bind_phase_slices(queue, binding["finding_id"], [{
                "phase": "A3", "target_realpaths": binding["target_realpaths"],
            }])
        return queue

    def finding(self, finding_id: str, action: str, status: str = "open") -> dict:
        value = {
            "id": finding_id, "domain": finding_id[:3], "severity": "high", "status": status,
            "scope": "global-runtime", "evidence": ["EV-SYNTHETIC"], "risk": "Synthetic risk.",
            "root_cause": "Synthetic root cause.", "recommended_fix": "Apply bound fix.",
            "action_class": action, "owner": "runtime-owner", "verification": "Run focused gate.",
        }
        if action in {"auto_fix_safe", "approval_required"}:
            target = (self.project / f"{finding_id.lower()}.txt").resolve()
            target.write_text("current target\n", encoding="utf-8")
            value["target_realpaths"] = [str(target)]
            value["current_pre_hashes"] = {str(target): QUEUE.sha256_file(target)}
            value["compensation_scope"] = "Restore the prior target bytes if verification fails."
        return value

    def partial_closeout_predecessor(self) -> tuple[Path, Path]:
        relative = Path(
            "00_RUNTIME_GOVERNANCE/queues/"
            "queue-20260823-finding-generator-fresh-audit-successor.json"
        )
        fixture_root = os.environ.get("PAISHU_QUEUE_FIXTURE_PROJECT_ROOT")
        if fixture_root:
            root = Path(fixture_root).resolve(strict=True)
            candidate = root / relative
            if candidate.is_file() and not candidate.is_symlink():
                return candidate.resolve(), root
        for root in (AGENT, *AGENT.parents):
            candidate = root / relative
            if candidate.is_file():
                return candidate.resolve(), root.resolve()
        self.skipTest("bound partial-closeout predecessor fixture is unavailable")

    def create_partial_closeout_successor(self) -> tuple[dict, Path]:
        predecessor, project_root = self.partial_closeout_predecessor()
        historical = materialize_historical_catalog(self.root, AGENT)
        historical_catalog_io(self, QUEUE, AGENT, historical)
        output = self.root / "partial-closeout-successor.json"
        post_audit = self.root / "PAISHU-Codex-Global-Audit-20260823-190000"
        queue = QUEUE.create_remediation_successor_from_partial_closeout(
            predecessor,
            historical,
            project_root,
            output,
            "run-partial-closeout-successor-test",
            post_audit,
        )
        return queue, output

    def test_current_catalog_fresh_audit_successor_preserves_lineage(self) -> None:
        source = self.root / "current-audit-source.json"
        queue = QUEUE.init_queue(CATALOG, self.project, source, "current-audit-source", "AUDIT",
                                 self.root / "PAISHU-Codex-Global-Audit-20260930-230001")
        bindings = QUEUE.supersede_authorization_bindings(queue, source)
        summary = "Test-only exact fresh audit supersede authorization."
        bindings.update(schema_version=QUEUE.SUPERSEDE_AUTH_SCHEMA, operation="supersede",
                        decision="approved", approver="fixture", rationale="Exercise current successor API.",
                        approval_evidence_summary=summary,
                        approval_evidence_sha256=QUEUE.sha256_bytes(summary.encode()), issued_at=QUEUE.now(),
                        expires_on_drift=True, external_side_effect=False, data_leaves_device=False,
                        sensitive_data_included=False, raw_session_content_included=False)
        authorization = self.root / "current-supersede-authorization.json"
        QUEUE.atomic_write(authorization, bindings)
        terminated = QUEUE.supersede(source, authorization, 0, QUEUE.sha256_file(source))
        self.assertEqual(terminated["state"], "CANCELLED")
        output = self.root / "current-audit-successor.json"
        successor = QUEUE.successor_from_terminated(source, CATALOG, self.project, output,
                    "current-audit-successor", self.root / "PAISHU-Codex-Global-Audit-20260930-230002")
        self.assertEqual(successor["queue_id"], queue["queue_id"])
        self.assertEqual(successor["target_mode"], "AUDIT")
        self.assertEqual(successor["catalog_sha256"], QUEUE.sha256_file(CATALOG))
        self.assertEqual(successor["predecessor"]["predecessor_queue_sha256"], QUEUE.sha256_file(source))
        self.assertTrue(QUEUE.validate_queue_data(successor, path=output)["ok"])
        self.assertTrue(all(record["approval"] is None and record["lease"] is None
                            for record in successor["tasks"].values()))

    def unique_phase_slice_task_id(self, queue: dict) -> str:
        candidates = [
            task_id for task_id, record in queue["tasks"].items()
            if task_id.startswith("REMEDIATE-SLICE-")
            and isinstance(record["definition"].get("phase_slice_binding"), dict)
        ]
        self.assertEqual(len(candidates), 1)
        task_id = candidates[0]
        binding = queue["tasks"][task_id]["definition"]["phase_slice_binding"]
        self.assertEqual(
            task_id,
            QUEUE.phase_slice_task_id(
                binding["parent_finding_id"], binding["slice_id"],
            ),
        )
        return task_id








    def approval_bundle(
        self,
        queue: dict,
        *,
        missing_target: bool = False,
        pre_sha256: str | None = None,
        missing_parent: bool = False,
        target: Path | None = None,
        explicit_missing_parent_target: bool = False,
    ) -> tuple[Path, str]:
        if missing_parent and not explicit_missing_parent_target:
            target = self.project / "portable-runtime/.codex/agents/paishu-ceo-agent/new-parent/approval-target.py"
        elif target is None:
            target = self.project / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/approval-target.py"
        if not missing_parent:
            target.parent.mkdir(parents=True, exist_ok=True)
        if not missing_target and not target.exists():
            target.write_text("# synthetic Portable approval target\n", encoding="utf-8")
            target.chmod(0o600)
        plan_digest = queue.get("plan_digest") or "b" * 64
        self.assertRegex(plan_digest or "", r"^[0-9a-f]{64}$")
        pre_mode = None if missing_target else stat.S_IMODE(target.stat().st_mode)
        bundle = {
            "schema_version": QUEUE.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,
            "authorization": {
                "authorization_digest": "a" * 64,
                "decision": None,
                "plan_digest": plan_digest,
                "reason": "Synthetic plan is persisted before Queue approval.",
                "status": "waiting_approval",
            },
            "plan": {
                "action_class": "A3",
                "implementation": ["Persisted test approval bundle."],
                "operation": "synthetic-approval-persistence-test",
                "plan_digest": plan_digest,
                "queue_binding": {
                    "catalog_sha256": queue["catalog_sha256"],
                    "phase_slice_bindings_digest": queue.get("phase_slice_bindings_digest"),
                    "queue_id": queue["queue_id"],
                    "queue_path": str(self.queue_path),
                    "queue_plan_digest": queue.get("plan_digest"),
                    "queue_revision": queue["revision"],
                    "queue_sha256": QUEUE.sha256_file(self.queue_path),
                    "queue_target_bindings_digest": queue.get("target_bindings_digest"),
                },
                "schema_version": QUEUE.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,
                "scope": {
                    "current": False, "delete": False, "install": False,
                    "live": False, "memory": False, "portable_only": True,
                    "post_audit_generator": False, "queue_mutation": False,
                    "remediation_apply": False, "sync": False,
                },
                "targets": [{
                    "pre_mode": pre_mode,
                    "pre_sha256": (
                        "missing" if missing_target else pre_sha256 or QUEUE.sha256_file(target)
                    ),
                    "realpath": str(target.resolve()),
                    "target_parent_directory": str(target.parent) if missing_parent else None,
                }],
                "verification": ["Synthetic consumer acceptance."],
            },
        }
        path = self.root / f"a3-plan-authorization-bundle-rev{queue['revision']}.json"
        dump(path, bundle)
        path.chmod(0o600)
        return path, QUEUE.sha256_file(path)





    def prepare_missing_a3_slice(
        self, finding_id: str, *, missing_parent: bool = False,
    ) -> tuple[dict, str, Path]:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        finding = self.finding(finding_id, "approval_required")
        target = Path(finding["target_realpaths"][0])
        target.unlink()
        finding["current_pre_hashes"] = {str(target): "missing"}
        findings = self.write_audit([finding])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(self.queue_path, findings, queue["revision"])
        self.complete("REMEDIATE-PLAN")
        self.complete("REMEDIATE-TARGET-BINDINGS")
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.approve_task(
            self.queue_path,
            "REMEDIATE-APPROVAL-GATE",
            self.approval(queue, "REMEDIATE-APPROVAL-GATE"),
            queue["revision"],
        )
        self.complete("REMEDIATE-PREHASH-CHECK")
        queue = QUEUE.load_queue(self.queue_path)
        binding = next(
            item for item in queue["phase_slice_bindings"]
            if item["parent_finding_id"] == finding_id
        )
        task_id = QUEUE.phase_slice_task_id(finding_id, binding["slice_id"])
        queue = QUEUE.approve_task(
            self.queue_path, task_id,
            self.approval(
                queue, task_id, missing_bundle_target=target,
                missing_bundle_parent=missing_parent,
            ),
            queue["revision"],
        )
        if missing_parent:
            bundle_path = Path(
                queue["tasks"][task_id]["approval"][
                    "plan_authorization_bundle_path"
                ]
            )
            target = Path(
                json.loads(bundle_path.read_text(encoding="utf-8"))["plan"]["targets"][0]["realpath"]
            )
        return queue, task_id, target

    def prepare_double_expired_a3_terminal_source(
        self,
    ) -> tuple[dict, dict[str, str], dict[str, Path]]:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        finding = self.finding(
            "G15-DOUBLE-EXPIRED-TERMINAL", "approval_required",
        )
        Path(finding["target_realpaths"][0]).unlink()
        quality_target = (
            self.project
            / "portable-runtime/.codex/skills/content-quality/new-schema.json"
        ).resolve()
        quality_target.parent.mkdir(parents=True)
        candidate_parent = (self.project / "recovery-candidates").resolve()
        fde_target = (candidate_parent / "fde-v2").resolve()
        ai_target = (candidate_parent / "ai-v3").resolve()
        a4_target = (self.project / "external-fde-v2").resolve()
        targets = [quality_target, fde_target, ai_target, a4_target]
        finding["target_realpaths"] = [str(target) for target in targets]
        finding["current_pre_hashes"] = {
            str(target): "missing" for target in targets
        }
        finding["compensation_scope"] = (
            "Synthetic double-expired terminal-only fixture."
        )
        findings = self.write_audit([finding])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(
            self.queue_path, findings, queue["revision"],
        )
        self.complete("REMEDIATE-PLAN")

        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.claim_task(
            self.queue_path, "REMEDIATE-TARGET-BINDINGS",
            "double-expired-fixture", 60, queue["revision"],
        )
        queue = QUEUE.load_queue(self.queue_path)
        target_result = packet("REMEDIATE-TARGET-BINDINGS")
        target_result["finding_bindings"] = [{
            "finding_id": finding["id"],
            "target_realpaths": finding["target_realpaths"],
            "current_pre_hashes": finding["current_pre_hashes"],
            "compensation_scope": finding["compensation_scope"],
        }]
        target_result_path = self.root / "double-expired-target-bindings.json"
        dump(target_result_path, target_result)
        queue = QUEUE.complete_task(
            self.queue_path, "REMEDIATE-TARGET-BINDINGS",
            target_result_path, queue["revision"],
        )
        queue = self.bind_phase_slices(queue, finding["id"], [
            {"phase": "A3", "target_realpaths": [str(quality_target)]},
            {"phase": "A3", "target_realpaths": [str(fde_target)]},
            {"phase": "A3", "target_realpaths": [str(ai_target)]},
            {"phase": "A4", "target_realpaths": [str(a4_target)]},
        ])
        queue = QUEUE.approve_task(
            self.queue_path, "REMEDIATE-APPROVAL-GATE",
            self.approval(queue, "REMEDIATE-APPROVAL-GATE"),
            queue["revision"],
        )
        self.complete("REMEDIATE-PREHASH-CHECK")
        queue = QUEUE.load_queue(self.queue_path)
        by_target = {
            Path(binding["target_realpaths"][0]): QUEUE.phase_slice_task_id(
                finding["id"], binding["slice_id"],
            )
            for binding in queue["phase_slice_bindings"]
        }
        task_ids = {
            "quality": by_target[quality_target],
            "fde": by_target[fde_target],
            "ai": by_target[ai_target],
            "a4": by_target[a4_target],
        }

        queue = QUEUE.approve_task(
            self.queue_path, task_ids["quality"],
            self.approval(
                queue, task_ids["quality"],
                missing_bundle_target=quality_target,
            ),
            queue["revision"],
        )
        queue = QUEUE.claim_task(
            self.queue_path, task_ids["quality"],
            "quality-worker", 60, queue["revision"],
        )
        quality_target.write_text("new schema post-state\n", encoding="utf-8")

        queue = QUEUE.approve_task(
            self.queue_path, task_ids["fde"],
            self.approval(
                queue, task_ids["fde"],
                missing_bundle_target=fde_target,
                missing_bundle_parent=True,
                explicit_missing_parent_target=True,
            ),
            queue["revision"],
        )
        queue = QUEUE.approve_task(
            self.queue_path, task_ids["ai"],
            self.approval(
                queue, task_ids["ai"],
                missing_bundle_target=ai_target,
                missing_bundle_parent=True,
                explicit_missing_parent_target=True,
            ),
            queue["revision"],
        )
        queue = QUEUE.claim_task(
            self.queue_path, task_ids["fde"],
            "fde-worker", 60, queue["revision"],
        )
        fde_target.mkdir(parents=True)
        (fde_target / "candidate.html").write_text(
            "<main>FDE candidate</main>\n", encoding="utf-8",
        )

        raw = QUEUE.read_json(self.queue_path)
        raw["tasks"][task_ids["quality"]]["lease"]["expires_at"] = (
            "2000-01-01T00:00:00+00:00"
        )
        raw["tasks"][task_ids["fde"]]["lease"]["expires_at"] = (
            "2000-01-01T00:01:00+00:00"
        )
        QUEUE.atomic_write(self.queue_path, raw)
        raw = QUEUE.read_json(self.queue_path)
        self.assertGreater(len(QUEUE.successful_result_hashes(raw)), 0)
        self.assertEqual(raw["tasks"][task_ids["ai"]]["status"], "READY")
        self.assertEqual(
            raw["tasks"][task_ids["a4"]]["status"], "WAITING_APPROVAL",
        )
        paths = {
            "quality": quality_target,
            "fde": fde_target,
            "ai": ai_target,
            "a4": a4_target,
            "candidate_parent": candidate_parent,
        }
        return raw, task_ids, paths

    def double_expired_terminal_authorization(
        self, queue: dict,
    ) -> tuple[dict, Path]:
        bindings = (
            QUEUE.double_expired_a3_terminal_supersede_authorization_bindings(
                queue, self.queue_path,
            )
        )
        summary = "Synthetic exact A1 terminal-only double-expired recovery."
        authorization = {
            "schema_version": (
                QUEUE.DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_SCHEMA
            ),
            "operation": (
                QUEUE.DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_OPERATION
            ),
            "decision": "approved",
            "approver": "rule-governor-test",
            "rationale": "Terminate only the exact interrupted fixture.",
            **bindings,
            "approval_evidence_summary": summary,
            "approval_evidence_sha256": hashlib.sha256(
                summary.encode("utf-8")
            ).hexdigest(),
            "issued_at": QUEUE.now(),
            "expires_on_drift": True,
            "terminal_queue_supersede_authority": True,
            "successor_required": True,
            "excluded_actions": QUEUE.DOUBLE_EXPIRED_A3_TERMINAL_EXCLUSIONS,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        path = self.root / "double-expired-terminal-authorization.json"
        dump(path, authorization)
        path.chmod(0o600)
        return authorization, path





    def prepare_existing_a3_slice(self, finding_id: str) -> tuple[dict, str, Path]:
        self.advance_until("AUDIT-VALIDATE-ARTIFACTS")
        finding = self.finding(finding_id, "approval_required")
        findings = self.write_audit([finding])
        self.complete("AUDIT-VALIDATE-ARTIFACTS")
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.enqueue_findings(self.queue_path, findings, queue["revision"])
        self.complete("REMEDIATE-PLAN")
        self.complete("REMEDIATE-TARGET-BINDINGS")
        queue = QUEUE.load_queue(self.queue_path)
        queue = QUEUE.approve_task(
            self.queue_path,
            "REMEDIATE-APPROVAL-GATE",
            self.approval(queue, "REMEDIATE-APPROVAL-GATE"),
            queue["revision"],
        )
        self.complete("REMEDIATE-PREHASH-CHECK")
        queue = QUEUE.load_queue(self.queue_path)
        binding = next(
            item for item in queue["phase_slice_bindings"]
            if item["parent_finding_id"] == finding_id
        )
        task_id = QUEUE.phase_slice_task_id(finding_id, binding["slice_id"])
        target = Path(binding["target_realpaths"][0])
        queue = QUEUE.approve_task(
            self.queue_path,
            task_id,
            self.approval(queue, task_id, bundle_target=target),
            queue["revision"],
        )
        return queue, task_id, target


    def prepare_legacy_unclaimed_a3_reclaim(
        self, *, exact_allowlist: bool = False,
    ) -> tuple[dict, str, Path]:
        self.queue_path.unlink()
        queue_suffix = QUEUE.LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_ID.removeprefix(
            "queue-"
        )
        with mock.patch.object(QUEUE.secrets, "token_hex", return_value=queue_suffix):
            QUEUE.init_queue(
                CATALOG, self.project, self.queue_path, "run-e2e", "REMEDIATE",
                self.audit, self.post_audit,
            )
        if not exact_allowlist:
            queue, task_id, target = self.prepare_missing_a3_slice("G02-A3-LEGACY-RECLAIM")
            claimed = QUEUE.claim_task(
                self.queue_path, task_id, "legacy-reclaim-worker", 60, queue["revision"],
            )
            claimed["tasks"][task_id]["lease"].pop("a3_no_overwrite_claim")
            QUEUE.atomic_write(self.queue_path, claimed)
            target.write_text("created by legacy A3 operation\n", encoding="utf-8")
            with mock.patch.object(
                QUEUE, "LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID", task_id,
            ):
                return QUEUE.load_queue(self.queue_path), task_id, target

        original_task_id = QUEUE.phase_slice_task_id

        def exact_task_id(finding_id: str, slice_id: str) -> str:
            if finding_id == "G02-A3-LEGACY-RECLAIM":
                return QUEUE.LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID
            return original_task_id(finding_id, slice_id)

        with mock.patch.object(QUEUE, "phase_slice_task_id", side_effect=exact_task_id):
            queue, task_id, target = self.prepare_missing_a3_slice("G02-A3-LEGACY-RECLAIM")
            claimed = QUEUE.claim_task(
                self.queue_path, task_id, "legacy-reclaim-worker", 60, queue["revision"],
            )
            claimed["tasks"][task_id]["lease"].pop("a3_no_overwrite_claim")
            claimed["tasks"][task_id]["lease"]["expires_at"] = "2000-01-01T00:00:00+00:00"
            claimed["revision"] = QUEUE.LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION
            QUEUE.atomic_write(self.queue_path, claimed)
            target.write_text("created by legacy A3 operation\n", encoding="utf-8")
            token_sha256 = QUEUE.sha256_bytes(
                claimed["tasks"][task_id]["lease"]["token"].encode("utf-8")
            )
            with mock.patch.object(
                QUEUE, "LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256", token_sha256,
            ):
                return QUEUE.load_queue(self.queue_path), task_id, target









    def approval(
        self, queue: dict, task_id: str, decision: str = "approved", *,
        missing_bundle_target: Path | None = None,
        missing_bundle_parent: bool = False,
        explicit_missing_parent_target: bool = False,
        bundle_target: Path | None = None,
        partial_scope: dict | None = None,
    ) -> Path:
        record = queue["tasks"][task_id]
        value = {
            "schema_version": QUEUE.APPROVAL_SCHEMA, "task_id": task_id, "decision": decision,
            "approver": "test-owner", "rationale": "Synthetic scoped approval.",
            "queue_id": queue["queue_id"], "catalog_sha256": queue["catalog_sha256"],
            "target_mode": queue["target_mode"], "binding_revision": queue["revision"],
            "plan_digest": queue.get("plan_digest"), "issued_at": QUEUE.now(),
            "target_bindings_digest": queue.get("target_bindings_digest"),
            "sensitive_data_included": False, "raw_session_content_included": False,
        }
        binding = QUEUE.remediation_binding(record["definition"])
        phase_binding = record["definition"].get("phase_slice_binding")
        if isinstance(phase_binding, dict):
            for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key"):
                value[field] = phase_binding[field]
        elif isinstance(binding, dict):
            for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "finding_plan_digest", "prehash_digest"):
                value[field] = binding[field]
        if queue.get("approval_contract_version") == QUEUE.APPROVAL_CONTRACT_CURRENT and queue.get("target_mode") == "REMEDIATE":
            value["engine_sha256"] = QUEUE.engine_sha256()
            value["phase_slice_bindings_digest"] = queue["phase_slice_bindings_digest"]
        if QUEUE.approval_requires_persisted_plan_bundle(queue, record["definition"]):
            bundle, bundle_sha256 = self.approval_bundle(
                queue,
                missing_target=missing_bundle_target is not None,
                missing_parent=missing_bundle_parent,
                target=missing_bundle_target or bundle_target,
                explicit_missing_parent_target=explicit_missing_parent_target,
            )
            value["plan_authorization_bundle_path"] = str(bundle)
            value["plan_authorization_bundle_sha256"] = bundle_sha256
        if partial_scope is not None:
            value["partial_remediation_scope"] = partial_scope
        if isinstance(phase_binding, dict):
            for field in ("parent_finding_id", "slice_id", "phase", "parent_binding_digest", "slice_plan_digest", "slice_prehash_digest", "target_realpaths", "current_pre_hashes"):
                value[field] = phase_binding[field]
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
            targets = [str((self.project / relative).resolve()) for relative in QUEUE.CURRENT_PACKAGE_TARGETS]
            value["target_realpaths"] = targets
            value["current_pre_hashes"] = {target: QUEUE.sha256_path(Path(target)) for target in targets}
        path = self.root / f"approval-{task_id}.json"; dump(path, value); return path
















class ForwardBindingV2Tests(unittest.TestCase):
    def test_forward_binding_requires_explicit_enable(self) -> None:
        queue = {"queue_id":"q","run_id":"r","revision":1,"catalog_sha256":"a"*64}
        binding = {"schema_version":QUEUE.FORWARD_BINDING_SCHEMA,"queue_identity_digest":QUEUE.queue_identity_digest_v1(queue),"authority_digest":"sha256:"+"b"*64,"plan_id":"p","plan_digest":"sha256:"+"c"*64,"plan_file_sha256":"sha256:"+"d"*64,"authorization_file_sha256":"sha256:"+"e"*64,"direction":"queue-identity-to-plan-to-auth-to-final-record","mutation_authority":False}
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_queue_forward_binding_v1(queue,binding)
        self.assertEqual(QUEUE.validate_queue_forward_binding_v1(queue,binding,enabled=True),binding)

    def test_forward_binding_rejects_queue_file_hash_cycle(self) -> None:
        queue = {"queue_id":"q","run_id":"r","revision":1,"catalog_sha256":"a"*64}
        binding = {"schema_version":QUEUE.FORWARD_BINDING_SCHEMA,"queue_identity_digest":QUEUE.queue_identity_digest_v1(queue),"authority_digest":"sha256:"+"b"*64,"plan_id":"p","plan_digest":"sha256:"+"c"*64,"plan_file_sha256":"sha256:"+"d"*64,"authorization_file_sha256":"sha256:"+"e"*64,"direction":"queue-identity-to-plan-to-auth-to-final-record","mutation_authority":False,"queue_sha256":"sha256:"+"f"*64}
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_queue_forward_binding_v1(queue,binding,enabled=True)

    def test_v1_queue_schema_remains_default(self) -> None:
        self.assertEqual(QUEUE.QUEUE_SCHEMA,"paishu-ceo-agent/control-plane-queue-v1")

    def test_forward_identity_excludes_mutable_queue_fields(self) -> None:
        queue = {"queue_id":"q","run_id":"r","revision":1,"catalog_sha256":"a"*64,"updated_at":"one"}
        before=QUEUE.queue_identity_digest_v1(queue);queue["updated_at"]="two";self.assertEqual(before,QUEUE.queue_identity_digest_v1(queue))

if __name__ == "__main__":
    unittest.main()
