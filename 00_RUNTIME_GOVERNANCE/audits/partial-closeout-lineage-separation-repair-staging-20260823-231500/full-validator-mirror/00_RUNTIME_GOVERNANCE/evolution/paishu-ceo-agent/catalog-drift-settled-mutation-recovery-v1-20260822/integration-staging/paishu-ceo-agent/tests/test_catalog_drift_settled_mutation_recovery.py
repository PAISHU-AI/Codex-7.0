from __future__ import annotations

import copy
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


AGENT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("task_queue", AGENT / "scripts/task_queue.py")
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = QUEUE
SPEC.loader.exec_module(QUEUE)


def result(task_id, *, verification=None):
    value = {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": "settled fixture",
        "evidence_refs": [],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": True,
    }
    if verification is not None:
        value["verification_evidence"] = verification
    return value


class CatalogDriftSettledMutationRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.manifest = "REMEDIATE-REFRESH-MANIFESTS"
        self.slice = "REMEDIATE-SLICE-0123456789abcdef"
        targets = [str((root / relative).resolve()) for relative in QUEUE.CURRENT_PACKAGE_TARGETS]
        verification = [
            f"{label}:{'a' * 64}" for label in sorted({
                "zip-sha256", "zip-sidecar-sha256", "installer-sha256",
                "installer-sidecar-sha256", "prompt-sha256", "prompt-sidecar-sha256",
            })
        ]
        self.queue = {
            "project_root": str(root),
            "tasks": {
                self.manifest: {
                    "status": "SUCCEEDED", "lease": None,
                    "definition": {
                        "id": self.manifest, "kind": "command",
                        "handler": "generate-runtime-governance-manifests",
                    },
                    "result": result(self.manifest),
                },
                self.slice: {
                    "status": "SUCCEEDED", "lease": None,
                    "definition": {
                        "id": self.slice, "kind": "finding-remediation-slice",
                        "action_class": "A4",
                        "phase_slice_binding": {
                            "phase": "A4", "user_action_class": "A2",
                            "parent_finding_id": "G15-CURRENT-PACKAGE-FRESHNESS",
                            "target_realpaths": targets,
                        },
                    },
                    "result": result(self.slice, verification=verification),
                },
            },
        }

    def tearDown(self):
        self.temp.cleanup()

    def reject(self, mutate):
        queue = copy.deepcopy(self.queue)
        mutate(queue)
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.catalog_drift_receipt_hashes(queue)

    def test_exact_settled_receipts_are_accepted(self):
        rows = QUEUE.catalog_drift_receipt_hashes(self.queue)
        self.assertEqual({row["task_id"] for row in rows}, {self.manifest, self.slice})

    def test_wrong_target_rejected(self):
        self.reject(lambda q: q["tasks"][self.slice]["definition"]["phase_slice_binding"]["target_realpaths"].__setitem__(0, "/tmp/wrong"))

    def test_extra_target_rejected(self):
        self.reject(lambda q: q["tasks"][self.slice]["definition"]["phase_slice_binding"]["target_realpaths"].append("/tmp/extra"))

    def test_other_finding_rejected(self):
        self.reject(lambda q: q["tasks"][self.slice]["definition"]["phase_slice_binding"].__setitem__("parent_finding_id", "G14-OTHER"))

    def test_other_phase_rejected(self):
        self.reject(lambda q: q["tasks"][self.slice]["definition"]["phase_slice_binding"].__setitem__("phase", "A3"))

    def test_failed_manual_running_and_active_lease_rejected(self):
        for field, value in (("outcome", "FAILED"), ("outcome", "MANUAL_CHECK")):
            self.reject(lambda q, f=field, v=value: q["tasks"][self.slice]["result"].__setitem__(f, v))
        self.reject(lambda q: q["tasks"][self.slice].__setitem__("status", "RUNNING"))
        self.reject(lambda q: q["tasks"][self.slice].__setitem__("lease", {"token": "active"}))

    def test_missing_verification_rejected(self):
        self.reject(lambda q: q["tasks"][self.slice]["result"].pop("verification_evidence"))

    def test_unknown_mutation_rejected(self):
        queue = copy.deepcopy(self.queue)
        queue["tasks"]["UNKNOWN"] = {
            "status": "SUCCEEDED", "lease": None,
            "definition": {"id": "UNKNOWN", "kind": "command", "handler": "unknown"},
            "result": result("UNKNOWN"),
        }
        with self.assertRaises(QUEUE.QueueError):
            QUEUE.catalog_drift_receipt_hashes(queue)

    def test_target_drift_duplicate_handler_action_and_digest_rejected(self):
        self.reject(lambda q: q.__setitem__("project_root", str(Path(q["project_root"]) / "drift")))
        self.reject(lambda q: q["tasks"][self.slice]["definition"]["phase_slice_binding"]["target_realpaths"].__setitem__(-1, q["tasks"][self.slice]["definition"]["phase_slice_binding"]["target_realpaths"][0]))
        self.reject(lambda q: q["tasks"][self.manifest]["definition"].__setitem__("handler", "wrong"))
        self.reject(lambda q: q["tasks"][self.slice]["definition"].__setitem__("action_class", "A3"))
        self.reject(lambda q: q["tasks"][self.slice]["result"]["verification_evidence"].__setitem__(0, "zip-sha256:bad"))


if __name__ == "__main__":
    unittest.main()
