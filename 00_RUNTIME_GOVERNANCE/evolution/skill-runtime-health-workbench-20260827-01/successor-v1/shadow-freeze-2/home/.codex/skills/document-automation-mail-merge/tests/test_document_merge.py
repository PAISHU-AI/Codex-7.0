from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


INSPECT = load("inspect_merge_inputs", ROOT / "scripts/inspect_merge_inputs.py")
VALIDATE = load("validate_merge_plan", ROOT / "scripts/validate_merge_plan.py")


def plan() -> dict:
    return {
        "schema_version": "document-merge-plan/v1",
        "status": "validated",
        "batch_id": "welcome-v1",
        "template": {"reference": "template.html", "sha256": "sha256:t", "format": "html"},
        "data_source": {"reference": "data.csv", "sha256": "sha256:d", "format": "csv"},
        "key_field": "customer_id",
        "record_count": 2,
        "available_fields": ["customer_id", "full_name", "email"],
        "placeholders": ["full_name"],
        "required_fields": ["customer_id", "full_name", "email"],
        "output_pattern": "{key}-welcome.html",
        "sample_ids": ["C1", "C2"],
        "duplicate_keys": [],
        "validation_errors": [],
        "outputs": [],
        "privacy": {"classification": "internal", "allowed_fields": ["customer_id", "full_name", "email"], "retention": "30 days"},
        "delivery": {"mode": "local-files", "authorized": False, "provider": "", "recipient_field": "", "idempotency_key": ""},
        "receipt_count": 0,
    }


class DocumentMergeTests(unittest.TestCase):
    def test_valid_plan(self) -> None:
        self.assertEqual(VALIDATE.validate(plan()), [])

    def test_unknown_placeholder_is_rejected(self) -> None:
        data = plan()
        data["placeholders"] = ["missing"]
        self.assertIn("placeholders must be a subset of available_fields", VALIDATE.validate(data))

    def test_remote_send_requires_authority(self) -> None:
        data = plan()
        data["status"] = "ready-to-send"
        data["outputs"] = [{"record_key": "C1"}, {"record_key": "C2"}]
        data["delivery"] = {"mode": "remote-email", "authorized": False, "provider": "mail", "recipient_field": "email", "idempotency_key": "batch-v1"}
        self.assertIn("ready-to-send status requires explicit delivery authorization", VALIDATE.validate(data))

    def test_inspector_finds_duplicate_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template = root / "template.html"
            data = root / "data.csv"
            template.write_text("Hello {{full_name}}", encoding="utf-8")
            data.write_text("customer_id,full_name,email\nC1,A,a@example.test\nC1,B,b@example.test\n", encoding="utf-8")
            result = INSPECT.inspect(template, data, "customer_id", ["full_name", "email"], "internal")
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["duplicate_keys"], ["C1"])


if __name__ == "__main__":
    unittest.main()

