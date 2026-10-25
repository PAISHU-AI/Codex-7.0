import importlib.util
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checks = load("financial_checks", ROOT / "scripts" / "financial_checks.py")
ledger = load("validate_evidence_ledger", ROOT / "scripts" / "validate_evidence_ledger.py")


class FinancialChecksTest(unittest.TestCase):
    def test_exact_number_avoids_binary_float_input(self):
        self.assertEqual(checks.number("0.1") + checks.number("0.2"), Decimal("0.3"))

    def test_pct_difference(self):
        self.assertEqual(checks.pct_difference(Decimal("100"), Decimal("101")), Decimal("1.00"))


class LedgerTest(unittest.TestCase):
    def payload(self):
        return {
            "schema": "paishu-investment-evidence-ledger/v1",
            "company": "Example Corp",
            "security": "EXMPL",
            "cutoff_date": "2026-08-26",
            "source_sufficiency": "A",
            "metrics": [{
                "id": "M-1", "label": "Revenue", "material": True,
                "period": "FY2025", "currency": "USD", "unit": "million", "accounting_basis": "GAAP",
                "primary": {"source_id": "S-1", "source_class": "filing", "value": "100", "retrieved_at": "2026-08-26"},
                "secondary": {"source_id": "S-2", "source_class": "independent", "value": "100.5", "retrieved_at": "2026-08-26"}
            }]
        }

    def test_passes_two_source_metric(self):
        self.assertEqual(ledger.validate(self.payload())["verdict"], "pass")

    def test_blocks_large_difference(self):
        data = self.payload()
        data["metrics"][0]["secondary"]["value"] = "110"
        self.assertEqual(ledger.validate(data)["verdict"], "block")

    def test_blocks_same_source(self):
        data = self.payload()
        data["metrics"][0]["secondary"]["source_id"] = "S-1"
        self.assertEqual(ledger.validate(data)["verdict"], "block")


if __name__ == "__main__":
    unittest.main()
