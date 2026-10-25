from __future__ import annotations

import importlib.util
import hashlib
import json
import os
import shutil
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SCRIPT = AGENT / "scripts/task_queue.py"
CATALOG = AGENT / "contracts/executable-task-catalog.json"
SPEC = importlib.util.spec_from_file_location("task_queue_e2e", SCRIPT)
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)
EXACT14_SPEC = importlib.util.spec_from_file_location(
    "exact14_manifest_e2e", AGENT / "scripts/exact_manifest_transaction.py",
)
EXACT14 = importlib.util.module_from_spec(EXACT14_SPEC)
assert EXACT14_SPEC and EXACT14_SPEC.loader
EXACT14_SPEC.loader.exec_module(EXACT14)
VALIDATOR_SCRIPT = AGENT / "scripts/validate_ceo_run.py"
VALIDATOR_SPEC = importlib.util.spec_from_file_location(
    "validate_ceo_run_e2e", VALIDATOR_SCRIPT,
)
VALIDATOR = importlib.util.module_from_spec(VALIDATOR_SPEC)
assert VALIDATOR_SPEC and VALIDATOR_SPEC.loader
VALIDATOR_SPEC.loader.exec_module(VALIDATOR)


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def packet(task_id: str, *, finding: bool = False) -> dict:
    result = {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": "Synthetic E2E evidence packet.",
        "evidence_refs": [f"EV-{task_id}"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": finding,
    }
    if finding:
        result["verification_evidence"] = [f"EV-VERIFY-{task_id}"]
    return result


class UnifiedQueueE2E(unittest.TestCase):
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
        output = self.root / "partial-closeout-successor.json"
        post_audit = self.root / "PAISHU-Codex-Global-Audit-20260823-190000"
        queue = QUEUE.create_remediation_successor_from_partial_closeout(
            predecessor,
            CATALOG,
            project_root,
            output,
            "run-partial-closeout-successor-test",
            post_audit,
        )
        return queue, output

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
