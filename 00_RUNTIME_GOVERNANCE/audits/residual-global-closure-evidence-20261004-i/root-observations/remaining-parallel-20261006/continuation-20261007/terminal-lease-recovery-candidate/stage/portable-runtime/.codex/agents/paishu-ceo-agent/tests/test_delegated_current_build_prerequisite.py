from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock


AGENT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("candidate_task_queue", AGENT / "scripts/task_queue.py")
QUEUE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(QUEUE)
PROJECT = next(parent for parent in Path(__file__).resolve().parents if (parent / "00_RUNTIME_GOVERNANCE/queues/queue-20260913-rights-selected-current-release.json").is_file())
QUEUE_PATH = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260913-rights-selected-current-release.json"
SLICE_ID = "REMEDIATE-SLICE-54a71635e13ceaf3bc4d47fbd94f0746"
BUILD_ID = "VERIFY-BUILD-CURRENT-PACKAGE"


def fixture_queue():
    queue = json.loads(QUEUE_PATH.read_text())
    queue["state"] = "RUNNING"
    queue["current_stage"] = "REMEDIATE"
    queue["termination"] = None
    for task_id in (SLICE_ID, "REMEDIATE-APPLY-BARRIER", BUILD_ID):
        queue["tasks"][task_id]["status"] = "PENDING"
        queue["tasks"][task_id]["lease"] = None
        queue["tasks"][task_id]["result"] = None
    return queue


def deferred(queue):
    binding = queue["tasks"][SLICE_ID]["definition"]["phase_slice_binding"]
    return {
        "schema_version": QUEUE.DELEGATED_CURRENT_BUILD_PREREQUISITE_SCHEMA,
        "fixed_task_id": BUILD_ID,
        "queue_id": queue["queue_id"],
        "audit_id": queue["audit_lineage"]["audit_id"],
        "artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
        "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "target_set_digest": QUEUE.sha256_bytes(QUEUE.canonical_json(binding["target_realpaths"])),
        "current_pre_hashes_digest": QUEUE.sha256_bytes(QUEUE.canonical_json(binding["current_pre_hashes"])),
        "preflight_evidence": ["g15-current-exact-six-delegation"],
        "runtime_mutation": False,
        "finding_closed": False,
        "settlement_state": "deferred",
        "mutation_authority": False,
        "settlement_receipt_sha256": None,
        "poststate_digest": None,
    }


