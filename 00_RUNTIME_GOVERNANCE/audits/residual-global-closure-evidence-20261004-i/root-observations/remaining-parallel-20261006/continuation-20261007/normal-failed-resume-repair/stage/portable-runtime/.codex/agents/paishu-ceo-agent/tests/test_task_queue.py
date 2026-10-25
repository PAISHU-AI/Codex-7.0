from _task_queue_support import *

TEST_DIR = str(Path(__file__).resolve().parent)
if TEST_DIR not in sys.path:
    sys.path.insert(0, TEST_DIR)
from _task_queue_cases_1 import QueueCaseTests1
from _task_queue_cases_2 import QueueCaseTests2
from _task_queue_cases_3 import QueueCaseTests3
from _task_queue_special_cases import TypedResourceCase, CurrentProfileMemoryV3Tests

class QueueCase(QueueCaseTests1, QueueCaseTests2, QueueCaseTests3, unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.install_preflight_fixture_files()
        self.queue_path = self.root / "queue.json"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def install_preflight_fixture_files(self) -> None:
        """Provide fixed, inert scripts required by the production preflight."""
        relatives = {
            "scripts/validate_paishu_ceo_agent.py",
            "scripts/audit_runtime_version_contract.py",
            "scripts/audit_portable_runtime.py",
            "scripts/audit_role_activation_contract.py",
            "scripts/audit_skill_lifecycle.py",
            "scripts/audit_project_memory_evidence.py",
            "scripts/audit_skill_execution_tiers.py",
            "scripts/audit_skill_frontmatter_yaml.py",
            "scripts/generate_skill_source_review.py",
            "scripts/audit_commercial_pack_content.py",
            "scripts/restore_on_new_mac.sh",
            "scripts/verify_restored_runtime.sh",
            "scripts/audit_asset_pack_freshness.py",
            "scripts/generate_runtime_governance_manifests.py",
            "scripts/verify_colleague_pack_checksum.sh",
            "scripts/final_release_check.sh",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs",
            "portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs",
            "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        }
        for relative in relatives:
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# inert preflight fixture\n", encoding="utf-8")
        (self.project / "00_RUNTIME_GOVERNANCE").mkdir()

    def init(self, target: str = "STATUS") -> dict:
        audit = self.root / "PAISHU-Codex-Global-Audit-20260718-200000" if target != "STATUS" else None
        post = self.root / "PAISHU-Codex-Global-Audit-20260718-200001" if target == "REMEDIATE" else None
        return QUEUE.init_queue(CATALOG, self.project, self.queue_path, "run-test", target, audit, post)

    def complete(self, task_id: str, outcome: str = "SUCCEEDED", **kwargs: bool) -> dict:
        queue = QUEUE.load_queue(self.queue_path)
        QUEUE.claim_task(self.queue_path, task_id, "test-worker", 60, queue["revision"])
        queue = QUEUE.load_queue(self.queue_path)
        packet = self.root / "result.json"
        dump(packet, result(task_id, outcome, **kwargs))
        return QUEUE.complete_task(self.queue_path, task_id, packet, queue["revision"])

    def supersede_status_queue(self) -> dict:
        """Create the smallest strictly valid superseded predecessor fixture."""
        queue = self.init()
        bindings = QUEUE.supersede_authorization_bindings(queue, self.queue_path)
        summary = "Synthetic successor predecessor authorization."
        authorization = {
            "schema_version": QUEUE.SUPERSEDE_AUTH_SCHEMA,
            "operation": QUEUE.SUPERSEDE_OPERATION,
            "decision": "approved",
            "approver": "rule-governor-test",
            "rationale": "Synthetic terminal predecessor fixture.",
            **bindings,
            "approval_evidence_summary": summary,
            "approval_evidence_sha256": hashlib.sha256(summary.encode()).hexdigest(),
            "issued_at": QUEUE.now(),
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        authorization_path = self.root / "supersede-authorization.json"
        dump(authorization_path, authorization)
        authorization_path.chmod(0o600)
        return QUEUE.supersede(
            self.queue_path, authorization_path, queue["revision"],
            QUEUE.sha256_file(self.queue_path),
        )

    def write_audit_artifacts(self, directory: Path) -> None:
        directory.mkdir()
        for name in QUEUE.EXPECTED_AUDIT_FILES:
            path = directory / name
            if name == "G01-G15-STATUS.json":
                dump(path, {"audit_id": "audit-unit-continuation"})
            elif name == "FINDINGS.jsonl":
                path.write_text("", encoding="utf-8")
            elif name.endswith(".json"):
                dump(path, {})
            else:
                path.write_text("redacted synthetic audit artifact\n", encoding="utf-8")

    def complete_audit_queue(
        self, queue: dict | None = None, queue_path: Path | None = None,
        closeout_outcome: str = "SUCCEEDED",
    ) -> dict:
        if queue is None:
            queue = self.init("AUDIT")
        else:
            if queue_path is None:
                raise AssertionError("an existing Queue fixture requires its path")
            self.queue_path = queue_path
        self.write_audit_artifacts(Path(queue["audit_directory"]))
        while queue["state"] not in {"COMPLETE", "PARTIAL"}:
            available = QUEUE.next_tasks(queue)
            ready = [item["task_id"] for item in available if item["status"] == "READY"]
            self.assertTrue(ready, f"AUDIT fixture stalled: {available}")
            task_id = ready[0]
            record = queue["tasks"][task_id]
            if record["definition"]["kind"] == "command":
                queue = QUEUE.execute_task(self.queue_path, task_id, queue["revision"])
                continue
            queue = QUEUE.claim_task(
                self.queue_path, task_id, "audit-fixture", 60, queue["revision"]
            )
            value = result(task_id)
            if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE"):
                value["iteration_route"] = "reject"
            if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF"):
                value["outcome"] = "SKIPPED"
            if task_id == "AUDIT-CLOSEOUT":
                value["outcome"] = closeout_outcome
            packet = self.root / "audit-result.json"
            dump(packet, value)
            queue = QUEUE.complete_task(
                self.queue_path, task_id, packet, queue["revision"]
            )
        return queue

    def continuation_authorization(
        self, queue: dict, post_audit: Path, **overrides: object,
    ) -> Path:
        value = {
            "schema_version": QUEUE.CONTINUATION_AUTH_SCHEMA,
            "operation": QUEUE.CONTINUATION_OPERATION,
            "decision": "approved",
            "approver": "test-rule-governor",
            "rationale": "Synthetic ledger-only continuation approval.",
            **QUEUE.continuation_authorization_bindings(
                queue, post_audit, self.queue_path,
            ),
            "remediation_authority": False,
            "plan_digest": None,
            "target_bindings_digest": None,
            "issued_at": QUEUE.now(),
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        value.update(overrides)
        path = self.root / "continuation-authorization.json"
        dump(path, value)
        path.chmod(0o600)
        return path



    def phase_slice_fixture(self, *, phase: str, include_user_action: bool) -> tuple[dict, dict, dict]:
        target = (self.project / "portable-phase-slice.txt").resolve()
        target.write_text("portable phase slice\n", encoding="utf-8")
        parent = {
            "audit_id": "audit-compat", "artifact_set_sha256": "a" * 64,
            "finding_snapshot_sha256": "b" * 64, "finding_id": "G01-COMPAT",
            "domain": "G01", "severity": "high", "owner": "runtime-owner",
            "root_cause": "compatibility", "recommended_fix": "bind exact phase",
            "finding_action": "approval_required", "verification": "focused test",
            "target_realpaths": [str(target)],
            "current_pre_hashes": {str(target): QUEUE.sha256_path(target)},
            "compensation_scope": "reversible", "targets_bound": True,
            "finding_plan_digest": "c" * 64, "prehash_digest": "d" * 64,
            "idempotency_key": "e" * 64,
        }
        queue = {
            "queue_id": "queue-compat", "catalog_sha256": "f" * 64,
            "project_root": str(self.project),
        }
        parent_task_id = "REMEDIATE-FINDING-G01-COMPAT"
        parent_digest = QUEUE.parent_finding_binding_digest(parent)
        binding = {
            "schema_version": QUEUE.PHASE_SLICE_SCHEMA,
            "queue_id": queue["queue_id"], "catalog_sha256": queue["catalog_sha256"],
            "parent_finding_id": parent["finding_id"], "parent_task_id": parent_task_id,
            "slice_id": QUEUE.stable_phase_slice_id(parent["finding_id"], parent_digest, phase, [str(target)]),
            "phase": phase, "target_realpaths": [str(target)],
            "current_pre_hashes": parent["current_pre_hashes"],
            "compensation_scope": parent["compensation_scope"],
            "parent_binding_digest": parent_digest, "slice_plan_digest": "",
            "slice_prehash_digest": "", "idempotency_key": "",
            "audit_id": parent["audit_id"],
            "artifact_set_sha256": parent["artifact_set_sha256"],
            "finding_snapshot_sha256": parent["finding_snapshot_sha256"],
            "created_at": QUEUE.now(),
        }
        if include_user_action:
            binding["user_action_class"] = QUEUE.user_facing_action_for_legacy_phase(phase)
        binding["slice_plan_digest"] = QUEUE.phase_slice_plan_digest(binding)
        binding["slice_prehash_digest"] = QUEUE.sha256_bytes(
            QUEUE.canonical_json(binding["current_pre_hashes"])
        )
        binding["idempotency_key"] = QUEUE.phase_slice_idempotency_key(binding)
        return queue, parent, binding





































































class PrebindingFindingScopeRegression(unittest.TestCase):
    IDS = ("G01-SCOPE-A", "G05-SCOPE-B")

    def queue(self):
        tasks = {}
        for fid in self.IDS:
            tid = f"REMEDIATE-FINDING-{fid}"
            binding = {"audit_id":"audit-current","artifact_set_sha256":"a"*64,"finding_snapshot_sha256":"b"*64,"finding_id":fid,"domain":"G01","severity":"medium","owner":"owner","root_cause":"cause","recommended_fix":"fix","finding_action":"approval_required","verification":"verify","target_realpaths":[],"current_pre_hashes":{},"compensation_scope":"scope","targets_bound":False,"finding_plan_digest":"c"*64,"prehash_digest":QUEUE.sha256_bytes(QUEUE.canonical_json({})),"idempotency_key":"d"*64}
            tasks[tid] = {"definition":{"id":tid,"finding_binding":binding,"required":True},"status":"PENDING","lease":None,"approval":None,"result":None}
        tasks["REMEDIATE-APPLY-BARRIER"] = {"dynamic_depends_on":[f"REMEDIATE-FINDING-{fid}" for fid in self.IDS]}
        return {"queue_id":"queue-testscope","run_id":"run-testscope","target_mode":"REMEDIATE","approval_contract_version":QUEUE.APPROVAL_CONTRACT_CURRENT,"catalog_sha256":"e"*64,"audit_lineage":{"audit_id":"audit-current","artifact_set_sha256":"a"*64},"finding_snapshot_sha256":"b"*64,"tasks":tasks,"phase_slice_bindings":[],"phase_slice_bindings_digest":QUEUE.sha256_bytes(QUEUE.canonical_json([]))}

    def bind_scope(self, queue, selected=None, omitted=None):
        selected = selected or [self.IDS[0]]; omitted = omitted if omitted is not None else [self.IDS[1]]
        queue["prebinding_finding_scope"] = {"schema_version":QUEUE.PREBINDING_SCOPE_SCHEMA,"operation":QUEUE.PREBINDING_SCOPE_OPERATION,"decision":"scope_selected","owner_role":"rule-governor","selected_finding_ids":selected,"omitted_finding_ids":omitted,"scope_digest":QUEUE.prebinding_scope_digest(queue,selected,omitted),"packet_sha256":"f"*64,"approval_authority":False,"mutation_authority":False,"bound_at":"2026-08-20T00:00:00+00:00"}
        for fid in omitted:
            record=queue["tasks"][f"REMEDIATE-FINDING-{fid}"]; record["definition"]["finding_binding"]["scope_disposition"]="report_only_unbound"; record["definition"]["required"]=False; record["status"]="SKIPPED"; record["result"]={"outcome":"SKIPPED","evidence_refs":["report_only_unbound"]}; queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"].remove(f"REMEDIATE-FINDING-{fid}")

    def test_default_still_requires_all_actionable_findings(self):
        queue=self.queue()
        with tempfile.TemporaryDirectory() as td:
            target=(Path(td)/"target"); target.write_text("x"); target=target.resolve(); row={"finding_id":self.IDS[0],"target_realpaths":[str(target)],"current_pre_hashes":{str(target):QUEUE.sha256_path(target)},"compensation_scope":"one"}
            with self.assertRaisesRegex(QUEUE.QueueError,"cover every actionable Finding"):
                QUEUE.apply_target_bindings(queue,[row])

    def test_selected_only_binding_keeps_omitted_report_only(self):
        queue=self.queue(); self.bind_scope(queue)
        with tempfile.TemporaryDirectory() as td:
            target=(Path(td)/"target"); target.write_text("x"); target=target.resolve(); row={"finding_id":self.IDS[0],"target_realpaths":[str(target)],"current_pre_hashes":{str(target):QUEUE.sha256_path(target)},"compensation_scope":"one"}; QUEUE.apply_target_bindings(queue,[row])
        omitted=queue["tasks"][f"REMEDIATE-FINDING-{self.IDS[1]}"]; self.assertEqual(omitted["status"],"SKIPPED"); self.assertIsNone(omitted["approval"]); self.assertIsNone(omitted["lease"]); self.assertNotIn(f"REMEDIATE-FINDING-{self.IDS[1]}",queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"])

    def test_scope_partition_replay_legacy_and_authority_fail_closed(self):
        queue=self.queue(); self.bind_scope(queue); self.assertIsNotNone(QUEUE.validate_prebinding_finding_scope(queue)); queue["prebinding_finding_scope"]["selected_finding_ids"]=[self.IDS[0],self.IDS[1]]
        with self.assertRaises(QUEUE.QueueError): QUEUE.validate_prebinding_finding_scope(queue)
        queue=self.queue(); self.bind_scope(queue); queue["approval_contract_version"]=QUEUE.APPROVAL_CONTRACT_LEGACY
        with self.assertRaisesRegex(QUEUE.QueueError,"current REMEDIATE queue"): QUEUE.validate_prebinding_finding_scope(queue)


class PrebindingPublicOperationRegression(unittest.TestCase):
    def test_public_packet_binding_and_fail_closed_matrix(self):
        helper=PrebindingFindingScopeRegression("test_default_still_requires_all_actionable_findings")
        def attempt(mutator=None, mode=0o600, symlink=False):
            with tempfile.TemporaryDirectory() as td:
                root=Path(td).resolve(); qpath=root/"queue.json"; ppath=root/"packet.json"; queue=helper.queue(); queue.update({"schema_version":QUEUE.QUEUE_SCHEMA,"revision":7,"current_stage":"REMEDIATE","state":"RUNNING","plan_digest":None,"target_bindings_digest":None,"prebinding_finding_scope":None,"events":[],"stage_history":[],"counts":{},"project_root":"/tmp","catalog_path":"/tmp/catalog"}); queue["tasks"]["REMEDIATE-INGEST-FINDINGS"]={"status":"SUCCEEDED"}; queue["tasks"]["REMEDIATE-PLAN"]={"status":"READY"}; dump(qpath,queue); qpath.chmod(0o600)
                packet={"schema_version":QUEUE.PREBINDING_SCOPE_SCHEMA,"operation":QUEUE.PREBINDING_SCOPE_OPERATION,"decision":"scope_selected","owner_role":"rule-governor","rationale":"bounded","queue_id":queue["queue_id"],"run_id":queue["run_id"],"queue_path":str(qpath),"binding_revision":7,"queue_sha256":QUEUE.sha256_file(qpath),"catalog_sha256":queue["catalog_sha256"],"engine_sha256":QUEUE.engine_sha256(),"audit_id":"audit-current","artifact_set_sha256":"a"*64,"finding_snapshot_sha256":"b"*64,"selected_finding_ids":[helper.IDS[0]],"omitted_finding_ids":[helper.IDS[1]],"issued_at":"2026-08-20T00:00:00+00:00","expires_on_drift":True,"mutation_authority":False,"approval_authority":False,"sensitive_data_included":False,"raw_session_content_included":False}; mutator and mutator(packet); dump(ppath,packet); ppath.chmod(mode)
                if symlink:
                    real=root/"real.json"; real.write_bytes(ppath.read_bytes()); real.chmod(0o600); ppath.unlink(); ppath.symlink_to(real)
                before=qpath.read_bytes()
                def atomic(path,value,**kwargs): path.write_bytes(QUEUE.canonical_json(value)); path.chmod(0o600)
                try:
                    with mock.patch.object(QUEUE,"validate_queue_data",return_value={}),mock.patch.object(QUEUE,"refresh",return_value=None),mock.patch.object(QUEUE,"record_stage_progression",return_value=0),mock.patch.object(QUEUE,"atomic_write",side_effect=atomic): result=QUEUE.bind_prebinding_scope(qpath,ppath,7)
                    return True,before,qpath.read_bytes(),result
                except Exception: return False,before,qpath.read_bytes(),None
        ok,_,_,result=attempt(); self.assertTrue(ok); self.assertEqual(result["prebinding_finding_scope"]["decision"],"scope_selected")
        mutations=[lambda p:p.update(binding_revision=6),lambda p:p.update(queue_sha256="0"*64),lambda p:p.update(catalog_sha256="0"*64),lambda p:p.update(engine_sha256="0"*64),lambda p:p.update(audit_id="audit-wrong"),lambda p:p.update(artifact_set_sha256="0"*64),lambda p:p.update(finding_snapshot_sha256="0"*64),lambda p:p.update(decision="approved"),lambda p:p.update(owner_role="other"),lambda p:p.update(approval_authority=True),lambda p:p.update(selected_finding_ids=[]),lambda p:p.update(omitted_finding_ids=[]),lambda p:p.update(selected_finding_ids=[helper.IDS[0],helper.IDS[1]],omitted_finding_ids=[helper.IDS[1]])]
        for mutate in mutations:
            ok,before,after,_=attempt(mutate); self.assertFalse(ok); self.assertEqual(after,before)
        for kwargs in ({"mode":0o644},{"symlink":True}):
            ok,before,after,_=attempt(**kwargs); self.assertFalse(ok); self.assertEqual(after,before)


class PrebindingFullQueueIntegration(QueueCase):
    def write_audit_artifacts(self, directory: Path) -> None:
        super().write_audit_artifacts(directory)
        rows=[]
        for fid,domain in (("G01-SCOPE-A","G01"),("G05-SCOPE-B","G05")):
            rows.append({"id":fid,"domain":domain,"severity":"medium","status":"open","scope":"global-runtime","evidence":["EV-SYNTHETIC"],"risk":"risk","root_cause":"cause","recommended_fix":"fix","action_class":"approval_required","owner":"owner","verification":"verify"})
        (directory/"FINDINGS.jsonl").write_text("".join(json.dumps(row)+"\n" for row in rows),encoding="utf-8")

    def test_full_queue_roundtrip_and_failure_atomicity(self):
        builder=lambda project,state:[sys.executable,"-c","pass"]
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS,{name:builder for name in QUEUE.HANDLER_BUILDERS}):
            audit=self.complete_audit_queue()
            post=self.root/"PAISHU-Codex-Global-Audit-20260718-230001"; authorization=self.continuation_authorization(audit,post); queue=QUEUE.continue_to_remediate(self.queue_path,post,authorization,audit["revision"])
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS,{name:builder for name in QUEUE.HANDLER_BUILDERS}):
            queue=QUEUE.enqueue_findings(self.queue_path,Path(queue["audit_directory"])/"FINDINGS.jsonl",queue["revision"])
            packet={"schema_version":QUEUE.PREBINDING_SCOPE_SCHEMA,"operation":QUEUE.PREBINDING_SCOPE_OPERATION,"decision":"scope_selected","owner_role":"rule-governor","rationale":"single finding","queue_id":queue["queue_id"],"run_id":queue["run_id"],"queue_path":str(self.queue_path),"binding_revision":queue["revision"],"queue_sha256":QUEUE.sha256_file(self.queue_path),"catalog_sha256":queue["catalog_sha256"],"engine_sha256":QUEUE.engine_sha256(),"audit_id":queue["audit_lineage"]["audit_id"],"artifact_set_sha256":queue["audit_lineage"]["artifact_set_sha256"],"finding_snapshot_sha256":queue["finding_snapshot_sha256"],"selected_finding_ids":["G01-SCOPE-A"],"omitted_finding_ids":["G05-SCOPE-B"],"issued_at":QUEUE.now(),"expires_on_drift":True,"mutation_authority":False,"approval_authority":False,"sensitive_data_included":False,"raw_session_content_included":False}; packet_path=self.root/"scope.json";dump(packet_path,packet);packet_path.chmod(0o600)
            frozen=self.queue_path.read_bytes(); stale=dict(packet);stale["binding_revision"]-=1;stale_path=self.root/"stale.json";dump(stale_path,stale);stale_path.chmod(0o600)
            with self.assertRaises(QUEUE.QueueError):QUEUE.bind_prebinding_scope(self.queue_path,stale_path,queue["revision"])
            self.assertEqual(self.queue_path.read_bytes(),frozen)
            queue=QUEUE.bind_prebinding_scope(self.queue_path,packet_path,queue["revision"]);self.assertTrue(QUEUE.validate_queue_for_readonly_cli(self.queue_path)["ok"]);self.assertEqual(queue["revision"],audit["revision"]+3);self.assertEqual(queue["events"][-1]["event"],"PREBINDING_FINDING_SCOPE_BOUND")
            omitted=queue["tasks"]["REMEDIATE-FINDING-G05-SCOPE-B"];self.assertEqual(omitted["status"],"SKIPPED");self.assertNotIn("REMEDIATE-FINDING-G05-SCOPE-B",queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"])
            for operation in (lambda:QUEUE.claim_task(self.queue_path,"REMEDIATE-FINDING-G05-SCOPE-B","x",10,queue["revision"]),lambda:QUEUE.execute_task(self.queue_path,"REMEDIATE-FINDING-G05-SCOPE-B",queue["revision"])):
                with self.assertRaises(QUEUE.QueueError):operation()
            queue=self.complete("REMEDIATE-PLAN");target=(self.root/"target");target.write_text("x");target=target.resolve();result_path=self.root/"bindings.json";value=result("REMEDIATE-TARGET-BINDINGS");value["finding_bindings"]=[{"finding_id":"G01-SCOPE-A","target_realpaths":[str(target)],"current_pre_hashes":{str(target):QUEUE.sha256_path(target)},"compensation_scope":"one"}];QUEUE.claim_task(self.queue_path,"REMEDIATE-TARGET-BINDINGS","x",60,queue["revision"]);queue=QUEUE.load_queue(self.queue_path);dump(result_path,value);queue=QUEUE.complete_task(self.queue_path,"REMEDIATE-TARGET-BINDINGS",result_path,queue["revision"]);self.assertTrue(QUEUE.validate_queue_for_readonly_cli(self.queue_path)["ok"]);self.assertTrue(queue["tasks"]["REMEDIATE-FINDING-G01-SCOPE-A"]["definition"]["finding_binding"]["targets_bound"])


class PrebindingApprovalGateIntegration(PrebindingFullQueueIntegration):
    def setUp(self):
        super().setUp()
        self.handler_patch=None

    def tearDown(self):
        if self.handler_patch is not None:
            self.handler_patch.stop()
        super().tearDown()

    def prepare_scoped_queue(self, *, bind_slice=True):
        builder=lambda project,state:[sys.executable,"-c","pass"]
        self.handler_patch=mock.patch.dict(QUEUE.HANDLER_BUILDERS,{name:builder for name in QUEUE.HANDLER_BUILDERS})
        self.handler_patch.start()
        with mock.patch.dict(QUEUE.HANDLER_BUILDERS,{name:builder for name in QUEUE.HANDLER_BUILDERS}):
            audit=self.complete_audit_queue();post=self.root/"PAISHU-Codex-Global-Audit-20260718-230001";authorization=self.continuation_authorization(audit,post);queue=QUEUE.continue_to_remediate(self.queue_path,post,authorization,audit["revision"]);queue=QUEUE.enqueue_findings(self.queue_path,Path(queue["audit_directory"])/"FINDINGS.jsonl",queue["revision"])
        packet={"schema_version":QUEUE.PREBINDING_SCOPE_SCHEMA,"operation":QUEUE.PREBINDING_SCOPE_OPERATION,"decision":"scope_selected","owner_role":"rule-governor","rationale":"single finding","queue_id":queue["queue_id"],"run_id":queue["run_id"],"queue_path":str(self.queue_path),"binding_revision":queue["revision"],"queue_sha256":QUEUE.sha256_file(self.queue_path),"catalog_sha256":queue["catalog_sha256"],"engine_sha256":QUEUE.engine_sha256(),"audit_id":queue["audit_lineage"]["audit_id"],"artifact_set_sha256":queue["audit_lineage"]["artifact_set_sha256"],"finding_snapshot_sha256":queue["finding_snapshot_sha256"],"selected_finding_ids":["G01-SCOPE-A"],"omitted_finding_ids":["G05-SCOPE-B"],"issued_at":QUEUE.now(),"expires_on_drift":True,"mutation_authority":False,"approval_authority":False,"sensitive_data_included":False,"raw_session_content_included":False};packet_path=self.root/"scope.json";dump(packet_path,packet);packet_path.chmod(0o600);queue=QUEUE.bind_prebinding_scope(self.queue_path,packet_path,queue["revision"]);queue=self.complete("REMEDIATE-PLAN");target=(self.root/"target");target.write_text("x");target=target.resolve();bindings=result("REMEDIATE-TARGET-BINDINGS");bindings["finding_bindings"]=[{"finding_id":"G01-SCOPE-A","target_realpaths":[str(target)],"current_pre_hashes":{str(target):QUEUE.sha256_path(target)},"compensation_scope":"one"}];bindings_path=self.root/"bindings.json";dump(bindings_path,bindings);queue=QUEUE.claim_task(self.queue_path,"REMEDIATE-TARGET-BINDINGS","x",60,queue["revision"]);queue=QUEUE.complete_task(self.queue_path,"REMEDIATE-TARGET-BINDINGS",bindings_path,queue["revision"])
        if bind_slice:
            parent=queue["tasks"]["REMEDIATE-FINDING-G01-SCOPE-A"]["definition"]["finding_binding"]
            request={"schema_version":QUEUE.PHASE_SLICE_REQUEST_SCHEMA,"queue_id":queue["queue_id"],"binding_revision":queue["revision"],"plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],"engine_sha256":QUEUE.engine_sha256(),"parent_finding_id":"G01-SCOPE-A","parent_binding_digest":QUEUE.parent_finding_binding_digest(parent),"creator":"rule-governor","rationale":"selected A4 slice","issued_at":QUEUE.now(),"remediation_authority":False,"sensitive_data_included":False,"raw_session_content_included":False,"slices":[{"phase":"A4","user_action_class":"A2","target_realpaths":[str(target)],"resource_ids":[]}]};request_path=self.root/"slices.json";dump(request_path,request);request_path.chmod(0o600);queue,_=QUEUE.bind_phase_slices(self.queue_path,request_path,queue["revision"])
        return queue,target

    def approval(self, queue):
        engine=Path(QUEUE.__file__).resolve();bundle={"schema_version":QUEUE.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"plan":{"schema_version":QUEUE.PLAN_AUTHORIZATION_BUNDLE_SCHEMA,"operation":"approve-selected-scope","action_class":"A3","plan_digest":queue["plan_digest"],"queue_binding":{"queue_id":queue["queue_id"],"queue_path":str(self.queue_path),"queue_revision":queue["revision"],"queue_sha256":QUEUE.sha256_file(self.queue_path),"catalog_sha256":queue["catalog_sha256"],"queue_plan_digest":queue["plan_digest"],"queue_target_bindings_digest":queue["target_bindings_digest"],"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"]},"scope":{"portable_only":True,"live":False,"memory":False,"current":False,"delete":False,"install":False,"sync":False,"queue_mutation":False,"remediation_apply":False,"post_audit_generator":False},"targets":[{"realpath":str(engine),"pre_sha256":QUEUE.sha256_file(engine),"pre_mode":stat.S_IMODE(engine.stat().st_mode),"target_parent_directory":None}],"implementation":["record selected plan"],"verification":["selected scope only"]},"authorization":{"status":"approved","decision":"approved","reason":"test","plan_digest":queue["plan_digest"],"authorization_digest":"a"*64}};bundle_path=self.root/"bundle.json";dump(bundle_path,bundle);bundle_path.chmod(0o600);approval={"schema_version":QUEUE.APPROVAL_SCHEMA,"task_id":"REMEDIATE-APPROVAL-GATE","decision":"approved","approver":"rule-governor","rationale":"selected scope","queue_id":queue["queue_id"],"catalog_sha256":queue["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":queue["revision"],"plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],"issued_at":QUEUE.now(),"sensitive_data_included":False,"raw_session_content_included":False,"engine_sha256":QUEUE.engine_sha256(),"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"],"plan_authorization_bundle_path":str(bundle_path),"plan_authorization_bundle_sha256":QUEUE.sha256_file(bundle_path)};approval_path=self.root/"approval.json";dump(approval_path,approval);approval_path.chmod(0o600);return approval_path

    def test_selected_approval_gate_passes_with_omitted_report_only(self):
        queue,_=self.prepare_scoped_queue();child=queue["phase_slice_bindings"][0];child_task=QUEUE.phase_slice_task_id(child["parent_finding_id"],child["slice_id"]);partial={"schema_version":QUEUE.PARTIAL_REMEDIATION_SCOPE_SCHEMA,"finding_ids":["G01-SCOPE-A"],"phase_slice_task_ids":[child_task]};validated=QUEUE.validate_partial_remediation_scope(partial,queue);self.assertEqual(validated["finding_ids"],["G01-SCOPE-A"])
        with self.assertRaises(QUEUE.QueueError):QUEUE.validate_partial_remediation_scope({"schema_version":QUEUE.PARTIAL_REMEDIATION_SCOPE_SCHEMA,"finding_ids":["G05-SCOPE-B"],"phase_slice_task_ids":[]},queue)
        approval=self.approval(queue);self.assertEqual(approval.read_text().count(queue["plan_digest"]),1);self.assertEqual(approval.read_text().count(queue["target_bindings_digest"]),1);queue=QUEUE.approve_task(self.queue_path,"REMEDIATE-APPROVAL-GATE",approval,queue["revision"]);self.assertEqual(queue["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"],"SUCCEEDED");self.assertEqual(len(queue["phase_slice_bindings"]),1);self.assertEqual(queue["phase_slice_bindings"][0]["parent_finding_id"],"G01-SCOPE-A");self.assertFalse(any(row["parent_finding_id"]=="G05-SCOPE-B" for row in queue["phase_slice_bindings"]));self.assertTrue(QUEUE.validate_queue_for_readonly_cli(self.queue_path)["ok"])

    def test_selected_still_requires_phase_slice(self):
        queue,_=self.prepare_scoped_queue(bind_slice=False);before=self.queue_path.read_bytes();approval=self.approval(queue)
        with self.assertRaises(QUEUE.QueueError):QUEUE.approve_task(self.queue_path,"REMEDIATE-APPROVAL-GATE",approval,queue["revision"])
        self.assertEqual(before,self.queue_path.read_bytes());self.assertEqual(queue["revision"],QUEUE.load_queue(self.queue_path)["revision"])

    def test_omitted_public_entrypoints_and_barrier_fail_closed(self):
        queue,_=self.prepare_scoped_queue();omitted="REMEDIATE-FINDING-G05-SCOPE-B";self.assertNotIn(omitted,queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]);before=self.queue_path.read_bytes()
        for call in (lambda:QUEUE.claim_task(self.queue_path,omitted,"x",10,queue["revision"]),lambda:QUEUE.execute_task(self.queue_path,omitted,queue["revision"]),lambda:QUEUE.approve_task(self.queue_path,omitted,self.approval(queue),queue["revision"])):
            with self.assertRaises(QUEUE.QueueError):call()
            self.assertEqual(before,self.queue_path.read_bytes())

    def test_post_audit_preserves_omitted_evidence(self):
        queue,_=self.prepare_scoped_queue();approval=self.approval(queue);queue=QUEUE.approve_task(self.queue_path,"REMEDIATE-APPROVAL-GATE",approval,queue["revision"]);omitted=queue["tasks"]["REMEDIATE-FINDING-G05-SCOPE-B"];self.assertEqual(omitted["definition"]["finding_binding"]["scope_disposition"],"report_only_unbound");self.assertIn("report_only_unbound",omitted["result"]["evidence_refs"]);self.assertEqual(queue["prebinding_finding_scope"]["omitted_finding_ids"],["G05-SCOPE-B"])

    def test_default_and_tampered_scope_fail_closed(self):
        helper=PrebindingFindingScopeRegression("test_default_still_requires_all_actionable_findings");queue=helper.queue();self.assertEqual(set(QUEUE.selected_actionable_finding_records(queue)),set(helper.IDS));helper.bind_scope(queue);self.assertEqual(set(QUEUE.selected_actionable_finding_records(queue)),{helper.IDS[0]});queue["prebinding_finding_scope"]["selected_finding_ids"]=[helper.IDS[0],helper.IDS[1]]
        with self.assertRaises(QUEUE.QueueError):QUEUE.selected_actionable_finding_records(queue)


class ExternalReceiptAdoptionIntegration(PrebindingApprovalGateIntegration):
    def setup_adoption(self, *, apply_post=True):
        queue,target=self.prepare_scoped_queue();gate=self.approval(queue);queue=QUEUE.approve_task(self.queue_path,"REMEDIATE-APPROVAL-GATE",gate,queue["revision"]);queue=self.complete("REMEDIATE-PREHASH-CHECK");child_id=next(k for k in queue["tasks"] if k.startswith("REMEDIATE-SLICE-"));binding=queue["tasks"][child_id]["definition"]["phase_slice_binding"]
        approval={"schema_version":QUEUE.APPROVAL_SCHEMA,"task_id":child_id,"decision":"approved","approver":"rule-governor","rationale":"external apply","queue_id":queue["queue_id"],"catalog_sha256":queue["catalog_sha256"],"target_mode":"REMEDIATE","binding_revision":queue["revision"],"plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],"issued_at":QUEUE.now(),"sensitive_data_included":False,"raw_session_content_included":False,"engine_sha256":QUEUE.engine_sha256(),"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"],"audit_id":binding["audit_id"],"artifact_set_sha256":binding["artifact_set_sha256"],"finding_snapshot_sha256":binding["finding_snapshot_sha256"],"idempotency_key":binding["idempotency_key"],"parent_finding_id":binding["parent_finding_id"],"slice_id":binding["slice_id"],"phase":binding["phase"],"user_action_class":binding["user_action_class"],"parent_binding_digest":binding["parent_binding_digest"],"slice_plan_digest":binding["slice_plan_digest"],"slice_prehash_digest":binding["slice_prehash_digest"],"target_realpaths":binding["target_realpaths"],"current_pre_hashes":binding["current_pre_hashes"]};ap=self.root/"slice-approval.json";dump(ap,approval);ap.chmod(0o600);queue=QUEUE.approve_task(self.queue_path,child_id,ap,queue["revision"])
        source=self.root/"portable-source";source.write_text("post");source.chmod(0o600);auth=self.root/"external-auth.json";dump(auth,{"approved":True,"targets":[str(target)]});auth.chmod(0o600);post={"target_realpath":str(target),"post_sha256":QUEUE.sha256_file(source),"post_mode":0o600,"post_size":source.stat().st_size};receipt=self.root/"receipt.json";dump(receipt,{"schema_version":QUEUE.EXTERNAL_RECEIPT_SCHEMA,"authorization_sha256":QUEUE.sha256_file(auth),"queue_id":queue["queue_id"],"target_bindings_digest":queue["target_bindings_digest"],"live_mutated":True,"global_agents_mutated":False,"other_agent_files_mutated":False,"skills_mutated":False,"memory_mutated":False,"current_mutated":False,"cleanup_mutated":False,"targets":[post]});receipt.chmod(0o600)
        if apply_post:target.write_bytes(source.read_bytes());target.chmod(0o600)
        packet={"schema_version":QUEUE.EXTERNAL_RECEIPT_ADOPTION_SCHEMA,"operation":QUEUE.EXTERNAL_RECEIPT_ADOPTION_OPERATION,"decision":"evidence_adopted","queue_id":queue["queue_id"],"queue_path":str(self.queue_path),"binding_revision":queue["revision"],"queue_sha256":QUEUE.sha256_file(self.queue_path),"catalog_sha256":queue["catalog_sha256"],"engine_sha256":QUEUE.engine_sha256(),"audit_id":queue["audit_lineage"]["audit_id"],"artifact_set_sha256":queue["audit_lineage"]["artifact_set_sha256"],"finding_snapshot_sha256":queue["finding_snapshot_sha256"],"plan_digest":queue["plan_digest"],"target_bindings_digest":queue["target_bindings_digest"],"phase_slice_bindings_digest":queue["phase_slice_bindings_digest"],"task_id":child_id,"slice_id":binding["slice_id"],"slice_plan_digest":binding["slice_plan_digest"],"slice_prehash_digest":binding["slice_prehash_digest"],"original_pre_hashes":binding["current_pre_hashes"],"current_posts":[post],"portable_sources":[{"target_realpath":str(target),"source_realpath":str(source),"source_sha256":QUEUE.sha256_file(source),"source_mode":0o600,"source_size":source.stat().st_size}],"approval_sha256":QUEUE.sha256_bytes(QUEUE.canonical_json(queue["tasks"][child_id]["approval"])),"external_executor_sha256":"e"*64,"authorization_path":str(auth),"authorization_sha256":QUEUE.sha256_file(auth),"receipt_path":str(receipt),"receipt_sha256":QUEUE.sha256_file(receipt),"receipt_schema":QUEUE.EXTERNAL_RECEIPT_SCHEMA,"platform_permission_evidence_sha256":"p".replace("p","f")*64,"one_time":True,"replay_key":"","approval_authority":False,"mutation_authority":False,"sensitive_data_included":False,"raw_session_content_included":False};packet["replay_key"]=QUEUE.sha256_bytes(QUEUE.canonical_json({"queue_id":queue["queue_id"],"revision":queue["revision"],"task_id":child_id,"receipt_sha256":packet["receipt_sha256"],"authorization_sha256":packet["authorization_sha256"]}));pp=self.root/"adopt.json";dump(pp,packet);pp.chmod(0o600);return queue,child_id,pp,target,packet

    def test_positive_exact_adoption(self):
        queue,child,packet,_,_=self.setup_adoption();queue=QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"]);self.assertEqual(queue["tasks"][child]["status"],"SUCCEEDED");self.assertIn(queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["status"],{"READY","SUCCEEDED"});self.assertTrue(QUEUE.validate_queue_for_readonly_cli(self.queue_path)["ok"])
    def test_binding_and_evidence_drift_fail_closed(self):
        queue,_,packet,_,value=self.setup_adoption();before=self.queue_path.read_bytes()
        for field in ("queue_sha256","receipt_sha256","authorization_sha256","task_id"):
            altered=dict(value);altered[field]="0"*64;dump(packet,altered);packet.chmod(0o600)
            with self.assertRaises(QUEUE.QueueError):QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"])
            self.assertEqual(before,self.queue_path.read_bytes())
    def test_target_state_fail_closed(self):
        queue,_,packet,target,_=self.setup_adoption(apply_post=False);before=self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"])
        self.assertEqual(before,self.queue_path.read_bytes());target.write_text("third-party")
        with self.assertRaises(QUEUE.QueueError):QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"])
    def test_lease_result_replay_fail_closed(self):
        queue,_,packet,_,_=self.setup_adoption();queue=QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"]);before=self.queue_path.read_bytes()
        with self.assertRaises(QUEUE.QueueError):QUEUE.adopt_external_receipt(self.queue_path,packet,queue["revision"])
        self.assertEqual(before,self.queue_path.read_bytes())
    def test_omitted_and_default_scope_invariants(self):
        queue,_,_,_,_=self.setup_adoption();omitted=queue["tasks"]["REMEDIATE-FINDING-G05-SCOPE-B"];self.assertEqual(omitted["status"],"SKIPPED");self.assertIsNone(omitted["approval"]);helper=PrebindingFindingScopeRegression("test_default_still_requires_all_actionable_findings");self.assertEqual(set(QUEUE.selected_actionable_finding_records(helper.queue())),set(helper.IDS))




if __name__ == "__main__":
    unittest.main()
