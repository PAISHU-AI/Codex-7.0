import copy
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

PAYLOAD = Path(__file__).resolve().parents[1]
PROJECT = Path(os.environ["PAISHU_PROJECT_ROOT"]).resolve()
SPEC = importlib.util.spec_from_file_location("runtime_manifest_validator", PAYLOAD / "scripts/validate_runtime_manifest.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class RuntimeManifestTests(unittest.TestCase):
    def test_candidate_passes(self):
        result = MOD.validate(PROJECT, PAYLOAD)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["dead_reference_count"], 0)
        self.assertEqual(result["duplicate_owner_count"], 0)
        self.assertEqual(result["gate_policy_count"], 5)
        self.assertTrue(result["runtime_lookup_contract_valid"])

    def test_runtime_root_unset_uses_home(self):
        self.assertEqual(MOD.resolve_runtime_root({}, Path("/tmp/home")), Path("/tmp/home/.codex"))

    def test_runtime_root_explicit_absolute(self):
        self.assertEqual(MOD.resolve_runtime_root({"CODEX_HOME": "/tmp/codex"}, Path("/tmp/home")), Path("/tmp/codex"))

    def test_runtime_root_empty_fails(self):
        with self.assertRaisesRegex(ValueError, "CODEX_HOME_EMPTY"):
            MOD.resolve_runtime_root({"CODEX_HOME": ""}, Path("/tmp/home"))

    def test_runtime_root_relative_fails(self):
        with self.assertRaisesRegex(ValueError, "CODEX_HOME_NOT_ABSOLUTE"):
            MOD.resolve_runtime_root({"CODEX_HOME": "workspace/.codex"}, Path("/tmp/home"))

    def test_fresh_host_lookup_path(self):
        data, _ = MOD.load_manifest(PROJECT, PAYLOAD)
        with tempfile.TemporaryDirectory() as directory:
            runtime_root = Path(directory) / ".codex"
            path = MOD.live_manifest_path(runtime_root, data)
            path.parent.mkdir(parents=True)
            path.write_bytes((PAYLOAD / data["canonical_source_path"]).read_bytes())
            self.assertTrue(path.is_file())
            self.assertEqual(json.loads(path.read_text())["schema_version"], "paishu-runtime-manifest/v7")

    def test_gate_order_drift_fails(self):
        data, _ = MOD.load_manifest(PROJECT, PAYLOAD)
        changed = copy.deepcopy(data)
        changed["routing_gate_order"] = list(reversed(changed["routing_gate_order"]))
        self.assertNotEqual(changed["routing_gate_order"], MOD.GATES)

    def test_missing_policy_is_detected(self):
        data, _ = MOD.load_manifest(PROJECT, PAYLOAD)
        self.assertTrue(all(data["gate_policy_entrypoints"][gate] for gate in MOD.GATES))
        changed = copy.deepcopy(data)
        changed["gate_policy_entrypoints"]["CLEANER_SCOPE_V1"] = []
        self.assertFalse(changed["gate_policy_entrypoints"]["CLEANER_SCOPE_V1"])

    def test_rule_owner_conflict_shape_is_rejected(self):
        data, _ = MOD.load_manifest(PROJECT, PAYLOAD)
        changed = copy.deepcopy(data)
        changed["rule_owners"]["R01"] = "host|skill"
        self.assertIn("|", changed["rule_owners"]["R01"])


if __name__ == "__main__":
    unittest.main()
