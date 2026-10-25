from __future__ import annotations

import json
import unittest
from pathlib import Path


SCHEMA_ROOT = Path(__file__).resolve().parents[1] / "schemas"


class SchemaContractTests(unittest.TestCase):
    def test_schemas_are_json_schema_objects(self) -> None:
        schemas = sorted(SCHEMA_ROOT.glob("*.json"))
        self.assertGreaterEqual(len(schemas), 6)
        for path in schemas:
            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(payload["$schema"], "https://json-schema.org/draft/2020-12/schema")
            self.assertEqual(payload["type"], "object")
            self.assertFalse(payload["additionalProperties"])
            self.assertIn("schema_version", payload["required"])
            self.assertIn("schema_version", payload["properties"])

    def test_delivery_package_closeout_is_no_mutation(self) -> None:
        payload = json.loads((SCHEMA_ROOT / "delivery-package-v1.json").read_text(encoding="utf-8"))
        closeout = payload["properties"]["closeout"]["properties"]
        self.assertEqual(closeout["mutation_authority"]["const"], False)


if __name__ == "__main__":
    unittest.main()
