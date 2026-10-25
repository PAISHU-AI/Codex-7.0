from __future__ import annotations

import unittest

from common import FIXED_NOW, request, trusted_context
from neutral_runtime.adapters import DeterministicModelAdapter, InMemoryAuthorityAdapter, InMemoryIdentityAdapter
from neutral_runtime.engine import NeutralRuntime


class EndToEndTests(unittest.TestCase):
    def test_assess_plan_apply_verify_journey_is_idempotent(self) -> None:
        runtime = NeutralRuntime(
            now=lambda: FIXED_NOW,
            identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "material"}),
            authority_adapter=InMemoryAuthorityAdapter({"authority-local-1"}, set()),
            model_adapter=DeterministicModelAdapter(),
        )
        states = []
        for operation in ("assess", "plan", "apply", "verify"):
            payload = request(capability_id="CAP-019", operation=operation)
            payload["request_id"] = f"journey-{operation}"
            response = runtime.handle(payload, trusted_context=trusted_context(payload) if operation == "apply" else None)
            self.assertIn(response["status"], {"complete", "partial"})
            states.append(response["state"])
        self.assertEqual(states, ["assessed", "planned", "verifying", "complete"])

        payload = request(capability_id="CAP-019", operation="verify")
        payload["request_id"] = "journey-verify"
        first = runtime.handle(payload)
        second = runtime.handle(payload)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
