#!/usr/bin/env python3
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
ENGINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
CONTRACT = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/status-audit-remediate-queue.md"
PROTECTED_TEST = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py"
CASES = ROOT / "evaluation/cases.json"
EVALUATOR = ROOT / "evaluation/evaluator.py"
BEHAVIOR = ROOT / "evaluation/test_prebinding_public_operation.py"
DURABLE = ROOT / "baseline-harness/paishu-ceo-agent/tests/test_task_queue.py"
REPORT = ROOT / "evidence/BASELINE-REPORT.json"
MANIFEST = ROOT / "EVALUATION-MANIFEST.json"
EXPECTED_GAPS = ["selected_approval_gate_passes","omitted_without_phase_slices","selected_only_approval_binding","post_audit_preserves_omitted_evidence","legacy_default_and_tamper_fail_closed"]

def sha(path): return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
def write_new(path, value):
    data=(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode();fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())

command=[sys.executable,"-B",str(EVALUATOR),"--cases",str(CASES),"--behavior",str(BEHAVIOR),"--engine",str(ENGINE),"--durable-test",str(DURABLE),"--label","baseline-v8"]
completed=subprocess.run(command,cwd=PROJECT,capture_output=True,text=True,check=True);result=json.loads(completed.stdout)
if not (result["engine_sha256"]==sha(ENGINE)==result["durable_engine_sha256"] and result["durable_engine_match"] is True and result["passed"]==25 and result["total"]==30 and result["critical_failures"]==EXPECTED_GAPS and result["protected_regressions"]==0 and result["side_effects"]==0): raise SystemExit("baseline execution does not match frozen five-gap contract")
report=dict(result,candidate_id="prebinding-approval-selection-v8-20260820",replay_command=command)
write_new(REPORT,report)
manifest={"schema_version":"paishu-ceo-agent/evolution-evaluation-manifest-v1","evaluation_id":"prebinding-approval-selection-v8","candidate_id":"prebinding-approval-selection-v8-20260820","parent_run_id":"run-prebinding-approval-selection-v8-20260820","review_round":"R4","mode":"EVOLVE_AGENT","frozen_before_staging":True,"evaluator_owner":"rule-governor","supersedes_validation_set_gap_round":"R3","rejection_record":"R3-REJECTION.json","rejection_record_sha256":sha(ROOT/"R3-REJECTION.json"),"frozen_evaluator":{"path":"evaluation/evaluator.py","sha256":sha(EVALUATOR)},"frozen_cases":{"path":"evaluation/cases.json","sha256":sha(CASES)},"baseline":{"source":"baseline/paishu-ceo-agent","report":"evidence/BASELINE-REPORT.json","report_sha256":sha(REPORT),"passed":result["passed"],"total":result["total"],"score":result["score"],"engine_sha256":sha(ENGINE),"contract_sha256":sha(CONTRACT),"protected_test_sha256":sha(PROTECTED_TEST)},"candidate_product_targets":["contracts/status-audit-remediate-queue.md","scripts/task_queue.py"],"independent_integration_targets":["tests/test_task_queue.py"],"interface_contract":{"agent_pre_waiting_schema":"paishu-ceo-agent/evolution-waiting-bundle-v1","project_post_waiting_schema":"paishu-rule-governor/evolution-promotion-bundle-v1","compatibility_alias_allowed":False,"validation_set_id_source":"evaluation_manifest.evaluation_id","validation_set_sha256_source":"evaluation_manifest.frozen_cases.sha256","external_promoter_project_relative_path":"scripts/apply_agent_evolution_promotion.py","agent_validator_is_sufficient_authority":False,"platform_permission_is_separate":True},"scoring":{"required_candidate_score":1.0,"minimum_effect":4/30,"critical_failure_added":False,"protected_metric_regressed":False},"stop_condition":"WAITING_APPROVAL or BLOCKED","candidate_may_apply":False,"candidate_may_edit_evaluator":False,"candidate_may_edit_protected_test":False,"candidate_may_mutate_portable":False,"candidate_may_mutate_live":False,"candidate_may_mutate_memory":False,"candidate_may_mutate_current":False,"candidate_may_mutate_catalog_or_handlers":False,"sensitive_data_included":False,"raw_session_content_included":False}
write_new(MANIFEST,manifest)
reopened=json.loads(REPORT.read_text());reopened_manifest=json.loads(MANIFEST.read_text())
if sha(REPORT)!=reopened_manifest["baseline"]["report_sha256"] or reopened["score"]!=reopened_manifest["baseline"]["score"] or reopened["engine_sha256"]!=reopened["durable_engine_sha256"]: raise SystemExit("frozen baseline reopen verification failed")
print(json.dumps({"ok":True,"baseline_report_sha256":sha(REPORT),"manifest_sha256":sha(MANIFEST),"passed":25,"total":30,"minimum_effect":4/30},sort_keys=True))
