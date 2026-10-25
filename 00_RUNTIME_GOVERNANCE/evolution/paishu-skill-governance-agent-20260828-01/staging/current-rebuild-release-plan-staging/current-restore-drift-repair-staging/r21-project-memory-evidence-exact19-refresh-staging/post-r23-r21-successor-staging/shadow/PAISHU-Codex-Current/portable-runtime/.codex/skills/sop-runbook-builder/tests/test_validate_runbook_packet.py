from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_runbook_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_runbook_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def packet() -> dict:
    return {
        "schema_version": "sop-runbook/v1",
        "runbook_id": "RB-001",
        "title": "Training workspace refund review",
        "version": "1.0.0",
        "status": "operational-ready",
        "scope": {
            "trigger": "approved training request enters the queue",
            "start_state": "request is queued",
            "end_state": "review decision and receipt are recorded",
            "environment": "isolated training workspace",
            "risk_level": "medium",
            "in_scope": ["manual review in training data"],
            "out_of_scope": ["live payment execution"],
        },
        "execution": {
            "mode": "documentation-only",
            "live_action_performed_by_skill": False,
        },
        "sources": [
            {
                "id": "SRC-1",
                "type": "observation",
                "locator": "training walkthrough 2026-07-18",
                "captured_at": "2026-07-18T09:00:00+08:00",
                "authority": "process owner",
                "notes": "Observed in an isolated workspace.",
            }
        ],
        "roles": [
            {
                "id": "ROLE-OP",
                "name": "Review operator",
                "responsibilities": "Review the queued training request and capture evidence.",
                "authority_limits": "Cannot execute a live refund.",
            },
            {
                "id": "ROLE-OWNER",
                "name": "Process owner",
                "responsibilities": "Approve the runbook and authorize rollback.",
                "authority_limits": "Training workspace only.",
            },
        ],
        "prerequisites": [
            {
                "id": "PRE-1",
                "requirement": "Training workspace is isolated from production.",
                "owner_role": "ROLE-OWNER",
                "verification_method": "Compare workspace ID with the approved training register.",
                "status": "verified",
                "evidence_ref": "EV-PRE-1",
            }
        ],
        "steps": [
            {
                "id": "STEP-1",
                "order": 1,
                "owner_role": "ROLE-OP",
                "action": "Open the queued training request and compare required fields.",
                "inputs": ["training request"],
                "expected_result": "All required review fields are visible.",
                "evidence_required": "Capture the request ID and field checklist result.",
                "checkpoint": "Every mandatory field is present and the workspace ID is training-only.",
                "stop_conditions": ["workspace ID is not training-only", "required field is missing"],
                "prerequisite_ids": ["PRE-1"],
                "basis": "observed",
                "source_ids": ["SRC-1"],
            },
            {
                "id": "STEP-2",
                "order": 2,
                "owner_role": "ROLE-OP",
                "action": "Record the review decision without sending a live payment instruction.",
                "inputs": ["completed field checklist"],
                "expected_result": "A training decision receipt is stored.",
                "evidence_required": "Store the training receipt ID.",
                "checkpoint": "Receipt ID resolves to the same training request.",
                "stop_conditions": ["system requests a production payment confirmation"],
                "prerequisite_ids": ["PRE-1"],
                "basis": "observed",
                "source_ids": ["SRC-1"],
            },
        ],
        "exceptions": [
            {
                "id": "EX-1",
                "trigger_condition": "A mandatory field is missing.",
                "detect_at_step": "STEP-1",
                "owner_role": "ROLE-OP",
                "actions": ["Stop the review.", "Record the missing field."],
                "escalation": "Return the request to the process owner for correction.",
                "terminal_state": "request is blocked pending correction",
                "rejoin_step": None,
            }
        ],
        "rollback": {
            "required": True,
            "triggers": ["training decision was linked to the wrong request"],
            "authority_role": "ROLE-OWNER",
            "steps": ["Mark the incorrect training receipt void.", "Restore the request to queued state."],
            "verification": "The void receipt and restored queue state reference the same request ID.",
            "non_reversible_reason": None,
        },
        "drills": [
            {
                "id": "DR-1",
                "scenario": "Missing-field exception in the isolated workspace.",
                "runbook_version": "1.0.0",
                "participant_role_ids": ["ROLE-OP", "ROLE-OWNER"],
                "result": "pass",
                "performed_at": "2026-07-18T10:00:00+08:00",
                "evidence_refs": ["EV-DR-1"],
                "findings": [],
                "corrective_actions": [],
            }
        ],
        "approvals": [
            {
                "id": "AP-1",
                "runbook_version": "1.0.0",
                "role_id": "ROLE-OWNER",
                "decision": "approved",
                "timestamp": "2026-07-18T11:00:00+08:00",
                "evidence_ref": "EV-AP-1",
            }
        ],
        "unresolved_items": [],
        "change_control": {
            "owner_role": "ROLE-OWNER",
            "review_triggers": ["workspace, role, field, or exception behavior changes"],
            "version_history": [
                {"version": "1.0.0", "date": "2026-07-18", "summary": "Initial verified training runbook."}
            ],
        },
    }


