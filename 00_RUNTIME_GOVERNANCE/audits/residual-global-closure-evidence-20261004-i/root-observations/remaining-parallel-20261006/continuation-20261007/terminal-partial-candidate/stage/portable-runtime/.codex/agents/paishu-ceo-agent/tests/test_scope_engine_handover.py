"""Strict native handover input/CLI boundaries; no real Queue mutations."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

AGENT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AGENT / 'scripts'))
import scope_engine_handover as H
from current_profile_v8 import ProfileError
spec = importlib.util.spec_from_file_location('scope_test_queue', AGENT/'scripts/task_queue.py')
Q = importlib.util.module_from_spec(spec);sys.modules[spec.name]=Q;spec.loader.exec_module(Q)


class ScopeEngineHandoverTests(unittest.TestCase):
    def packet(self):
        p={field:'a'*64 for field in H.FIELDS}
        p.update(schema_version=H.SCHEMA, operation='source-profile-only-handover',decision='approved',
                 new_engine_sha256=Q.engine_sha256(),old_engine_sha256='1'*64,
                 mutation_authority=False,runtime_authority=False,approval_inheritance=False,single_use=True,
                 source_file_bindings=[{'path':'candidate.py','sha256':'b'*64}])
        return p

    def test_complete_explicit_packet_shape_accepts_exact_new_engine(self):
        p=self.packet();self.assertEqual(H.validate_packet(Q,p),p)

    def test_missing_explicit_run_catalog_registry_source_fields_rejected(self):
        for field in ('run_id','catalog_sha256','capability_registry_sha256','source_file_bindings'):
            p=self.packet();p.pop(field)
            with self.subTest(field=field),self.assertRaises(ProfileError):H.validate_packet(Q,p)

    def test_self_selected_new_engine_or_inherited_approval_rejected(self):
        p=self.packet();p['new_engine_sha256']='f'*64
        with self.assertRaises(ProfileError):H.validate_packet(Q,p)
        p=self.packet();p['approval_inheritance']=True
        with self.assertRaises(ProfileError):H.validate_packet(Q,p)

    def test_cli_requires_independent_authorization_sha256(self):
        r=subprocess.run([sys.executable,'-B',str(AGENT/'scripts/task_queue.py'),
                          'source-profile-engine-handover','--queue','/private/tmp/missing-q.json',
                          '--authorization','/private/tmp/missing-a.json'],capture_output=True,text=True)
        self.assertEqual(r.returncode,2);self.assertIn('--authorization-sha256',r.stderr)

    def test_authorization_0600_and_digest_required_before_parse(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t).resolve()/'authorization.json';p.write_text('{}');p.chmod(0o644)
            expected=hashlib.sha256(p.read_bytes()).hexdigest()
            with self.assertRaises(ProfileError):H.private(p,expected)
            p.chmod(0o600)
            with self.assertRaises(ProfileError):H.private(p,'0'*64)

    def test_parent_parts_directory_symlink_rejected_before_part_reads(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t).resolve();entry=root/'task_queue.py';shutil.copy2(AGENT/'scripts/task_queue.py',entry)
            external=root/'external';external.mkdir();(external/'part_01.py').write_text('must not execute')
            (root/'task_queue_parts').symlink_to(external,target_is_directory=True)
            p=self.packet();p.update(old_engine_entry_path=str(entry),old_engine_sha256=hashlib.sha256(entry.read_bytes()).hexdigest())
            with self.assertRaisesRegex(ProfileError,'parts directory escapes'):H.old_engine(p)

    def test_marker_only_packet_cannot_be_used_without_recorded_authorization(self):
        with self.assertRaisesRegex(ProfileError,'marker fields'):H.marker_old_engine(Q,{},Path('/private/tmp/q'),self.packet())


if __name__=='__main__':unittest.main()
