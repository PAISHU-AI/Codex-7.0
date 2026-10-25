from __future__ import annotations

import unittest

from common import FIXED_NOW, request
from neutral_runtime.adapters import DeterministicModelAdapter, InMemoryIdentityAdapter
from neutral_runtime.capabilities import CAPABILITIES, black_box_vectors
from neutral_runtime.engine import NeutralRuntime


class CapabilityMatrixTests(unittest.TestCase):
    def test_two_black_box_vectors_exist_for_each_capability(self) -> None:
        vectors = black_box_vectors()
        self.assertEqual(len(vectors), 76)
        counts = {capability_id: 0 for capability_id in CAPABILITIES}
        for vector in vectors:
            counts[vector["capability_id"]] += 1
        self.assertEqual(set(counts.values()), {2})

    def test_all_black_box_vectors_match_expected_status(self) -> None:
        for vector in black_box_vectors():
            capability_id = vector["capability_id"]
            with self.subTest(vector_id=vector["vector_id"]):
                runtime = NeutralRuntime(
                    now=lambda: FIXED_NOW,
                    identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "matrix-only"}),
                    model_adapter=DeterministicModelAdapter() if capability_id == "CAP-022" else None,
                )
                operation = "verify" if capability_id == "CAP-022" else "assess"
                input_data = {"question": "bounded help", "locale": "en", "classifications": {"question": "internal"}} if capability_id == "CAP-022" else {}
                payload = request(capability_id=capability_id, operation=operation, input_data=input_data)
                payload["request_id"] = vector["vector_id"].lower()
                if vector["kind"] == "scope_denied":
                    payload["scope"] = "workspace/not-entitled"
                response = runtime.handle(payload)
                self.assertEqual(response["status"], vector["expected_status"])


if __name__ == "__main__":
    unittest.main()
