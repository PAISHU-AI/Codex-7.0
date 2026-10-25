from __future__ import annotations
import importlib.util, pathlib, tempfile, unittest

ENGINE = pathlib.Path(__file__).resolve().parents[1] / "scripts/task_queue.py"
SPEC = importlib.util.spec_from_file_location("candidate_queue", ENGINE)
assert SPEC and SPEC.loader
Q = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(Q)

def binding(fid: str) -> dict:
    return {"audit_id":"audit-current","artifact_set_sha256":"a"*64,"finding_snapshot_sha256":"b"*64,"finding_id":fid,"domain":"G01","severity":"medium","owner":"owner","root_cause":"cause","recommended_fix":"fix","finding_action":"approval_required","verification":"verify","target_realpaths":[],"current_pre_hashes":{},"compensation_scope":"scope","targets_bound":False,"finding_plan_digest":"c"*64,"prehash_digest":Q.sha256_bytes(Q.canonical_json({})),"idempotency_key":"d"*64}

def queue() -> dict:
    tasks={}
    for fid in ("G01-SCOPE-A","G05-SCOPE-B"):
        tid=f"REMEDIATE-FINDING-{fid}"
        tasks[tid]={"definition":{"id":tid,"finding_binding":binding(fid),"required":True},"status":"PENDING","lease":None,"approval":None,"result":None}
    tasks["REMEDIATE-APPLY-BARRIER"]={"dynamic_depends_on":["REMEDIATE-FINDING-G01-SCOPE-A","REMEDIATE-FINDING-G05-SCOPE-B"]}
    return {"queue_id":"queue-testscope","run_id":"run-testscope","target_mode":"REMEDIATE","approval_contract_version":Q.APPROVAL_CONTRACT_CURRENT,"catalog_sha256":"e"*64,"audit_lineage":{"audit_id":"audit-current","artifact_set_sha256":"a"*64},"finding_snapshot_sha256":"b"*64,"tasks":tasks,"phase_slice_bindings":[],"phase_slice_bindings_digest":Q.sha256_bytes(Q.canonical_json([]))}

def bind_scope(q: dict, selected: list[str], omitted: list[str]) -> None:
    q["prebinding_finding_scope"]={"schema_version":Q.PREBINDING_SCOPE_SCHEMA,"operation":Q.PREBINDING_SCOPE_OPERATION,"selected_finding_ids":selected,"omitted_finding_ids":omitted,"scope_digest":Q.prebinding_scope_digest(q,selected,omitted),"packet_sha256":"f"*64,"bound_at":"2026-08-20T00:00:00+00:00"}
    for fid in omitted:
        record=q["tasks"][f"REMEDIATE-FINDING-{fid}"]; record["definition"]["finding_binding"]["scope_disposition"]="report_only_unbound"; record["definition"]["required"]=False; record["status"]="SKIPPED"; record["result"]={"outcome":"SKIPPED","evidence_refs":["report_only_unbound"]}; q["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"].remove(f"REMEDIATE-FINDING-{fid}")

class Tests(unittest.TestCase):
    def test_default_behavior_still_requires_all_findings(self):
        q=queue()
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)/"target"; p.write_text("x"); p=p.resolve()
            row={"finding_id":"G01-SCOPE-A","target_realpaths":[str(p)],"current_pre_hashes":{str(p):Q.sha256_path(p)},"compensation_scope":"one"}
            with self.assertRaisesRegex(Q.QueueError,"cover every actionable Finding"):
                Q.apply_target_bindings(q,[row])

    def test_explicit_scope_allows_selected_only(self):
        q=queue(); bind_scope(q,["G01-SCOPE-A"],["G05-SCOPE-B"])
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)/"target"; p.write_text("x"); p=p.resolve()
            row={"finding_id":"G01-SCOPE-A","target_realpaths":[str(p)],"current_pre_hashes":{str(p):Q.sha256_path(p)},"compensation_scope":"one"}
            Q.apply_target_bindings(q,[row])
        self.assertTrue(q["tasks"]["REMEDIATE-FINDING-G01-SCOPE-A"]["definition"]["finding_binding"]["targets_bound"])
        self.assertFalse(q["tasks"]["REMEDIATE-FINDING-G05-SCOPE-B"]["definition"]["finding_binding"]["targets_bound"])

    def test_unknown_and_duplicate_ids_rejected(self):
        q=queue(); bind_scope(q,["G01-SCOPE-A"],["G05-SCOPE-B"]); q["prebinding_finding_scope"]["selected_finding_ids"]=["G99-UNKNOWN"]
        with self.assertRaisesRegex(Q.QueueError,"unknown Finding"):
            Q.validate_prebinding_finding_scope(q)
        q=queue(); bind_scope(q,["G01-SCOPE-A","G01-SCOPE-A"],["G05-SCOPE-B"])
        with self.assertRaisesRegex(Q.QueueError,"duplicates|duplicate Finding"):
            Q.validate_prebinding_finding_scope(q)

    def test_omitted_finding_cannot_be_claimed(self):
        q=queue(); bind_scope(q,["G01-SCOPE-A"],["G05-SCOPE-B"]); q["tasks"]["REMEDIATE-FINDING-G05-SCOPE-B"]["status"]="READY"
        with self.assertRaisesRegex(Q.QueueError,"cannot be approved or claimed"):
            Q.validate_prebinding_finding_scope(q)

    def test_scope_digest_drift_rejected(self):
        q=queue(); bind_scope(q,["G01-SCOPE-A"],["G05-SCOPE-B"]); q["prebinding_finding_scope"]["scope_digest"]="0"*64
        with self.assertRaisesRegex(Q.QueueError,"scope_digest drifted"):
            Q.validate_prebinding_finding_scope(q)

    def test_legacy_queue_bypass_rejected(self):
        q=queue(); bind_scope(q,["G01-SCOPE-A"],["G05-SCOPE-B"]); q["approval_contract_version"]=Q.APPROVAL_CONTRACT_LEGACY
        with self.assertRaisesRegex(Q.QueueError,"current REMEDIATE queue"):
            Q.validate_prebinding_finding_scope(q)

if __name__ == "__main__": unittest.main()
