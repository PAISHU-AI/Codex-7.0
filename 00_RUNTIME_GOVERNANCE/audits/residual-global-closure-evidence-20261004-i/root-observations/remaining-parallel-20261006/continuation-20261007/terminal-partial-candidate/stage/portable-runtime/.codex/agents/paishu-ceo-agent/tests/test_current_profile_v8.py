import copy
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

AGENT = Path(__file__).resolve().parents[1]
BASE = AGENT
PROJECT = Path(os.environ.get("PAISHU_PROJECT_ROOT", str(AGENT.parents[3])))
sys.path.insert(0, str(AGENT / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(PROJECT / 'scripts'))
from current_profile_v8 import CurrentProfileV8, SCHEMA, ENVELOPE_SCHEMA, IMPLEMENTATIONS, ProfileError, digest
from _engine_handover_fixture_support import check_handover, packed, sha, immutable_lineage
import rights_source_selection as selector
from current_package_contract import render_condensed_runtime_memory

spec = importlib.util.spec_from_file_location('v8_candidate_queue', AGENT / 'scripts/task_queue.py')
Q = importlib.util.module_from_spec(spec); sys.modules[spec.name] = Q; spec.loader.exec_module(Q)


class CurrentProfileV8Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name).resolve()
        self.live = self.project / 'live'
        self.env = patch.dict(os.environ, {'CODEX_HOME': str(self.live)})
        self.env.start(); self.addCleanup(self.env.stop)
        for rel in IMPLEMENTATIONS:
            p = self.project / rel; p.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(PROJECT / rel, p)
        skills = self.project / 'portable-runtime/.codex/skills'
        for i in range(337):
            folder = skills / f'fixture-{i:03}'; folder.mkdir(parents=True)
            (folder / 'SKILL.md').write_text(f'---\nname: fixture-{i:03}\ndescription: fixture\n---\n')
        yp = skills / 'yonghu-preferences'; (yp / 'user-skills').mkdir(parents=True)
        (yp / 'SKILL.md').write_text('---\nname: yonghu-preferences\ndescription: fixture\n---\n')
        (yp / 'user-skills/installed-professional-skills-index.md').write_text('# Fixture index\n')
        shutil.copytree(skills, self.live / 'skills')
        for rel in [selector.REVIEW, selector.FREEZE_PATH, selector.RUNTIME]:
            p = self.project / rel; p.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(PROJECT / rel, p)
        runtime = json.loads((self.project / selector.RUNTIME).read_text())
        for key in ['live_codex_skills','portable_codex_skills','portable_canonical_skill_files','portable_canonical_top_level_skill_dirs']:
            runtime['counts'][key] = 338
        (self.project / selector.RUNTIME).write_text(json.dumps(runtime))
        note = render_condensed_runtime_memory(runtime).encode()
        row = {'path': 'CURRENT_PACKAGE_RUNTIME.md', 'type': 'file', 'mode': 420, 'size': len(note), 'sha256': digest(note)}
        manifest = json.loads((PROJECT / selector.SOURCE).read_text())
        manifest.update(rows=[row], inventory_digest=selector.sha(selector.packed([row])))
        (self.project / selector.SOURCE).write_text(json.dumps(manifest))
        now = dt.datetime.now(dt.timezone.utc)-dt.timedelta(seconds=1)
        self.policy_rel = 'governance/policy.json'; pp = self.project / self.policy_rel; pp.parent.mkdir()
        inventory = selector.selected_inventory(self.project)
        policy = {'schema_version':'paishu/rights-source-selection-v1', 'project_root':str(self.project),
            'canonical_skill_root':str(skills), 'scope':'current-internal-only', 'decision':'include_reviewed_cleanroom',
            'excluded':[], 'raw_portable_count':338, 'selected_skill_count':338,
            'selected_source_inventory_sha256':selector.sha(selector.packed(inventory)),
            'source_review_manifest_sha256':digest((self.project / selector.REVIEW).read_bytes()),
            'root_decision_sha256':selector.FREEZE, 'issued_at':now.isoformat(),
            'expires_at':(now+dt.timedelta(days=1)).isoformat(), 'mutation_authority':False}
        pp.write_text(json.dumps(policy))
        self.envelope_rel = 'governance/root-envelope.json'
        self.envelope = {'schema_version':ENVELOPE_SCHEMA, 'scope':'current-internal-only',
            'policy_relative_path':self.policy_rel, 'policy_sha256':digest(pp.read_bytes()),
            'selected_inventory_sha256':policy['selected_source_inventory_sha256'], 'selected_skill_count':338,
            'implementation_hashes':{rel:digest((self.project / rel).read_bytes()) for rel in IMPLEMENTATIONS},
            'issued_at':now.isoformat(), 'expires_at':(now+dt.timedelta(days=1)).isoformat(),
            'mutation_authority':False, 'approval_evidence_sha256':'a'*64,
            'public_distribution_authorized':False, 'host_memory_write_authorized':False}
        self.write_envelope()
        self.profile = self.open_profile()
        self.queue = {'queue_id':'fixture-queue', 'project_root':str(self.project)}
        for folder in (self.project/'portable-runtime/.codex/memories', self.live/'memories'):
            folder.mkdir(parents=True); (folder/'MEMORY.md').write_text('private fixture aggregate\n')
        snapshot = Q.current_profile_memory_snapshot(self.queue)
        pre = {}
        for target in Q._current_exact_six(self.queue):
            p = Path(target); p.parent.mkdir(parents=True, exist_ok=True); p.write_text('old fixture surface\n'); pre[target]=digest(p.read_bytes())
        self.value = {'schema_version':SCHEMA, 'agent_runtime_mutation':False, 'observed_changes':False,
            'actor_attribution':'unknown', 'before':snapshot, 'after':snapshot,
            'settlement_status':'current_profile_ready', 'successor_required':False,
            'durable_memory_union_authorized':False, 'audit_evidence_refs':['before-proof','after-proof'],
            'profile_binding':Q.v5_profile_binding(self.project, self.profile.policy()),
            'source_selection':self.profile.source_binding(), 'current_pre_hashes':pre}

    def write_envelope(self):
        p = self.project / self.envelope_rel; p.write_text(json.dumps(self.envelope)); p.chmod(0o600)
        self.envelope_hash = digest(p.read_bytes())

    def open_profile(self):
        return CurrentProfileV8(Q, self.project, self.envelope_rel, self.envelope_hash)

    def test_338_real_selector_and_live_binding_without_current_zip(self):
        archive=self.project/'输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
        archive.unlink()
        self.assertEqual(self.profile.live_binding(self.queue,self.value).selected_skill_count,338)
        self.assertFalse(archive.exists())

    def test_host_memory_never_written(self):
        files=[self.live/'memories/MEMORY.md',self.project/'portable-runtime/.codex/memories/MEMORY.md']
        before=[p.read_bytes() for p in files]
        self.profile.live_binding(self.queue,self.value); self.profile.prestate(self.queue,self.value,self.value['current_pre_hashes'])
        self.assertEqual(before,[p.read_bytes() for p in files])

    def test_self_supplied_or_missing_root_hash_rejected(self):
        with self.assertRaises(ProfileError): CurrentProfileV8(Q,self.project,self.envelope_rel,None)
        v=copy.deepcopy(self.value);v['source_selection']['root_envelope_sha256']='0'*64
        with self.assertRaises(ProfileError):self.profile.validate_settlement(v,'SUCCEEDED')

    def test_mode_0644_rejected(self):
        (self.project/self.envelope_rel).chmod(0o644)
        with self.assertRaises(ProfileError):self.open_profile()

    def test_expired_envelope_rejected(self):
        self.envelope['expires_at']='2026-01-01T00:00:00+00:00';self.write_envelope()
        with self.assertRaises(ProfileError):self.open_profile()

    def test_public_and_memory_authority_rejected(self):
        for field in ['public_distribution_authorized','host_memory_write_authorized','mutation_authority']:
            with self.subTest(field=field):
                old=self.envelope[field];self.envelope[field]=True;self.write_envelope()
                with self.assertRaises(ProfileError):self.open_profile()
                self.envelope[field]=old

    def test_policy_drift_and_missing_rejected(self):
        p=self.project/self.policy_rel;p.write_text('changed')
        with self.assertRaises(ProfileError):self.profile.recheck()
        p.unlink()
        with self.assertRaises(OSError):self.profile.recheck()

    def test_parent_traversal_and_symlink_rejected(self):
        self.envelope['policy_relative_path']='../outside.json';self.write_envelope()
        with self.assertRaises(ProfileError):self.open_profile()
        p=self.project/self.envelope_rel;p.unlink();p.symlink_to(self.project/self.policy_rel)
        with self.assertRaises(ProfileError):self.open_profile()

    def test_implementation_drift_rejected(self):
        (self.project/IMPLEMENTATIONS[0]).write_text('changed')
        with self.assertRaises(ProfileError):self.profile.recheck()

    def test_selected_source_drift_rejected(self):
        (self.project/'portable-runtime/.codex/skills/fixture-000/SKILL.md').write_text('changed')
        with self.assertRaises(ValueError):self.profile.policy()

    def test_live_source_drift_rejected(self):
        (self.live/'skills/fixture-000/SKILL.md').write_text('changed')
        with self.assertRaises(ValueError):self.profile.policy()

    def test_exact6_wrong_approval_and_changed_target_rejected(self):
        with self.assertRaises(ProfileError):self.profile.prestate(self.queue,self.value,{'wrong':'0'*64})
        p=Path(next(iter(self.value['current_pre_hashes'])));p.write_text('changed')
        with self.assertRaises(ProfileError):self.profile.prestate(self.queue,self.value,self.value['current_pre_hashes'])

    def test_memory_drift_and_duplicate_evidence_rejected(self):
        v=copy.deepcopy(self.value);v['audit_evidence_refs']=['same','same']
        with self.assertRaisesRegex(Q.QueueError, 'contains duplicates'):
            self.profile.validate_settlement(v, 'SUCCEEDED')
        (self.live/'memories/MEMORY.md').write_text('changed')
        with self.assertRaises(ProfileError):self.profile.live_binding(self.queue,self.value)

    def test_v8_dispatch_fails_until_root_context_frozen(self):
        with patch.object(Q,'V8_ROOT_PROFILE_CONTEXT',None):
            with self.assertRaises(Q.QueueError):Q.validate_fresh_memory_settlement(self.value,'SUCCEEDED')
        binding={'project_root':str(self.project),'queue_id':self.queue['queue_id'],
                 'envelope_relative_path':self.envelope_rel,'envelope_sha256':self.envelope_hash}
        with patch.object(Q,'V8_ROOT_PROFILE_CONTEXT',binding):
            self.assertEqual(Q.validate_fresh_memory_settlement(self.value,'SUCCEEDED'),self.value)
            self.assertIn('--source-selection-v3',Q.selected_build_arguments(self.value))

    def test_v7_literal_pins_and_stale_policy_still_reject_338(self):
        self.assertEqual(Q.V7_SELECTED_SKILL_COUNT,354)
        v=copy.deepcopy(self.value);v['schema_version']=Q.FRESH_MEMORY_SETTLEMENT_SCHEMA_V7
        with self.assertRaises(Q.QueueError):Q.validate_fresh_memory_settlement(v,'SUCCEEDED')


