from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ContractTests(unittest.TestCase):
    def test_schemas_are_strict_and_authorities_are_false(self) -> None:
        schemas = [json.loads(path.read_text(encoding="utf-8")) for path in sorted((ROOT / "schemas").glob("*.json"))]
        self.assertEqual(len(schemas), 4)
        for schema in schemas:
            self.assertFalse(schema["additionalProperties"])
        text = "\n".join(json.dumps(schema, sort_keys=True) for schema in schemas)
        for authority in (
            "mutation_authority", "skill_dispatch_authority",
            "portable_promotion_authority", "live_sync_authority",
            "current_rebuild_authority", "background_authority",
        ):
            self.assertIn(authority, text)
        self.assertNotIn('"const": true', text)

    def test_contract_names_owner_and_exact_skill_path(self) -> None:
        text = (ROOT / "contracts/skill-health-coordination-contract.md").read_text(encoding="utf-8")
        self.assertIn("paishu-cqo-agent", text)
        self.assertIn("skill-runtime-health-workbench", text)
        self.assertIn("at most five", text)
        self.assertIn("Missing", text)


if __name__ == "__main__":
    unittest.main()
