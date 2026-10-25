import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).parents[1] / "scripts" / "live_to_portable_memory_promotion.py"
spec = importlib.util.spec_from_file_location("promotion", MODULE); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class PromotionTests(unittest.TestCase):
    def fixture(self, target_count=4):
        temp = tempfile.TemporaryDirectory(); root = Path(temp.name); live, portable = root / "live", root / "portable"; live.mkdir(); portable.mkdir()
        rows = []
        for index in range(target_count):
            relative = f"rollout_summaries/item-{index}.md"; source = live / relative; source.parent.mkdir(exist_ok=True); source.write_text(f"redacted durable note {index}", encoding="utf-8")
            rows.append({"relative_path": relative, "content_class": "redacted-rollout-summary", "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest()})
            (portable / "rollout_summaries").mkdir(exist_ok=True)
        live_root, portable_root = live.resolve(), portable.resolve()
        targets = [str(portable_root / row["relative_path"]) for row in rows]
        manifest = {"schema_version": m.SCHEMA, "queue_id":"q", "catalog_sha256":"c", "plan_digest":"p", "target_bindings_digest":"t", "phase_slice_bindings_digest":"s", "task_id":"task", "slice_id":"slice", "source_root":str(live_root), "target_root":str(portable_root), "targets":rows}
        queue = {"queue_id":"q", "catalog_sha256":"c", "plan_digest":"p", "target_bindings_digest":"t", "phase_slice_bindings_digest":"s", "tasks":{"task":{"status":"READY", "approval":{}}}, "phase_slice_bindings":[{"slice_id":"slice", "phase":"A3", "current_pre_hashes":{target:"missing" for target in targets}, "target_realpaths":targets}]}
        return temp, live, portable, manifest, queue

    def test_exact_three_preflight_and_atomic_copy(self):
        temp, live, portable, manifest, queue = self.fixture(3)
        with temp:
            entries = m.preflight(manifest, queue, apply=False); self.assertEqual(3, len(entries))
            queue["tasks"]["task"].update(status="RUNNING", lease={})
            promoted = m.atomic_copy(m.preflight(manifest, queue, apply=True)); self.assertEqual(3, len(promoted))
            self.assertTrue(all((portable / row["relative_path"]).is_file() for row in manifest["targets"]))

    def test_exact_four_preflight_and_atomic_copy(self):
        temp, live, portable, manifest, queue = self.fixture(4)
        with temp:
            entries = m.preflight(manifest, queue, apply=False); self.assertEqual(4, len(entries))
            queue["tasks"]["task"].update(status="RUNNING", lease={})
            promoted = m.atomic_copy(m.preflight(manifest, queue, apply=True)); self.assertEqual(4, len(promoted))
            self.assertTrue(all((portable / row["relative_path"]).is_file() for row in manifest["targets"]))

    def test_rejects_overwrite_and_hash_drift(self):
        temp, live, portable, manifest, queue = self.fixture()
        with temp:
            (portable / manifest["targets"][0]["relative_path"]).write_text("existing", encoding="utf-8")
            with self.assertRaises(m.PromotionError): m.preflight(manifest, queue, apply=False)
            (portable / manifest["targets"][0]["relative_path"]).unlink()
            (live / manifest["targets"][0]["relative_path"]).write_text("drift", encoding="utf-8")
            with self.assertRaises(m.PromotionError): m.preflight(manifest, queue, apply=False)

    def test_rejects_duplicate_omitted_or_extra_target_sets(self):
        temp, live, portable, manifest, queue = self.fixture()
        with temp:
            duplicate = manifest["targets"][0].copy()
            manifest["targets"].append(duplicate)
            with self.assertRaisesRegex(m.PromotionError, "pre-hash"):
                m.preflight(manifest, queue, apply=False)
            manifest["targets"].pop()
            manifest["targets"] = manifest["targets"][:3]
            with self.assertRaisesRegex(m.PromotionError, "exactly match"):
                m.preflight(manifest, queue, apply=False)
            manifest["targets"] = manifest["targets"] + [
                {"relative_path": "rollout_summaries/item-3.md", "content_class": "redacted-rollout-summary", "source_sha256": hashlib.sha256((live / "rollout_summaries/item-3.md").read_bytes()).hexdigest()}
            ]
            extra_target = str(portable.resolve() / "rollout_summaries/extra.md")
            queue["phase_slice_bindings"][0]["target_realpaths"].append(extra_target)
            queue["phase_slice_bindings"][0]["current_pre_hashes"][extra_target] = "missing"
            with self.assertRaisesRegex(m.PromotionError, "exactly match"):
                m.preflight(manifest, queue, apply=False)

    def test_privacy_rejects_secret_and_non_utf8(self):
        temp, live, portable, manifest, queue = self.fixture()
        with temp:
            source = live / manifest["targets"][0]["relative_path"]
            source.write_text("api_key=abcdefghijklmnopqrstuvwxyz012345", encoding="utf-8")
            with self.assertRaises(m.PromotionError): m.preflight(manifest, queue, apply=False)
            source.write_bytes(b"\xff")
            with self.assertRaises(m.PromotionError): m.preflight(manifest, queue, apply=False)

    def test_manifest_bound_single_missing_parent_is_created_once_with_0755(self):
        temp, live, portable, manifest, queue = self.fixture()
        with temp:
            parent = portable / "rollout_summaries"
            parent.rmdir()
            manifest["target_parent_directory"] = "rollout_summaries"
            entries = m.preflight(manifest, queue, apply=False)
            queue["tasks"]["task"].update(status="RUNNING", lease={})
            promoted = m.atomic_copy(m.preflight(manifest, queue, apply=True), target_parent_directory=m.planned_target_parent(manifest, portable.resolve(), [target for _, target, _ in entries]))
            self.assertEqual(4, len(promoted))
            self.assertEqual(0o755, parent.stat().st_mode & 0o777)
            self.assertTrue(all((portable / row["relative_path"]).is_file() for row in manifest["targets"]))

    def test_rejects_unlisted_recursive_or_unsafe_parent_creation(self):
        temp, live, portable, manifest, queue = self.fixture()
        with temp:
            parent = portable / "rollout_summaries"
            parent.rmdir()
            with self.assertRaisesRegex(m.PromotionError, "target parent"):
                m.preflight(manifest, queue, apply=False)
            manifest["target_parent_directory"] = "nested/rollout_summaries"
            with self.assertRaisesRegex(m.PromotionError, "parent"):
                m.preflight(manifest, queue, apply=False)
            queue["phase_slice_bindings"][0]["phase"] = "A4"
            manifest["target_parent_directory"] = "rollout_summaries"
            with self.assertRaisesRegex(m.PromotionError, "A3 slice"):
                m.preflight(manifest, queue, apply=False)
            queue["phase_slice_bindings"][0]["phase"] = "A3"
            manifest["target_parent_directory"] = "rollout_summaries"
            outside = portable / "outside"
            outside.mkdir()
            parent.symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(m.PromotionError, "parent"):
                m.preflight(manifest, queue, apply=False)

    def test_rejects_existing_parent_policy_and_existing_target(self):
        temp, live, portable, manifest, queue = self.fixture()
        with temp:
            manifest["target_parent_directory"] = "rollout_summaries"
            with self.assertRaisesRegex(m.PromotionError, "remain missing"):
                m.preflight(manifest, queue, apply=False)
            manifest.pop("target_parent_directory")
            (portable / manifest["targets"][0]["relative_path"]).write_text("existing", encoding="utf-8")
            with self.assertRaisesRegex(m.PromotionError, "target must remain absent"):
                m.preflight(manifest, queue, apply=False)

if __name__ == "__main__": unittest.main()
