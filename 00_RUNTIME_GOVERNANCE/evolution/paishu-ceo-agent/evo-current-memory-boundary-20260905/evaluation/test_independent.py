"""Root-owned held-out cases. All writes stay in TemporaryDirectory fixtures."""
from pathlib import Path
import copy
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path.cwd()
WAVE = Path(__file__).resolve().parent.parent
ENGINE_PATH = WAVE / "memory-settlement-evolution/candidate/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
PROFILE_PATH = WAVE / "current-profile-wave/candidate/scripts/current_package_contract.py"
BUILDER_PATH = WAVE / "current-profile-wave/candidate/scripts/build_current_package.py"


def load(name, source):
    spec = importlib.util.spec_from_file_location(name, source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def sha(data):
    return hashlib.sha256(data).hexdigest()


profile = load("current_package_contract", PROFILE_PATH)
builder = load("root_heldout_builder", BUILDER_PATH)
engine = load("root_heldout_engine", ENGINE_PATH)


class HeldOut(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="paishu-root-heldout-")
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name).resolve()
        self.portable = self.project / "portable-runtime/.codex/memories"
        self.live = self.project / "simulated-host/memories"
        self.note_rel = "extensions/ad_hoc/notes/nested/20260905-review.md"
        for base in (self.portable, self.live):
            self.put(base / self.note_rel, b"independent governed note\n", 0o600)
            self.put(base / "extensions/manual/stable.json", b'{"stable":true}\n')
        self.private = "SHENLAN 独立验收保密夹具 8f1c\n".encode()
        self.put(self.portable / "MEMORY.md", self.private)
        self.put(self.live / "MEMORY.md", b"observed host aggregate 41ba\n")
        self.put(self.portable / "rollout_summaries/fixture-a.md", b"protected historical fixture alpha\n")
        self.put(self.live / "rollout_summaries/fixture-b.md", b"protected historical fixture beta\n")
        self.addCleanup(patch.stopall)
        patch.dict(os.environ, {"CODEX_HOME": str(self.live.parent)}).start()
        contract_bytes = PROFILE_PATH.read_bytes()
        self.assertEqual(engine.CURRENT_PROFILE_CONTRACT_SHA256, sha(contract_bytes), "candidate integration is not frozen")
        self.put(self.project / "scripts/current_package_contract.py", contract_bytes)
        self.runtime_bytes = b'{"counts":{"portable_codex_skills":337,"portable_custom_agents":17,"portable_agent_skills":11}}'
        self.put(self.project / profile.CURRENT_RUNTIME_MANIFEST, self.runtime_bytes)
        note = profile.render_condensed_runtime_memory(json.loads(self.runtime_bytes)).encode()
        source_manifest = {"schema_version": "paishu/current-package-source-v1", "profile": "current", "mutation_authority": False,
                           "rows": [{"path": "CURRENT_PACKAGE_RUNTIME.md", "type": "file", "mode": 420, "size": len(note), "sha256": sha(note)}]}
        self.put(self.project / "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json", json.dumps(source_manifest).encode())
        self.queue = {"project_root": str(self.project)}
        self.snapshot = engine.current_profile_memory_snapshot(self.queue)
        self.value = {"schema_version": engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,
                      "agent_runtime_mutation": False, "observed_changes": False, "actor_attribution": "unknown",
                      "before": copy.deepcopy(self.snapshot), "after": copy.deepcopy(self.snapshot),
                      "settlement_status": "current_profile_ready", "successor_required": False,
                      "durable_memory_union_authorized": False,
                      "audit_evidence_refs": ["root-fixture-before", "root-fixture-after"],
                      "profile_binding": engine.current_memory_profile_binding(self.project)}
        self.delivery = self.project / profile.CURRENT_DELIVERY_DIR

    @staticmethod
    def put(path, data, mode=0o644):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        path.chmod(mode)

    def archive(self, extras=()):
        self.delivery.mkdir(parents=True, exist_ok=True)
        target = self.delivery / f"{profile.PACKAGE_NAME}.zip"
        note = profile.render_condensed_runtime_memory(json.loads(self.runtime_bytes)).encode()
        with zipfile.ZipFile(target, "w") as bundle:
            prefix = profile.PACKAGE_NAME + "/"
            bundle.writestr(prefix + profile.CONDENSED_MEMORY_RELATIVE_PATH, note)
            bundle.writestr(prefix + profile.CURRENT_RUNTIME_MANIFEST, self.runtime_bytes)
            for path, data in extras:
                bundle.writestr(prefix + path, data)
        return target

    def test_H01_genuine_divergence_retained(self):
        engine.validate_fresh_memory_settlement(self.value, "SUCCEEDED")
        engine.validate_current_profile_live_binding(self.queue, self.value)
        self.assertFalse(self.value["after"]["raw_memory_parity"])
        self.assertGreaterEqual(self.value["after"]["raw_difference_count"], 3)
        self.assertEqual(self.value["actor_attribution"], "unknown")
        self.assertEqual((self.portable / "MEMORY.md").read_bytes(), self.private)

    def test_H02_old_garbage_does_not_block_eligibility(self):
        target = self.delivery / f"{profile.PACKAGE_NAME}.zip"
        self.put(target, b"not a zip; replaceable old private fixture")
        original = target.read_bytes()
        engine.validate_current_profile_live_binding(self.queue, self.value)
        self.assertEqual(target.read_bytes(), original)

    def test_H03_same_count_rehashed_lie_rejected(self):
        value = copy.deepcopy(self.value)
        for phase in ("before", "after"):
            lines = value[phase]["raw_diff"]
            self.assertGreaterEqual(len(lines), 3)
            lines[-1] = lines[0]
            value[phase]["raw_diff_sha256"] = engine.sha256_bytes(engine.canonical_json(lines))
        with self.assertRaises(engine.QueueError):
            engine.validate_fresh_memory_settlement(value, "SUCCEEDED")

    def test_H04_renamed_transformed_private_payload_rejected(self):
        extra = profile.scrub_package_brand_bytes(self.private)
        self.assertNotEqual(extra, self.private)
        archive = self.archive([("reference/innocent-name.log", extra)])
        with self.assertRaises(ValueError):
            profile.validate_current_archive(archive, forbidden_payload_hashes=profile.current_private_payload_hashes(self.project), expected_runtime_manifest=self.runtime_bytes)

    def test_H05_permission_only_governed_drift_rejected(self):
        (self.live / self.note_rel).chmod(0o640)
        with self.assertRaises(engine.QueueError):
            engine.validate_current_profile_live_binding(self.queue, self.value)

    def test_H06_near_prefix_is_not_protected(self):
        self.put(self.live / "rollout_summaries_extra/fragment.md", b"unclassified input")
        changed = engine.current_profile_memory_snapshot(self.queue)
        value = dict(self.value, after=changed, observed_changes=True)
        with self.assertRaises(engine.QueueError):
            engine.validate_fresh_memory_settlement(value, "SUCCEEDED")

    def test_H07_stale_prestate_preserves_all_six(self):
        names = profile.DELIVERY_SURFACE_EXPECTED_FILES[profile.CURRENT_DELIVERY_DIR]
        original = {}
        for number, name in enumerate(names):
            original[name] = f"old authorized fixture {number}\n".encode()
            self.put(self.delivery / name, original[name])
        approved = {str(self.delivery / name): sha(data) for name, data in original.items()}
        approved[str(self.delivery / names[-1])] = "0" * 64
        with self.assertRaises(ValueError):
            builder.require_expected_prestate(self.delivery, approved)
        self.assertEqual({name: (self.delivery / name).read_bytes() for name in names}, original)

    def test_H08_unicode_archive_alias_rejected(self):
        archive = self.archive([("assets/e\u0301.txt", b"first"), ("assets/é.txt", b"second")])
        with self.assertRaises(ValueError):
            profile.validate_current_archive(archive, forbidden_payload_hashes=frozenset(), expected_runtime_manifest=self.runtime_bytes)


if __name__ == "__main__":
    before = {str(path): sha(path.read_bytes()) for path in (ENGINE_PATH, PROFILE_PATH, BUILDER_PATH)}
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(HeldOut))
    after = {str(path): sha(path.read_bytes()) for path in (ENGINE_PATH, PROFILE_PATH, BUILDER_PATH)}
    report = {"schema": "paishu-root-heldout-result-v1", "tests": result.testsRun,
              "failures": len(result.failures), "errors": len(result.errors),
              "success": result.wasSuccessful() and before == after,
              "candidate_hashes": after, "candidate_bytes_unchanged_during_test": before == after,
              "production_writes": False, "host_memory_writes": False}
    Path(__file__).with_name("RESULT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    raise SystemExit(not report["success"])
