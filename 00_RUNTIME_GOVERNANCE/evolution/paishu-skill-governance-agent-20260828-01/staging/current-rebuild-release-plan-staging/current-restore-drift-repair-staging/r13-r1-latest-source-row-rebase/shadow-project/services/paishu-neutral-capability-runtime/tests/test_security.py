from __future__ import annotations

import unittest

from common import FIXED_NOW, principal, request
from neutral_runtime.adapters import InMemoryIdentityAdapter
from neutral_runtime.security import AuthorizationEngine, EgressGate, IdentityError, IdentityVerifier


class SecurityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.identity = IdentityVerifier(
            InMemoryIdentityAdapter({"local-trust-anchor": "local-anchor-material"})
        )

    def test_client_tenant_claim_is_not_trusted(self) -> None:
        payload = principal(tenant="tenant-a")
        with self.assertRaisesRegex(IdentityError, "tenant"):
            self.identity.verify(payload, request_tenant="tenant-b", now=FIXED_NOW)

    def test_expired_or_unknown_issuer_is_rejected(self) -> None:
        payload = principal()
        payload["expires_at"] = FIXED_NOW - 1
        with self.assertRaisesRegex(IdentityError, "expired"):
            self.identity.verify(payload, request_tenant="tenant-a", now=FIXED_NOW)

        payload = principal()
        payload["issuer_ref"] = "unknown"
        with self.assertRaisesRegex(IdentityError, "issuer"):
            self.identity.verify(payload, request_tenant="tenant-a", now=FIXED_NOW)

    def test_authorization_is_scope_bound_and_default_deny(self) -> None:
        verified = self.identity.verify(principal(), request_tenant="tenant-a", now=FIXED_NOW)
        engine = AuthorizationEngine()
        self.assertEqual(engine.decide(verified, request()), "allow")
        self.assertEqual(engine.decide(verified, request(scope="workspace/other")), "deny")

    def test_mutation_requires_platform_permission_and_precondition(self) -> None:
        verified = self.identity.verify(principal(), request_tenant="tenant-a", now=FIXED_NOW)
        payload = request(operation="apply")
        self.assertEqual(AuthorizationEngine().decide(verified, payload), "waiting_approval")
        payload["authorization"]["precondition_hash"] = ""
        self.assertEqual(AuthorizationEngine().decide(verified, payload), "waiting_approval")
        payload["authorization"]["precondition_hash"] = "sha256:pre-v1"
        self.assertEqual(AuthorizationEngine().decide(verified, payload, {"verified": True}), "allow")

    def test_egress_gate_redacts_personal_and_blocks_secret(self) -> None:
        gate = EgressGate()
        redacted = gate.process(
            {"email": "person@example.test", "note": "public text"},
            {"email": "personal", "note": "public"},
        )
        self.assertEqual(redacted.action, "redact")
        self.assertNotIn("person@example.test", str(redacted.payload))
        self.assertNotIn("person@example.test", str(redacted.receipt))

        blocked = gate.process({"token": "top-secret"}, {"token": "secret"})
        self.assertEqual(blocked.action, "block")
        self.assertEqual(blocked.payload, {})

        unknown = gate.process({"field": "value"}, {"field": "unclassified"})
        self.assertEqual(unknown.action, "block")


if __name__ == "__main__":
    unittest.main()
