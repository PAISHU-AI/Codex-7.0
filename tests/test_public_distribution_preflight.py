"""Real fail-closed entrypoint checks; no production packages or licence grants."""
import ast
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
REAL_PROJECT = next((root for root in Path(__file__).resolve().parents if (root / "00_RUNTIME_GOVERNANCE/state/runtime-version.json").is_file()), PROJECT)
SCRIPTS = PROJECT / "scripts"
spec = importlib.util.spec_from_file_location("guard_under_test", SCRIPTS / "public_distribution_preflight.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class PublicDistributionClosureTests(unittest.TestCase):
    def test_personal_complete_closure_unproven(self):
        with self.assertRaisesRegex(guard.PublicDistributionBlocked, "rights_full_payload_distribution_unproven"):
            guard.require_distributable_payload(PROJECT, scope="personal")

    def test_colleague_complete_closure_unproven(self):
        with self.assertRaisesRegex(guard.PublicDistributionBlocked, "rights_full_payload_distribution_unproven"):
            guard.require_distributable_payload(PROJECT, scope="colleague")

    def test_internal_scope_never_becomes_public_permission(self):
        with self.assertRaisesRegex(guard.PublicDistributionBlocked, "rights_public_scope_invalid"):
            guard.require_distributable_payload(PROJECT, scope="current-internal-only")

    def assert_builder_rejects(self, script, args, values):
        with tempfile.TemporaryDirectory(prefix="paishu-public-guard-negative-") as tmp:
            output = Path(tmp) / "must-not-be-created"
            env = dict(os.environ)
            for key in ("PAISHU_RIGHTS_SELECTION", "PAISHU_RIGHTS_SELECTION_SHA256", "PAISHU_RIGHTS_SELECTION_SCOPE"):
                env.pop(key, None)
            env.update(values)
            env["PYTHONPATH"] = os.pathsep.join([str(SCRIPTS), str(REAL_PROJECT / "scripts")])
            run = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *args, "--output-root", str(output)],
                                 capture_output=True, env=env, timeout=20, check=False)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(b"rights_full_payload_distribution_unproven", run.stderr)
            self.assertFalse(output.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_real_personal_no_policy(self):
        self.assert_builder_rejects("build_asset_pack.py", ["--profile", "personal"], {})

    def test_real_asset_colleague_no_policy(self):
        self.assert_builder_rejects("build_asset_pack.py", ["--profile", "colleague"], {})

    def test_real_whitelabel_no_policy(self):
        self.assert_builder_rejects("build_whitelabel_colleague_packs.py", [], {})

    def test_real_personal_wrong_policy(self):
        self.assert_builder_rejects("build_asset_pack.py", ["--profile", "personal"],
                                   {"PAISHU_RIGHTS_SELECTION": "/nonexistent/forged-policy.json", "PAISHU_RIGHTS_SELECTION_SHA256": "0"*64})

    def test_real_whitelabel_wrong_policy(self):
        self.assert_builder_rejects("build_whitelabel_colleague_packs.py", [],
                                   {"PAISHU_RIGHTS_SELECTION": "/nonexistent/forged-policy.json", "PAISHU_RIGHTS_SELECTION_SHA256": "0"*64})

    def test_real_personal_internal_v3_scope(self):
        self.assert_builder_rejects("build_asset_pack.py", ["--profile", "personal"],
                                   {"PAISHU_RIGHTS_SELECTION_SCOPE": "current-internal-only"})

    def test_real_whitelabel_internal_v3_scope(self):
        self.assert_builder_rejects("build_whitelabel_colleague_packs.py", [],
                                   {"PAISHU_RIGHTS_SELECTION_SCOPE": "current-internal-only"})

    def test_gate_precedes_every_old_public_preflight(self):
        for name, function in [("build_asset_pack.py", "build"), ("build_whitelabel_colleague_packs.py", "main")]:
            tree = ast.parse((SCRIPTS / name).read_text())
            body = next(n.body for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == function)
            calls = [n.value.func.id for n in body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name)]
            self.assertLess(calls.index("require_distributable_payload"), calls.index("public_preflight"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
