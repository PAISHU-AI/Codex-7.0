from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/audit_skill_lifecycle.py"
SPEC = importlib.util.spec_from_file_location("audit_skill_lifecycle", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AuditSkillLifecycleTests(unittest.TestCase):
    def scan(self, text: str) -> list[dict]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "SKILL.md"
            skill.write_text(text, encoding="utf-8")
            return MODULE.scan_skill(root, skill, MODULE.WARNING_RULES, "warning")

    def test_sell_point_contract_field_is_not_a_redistribution_claim(self) -> None:
        findings = self.scan("Keep hook, sell-point, and reason-cta in order.")
        self.assertNotIn("redistribution-claim", {item["rule"] for item in findings})

    def test_explicit_sell_permission_is_a_redistribution_claim(self) -> None:
        findings = self.scan("You may sell this package without review.")
        self.assertIn("redistribution-claim", {item["rule"] for item in findings})

    def test_explicit_redistribution_permission_is_detected(self) -> None:
        findings = self.scan("Public release and redistribute are permitted.")
        self.assertIn("redistribution-claim", {item["rule"] for item in findings})


if __name__ == "__main__":
    unittest.main()