class EngineHandoverTests(unittest.TestCase):
    def setUp(self):
        self.path=Path('/private/tmp/fixture-queue.json')
        self.queue={'queue_id':'fixture','revision':3,'target_mode':'REMEDIATE','current_stage':'REMEDIATE',
            'target_bindings_digest':None,'predecessor':{'successor_engine_sha256':'1'*64},
            'catalog_sha256':'a'*64,'audit_lineage':{'audit_id':'fixture'},'plan_digest':'b'*64,
            'tasks':{'REMEDIATE-TARGET-BINDINGS':{'status':'READY','lease':None,'approval':None}}}
        self.packet={'schema_version':'paishu/root-source-profile-engine-handover-v1',
            'operation':'source-profile-only-handover','queue_id':'fixture','queue_path':str(self.path),
            'queue_revision':3,'queue_pre_sha256':sha(packed(self.queue)), 'old_engine_sha256':'1'*64,
            'new_engine_sha256':'2'*64,'old_engine_bundle_sha256':'3'*64,
            'immutable_lineage_sha256':sha(packed(immutable_lineage(self.queue))),
            'approval_evidence_sha256':'4'*64,'mutation_authority':False,'runtime_authority':False,
            'approval_inheritance':False,'single_use':True}
        self.validated=[]

    def run_check(self, trusted=True):
        raw=packed(self.packet)
        return check_handover(self.queue,packed(self.queue),self.path,raw,sha(raw) if trusted else None,
                              '1'*64,'3'*64,'2'*64,lambda q:self.validated.append(q))

    def test_scoped_positive_preserves_queue_and_calls_frozen_old_engine(self):
        before=copy.deepcopy(self.queue);self.assertEqual(self.run_check()['status'],'review_ready')
        self.assertEqual(before,self.queue);self.assertEqual(self.validated,[self.queue])

    def test_untrusted_packet_and_engine_drift_rejected(self):
        with self.assertRaises(ValueError):self.run_check(False)
        self.packet['new_engine_sha256']='5'*64
        with self.assertRaises(ValueError):self.run_check()

    def test_old_approval_lease_and_second_use_rejected(self):
        for field,value in [('approval',{'decision':'approved'}),('lease',{'id':'x'})]:
            with self.subTest(field=field):
                self.queue['tasks']['REMEDIATE-TARGET-BINDINGS'][field]=value
                self.packet['queue_pre_sha256']=sha(packed(self.queue));self.packet['immutable_lineage_sha256']=sha(packed(immutable_lineage(self.queue)))
                with self.assertRaises(ValueError):self.run_check()
                self.queue['tasks']['REMEDIATE-TARGET-BINDINGS'][field]=None
        self.queue['engine_transitions']=[{}];self.packet['queue_pre_sha256']=sha(packed(self.queue))
        with self.assertRaises(ValueError):self.run_check()

    def test_catalog_plan_results_drift_rejected(self):
        self.queue['catalog_sha256']='f'*64;self.packet['queue_pre_sha256']=sha(packed(self.queue))
        with self.assertRaises(ValueError):self.run_check()

    def test_audit_mode_cannot_be_silently_advanced(self):
        self.queue['target_mode']='AUDIT';self.packet['queue_pre_sha256']=sha(packed(self.queue));self.packet['immutable_lineage_sha256']=sha(packed(immutable_lineage(self.queue)))
        with self.assertRaises(ValueError):self.run_check()


if __name__=='__main__':unittest.main()
