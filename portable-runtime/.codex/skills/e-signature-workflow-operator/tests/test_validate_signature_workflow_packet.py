from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_signature_workflow_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_signature_workflow_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def packet() -> dict:
    return {
        "schema_version": "e-signature-workflow/v1",
        "status": "completed",
        "workflow": {"id": "SIG-1", "purpose": "Approved agreement", "jurisdiction": "reviewed market", "owner": "contract owner", "provider": "authorized-provider", "provider_capability_status": "available-authorized"},
        "documents": [
            {"id": "DOC-1", "version": "2.0", "hash": "sha256:locked-doc", "authoritative": True, "locked": True}
        ],
        "signers": [
            {"id": "S-1", "role": "authorized signatory", "order": 1, "action": "sign", "identity_method": "provider verified", "consent_status": "confirmed", "contact_reference": "contact-ref-1"}
        ],
        "fields": [
            {"id": "F-1", "document_id": "DOC-1", "signer_id": "S-1", "type": "signature", "page": 3, "anchor": "signature block", "required": True}
        ],
        "execution": {"mode": "authorized-provider-action", "confirmation_id": "CONF-1", "remote_action_performed": True, "envelope_id": "ENV-1", "provider_status": "completed", "receipt_verified": True, "last_checked_at": "2026-07-18T08:00:00Z"},
        "audit_events": [
            {"id": "EV-1", "type": "submitted", "timestamp": "2026-07-18T07:00:00Z", "evidence": "provider create receipt"},
            {"id": "EV-2", "type": "completed", "timestamp": "2026-07-18T08:00:00Z", "evidence": "provider completion receipt"},
        ],
        "gates": [
            {"name": "document-lock", "status": "passed", "evidence": "hash record"},
            {"name": "legal-review", "status": "passed", "evidence": "legal approval"},
            {"name": "signer-order", "status": "passed", "evidence": "participant review"},
            {"name": "fields", "status": "passed", "evidence": "field preflight"},
            {"name": "consent", "status": "passed", "evidence": "provider consent record"},
            {"name": "provider-authority", "status": "passed", "evidence": "capability check"},
            {"name": "completion", "status": "passed", "evidence": "independent status read"},
        ],
        "unknowns": [],
    }


class SignatureWorkflowPacketTests(unittest.TestCase):
    def test_valid_completed_packet(self) -> None:
        self.assertEqual(MODULE.validate(packet()), [])

    def test_unknown_signer_field_is_rejected(self) -> None:
        data = packet()
        data["fields"][0]["signer_id"] = "S-9"
        self.assertIn("fields[0].signer_id must reference a registered signer", MODULE.validate(data))

    def test_remote_state_requires_authority_and_confirmation(self) -> None:
        data = packet()
        data["workflow"]["provider_capability_status"] = "available-unauthorized"
        data["execution"]["confirmation_id"] = None
        errors = MODULE.validate(data)
        self.assertIn("remote signature states require an available authorized provider", errors)
        self.assertIn("remote signature states require an explicit confirmation ID", errors)

    def test_completed_requires_verified_receipt(self) -> None:
        data = packet()
        data["execution"]["receipt_verified"] = False
        data["audit_events"] = data["audit_events"][:1]
        errors = MODULE.validate(data)
        self.assertIn("completed workflows require a verified provider receipt", errors)
        self.assertIn("completed workflows require a completion audit event", errors)


if __name__ == "__main__":
    unittest.main()
