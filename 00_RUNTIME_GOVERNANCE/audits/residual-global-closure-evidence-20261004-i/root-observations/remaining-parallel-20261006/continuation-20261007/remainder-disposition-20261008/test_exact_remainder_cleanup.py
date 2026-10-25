"""Synthetic-only mutation fixtures; actual isolated CLI and live lsof."""
import copy
import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('remainder_test_tool',OUT/'exact_remainder_cleanup.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)


class RemainderTests(unittest.TestCase):
    def setUp(self):
        (OUT/'synthetic-fixtures').mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(prefix='remainder-',dir=OUT/'synthetic-fixtures')
        self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve()
        self.evidence=self.root/'.fixture-evidence';self.evidence.mkdir()
        self.ds=['.DS_Store','knowledge-retrieval/exact-source/.DS_Store']
        for relative in self.ds:
            p=self.root/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(m.DS_HEADER+b'fixture Finder metadata')
        self.business=self.root/'knowledge-retrieval/exact-source/business.md'
        self.business.write_bytes(b'original business bytes preserved')
        (self.root/m.CACHE_PATH).mkdir(parents=True)
        self.regen=[]
        for relative in m.PYC_TARGETS:
            p=self.root/relative;p.write_bytes(m.MAGIC+b'synthetic bytecode')
            source=Path(relative).parent.parent/(m.PYC.fullmatch(p.name)['stem']+'.py')
            (self.root/source).write_bytes(b'fixture_source=1\n')
            self.regen.append({'path':relative,'source':str(source),'source_sha256':m.digest((self.root/source).read_bytes()),
                              'interpreter':sys.executable,'exit_code':0,'status':'regeneration_proven','bytecode_magic':m.MAGIC.hex()})
        held=self.root/m.HOLDS[0];held.parent.mkdir(parents=True);held.write_bytes(b'unknown pytest retained')
        (self.root/'.pytest_cache').mkdir();(self.root/'.pytest_cache/CACHEDIR.TAG').write_bytes(b'retained test cache')
        self.preflight={'scope':'synthetic explicit eight entries','mutation_authority':False,'rows':[]}
        for relative in [*self.ds,*m.PYC_TARGETS,m.CACHE_PATH,*m.HOLDS]:
            p=self.root/relative;info=p.stat();directory=p.is_dir()
            row={'relative_path':relative,'absolute_path':str(p),'mode':info.st_mode,'inode':info.st_ino,
                 'device':info.st_dev,'nlink':info.st_nlink,'size':info.st_size,'mtime_ns':info.st_mtime_ns,
                 'kind':'directory' if directory else 'file'}
            if directory:row['immediate_entries']=sorted(os.listdir(p))
            else:
                row['sha256']=m.digest(p.read_bytes())
                if p.name=='.DS_Store':row['ds_store_header_valid']=True
            self.preflight['rows'].append(row)
        self.protected={'scope':'synthetic exact originals','sha256':{str(self.business):m.digest(self.business.read_bytes())}}
        self.runtime={'mutation_authority':False,'results':{k:{'checked':0,'mismatches':[]} for k in
                      ('source_code_hashes','live_code_hashes','current_post_hashes')}}
        values={'ROOT-REMAINDER23-PREFLIGHT.json':self.preflight,'ROOT-REGENERATION2.json':self.regen,
                'ROOT-PROTECTED-PRE-HASHES.json':self.protected,'ROOT-RUNTIME-BASELINE-READBACK.json':self.runtime}
        self.refs={}
        for name,value in values.items():
            p=self.put(name,value);self.refs[name]={'path':str(p),'sha256':m.digest(p.read_bytes())}
        self.refs_path=self.put('refs.json',self.refs)
        self.plan=m.freeze(self.root,self.refs);self.plan_path=self.put('plan.json',self.plan)
        self.user=self.auth('Root-user');self.permission=self.auth('platform')
        self.user_path=self.put('user.json',self.user);self.permission_path=self.put('permission.json',self.permission)

    def put(self,name,value):
        p=self.evidence/name;p.write_bytes(m.packed(value));p.chmod(0o600);return p

    def auth(self,role):
        instant=dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        discard={'accepted':True,'exact_paths':self.plan['Finder_discard_paths'],'Finder_layout_discarded':True,
                 'old_view_restorable':False,'knowledge_or_backup_content_authorized':False}
        return {'schema':m.AUTH_SCHEMA,'role':role,'decision':'approved','scope':m.SCOPE,'project_root':str(self.root),
                'plan_sha256':self.plan['plan_sha256'],'target_order':self.plan['target_order'],
                'source_bindings_sha256':m.sha(self.plan['source_bindings']),
                'source_pins_sha256':m.sha(self.plan['source_pins']),'Root_references_sha256':m.sha(self.plan['Root_references']),
                'receipt_id':'synthetic-remainder-only','issued_at':instant.isoformat(),
                'expires_at':(instant+dt.timedelta(minutes=15)).isoformat(),
                'risk_acceptance':m.RISK if role=='Root-user' else None,'atomic_guarantee_required':False,
                'host_memory_write_authorized':False,'runtime_write_authorized':False,
                'finder_view_discard':discard if role=='Root-user' else None}

    def argv(self):
        return ['apply','--plan',str(self.plan_path),'--plan-sha256',m.digest(self.plan_path.read_bytes()),
                '--user-authority',str(self.user_path),'--user-sha256',m.digest(self.user_path.read_bytes()),
                '--platform-authority',str(self.permission_path),'--platform-sha256',m.digest(self.permission_path.read_bytes())]

    def cli(self,args,label):
        label=os.environ.get('PAISHU_REMAINDER_TEST_PREFIX','RUN-'+str(os.getpid()))+'-'+label
        argv=[sys.executable,'-I','-S','-B',str(OUT/'exact_remainder_cleanup.py'),*args]
        result=subprocess.run(argv,capture_output=True,timeout=120)
        sout=OUT/(label+'.stdout');serr=OUT/(label+'.stderr');sout.write_bytes(result.stdout);serr.write_bytes(result.stderr)
        receipt={'argv':argv,'exit_code':result.returncode,'fixture_only':True,
                 'tested_source_hashes':{str(OUT/n):m.digest((OUT/n).read_bytes()) for n in ('exact_remainder_cleanup.py','test_exact_remainder_cleanup.py')},
                 'stdout_path':str(sout),'stdout_sha256':m.digest(result.stdout),'stderr_path':str(serr),'stderr_sha256':m.digest(result.stderr)}
        (OUT/(label+'-RECEIPT.json')).write_bytes(m.packed(receipt));print('ACTUAL_CLI_RECEIPT='+json.dumps(receipt,sort_keys=True))
        return result

    def execute(self,**kw):
        return m.apply(self.plan_path,m.digest(self.plan_path.read_bytes()),self.user_path,m.digest(self.user_path.read_bytes()),
                       self.permission_path,m.digest(self.permission_path.read_bytes()),
                       checker=lambda p:{'status':'closed','method':'synthetic-open-state'},**kw)

    def test_actual_CLI_freeze_apply_and_three_holds(self):
        # The nested DS fixture has independently observed external-open activity.
        # Keep it and its business neighbor; freeze a smaller exact synthetic map.
        nested=self.ds[1];nested_before=(self.root/nested).read_bytes()
        self.preflight['rows']=[row for row in self.preflight['rows'] if row['relative_path']!=nested]
        self.protected['sha256'][str(self.root/nested)]=m.digest(nested_before)
        for name,value in [('ROOT-REMAINDER23-PREFLIGHT.json',self.preflight),
                           ('ROOT-PROTECTED-PRE-HASHES.json',self.protected)]:
            p=self.put(name,value);self.refs[name]['sha256']=m.digest(p.read_bytes())
        self.refs_path=self.put('refs.json',self.refs)
        self.plan=m.freeze(self.root,self.refs);self.plan_path=self.put('plan.json',self.plan)
        self.user=self.auth('Root-user');self.permission=self.auth('platform')
        self.put('user.json',self.user);self.put('permission.json',self.permission)
        before={p:m.record(self.root/p) for p in self.plan['files']}
        result=self.cli(['freeze','--project-root',str(self.root),'--Root-references',str(self.refs_path),
                         '--Root-references-sha256',m.digest(self.refs_path.read_bytes())],'CORE-FREEZE')
        self.assertEqual(result.returncode,0,result.stderr.decode());self.assertEqual(json.loads(result.stdout),self.plan)
        self.assertEqual({p:m.record(self.root/p) for p in self.plan['files']},before)
        result=self.cli(self.argv(),'CORE-APPLY')
        self.assertEqual(result.returncode,0,result.stdout.decode()+result.stderr.decode())
        receipt=json.loads(result.stdout);self.assertEqual(receipt['status'],'complete')
        self.assertEqual(len(receipt['deleted_files']),3);self.assertEqual(len(receipt['removed_directories']),1)
        self.assertEqual(receipt['hold_disposition'],'retained_accepted_report_only_not_fault')
        self.assertEqual(self.business.read_bytes(),b'original business bytes preserved')
        self.assertEqual((self.root/m.HOLDS[0]).read_bytes(),b'unknown pytest retained')
        self.assertTrue((self.root/'.pytest_cache/CACHEDIR.TAG').exists())
        self.assertFalse((self.root/m.CACHE_PATH).exists())
        self.assertEqual(receipt['finder_view_discard']['exact_paths'],[self.ds[0]])
        self.assertEqual((self.root/nested).read_bytes(),nested_before)

    def assert_zero(self,result):
        self.assertEqual(result['status'],'blocked',result);self.assertFalse(result['writes_performed'])
        self.assertEqual(result['completed_targets'],[])
        self.assertTrue(all((self.root/p).exists() for p in self.plan['files']))
        self.assertEqual(self.business.read_bytes(),b'original business bytes preserved')

    def test_missing_or_wrong_Finder_acceptance_actual_CLI_rejects(self):
        for label, value in [('missing',None),('wrong',{'accepted':True,'exact_paths':[]})]:
            self.user=self.auth('Root-user');self.user['finder_view_discard']=value;self.put('user.json',self.user)
            result=self.cli(self.argv(),'NEGATIVE-FINDER-'+label)
            self.assertEqual(result.returncode,2);receipt=json.loads(result.stdout)
            self.assertIn('Finder_discard',receipt['reason']);self.assert_zero(receipt)

    def test_wrong_scope_or_expired_permission_actual_CLI_rejects(self):
        for label, key, value in [('scope','scope','all-DSStore'),('expired','expires_at','2026-01-01T00:00:00+00:00')]:
            self.permission=self.auth('platform');self.permission[key]=value;self.put('permission.json',self.permission)
            result=self.cli(self.argv(),'NEGATIVE-PERMISSION-'+label)
            self.assertEqual(result.returncode,2);self.assert_zero(json.loads(result.stdout))

    def test_DS_header_or_content_drift_rejects_before_any_delete(self):
        target=self.root/self.ds[0];target.write_bytes(b'invalid DS store head')
        result=self.execute();self.assertIn('content_drift',result['reason']);self.assert_zero(result)

    def test_unknown_DS_header_never_promoted_by_extension(self):
        target=self.root/self.ds[0];target.write_bytes(b'invalid header')
        row=next(row for row in self.preflight['rows'] if row['relative_path']==self.ds[0])
        row['size']=target.stat().st_size;row['sha256']=m.digest(target.read_bytes())
        p=self.put('ROOT-REMAINDER23-PREFLIGHT.json',self.preflight)
        self.refs[p.name]['sha256']=m.digest(p.read_bytes())
        with self.assertRaisesRegex(m.GuardError,'Bud1_header'):
            m.freeze(self.root,self.refs)
        self.assertTrue(target.exists())

    def test_pyc_magic_proof_and_source_drift_reject(self):
        (self.root/m.PYC_TARGETS[0]).write_bytes(b'wrong magic')
        result=self.execute();self.assert_zero(result)
        source=self.root/self.regen[0]['source'];source.write_bytes(b'changed source')
        result=self.execute();self.assertIn('source',result['reason']);self.assert_zero(result)

    def test_changed_Root_regeneration_metadata_rejects(self):
        self.regen[0]['bytecode_magic']='00000000';self.put('ROOT-REGENERATION2.json',self.regen)
        result=self.execute();self.assertIn('sha_drift',result['reason']);self.assert_zero(result)

    def test_symlink_hardlink_and_FIFO_reject(self):
        target=self.root/self.ds[0];original=target.read_bytes();target.unlink();target.symlink_to(self.business)
        result=self.execute();self.assertFalse(result['writes_performed'])
        target.unlink();target.write_bytes(original);other=self.evidence/'hardlink';os.link(target,other)
        result=self.execute();self.assertIn('link',result['reason']);self.assertFalse(result['writes_performed'])
        other.unlink();target.unlink();os.mkfifo(target)
        result=self.execute();self.assertFalse(result['writes_performed']);self.assertEqual(result['completed_targets'],[])

    def test_added_parent_or_cache_member_blocks_complete_set(self):
        added=self.root/'knowledge-retrieval/exact-source/new-item.pyc';added.write_bytes(b'not approved')
        result=self.execute();self.assertIn('set_drift',result['reason']);self.assert_zero(result)

    def test_held_content_and_directory_members_preserved_and_guarded(self):
        held=self.root/m.HOLDS[0];held.write_bytes(b'changed held bytes')
        result=self.execute();self.assertFalse(result['writes_performed']);self.assertIn('held_binding_drift',result['reason'])

    def test_open_unknown_failure_evidence_preserved(self):
        for state in ('open','unknown'):
            result=m.apply(self.plan_path,m.digest(self.plan_path.read_bytes()),self.user_path,m.digest(self.user_path.read_bytes()),
                           self.permission_path,m.digest(self.permission_path.read_bytes()),
                           checker=lambda p:{'status':state,'method':'fixture-live-boundary','exit_code':7,
                                             'stdout_sha256':m.digest(b'fixture'),'stderr_sha256':m.digest(b'fixture-stderr')})
            self.assert_zero(result);observed=result['environment_observation'][0]['observations'][-1]
            self.assertEqual(observed['status'],state);self.assertEqual(observed['method'],'fixture-live-boundary')
            self.assertIn('observed_at',observed);self.assertEqual(observed['stderr_sha256'],m.digest(b'fixture-stderr'))

    def test_partial_DS_delete_then_source_drift_records_prefix_and_suffix(self):
        first=self.plan['target_order'][0]
        def changed(index,relative):
            if index==1:(self.root/self.regen[0]['source']).write_bytes(b'drift after first irreversible deletion')
        result=self.execute(before_boundary=changed)
        self.assertEqual(result['status'],'partial_failure');self.assertEqual(result['completed_targets'],[first])
        self.assertEqual(result['remaining_targets'],self.plan['target_order'][1:])
        self.assertEqual(result['deleted_files'][0]['inode'],self.plan['files'][first]['binding']['inode'])
        self.assertEqual(result['deleted_files'][0]['content_sha256'],self.plan['files'][first]['binding']['content_sha256'])
        self.assertEqual(self.business.read_bytes(),b'original business bytes preserved')

    def test_partial_DS_delete_then_authority_changed_stops_suffix(self):
        def expired(index,relative):
            if index==1:
                self.user['expires_at']='2026-01-01T00:00:00+00:00';self.put('user.json',self.user)
        result=self.execute(before_boundary=expired)
        self.assertEqual(result['status'],'partial_failure');self.assertEqual(len(result['completed_targets']),1)
        self.assertIn('sha_drift',result['reason'])

    def test_rename_restore_name_conflict_preserves_foreign_and_remaining(self):
        cache=self.root/m.CACHE_PATH;renamed=cache.parent/'external-renamed-cache'
        def moved(index,relative):
            if index==1:
                cache.rename(renamed);cache.mkdir();(cache/'foreign.pyc').write_bytes(b'foreign conflict')
        result=self.execute(before_boundary=moved)
        self.assertEqual(result['status'],'partial_failure');self.assertEqual(len(result['completed_targets']),1)
        self.assertTrue(renamed.exists());self.assertEqual((cache/'foreign.pyc').read_bytes(),b'foreign conflict')
        self.assertTrue(all((renamed/Path(p).name).exists() for p in m.PYC_TARGETS))

    def test_replay_and_legacy_delete_entry_reject(self):
        result=self.execute();self.assertEqual(result['status'],'complete')
        replay=self.execute();self.assertFalse(replay['writes_performed']);self.assertEqual(replay['completed_targets'],[])
        result=self.cli(['apply-exact'],'NEGATIVE-LEGACY');self.assertNotEqual(result.returncode,0)

    def test_runtime_or_protected_metadata_drift_reject(self):
        self.put('ROOT-PROTECTED-PRE-HASHES.json',{'scope':'changed','sha256':{}})
        result=self.execute();self.assertIn('sha_drift',result['reason']);self.assert_zero(result)

    def test_production_Root_refs_not_replaceable_by_selfmade_metadata(self):
        with self.assertRaisesRegex(m.GuardError,'frozen_Root_reference'):
            m.reference_bindings(m.PROJECT,self.refs)


if __name__=='__main__':unittest.main(verbosity=2)
