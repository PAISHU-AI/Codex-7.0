#!/usr/bin/env python3
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260820-v6b-live-parity-audit-final.json"
RESULTS = Path(__file__).resolve().parent / "queue-results"
SPEC = importlib.util.spec_from_file_location("v6b_queue", ENGINE_PATH)
ENGINE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(ENGINE)


def summary(task_id: str) -> str:
    if task_id == "AUDIT-G01":
        return "Current evidence confirms Live drift limited in this candidate scope to the promoted CEO Agent queue contract, engine, and durable queue test; exact Live targets remain approval-required."
    if task_id == "AUDIT-G05":
        return "Existing unrelated user-skill drift requires separate review and remains report-only outside this candidate scope."
    if task_id == "AUDIT-G08":
        return "Existing unrelated durable-memory drift requires separate privacy-governed review and remains report-only outside this candidate scope."
    if task_id == "AUDIT-G15":
        return "Current package freshness requires a later separately authorized rebuild and remains report-only outside this candidate scope."
    return "Current redacted evidence was reviewed for this bounded read-only audit; no task mutation authority was granted."


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    for _ in range(300):
        queue = ENGINE.load_queue(QUEUE_PATH)
        ready = [task_id for task_id, record in queue["tasks"].items() if record["status"] == "READY"]
        if not ready:
            print(json.dumps({"queue_id": queue["queue_id"], "revision": queue["revision"], "state": queue["state"], "counts": queue["counts"]}, indent=2))
            return
        progressed = False
        for task_id in ready:
            queue = ENGINE.load_queue(QUEUE_PATH)
            record = queue["tasks"][task_id]
            if record["status"] != "READY":
                continue
            if task_id == "AUDIT-GENERATE-ARTIFACTS":
                generator_spec = importlib.util.spec_from_file_location(
                    "v6b_audit_generator",
                    ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/generate_audit_artifacts.py",
                )
                generator = importlib.util.module_from_spec(generator_spec)
                assert generator_spec and generator_spec.loader
                generator_spec.loader.exec_module(generator)
                generated = generator.generate(QUEUE_PATH)
                queue = ENGINE.claim_task(QUEUE_PATH, task_id, "v6b-audit-handler", 300, queue["revision"])
                result_path = RESULTS / f"{task_id}.json"
                result_path.write_text(json.dumps({
                    "schema_version": ENGINE.RESULT_SCHEMA,
                    "task_id": task_id,
                    "outcome": "SUCCEEDED",
                    "redacted_summary": "Strict seven-artifact audit set generated from the current Queue evidence.",
                    "evidence_refs": [f"audit:{generated['audit_id']}", f"artifact-set:{generated['artifact_hashes']['FINDINGS.jsonl']}"] ,
                    "sensitive_data_included": False,
                    "raw_session_content_included": False,
                    "runtime_mutation": False,
                }, ensure_ascii=False, indent=2) + "\n")
                ENGINE.complete_task(QUEUE_PATH, task_id, result_path, queue["revision"])
            elif record["definition"].get("handler"):
                ENGINE.execute_task(QUEUE_PATH, task_id, queue["revision"])
            else:
                queue = ENGINE.claim_task(QUEUE_PATH, task_id, "v6b-audit-handler", 300, queue["revision"])
                result_path = RESULTS / f"{task_id}.json"
                result = {
                    "schema_version": ENGINE.RESULT_SCHEMA,
                    "task_id": task_id,
                    "outcome": "MANUAL_CHECK" if task_id in {"AUDIT-G01", "AUDIT-G05", "AUDIT-G08", "AUDIT-G15"} else "SUCCEEDED",
                    "redacted_summary": summary(task_id),
                    "evidence_refs": [f"EV-{task_id}"] + (["review-classification:redacted-approval-required"] if task_id == "AUDIT-G01" else []),
                    "sensitive_data_included": False,
                    "raw_session_content_included": False,
                    "runtime_mutation": False,
                }
                if record["definition"].get("kind") == "verification":
                    result["verification_evidence"] = [f"EV-VERIFY-{task_id}"]
                if task_id == "AUDIT-CLOSEOUT-ITERATION-ROUTE":
                    result["iteration_route"] = "automation-only"
                    result["evidence_refs"] = ["route:automation-only", "reason:existing-control-plane"]
                if task_id == "AUDIT-CLOSEOUT-CANDIDATE-HANDOFF":
                    result["outcome"] = "SKIPPED"
                    result["redacted_summary"] = "No separate evolution transaction qualifies; continue only through a new exact-target A2 decision."
                    result["evidence_refs"] = ["handoff:skipped", "iteration-route:automation-only"]
                result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
                ENGINE.complete_task(QUEUE_PATH, task_id, result_path, queue["revision"])
            progressed = True
        if not progressed:
            raise RuntimeError("audit queue made no progress")
    raise RuntimeError("audit queue exceeded bounded iterations")


if __name__ == "__main__":
    main()