def slice_result(queue):
    return {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": SLICE_ID,
        "outcome": "SUCCEEDED",
        "redacted_summary": "Current mutation delegated to the ordered fixed build task.",
        "evidence_refs": ["g15-delegation"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "delegated_current_build_prerequisite": deferred(queue),
    }


def build_receipt(queue, post_digest="b" * 64):
    binding = queue["tasks"][SLICE_ID]["definition"]["phase_slice_binding"]
    targets = binding["target_realpaths"]
    queue["tasks"][BUILD_ID]["approval"] = {
        "target_realpaths": list(targets),
        "current_pre_hashes": dict(binding["current_pre_hashes"]),
    }
    return {
        "schema_version": QUEUE.CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA,
        "task_id": BUILD_ID,
        "target_realpaths": list(targets),
        "current_pre_hashes": dict(binding["current_pre_hashes"]),
        "current_post_hashes": {target: post_digest for target in targets},
        "mutation_authority": False,
    }


def build_result(receipt, outcome="SUCCEEDED"):
    return {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": BUILD_ID,
        "outcome": outcome,
        "redacted_summary": "Fixed Current build completed.",
        "evidence_refs": ["current-build-receipt"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": outcome == "SUCCEEDED",
        "current_build_settlement_receipt": receipt,
    }


def _case_g15_slice_can_defer_without_early_runtime_mutation_and_barrier_advances():
    queue = fixture_queue()
    record = queue["tasks"][SLICE_ID]
    validated = QUEUE.validate_result(slice_result(queue), SLICE_ID, record, queue)
    assert validated["runtime_mutation"] is False
    assert validated["delegated_current_build_prerequisite"]["finding_closed"] is False
    assert validated["delegated_current_build_prerequisite"]["settlement_state"] == "deferred"
    record["status"] = "SUCCEEDED"
    record["result"] = validated
    record["lease"] = None
    QUEUE.refresh(queue)
    assert queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["status"] == "READY"


def _case_delegation_rejects_non_g15_scope_and_non_exact_six():
    for mutate in (
        lambda q: q["tasks"][SLICE_ID]["definition"]["phase_slice_binding"].__setitem__("parent_finding_id", "G14-OTHER"),
        lambda q: q["tasks"][SLICE_ID]["definition"]["phase_slice_binding"]["target_realpaths"].pop(),
    ):
        queue = fixture_queue()
        value = slice_result(queue)
        mutate(queue)
        with unittest.TestCase().assertRaises(QUEUE.QueueError):
            QUEUE.validate_result(value, SLICE_ID, queue["tasks"][SLICE_ID], queue)


def _case_successful_fixed_build_exact_six_settles_delegated_slice():
    queue = fixture_queue()
    slice_record = queue["tasks"][SLICE_ID]
    slice_record["status"] = "SUCCEEDED"
    slice_record["result"] = QUEUE.validate_result(slice_result(queue), SLICE_ID, slice_record, queue)
    receipt = build_receipt(queue)
    fixed = queue["tasks"][BUILD_ID]
    fixed["status"] = "SUCCEEDED"
    fixed["lease"] = None
    fixed["result"] = build_result(receipt)
    with mock.patch.object(QUEUE, "sha256_file", return_value="b" * 64):
        QUEUE.validate_current_build_settlement_receipt(receipt, queue, fixed)
        QUEUE.settle_delegated_current_build_prerequisites(queue)
    settled = slice_record["result"]["delegated_current_build_prerequisite"]
    assert settled["finding_closed"] is True
    assert settled["settlement_state"] == "settled"
    assert settled["settlement_receipt_sha256"] == QUEUE.sha256_bytes(QUEUE.canonical_json(receipt))
    assert settled["poststate_digest"] == QUEUE.sha256_bytes(QUEUE.canonical_json(receipt["current_post_hashes"]))


def _case_failed_or_manual_build_cannot_settle(outcome):
    queue = fixture_queue()
    slice_record = queue["tasks"][SLICE_ID]
    slice_record["status"] = "SUCCEEDED"
    slice_record["result"] = slice_result(queue)
    fixed = queue["tasks"][BUILD_ID]
    fixed["status"] = outcome
    fixed["result"] = {
        "schema_version": QUEUE.RESULT_SCHEMA,
        "task_id": BUILD_ID,
        "outcome": outcome,
        "redacted_summary": "Build did not complete.",
        "evidence_refs": ["build-not-complete"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }
    before = copy.deepcopy(slice_record["result"])
    with unittest.TestCase().assertRaises(QUEUE.QueueError):
        QUEUE.settle_delegated_current_build_prerequisites(queue)
    assert slice_record["result"] == before


def _case_success_without_receipt_or_with_posthash_drift_cannot_settle():
    queue = fixture_queue()
    slice_record = queue["tasks"][SLICE_ID]
    slice_record["status"] = "SUCCEEDED"
    slice_record["result"] = slice_result(queue)
    fixed = queue["tasks"][BUILD_ID]
    fixed["status"] = "SUCCEEDED"
    fixed["result"] = build_result(build_receipt(queue))
    fixed["result"].pop("current_build_settlement_receipt")
    with unittest.TestCase().assertRaises(QUEUE.QueueError):
        QUEUE.settle_delegated_current_build_prerequisites(queue)
    receipt = build_receipt(queue)
    fixed["result"] = build_result(receipt)
    with mock.patch.object(QUEUE, "sha256_file", return_value="c" * 64), unittest.TestCase().assertRaises(QUEUE.QueueError):
        QUEUE.settle_delegated_current_build_prerequisites(queue)


def _case_current_build_receipt_rejects_non_exact_distinct_six_and_unchanged_set():
    for mutation in ("missing", "extra", "duplicate", "substitute", "missing_post", "extra_post", "unchanged"):
        queue = fixture_queue()
        receipt = build_receipt(queue)
        fixed = queue["tasks"][BUILD_ID]
        targets = receipt["target_realpaths"]
        if mutation == "missing":
            receipt["target_realpaths"] = targets[:-1]
        elif mutation == "extra":
            receipt["target_realpaths"] = targets + ["/tmp/extra"]
        elif mutation == "duplicate":
            receipt["target_realpaths"][-1] = receipt["target_realpaths"][0]
        elif mutation == "substitute":
            receipt["target_realpaths"][-1] = "/tmp/substituted"
        elif mutation == "missing_post":
            receipt["current_post_hashes"].pop(targets[-1])
        elif mutation == "extra_post":
            receipt["current_post_hashes"]["/tmp/extra"] = "b" * 64
        else:
            receipt["current_post_hashes"] = dict(receipt["current_pre_hashes"])
        assert len(set(_current for _current in build_receipt(queue)["target_realpaths"])) == 6
        with mock.patch.object(QUEUE, "sha256_file", return_value="b" * 64), unittest.TestCase().assertRaises(QUEUE.QueueError):
            QUEUE.validate_current_build_settlement_receipt(receipt, queue, fixed)


def _case_complete_task_atomic_path_transitions_build_then_settles_slice():
    queue = fixture_queue()
    slice_record = queue["tasks"][SLICE_ID]
    slice_record["status"] = "SUCCEEDED"
    slice_record["lease"] = None
    slice_record["result"] = QUEUE.validate_result(slice_result(queue), SLICE_ID, slice_record, queue)
    receipt = build_receipt(queue)
    fixed = queue["tasks"][BUILD_ID]
    fixed["status"] = "RUNNING"
    fixed["lease"] = {"token": "candidate-integration", "worker": "test", "expires_at": "2099-01-01T00:00:00+00:00"}
    result = build_result(receipt)
    real_sha256_file = QUEUE.sha256_file
    targets = set(receipt["target_realpaths"])
    def observed_sha(path):
        return "b" * 64 if str(path) in targets else real_sha256_file(path)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        queue_path = root / "queue.json"
        result_path = root / "result.json"
        queue_path.write_bytes(QUEUE.canonical_json(queue));queue_path.chmod(0o600)
        result_path.write_text(json.dumps(result));result_path.chmod(0o600)
        with (
            mock.patch.object(QUEUE, "validate_queue_data", return_value={"ok": True}),
            mock.patch.object(QUEUE, "validate_current_profile_zip", return_value={"zip_sha256": "b" * 64}),
            mock.patch.object(QUEUE, "sha256_file", side_effect=observed_sha),
        ):
            completed = QUEUE.complete_task(queue_path, BUILD_ID, result_path, queue["revision"])
        persisted = json.loads(queue_path.read_text())
    for value in (completed, persisted):
        assert value["revision"] == queue["revision"] + 1
        assert value["tasks"][BUILD_ID]["status"] == "SUCCEEDED"
        assert value["tasks"][BUILD_ID]["lease"] is None
        delegated = value["tasks"][SLICE_ID]["result"]["delegated_current_build_prerequisite"]
        assert delegated["finding_closed"] is True
        assert delegated["settlement_state"] == "settled"


class TestDelegatedCurrentBuildPrerequisite(unittest.TestCase):
    def test_g15_slice_can_defer_without_early_runtime_mutation_and_barrier_advances(self):
        _case_g15_slice_can_defer_without_early_runtime_mutation_and_barrier_advances()

    def test_delegation_rejects_non_g15_scope_and_non_exact_six(self):
        _case_delegation_rejects_non_g15_scope_and_non_exact_six()

    def test_successful_fixed_build_exact_six_settles_delegated_slice(self):
        _case_successful_fixed_build_exact_six_settles_delegated_slice()

    def test_failed_build_cannot_settle(self):
        _case_failed_or_manual_build_cannot_settle("FAILED")

    def test_manual_check_build_cannot_settle(self):
        _case_failed_or_manual_build_cannot_settle("MANUAL_CHECK")

    def test_success_without_receipt_or_with_posthash_drift_cannot_settle(self):
        _case_success_without_receipt_or_with_posthash_drift_cannot_settle()

    def test_current_build_receipt_rejects_non_exact_distinct_six_and_unchanged_set(self):
        _case_current_build_receipt_rejects_non_exact_distinct_six_and_unchanged_set()

    def test_complete_task_atomic_path_transitions_build_then_settles_slice(self):
        _case_complete_task_atomic_path_transitions_build_then_settles_slice()
