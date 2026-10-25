from __future__ import annotations

import hashlib
import importlib.util
import json
import stat
import tempfile
import unittest
from pathlib import Path

import canonical_init_wrapper as WRAPPER

VALIDATOR = WRAPPER.PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py"


def validator_module():
    spec = importlib.util.spec_from_file_location("canonical_init_packet_validator", VALIDATOR)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


class CanonicalInitWrapperTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.output = self.root / "queue.json"
        self.audit = self.root / "PAISHU-Codex-Global-Audit-20260824-041500"
        self.post = self.root / "PAISHU-Codex-Global-Audit-20260824-041501"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def create(self):
        return WRAPPER.create_queue(
            project_root=self.root,
            output=self.output,
            run_id="run-20260824-current-release-final-closure",
            queue_id="queue-20260824-current-release-final-closure",
            audit_directory=self.audit,
            post_audit_directory=self.post,
        )

    def test_actual_canonical_init_exact_id_rev0_private_no_carryover(self) -> None:
        queue = self.create()
        self.assertEqual(queue["queue_id"], "queue-20260824-current-release-final-closure")
        self.assertEqual(queue["revision"], 0)
        self.assertEqual(queue["current_stage"], "STATUS")
        self.assertEqual(stat.S_IMODE(self.output.stat().st_mode), 0o600)
        self.assertIsNone(queue["audit_lineage"])
        self.assertIsNone(queue["post_audit_lineage"])

    def test_preexisting_output_fails_without_overwrite(self) -> None:
        self.output.write_bytes(b"sentinel")
        before = self.output.read_bytes()
        with self.assertRaises(RuntimeError):
            self.create()
        self.assertEqual(self.output.read_bytes(), before)
        self.assertFalse(self.audit.exists())
        self.assertFalse(self.post.exists())

    def test_actual_rev0_no_carryover_packet_validator(self) -> None:
        queue = self.create()
        module = validator_module()
        packet = {
            "schema_version": module.SCHEMA_VERSION,
            "agent_name": module.AGENT_NAME,
            "run_id": queue["run_id"],
            "mode": "REMEDIATE",
            "phase": "PLAN",
            "phase_history": ["EVIDENCE_ONLY", "PLAN"],
            "status": "partial",
            "active_route": "PAISHU Source Route",
            "read_only_default": True,
            "background_execution": False,
            "runtime_mutation_performed": False,
            "authority_map": {},
            "trigger": {"route_contract": "CEO_SCOPE_V1", "source": "host-semantic-gate", "match_reason": "cross_layer_runtime_governance_requires_ceo", "scope": "GLOBAL_CONTROL_PLANE", "auto_triggered": True},
            "authorization": {"action_class": "A1", "approved": True, "plan_digest": "", "pre_hash": "", "target_realpaths": [], "external_side_effect": False, "data_leaves_device": False},
            "domain_matrix": {f"G{i:02d}": {"status": "manual_check", "reason": "fresh audit pending", "evidence": "rev0 no-carryover"} for i in range(1, 16)},
            "findings": [],
            "capsule": {}, "skill_candidates": [], "validation_results": [], "outputs": [], "residual_risks": [],
            "task_queue": WRAPPER.queue_summary(queue, self.output, hashlib.sha256(self.output.read_bytes()).hexdigest()),
        }
        self.assertEqual(module.validate_packet(packet), [])


if __name__ == "__main__":
    unittest.main()
