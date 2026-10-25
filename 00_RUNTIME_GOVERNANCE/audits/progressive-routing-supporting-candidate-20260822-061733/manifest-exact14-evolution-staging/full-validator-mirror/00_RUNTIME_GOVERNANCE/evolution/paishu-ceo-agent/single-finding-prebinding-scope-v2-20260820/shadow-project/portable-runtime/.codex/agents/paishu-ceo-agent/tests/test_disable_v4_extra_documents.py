import argparse
import importlib.util
from pathlib import Path
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "disable_v4_extra_documents.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("disable_v4_extra_documents", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class DisableV4ExtraDocumentsTests(unittest.TestCase):
    def test_classify_splits_source_and_extras_by_external_id(self):
        module = load_module()
        rows = [
            {"external_id": "a.md", "enabled": True},
            {"external_id": "b.md", "enabled": True},
            {"external_id": "legacy.md", "enabled": True},
            {"external_id": "old.md", "enabled": False},
        ]

        state = module.classify(rows, {"a.md", "b.md"})

        self.assertEqual(2, len(state["source"]))
        self.assertEqual(2, len(state["extras"]))
        self.assertEqual(["legacy.md"], [row["external_id"] for row in state["enabled_extras"]])
        self.assertEqual(["old.md"], [row["external_id"] for row in state["disabled_extras"]])
        self.assertEqual([], state["missing"])

    def test_expected_state_rejects_enabled_extra_drift(self):
        module = load_module()
        state = {
            "source": [{"external_id": "a.md"}],
            "extras": [{"external_id": "legacy.md", "enabled": True}],
            "enabled_extras": [{"external_id": "legacy.md", "enabled": True}],
            "disabled_extras": [],
            "missing": [],
        }
        args = argparse.Namespace(
            expected_entry_count=1,
            expected_extra_count=1,
            expected_enabled_extra_count=0,
            expected_disabled_extra_count=1,
        )

        with self.assertRaises(module.DisableExtrasError):
            module.assert_expected_state(state, args)


if __name__ == "__main__":
    unittest.main()
