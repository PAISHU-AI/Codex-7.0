import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).with_name("live_to_portable_memory_promotion_executor.py")
spec = importlib.util.spec_from_file_location("promotion_executor", MODULE)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class PromotionExecutorTests(unittest.TestCase):
    def test_privacy_rejects_non_utf8_and_secret(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "item.md"; row = {"relative_path":"rollout_summaries/item.md","content_class":"redacted-rollout-summary"}
            p.write_bytes(b"\xff");
            with self.assertRaises(m.PromotionError): m.privacy_check(p, row)
            p.write_text("api_key=abcdefghijklmnopqrstuvwxyz012345", encoding="utf-8")
            with self.assertRaises(m.PromotionError): m.privacy_check(p, row)

    def test_preflight_rejects_non_ready_slice_before_any_copy(self):
        binding = json.loads(m.BINDING_PATH.read_text(encoding="utf-8")); queue = json.loads(m.QUEUE_PATH.read_text(encoding="utf-8"))
        queue["tasks"][binding["task_id"]]["status"] = "WAITING_APPROVAL"
        with self.assertRaises(m.PromotionError): m.preflight(binding, queue, Path(binding["source_root"]), Path(binding["target_root"]))

    def test_preflight_rejects_hash_drift_before_any_copy(self):
        binding = json.loads(m.BINDING_PATH.read_text(encoding="utf-8")); queue = json.loads(m.QUEUE_PATH.read_text(encoding="utf-8"))
        queue["tasks"][binding["task_id"]]["status"] = "READY"; queue["tasks"][binding["task_id"]]["approval"] = {}
        binding["targets"][0]["source_sha256"] = "0" * 64
        with self.assertRaises(m.PromotionError): m.preflight(binding, queue, Path(binding["source_root"]), Path(binding["target_root"]))

    def test_apply_preflight_requires_queue_claim(self):
        binding = json.loads(m.BINDING_PATH.read_text(encoding="utf-8")); queue = json.loads(m.QUEUE_PATH.read_text(encoding="utf-8"))
        queue["tasks"][binding["task_id"]]["status"] = "READY"; queue["tasks"][binding["task_id"]]["approval"] = {}
        with self.assertRaises(m.PromotionError): m.preflight(binding, queue, Path(binding["source_root"]), Path(binding["target_root"]), apply=True)

if __name__ == "__main__": unittest.main()
