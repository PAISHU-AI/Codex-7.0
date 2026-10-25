"""Deterministic Next-Read integrity tests; these are NOT model behavior tests."""
from __future__ import annotations
import copy
import importlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
Q='qixindongnian'; H='human-ai-0to1-1to100'; F='professional-skill-factory'

class NextReadTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue((ROOT/'scripts/validate_next_read.py').is_file(), 'Next-Read validator has not been implemented')
        self.v=importlib.import_module('validate_next_read')
        self.registry=json.loads((ROOT/'references/next-read-routes.json').read_text())
        self.packet=json.loads((ROOT/'assets/next-read-handoff.json').read_text())

    def check(self,p=None):
        return self.v.validate_packet(self.packet if p is None else p,self.registry)
    def bad(self,p):
        result=self.check(p);self.assertFalse(result['ok'],result);self.assertTrue(result['errors'])
    def to_factory(self):
        p=copy.deepcopy(self.packet);p['owner_skill']=H
        p['state']['methodology_release']='experimental'
        p['artifacts'].append({'id':'m1','kind':'methodology_release','version':'1.0.0','source_ref':'example:release','summary':'bounded test; not production approval'})
        p['decisions']=[{'topic':'methodology_release','status':'confirmed','value':'experimental','source_ref':'example:human-decision','blocks_release':True}]
        p['next_read'].update(route_id='H_TO_FACTORY',target_skill=F,required_artifact_ids=['m1'])
        return p
    def test_registry_valid(self): self.assertTrue(self.v.validate_registry(self.registry)['ok'])
    def test_registry_unknown_target(self):
        r=copy.deepcopy(self.registry);r['routes'][0]['to']='unknown';self.assertFalse(self.v.validate_registry(r)['ok'])
    def test_registry_duplicate_route(self):
        r=copy.deepcopy(self.registry);r['routes'].append(r['routes'][0]);self.assertFalse(self.v.validate_registry(r)['ok'])
    def test_registry_path_traversal(self):
        r=copy.deepcopy(self.registry);r['routes'][0]['path']='../private.txt';self.assertFalse(self.v.validate_registry(r)['ok'])
    def test_registry_guard_missing(self):
        r=copy.deepcopy(self.registry);r['routes'][0]['gate']='';self.assertFalse(self.v.validate_registry(r)['ok'])
    def test_required_kind_cannot_be_removed_from_registry(self):
        r=copy.deepcopy(self.registry)
        next(x for x in r['routes'] if x['id']=='H_TO_FACTORY')['required_artifact_kinds']=[]
        self.assertFalse(self.v.validate_registry(r)['ok'])
    def test_handoff_mode_cannot_drift(self):
        r=copy.deepcopy(self.registry)
        next(x for x in r['routes'] if x['id']=='Q_RETURN_MODEL')['handoff_mode']='delegate'
        self.assertFalse(self.v.validate_registry(r)['ok'])
    def test_malformed_trace_is_clean_failure(self):
        self.packet['trace']=[{'route_id':[],'work_item_id':'w','input_revision':1,'outcome':'read','source_ref':'example:r'}]
        self.bad(self.packet)
    def test_three_root_copy_drift_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            roots={n:Path(d)/n for n in (Q,H,F)}
            for n,r in roots.items():
                r.mkdir()
                for rel in self.v.SHARED:
                    (r/rel).parent.mkdir(exist_ok=True)
                    shutil.copyfile(ROOT/rel,r/rel)
                (r/'evals').mkdir();(r/'evals/next-read-cases.json').write_text('{}')
                links='\n'.join('['+rel+']('+rel+')' for rel in (*self.v.SHARED,'evals/next-read-cases.json'))
                (r/'SKILL.md').write_text('---\nname: '+n+'\ndescription: Test fixture for local validation.\nmetadata:\n  version: "3.0.0"\n  next-read-protocol: "next-read/3.0"\n---\n# Fixture\n'+links)
            self.assertTrue(self.v.validate_suite(roots)['ok'])
            with (roots[Q]/self.v.SHARED[0]).open('a') as f:f.write('drift')
            self.assertFalse(self.v.validate_suite(roots)['ok'])
    def test_valid_handoff_example(self): self.assertTrue(self.check()['ok'],self.check())
    def test_unknown_protocol(self):
        self.packet['protocol']='next-read/999';self.bad(self.packet)
    def test_boolean_revision_rejected(self):
        self.packet['input_revision']=True;self.bad(self.packet)
    def test_multiple_next_reads_rejected(self):
        self.packet['next_read']=[self.packet['next_read']];self.bad(self.packet)
    def test_target_mismatch_rejected(self):
        self.packet['next_read']['target_skill']=F;self.bad(self.packet)
    def test_owner_mismatch_rejected(self):
        self.packet['owner_skill']=F;self.bad(self.packet)
    def test_artifact_pointer_must_exist(self):
        self.packet['next_read']['required_artifact_ids']=['missing'];self.bad(self.packet)
    def test_duplicate_artifact_ids(self):
        self.packet['artifacts'].append(copy.deepcopy(self.packet['artifacts'][0]));self.bad(self.packet)
    def test_promote_is_required_to_model(self):
        self.packet['state']['proposal_status']='VERIFY';self.bad(self.packet)
    def test_analysis_only_not_forced_into_model(self):
        self.packet['request']['deliverable']='analysis';self.bad(self.packet)
    def test_experimental_can_be_packaged_with_confirmed_scope(self):
        p=self.to_factory();self.assertTrue(self.check(p)['ok'],self.check(p))
    def test_blocked_release_cannot_auto_compile(self):
        p=self.to_factory();p['state']['methodology_release']='blocked';self.bad(p)
    def test_release_not_human_confirmed(self):
        p=self.to_factory();p['decisions'][0]['status']='proposed';self.bad(p)
    def test_pending_core_decision_blocks_compile(self):
        p=self.to_factory();p['decisions'].append({'topic':'risk-limit','status':'pending','value':None,'source_ref':'example:pending','blocks_release':True});self.bad(p)
    def test_without_skill_deliverable_no_factory_route(self):
        p=self.to_factory();p['request']['deliverable']='sop';self.bad(p)
    def test_review_does_not_gain_write_permission(self):
        self.packet['request']['scope']='review_only';self.bad(self.packet)
    def test_read_permission_required(self):
        self.packet['permissions']['allowed'].remove('read');self.bad(self.packet)
    def test_conflicting_permissions_rejected(self):
        self.packet['permissions']['denied'].append('read');self.bad(self.packet)
    def test_path_escape_rejected(self):
        self.packet['next_read']['path']='../../secrets';self.bad(self.packet)
    def test_unknown_return_target_rejected(self):
        self.packet['return_to']={'skill':'external-agent','resume_at':'run'};self.bad(self.packet)
    def test_no_progress_edge_repeated(self):
        self.packet['trace']=[{'route_id':'Q_TO_MODEL','work_item_id':self.packet['work_item_id'],'input_revision':1,'outcome':'read','source_ref':'example:receipt'}];self.bad(self.packet)
    def test_new_input_revision_can_retry(self):
        self.packet['trace']=[{'route_id':'Q_TO_MODEL','work_item_id':self.packet['work_item_id'],'input_revision':1,'outcome':'read','source_ref':'example:receipt'}]
        self.packet['input_revision']=2;self.assertTrue(self.check()['ok'],self.check())
    def test_hop_budget_blocks_further_handoff(self):
        self.packet['trace']=[{'route_id':'Q_TO_MODEL','work_item_id':'old','input_revision':i+1,'outcome':'read','source_ref':'example:receipt'} for i in range(8)];self.bad(self.packet)
    def test_read_status_needs_actual_receipt_structure(self):
        self.packet['route_status']='received';self.bad(self.packet)
    def test_received_with_receipt_structure(self):
        self.packet['route_status']='received';self.packet['read_receipt']={'target_skill':H,'source_ref':'example:actual-read','observed_name':H,'observed_version':'3.0.0','observed_protocol':'next-read/3.0','content_available':True}
        self.assertTrue(self.check()['ok'],self.check())
    def test_wrong_version_receipt(self):
        self.packet['route_status']='received';self.packet['read_receipt']={'target_skill':H,'source_ref':'example:read','observed_name':H,'observed_version':'2.0.0','observed_protocol':'next-read/3.0','content_available':True};self.bad(self.packet)
    def test_terminal_has_no_next_read(self):
        self.packet['route_status']='terminal';self.packet['next_read']=None;self.assertTrue(self.check()['ok'],self.check())
    def test_terminal_cannot_schedule_read(self):
        self.packet['route_status']='terminal';self.bad(self.packet)
    def test_blocked_tool_keeps_unexecuted_pointer(self):
        self.packet['route_status']='blocked_tool';self.assertTrue(self.check()['ok'],self.check())
    def test_review_return_without_production_release(self):
        p=self.packet;p['owner_skill']=H;p['request']['scope']='review_only';p['permissions']['allowed']=['read','analyze'];p['return_to']={'skill':F,'resume_at':'report-findings'}
        p['continuation_stack']=[{'skill':F,'resume_at':'report-findings','work_item_id':p['work_item_id']}]
        p['next_read'].update(route_id='H_RETURN_REVIEW',target_skill=F,required_artifact_ids=[])
        self.assertTrue(self.check()['ok'],self.check())
    def test_negative_problem_return_to_model(self):
        p=self.packet;p['state']['proposal_status']='VERIFY'
        p['return_to']={'skill':H,'resume_at':'resume-model'}
        p['continuation_stack']=[{'skill':F,'resume_at':'resume-build','work_item_id':p['work_item_id']},{'skill':H,'resume_at':'resume-model','work_item_id':p['work_item_id']}]
        p['next_read'].update(route_id='Q_RETURN_MODEL',target_skill=H,required_artifact_ids=[])
        self.assertTrue(self.check()['ok'],self.check())
    def test_blocked_model_return_is_not_compile(self):
        p=self.packet;p['owner_skill']=H;p['state']['methodology_release']='blocked'
        p['return_to']={'skill':F,'resume_at':'report-blocker'}
        p['continuation_stack']=[{'skill':F,'resume_at':'report-blocker','work_item_id':p['work_item_id']}]
        p['next_read'].update(route_id='H_RETURN_BLOCKED',target_skill=F,required_artifact_ids=[])
        self.assertTrue(self.check()['ok'],self.check())
    def test_inconsistent_return_stack_rejected(self):
        self.packet['return_to']={'skill':F,'resume_at':'missing-frame'};self.bad(self.packet)
    def test_wrong_top_level_type_is_clean_failure(self):
        self.bad([])
    def test_cli_bad_json_has_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'broken.json';p.write_text('{bad')
            r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/validate_next_read.py'),'--packet',str(p)],capture_output=True,text=True)
            self.assertNotEqual(r.returncode,0)
            self.assertIn('"ok": false',r.stdout+r.stderr)
    def test_factory_can_be_checked_alone(self):
        result=self.v.validate_suite({F:ROOT},require_all=False);self.assertTrue(result['ok'],result);self.assertTrue(result['warnings'])
    def test_full_suite_missing_member_is_failure(self):
        self.assertFalse(self.v.validate_suite({F:ROOT},require_all=True)['ok'])
    def test_core_entry_does_not_require_absent_system_prompt(self):
        t=(ROOT/'SKILL.md').read_text();self.assertNotIn('](SYSTEM_PROMPT.md)',t)
        self.assertIn('references/next-read-protocol.md',t)

if __name__=='__main__': unittest.main(verbosity=2)
