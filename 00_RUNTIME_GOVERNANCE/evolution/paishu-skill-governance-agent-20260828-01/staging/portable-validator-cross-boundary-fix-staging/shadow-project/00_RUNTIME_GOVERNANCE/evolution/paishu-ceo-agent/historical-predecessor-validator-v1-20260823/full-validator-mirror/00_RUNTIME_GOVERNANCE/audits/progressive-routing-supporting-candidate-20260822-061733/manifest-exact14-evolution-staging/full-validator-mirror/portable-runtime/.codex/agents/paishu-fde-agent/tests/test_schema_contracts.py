from __future__ import annotations

import json
import unittest
from pathlib import Path


SCHEMA_ROOT = Path(__file__).resolve().parents[1] / "schemas"


class SchemaContractTests(unittest.TestCase):
    def test_schemas_are_closed_draft_2020_objects(self) -> None:
        schemas = sorted(SCHEMA_ROOT.glob("*.json"))
        self.assertEqual(len(schemas), 4)
        for path in schemas:
            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(
                payload["$schema"],
                "https://json-schema.org/draft/2020-12/schema",
            )
            self.assertEqual(payload["type"], "object")
            self.assertFalse(payload["additionalProperties"])
            self.assertIn("schema_version", payload["required"])
            self.assertIn("schema_version", payload["properties"])

    def test_productization_packet_never_grants_promotion_or_secrets(self) -> None:
        payload = json.loads(
            (SCHEMA_ROOT / "productization-candidate-v1.json").read_text(
                encoding="utf-8"
            )
        )
        properties = payload["properties"]
        self.assertFalse(properties["promotion_authority"]["const"])
        self.assertFalse(properties["contains_customer_secrets"]["const"])
        self.assertEqual(properties["product_owner"]["const"], "paishu-cto-agent")
        self.assertGreaterEqual(len(payload["allOf"]), 2)

    def test_closeout_receipt_has_no_runtime_or_skill_authority(self) -> None:
        payload = json.loads(
            (SCHEMA_ROOT / "delivery-closeout-v1.json").read_text(encoding="utf-8")
        )
        authorities = payload["properties"]["authorities"]["properties"]
        for name in (
            "mutation_authority",
            "skill_dispatch_authority",
            "product_promotion_authority",
            "live_sync_authority",
            "current_rebuild_authority",
        ):
            self.assertFalse(authorities[name]["const"])

    def test_delivery_ledger_separates_ack_from_apply(self) -> None:
        payload = json.loads(
            (SCHEMA_ROOT / "delivery-ledger-v1.json").read_text(encoding="utf-8")
        )
        side_effect = payload["properties"]["side_effects"]["items"]["properties"]
        statuses = side_effect["execution_status"]["enum"]
        self.assertIn("acknowledged", statuses)
        self.assertIn("applied", statuses)
        self.assertIn("unknown", statuses)


if __name__ == "__main__":
    unittest.main()
