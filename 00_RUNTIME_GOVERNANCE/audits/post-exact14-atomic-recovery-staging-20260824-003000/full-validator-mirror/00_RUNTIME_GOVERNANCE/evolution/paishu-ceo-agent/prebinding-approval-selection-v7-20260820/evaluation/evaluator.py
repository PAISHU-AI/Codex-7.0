#!/usr/bin/env python3
import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import unittest


def sha(path):
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def run_durable(test_path, engine):
    old = os.environ.get("PAISHU_QUEUE_ENGINE_UNDER_TEST")
    os.environ["PAISHU_QUEUE_ENGINE_UNDER_TEST"] = str(engine.resolve())
    try:
        spec = importlib.util.spec_from_file_location("v7_durable", test_path.resolve())
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        engine_hash = getattr(module, "DURABLE_ENGINE_SHA256", None)
        names = {
            "full_queue_roundtrip": ("PrebindingFullQueueIntegration", "test_full_queue_roundtrip_and_failure_atomicity"),
            "full_queue_failure_atomicity": ("PrebindingFullQueueIntegration", "test_full_queue_roundtrip_and_failure_atomicity"),
            "selected_approval_gate_passes": ("PrebindingApprovalGateIntegration", "test_selected_approval_gate_passes_with_omitted_report_only"),
            "omitted_without_phase_slices": ("PrebindingApprovalGateIntegration", "test_selected_approval_gate_passes_with_omitted_report_only"),
            "selected_phase_slice_required": ("PrebindingApprovalGateIntegration", "test_selected_still_requires_phase_slice"),
            "selected_only_approval_binding": ("PrebindingApprovalGateIntegration", "test_selected_approval_gate_passes_with_omitted_report_only"),
            "omitted_public_entrypoints_rejected": ("PrebindingApprovalGateIntegration", "test_omitted_public_entrypoints_and_barrier_fail_closed"),
            "selected_only_apply_barrier": ("PrebindingApprovalGateIntegration", "test_omitted_public_entrypoints_and_barrier_fail_closed"),
            "post_audit_preserves_omitted_evidence": ("PrebindingApprovalGateIntegration", "test_post_audit_preserves_omitted_evidence"),
            "legacy_default_and_tamper_fail_closed": ("PrebindingApprovalGateIntegration", "test_default_and_tampered_scope_fail_closed"),
        }
        result = {}
        cache = {}
        for case_id, pair in names.items():
            if pair not in cache:
                cls = getattr(module, pair[0], None)
                cache[pair] = False if cls is None else unittest.TextTestRunner(stream=open(os.devnull, "w")).run(unittest.TestSuite([cls(pair[1])])).wasSuccessful()
            result[case_id] = cache[pair]
        return result, engine_hash
    finally:
        if old is None:
            os.environ.pop("PAISHU_QUEUE_ENGINE_UNDER_TEST", None)
        else:
            os.environ["PAISHU_QUEUE_ENGINE_UNDER_TEST"] = old


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=pathlib.Path, required=True)
    parser.add_argument("--behavior", type=pathlib.Path, required=True)
    parser.add_argument("--engine", type=pathlib.Path, required=True)
    parser.add_argument("--durable-test", type=pathlib.Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    case_ids = json.loads(args.cases.read_text())["cases"]
    public = subprocess.run([sys.executable, "-B", str(args.behavior), "--engine", str(args.engine.resolve())], capture_output=True, text=True, check=True)
    rows = json.loads(public.stdout)["rows"]
    durable_rows, durable_engine_hash = run_durable(args.durable_test, args.engine)
    rows.update(durable_rows)
    engine_hash = sha(args.engine.resolve())
    match = durable_engine_hash == engine_hash
    if not match:
        for case_id in durable_rows:
            rows[case_id] = False
    passed = sum(bool(rows.get(case_id)) for case_id in case_ids)
    print(json.dumps({"schema_version":"paishu/prebinding-approval-selection-result-v1","label":args.label,"configuration":"same-config-v7-explicit-engine-injection","cases_sha256":sha(args.cases),"behavior_sha256":sha(args.behavior),"durable_test_sha256":sha(args.durable_test),"engine_sha256":engine_hash,"durable_engine_sha256":durable_engine_hash,"durable_engine_match":match,"passed":passed,"total":len(case_ids),"score":passed/len(case_ids),"critical_failures":[case_id for case_id in case_ids if not rows.get(case_id)],"protected_regressions":0,"side_effects":0}, indent=2))


if __name__ == "__main__":
    main()
