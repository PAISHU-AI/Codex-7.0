from __future__ import annotations

import unittest

from common import FIXED_NOW, request
from neutral_runtime.adapters import InMemoryIdentityAdapter
from neutral_runtime.audit import AuditJournal, RecoveryCoordinator
from neutral_runtime.engine import NeutralRuntime


class LoadAndRecoveryTests(unittest.TestCase):
    def test_local_runtime_handles_bounded_repeated_requests(self) -> None:
        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
        )
        for index in range(500):
            payload = request(capability_id="CAP-035", operation="assess")
            payload["request_id"] = f"load-{index}"
            response = runtime.handle(payload)
            self.assertEqual(response["status"], "complete")
        self.assertEqual(len(runtime.audit.events), 500)

    def test_audit_receipt_omits_raw_secret(self) -> None:
        journal = AuditJournal(now=lambda: FIXED_NOW)
        event = journal.record(
            request_id="req-1",
            tenant_id="tenant-a",
            principal_ref="subject-a",
            capability_id="CAP-028",
            operation="verify",
            decision="allow",
            target={"token": "raw-secret"},
            result={"status": "complete"},
        )
        self.assertNotIn("raw-secret", str(event))
        self.assertIn("target_hashes", event)

    def test_recovery_rejects_scope_or_precondition_drift(self) -> None:
        coordinator = RecoveryCoordinator()
        receipt = {
            "request_id": "req-1",
            "scope": "workspace/item-1",
            "precondition_hash": "sha256:pre-v1",
            "result_hash": "sha256:result-v1",
        }
        self.assertEqual(
            coordinator.check(receipt, "workspace/item-1", "sha256:pre-v1"),
            "ready",
        )
        self.assertEqual(coordinator.check(receipt, "workspace/other", "sha256:pre-v1"), "blocked")
        self.assertEqual(coordinator.check(receipt, "workspace/item-1", "sha256:changed"), "blocked")


if __name__ == "__main__":
    unittest.main()