class RunbookPacketTests(unittest.TestCase):
    def test_valid_operational_ready_packet(self) -> None:
        self.assertEqual(MODULE.validate(packet()), [])

    def test_live_action_is_rejected(self) -> None:
        data = packet()
        data["execution"]["live_action_performed_by_skill"] = True
        self.assertIn(
            "execution must remain documentation-only with live_action_performed_by_skill false",
            MODULE.validate(data),
        )

    def test_inferred_step_blocks_ready_status(self) -> None:
        data = packet()
        data["status"] = "drill-ready"
        data["steps"][0]["basis"] = "inferred"
        data["steps"][0]["source_ids"] = []
        self.assertIn("drill-ready cannot contain inferred steps", MODULE.validate(data))

    def test_invalid_order_and_role_references_are_rejected(self) -> None:
        data = packet()
        data["steps"][1]["order"] = 3
        data["steps"][1]["owner_role"] = "ROLE-MISSING"
        errors = MODULE.validate(data)
        self.assertIn("steps.order must be unique and contiguous from 1", errors)
        self.assertIn("steps[1].owner_role must reference a registered role", errors)

    def test_high_risk_requires_executable_rollback(self) -> None:
        data = packet()
        data["scope"]["risk_level"] = "high"
        data["rollback"] = {
            "required": False,
            "triggers": [],
            "authority_role": None,
            "steps": [],
            "verification": None,
            "non_reversible_reason": "No rollback is documented.",
        }
        self.assertIn("high or critical risk requires an executable rollback contract", MODULE.validate(data))

    def test_operational_ready_requires_exact_version_approval_and_drill(self) -> None:
        data = packet()
        data["approvals"][0]["runbook_version"] = "0.9.0"
        data["drills"][0]["runbook_version"] = "0.9.0"
        errors = MODULE.validate(data)
        self.assertIn(
            "operational-ready requires only approved decisions for the exact runbook version",
            errors,
        )
        self.assertIn(
            "operational-ready requires a passed drill after the latest exact-version issue",
            errors,
        )

        conflicting = packet()
        conflicting["approvals"].append(
            {
                "id": "AP-2",
                "runbook_version": "1.0.0",
                "role_id": "ROLE-OWNER",
                "decision": "rejected",
                "timestamp": "2026-07-18T11:30:00+08:00",
                "evidence_ref": "EV-AP-2",
            }
        )
        self.assertIn(
            "operational-ready requires only approved decisions for the exact runbook version",
            MODULE.validate(conflicting),
        )

        later_failure = packet()
        later_failure["drills"].append(
            {
                "id": "DR-2",
                "scenario": "Receipt mismatch after the earlier pass.",
                "runbook_version": "1.0.0",
                "participant_role_ids": ["ROLE-OP", "ROLE-OWNER"],
                "result": "fail",
                "performed_at": "2026-07-18T12:00:00+08:00",
                "evidence_refs": ["EV-DR-2"],
                "findings": ["The receipt linked to the wrong request."],
                "corrective_actions": ["Repair the linkage check and repeat the drill."],
            }
        )
        self.assertIn(
            "operational-ready requires a passed drill after the latest exact-version issue",
            MODULE.validate(later_failure),
        )

    def test_blocking_unknown_prevents_ready_status(self) -> None:
        data = packet()
        data["status"] = "approved"
        data["unresolved_items"] = [
            {
                "id": "U-1",
                "severity": "blocking",
                "question": "Who owns the production boundary?",
                "owner_role": "ROLE-OWNER",
            }
        ]
        self.assertIn("approved cannot contain blocking unresolved items", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()
