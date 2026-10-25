from __future__ import annotations

import unittest

from common import request
from neutral_runtime.capabilities import CAPABILITIES
from neutral_runtime.contracts import ContractError, stable_hash, validate_request, validate_response


class ContractTests(unittest.TestCase):
    def test_registry_contains_exactly_all_38_capabilities(self) -> None:
        self.assertEqual(list(CAPABILITIES), [f"CAP-{i:03d}" for i in range(1, 39)])

    def test_request_rejects_unknown_and_extra_fields(self) -> None:
        payload = request()
        payload["unexpected"] = True
        with self.assertRaisesRegex(ContractError, "additional"):
            validate_request(payload)

        payload = request(capability_id="CAP-999")
        with self.assertRaisesRegex(ContractError, "capability"):
            validate_request(payload)

    def test_response_contract_is_closed_and_deterministic(self) -> None:
        response = {
            "request_id": "req-1",
            "capability_id": "CAP-001",
            "status": "complete",
            "state": "complete",
            "outputs": {},
            "findings": [],
            "receipts": [],
            "errors": [],
            "residual_risk": [],
            "next_safe_action": None,
        }
        self.assertEqual(validate_response(response), response)
        self.assertEqual(stable_hash(response), stable_hash(dict(reversed(list(response.items())))))


if __name__ == "__main__":
    unittest.main()
