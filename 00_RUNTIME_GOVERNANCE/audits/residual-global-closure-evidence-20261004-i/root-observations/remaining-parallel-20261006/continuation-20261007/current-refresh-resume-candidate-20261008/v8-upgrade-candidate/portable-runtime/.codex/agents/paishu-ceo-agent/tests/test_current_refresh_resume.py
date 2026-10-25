"""Isolated real SDK/CLI tests; historical transport is a synthetic boundary.

No production Queue, Current, memory, or session payload is read.
"""
import copy,datetime as dt,hashlib,importlib,json,os,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

AGENT=Path(__file__).resolve().parents[1]

def sha(raw):return hashlib.sha256(raw).hexdigest()
def packed(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def objsha(value):return sha(packed(value))

def archive_transport(runtime,project,binding,seen=()):
    import postbuild_terminal_partial as t
    prior=t.reference(project,binding['queue_archive'])
    previous=t.reference(project,binding['previous_context'])
    accepted=t.reference(project,binding['history_acceptance'])
    if accepted!={'synthetic_archive_sha256':binding['queue_archive']['sha256']}:raise ValueError('synthetic archive drift')
    # This boundary substitutes only the existing complete historical validator,
    # not current authority, SDK transactions, pins, selection, or CLI.
    bridge=SimpleNamespace(ctl=SimpleNamespace(project=project),r=runtime)
    if t.REFRESH in prior:t.refresh_record(bridge,prior)
    return prior,previous,bridge

class Fixture(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='paishu-refresh-')
        self.root=Path(self.temp.name).resolve();self.addCleanup(self.temp.cleanup)
        self.sdk=self.root/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts'
        shutil.copytree(AGENT/'scripts',self.sdk,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        # Unmodified imports/parts are sourced from the installed-layout test
        # overlay prepared by the test runner, never a top-level test import.
        self.project_source=Path(os.environ['PAISHU_REFRESH_PROJECT_SOURCE'])
        scripts=self.root/'scripts';scripts.mkdir()
        for name in ('rights_source_selection.py','rights_source_selection_v2.py','rights_source_selection_v3.py','current_package_contract.py'):
            shutil.copyfile(self.project_source/'scripts'/name,scripts/name)
        self.live=self.root/'live';(self.live/'agents/paishu-ceo-agent/scripts').mkdir(parents=True)
        skill=self.root/'portable-runtime/.codex/skills/example';skill.mkdir(parents=True)
        (skill/'SKILL.md').write_text('---\nname: example\ndescription: synthetic only\n---\n')
        index=self.root/'portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md'
        index.parent.mkdir(parents=True);index.write_text('synthetic index\n')
        shutil.copytree(self.root/'portable-runtime/.codex/skills',self.live/'skills')
        self.obs=self.root/'00_RUNTIME_GOVERNANCE/audits/synthetic/root-observations';self.obs.mkdir(parents=True)
        self.receipts=self.obs/'refresh-execution';self.receipts.mkdir()
        self.qpath=self.root/'00_RUNTIME_GOVERNANCE/queues/queue.json';self.qpath.parent.mkdir(parents=True)
        self.oldenv=os.environ.get('CODEX_HOME');os.environ['CODEX_HOME']=str(self.live)
        self.addCleanup(self.restore_env)
        for key in list(sys.modules):
            if key in {'task_queue','postbuild_terminal_partial','postbuild_resume','postbuild_resume_bridge','postbuild_resume_cli','current_profile_v8','rights_source_selection','rights_source_selection_v2','rights_source_selection_v3','current_package_contract'}:sys.modules.pop(key,None)
        sys.path.insert(0,str(self.sdk));sys.path.insert(0,str(scripts));self.addCleanup(lambda:sys.path.remove(str(self.sdk)));self.addCleanup(lambda:sys.path.remove(str(scripts)))
        import task_queue as r,postbuild_terminal_partial as t,rights_source_selection as rights,current_profile_v8 as v8
        self.r,self.t=r,t
        self.current={}
        for target in r._current_exact_six({'project_root':str(self.root)}):
            path=Path(target);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b'old Current fixture');self.current[target]=sha(path.read_bytes())
        builder=scripts/'build_current_package.py'
        builder.write_text("import json,sys\nfrom pathlib import Path\na=sys.argv\nv=json.loads(Path(a[a.index('--expected-prestate')+1]).read_text())\nimport importlib.util,os\nspec=importlib.util.spec_from_file_location('actual_builder_contract',Path(os.environ['PAISHU_REFRESH_PROJECT_SOURCE'])/'scripts/build_current_package.py')\nm=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)\nm.require_expected_prestate(Path(next(iter(v))).parent,v)\nfor p,h in v.items():\n import hashlib\n assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h\nfor p in v:Path(p).write_bytes(b'new Current fixture')\nprint(json.dumps({'fixture_build':True}))\n")
        self.q={'schema_version':'synthetic-production-shaped','project_root':str(self.root),'queue_id':'queue-synthetic-r254',
            'revision':254,'updated_at':'2026-10-07T00:00:00+00:00','state':'PARTIAL','current_stage':'CLOSEOUT',
            'counts':{'historical':True},'events':[{'seq':1,'event':'original-native-failure'}],
            'tasks':{task:{'status':'SUCCEEDED','attempts':1,'lease':None,'result':{'old':'accepted'},
                 'command_evidence':{'old':'immutable'}} for task in (*t.TASKS,'VERIFY-BUILD-CURRENT-PACKAGE')},
            t.FIELD:{'attempts':[{'task_id':task,'status':'SUCCEEDED'} for task in t.TASKS],
                'native_frame':{'active_attempt':None,'epoch_history':[{'failed':1},{'failed':2}]},
                'source_upgrade_parent':{'old':'sealed'}},
            t.PARENT:{'old':'immutable lifecycle chain'},t.TERMINAL:{'old':'immutable terminal marker','raw_memory_parity':False,'global_accepted':False}}
        self.write(self.qpath,self.q);self.original=self.qpath.read_bytes()
        self.previous={'source_code_hashes':{'scripts/build_current_package.py':'0'*64},
            'live_code_hashes':{},'live_projection_root':str(self.live),'authorization_sha256':'expired historical auth'}
        predecessor={k:self.save(k+'.json',v) for k,v in [('queue_archive',self.q),('previous_context',self.previous),('readonly_receipt',{'synthetic':True})]}
        predecessor['history_acceptance']=self.save('history_acceptance.json',{'synthetic_archive_sha256':predecessor['queue_archive']['sha256']})
        freeze=rights.FREEZE_PATH;dst=self.root/freeze;dst.parent.mkdir(parents=True);shutil.copyfile(self.project_source/freeze,dst)
        review=self.root/rights.REVIEW;review.parent.mkdir(parents=True,exist_ok=True);review.write_bytes(b'{}')
        issued=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(minutes=1)).replace(microsecond=0).isoformat()
        expires=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(hours=1)).replace(microsecond=0).isoformat()
        self.period={'issued_at':issued,'expires_at':expires}
        rows=rights.selected_inventory(self.root)
        policy={'schema_version':'paishu/rights-source-selection-v1','project_root':str(self.root),
            'canonical_skill_root':str(self.root/'portable-runtime/.codex/skills'),'scope':'current-internal-only',
            'decision':'include_reviewed_cleanroom','excluded':[],'raw_portable_count':1,'selected_skill_count':1,
            'selected_source_inventory_sha256':rights.sha(rights.packed(rows)),'source_review_manifest_sha256':sha(review.read_bytes()),
            'root_decision_sha256':rights.FREEZE,'mutation_authority':False,**self.period}
        self.policy=self.save('fresh-policy.json',policy)
        implementations={p:sha((self.root/p).read_bytes()) for p in v8.IMPLEMENTATIONS}
        envelope={'schema_version':v8.ENVELOPE_SCHEMA,'scope':'current-internal-only',
            'policy_relative_path':self.policy['relative_path'],'policy_sha256':self.policy['sha256'],
            'selected_inventory_sha256':policy['selected_source_inventory_sha256'],'selected_skill_count':1,
            'implementation_hashes':implementations,**self.period,'mutation_authority':False,
            'approval_evidence_sha256':'1'*64,'public_distribution_authorized':False,'host_memory_write_authorized':False}
        self.envelope=self.save('fresh-envelope.json',envelope)
        source={p.relative_to(self.root).as_posix():sha(p.read_bytes()) for p in scripts.iterdir() if p.is_file()}
        live={}
        for path in self.sdk.iterdir():
            if path.is_file():
                relative=path.relative_to(self.root).as_posix();source[relative]=sha(path.read_bytes())
                lrel='agents/paishu-ceo-agent/scripts/'+path.name;lpath=self.live/lrel;shutil.copyfile(path,lpath)
                live[lrel]={'source_relative':relative,'sha256':source[relative]}
        self.c={'schema_version':t.REFRESH_CONTEXT_SCHEMA,'project_root':str(self.root),'queue_id':self.q['queue_id'],
            'queue_path':str(self.qpath),'expected_revision':254,'expected_queue_sha256':sha(self.original),
            'predecessor':predecessor,'current_pre_hashes':self.current,'source_code_hashes':source,'live_code_hashes':live,
            'engine_sha256':r.engine_sha256(),'root_profile_context':{'project_root':str(self.root),'queue_id':self.q['queue_id'],
                'envelope_relative_path':self.envelope['relative_path'],'envelope_sha256':self.envelope['sha256']},
            'interpreter':sys.executable,'receipt_directory':str(self.receipts.relative_to(self.root))}
        self.sign()
    def restore_env(self):
        if self.oldenv is None:os.environ.pop('CODEX_HOME',None)
        else:os.environ['CODEX_HOME']=self.oldenv
    def write(self,path,v):path.write_bytes(packed(v));path.chmod(0o600)
    def save(self,name,v):
        p=self.obs/(getattr(self,'ref_prefix','')+name);self.write(p,v);return {'relative_path':str(p.relative_to(self.root)),'sha256':sha(p.read_bytes())}
    def sign(self):
        c=self.c;c.pop('platform_evidence',None);c.pop('authorization',None)
        argv=[c['interpreter'],'-B',str(self.root/'scripts/build_current_package.py'),'--expected-prestate',str(self.receipts/'current-prestate.json'),
            '--source-selection',str(self.root/self.policy['relative_path']),'--source-selection-sha256',self.policy['sha256'],'--source-selection-v3']
        platform={'schema_version':self.t.REFRESH_PLATFORM_SCHEMA,'decision':'granted','scope':'Current-internal-exact-six-refresh',
            'queue_path':str(self.qpath),'context_sha256':objsha(c),'current_targets':sorted(self.current),'argv':argv,**self.period,
            'host_memory_write_authorized':False,'public_distribution_authorized':False}
        c['platform_evidence']=self.save('platform.json',platform)
        auth={'schema_version':self.t.REFRESH_AUTH_SCHEMA,'decision':'approved','scope':'Current-internal-exact-six-refresh',
            'context_sha256':objsha(c),**self.period,'current_build_authorized':True,'queue_refresh_authorized':True,
            'public_distribution_authorized':False,'host_memory_write_authorized':False,'canonical_memory_write_authorized':False,
            'raw_memory_parity':False,'global_accepted':False}
        c['authorization']=self.save('auth.json',auth);self.ctx=self.save('refresh-context.json',c)
    def rebind_auth(self):
        value=json.loads((self.obs/'auth.json').read_bytes())
        value['context_sha256']=objsha({k:v for k,v in self.c.items() if k!='authorization'})
        self.c['authorization']=self.save('auth.json',value)
        self.ctx=self.save('refresh-context.json',self.c)
    def rebind_policy(self,value):
        self.policy=self.save('fresh-policy.json',value)
        envelope=json.loads((self.obs/'fresh-envelope.json').read_bytes())
        envelope['policy_sha256']=self.policy['sha256']
        self.envelope=self.save('fresh-envelope.json',envelope)
        self.c['root_profile_context']['envelope_sha256']=self.envelope['sha256']
        self.sign()
    def session(self):return self.t.CurrentRefreshSession(self.r,self.root/self.ctx['relative_path'],self.ctx['sha256'])
    def execute(self,operation):
        with patch.object(self.t,'validate_archive',side_effect=archive_transport):
            return self.session().execute(operation,self.r.read_json(self.qpath)['revision'],sha(self.qpath.read_bytes()))
    def cli(self,operation):
        code="import sys;sys.path[:0]="+repr([str(self.sdk),str(AGENT/'tests')])+";import task_queue as r,postbuild_terminal_partial as t;from test_current_refresh_resume import archive_transport;t.validate_archive=archive_transport;import postbuild_resume_cli as cli;sys.argv="+repr(['cli',operation,'--root-context',str(self.root/self.ctx['relative_path']),'--root-context-sha256',self.ctx['sha256'],'--expected-revision',str(self.r.read_json(self.qpath)['revision']),'--expected-queue-sha256',sha(self.qpath.read_bytes())])+";cli.main()"
        return subprocess.run([sys.executable,'-I','-S','-B','-c',code],env=os.environ.copy(),capture_output=True,timeout=30)

class Tests(Fixture):
    def test_actual_CLI_bind_build_selfdeployment_preserves_old_terminal(self):
        a=self.cli('current-refresh-bind');self.assertEqual(a.returncode,0,a.stderr.decode())
        b=self.cli('current-refresh-build');self.assertEqual(b.returncode,0,b.stderr.decode())
        q=self.r.read_json(self.qpath);self.assertEqual(q[self.t.REFRESH]['transitions'][-1]['state'],'SUCCEEDED')
        for key in ('tasks','counts',self.t.FIELD,self.t.PARENT,self.t.TERMINAL):self.assertEqual(q[key],self.q[key])
        self.assertEqual((self.root/self.c['predecessor']['queue_archive']['relative_path']).read_bytes(),self.original)
        receipt=json.loads((self.receipts/'COMMAND.json').read_bytes());self.assertTrue(receipt['independent_acceptance_required'])
        self.assertNotIn('decision',receipt);self.assertNotEqual(receipt['current_post_hashes'],self.current)
        self.assertFalse(receipt['raw_memory_parity']);self.assertFalse(receipt['global_accepted'])

    def test_expired_and_missing_Root_and_platform_refuse_without_write(self):
        for field in ('authorization','platform_evidence'):
            with self.subTest(field=field):
                original=copy.deepcopy(self.c);self.c[field]['sha256']='0'*64
                self.ctx=self.save('refresh-context.json',self.c)
                with self.assertRaises(ValueError):self.execute('current-refresh-bind')
                self.assertEqual(self.qpath.read_bytes(),self.original)
                self.c=original;self.ctx=self.save('refresh-context.json',self.c)
        for name in ('auth.json','platform.json'):
            with self.subTest(expired=name):
                path=self.obs/name;original=path.read_bytes();value=json.loads(original)
                value.update(issued_at='2020-01-01T00:00:00+00:00',expires_at='2020-01-02T00:00:00+00:00')
                ref=self.save(name,value);old=copy.deepcopy(self.c)
                self.c['authorization' if name=='auth.json' else 'platform_evidence']=ref
                if name=='platform.json':self.rebind_auth()
                self.ctx=self.save('refresh-context.json',self.c)
                with self.assertRaises(ValueError):self.execute('current-refresh-bind')
                self.assertEqual(self.qpath.read_bytes(),self.original)
                path.write_bytes(original);self.c=old;self.ctx=self.save('refresh-context.json',self.c)
    def test_wrong_scope_current_and_Source_drift_refuse(self):
        for name,key in (('auth.json','authorization'),('platform.json','platform_evidence')):
            value=json.loads((self.obs/name).read_bytes());value['scope']='public-distribution'
            self.c[key]=self.save(name,value)
            if key=='platform_evidence':self.rebind_auth()
            self.ctx=self.save('refresh-context.json',self.c)
            with self.assertRaisesRegex(ValueError,'refresh_independent_'):self.execute('current-refresh-bind')
            self.sign()
        target=Path(next(iter(self.current)));raw=target.read_bytes();target.write_bytes(b'drift')
        with self.assertRaises(ValueError):self.execute('current-refresh-bind')
        target.write_bytes(raw)
        target=self.root/'scripts/build_current_package.py';raw=target.read_bytes();target.write_bytes(raw+b'\n# drift')
        with self.assertRaises(ValueError):self.execute('current-refresh-bind')
        target.write_bytes(raw);self.assertEqual(self.qpath.read_bytes(),self.original)
    def test_expired_selection_inventory_and_Live_drift_refuse(self):
        path=self.root/self.policy['relative_path'];raw=path.read_bytes();v=json.loads(raw)
        v['expires_at']='2020-01-02T00:00:00+00:00';self.rebind_policy(v)
        with self.assertRaisesRegex(ValueError,'rights_expiry'):self.execute('current-refresh-bind')
        self.rebind_policy(json.loads(raw))
        path=self.root/'portable-runtime/.codex/skills/example/SKILL.md';raw=path.read_bytes();path.write_bytes(raw+b'changed')
        with self.assertRaises(ValueError):self.execute('current-refresh-bind')
        path.write_bytes(raw)
        path=self.live/'agents/paishu-ceo-agent/scripts/task_queue.py';raw=path.read_bytes();path.write_bytes(raw+b'changed')
        with self.assertRaises(ValueError):self.execute('current-refresh-bind')
        path.write_bytes(raw);self.assertEqual(self.qpath.read_bytes(),self.original)
    def test_CAS_lease_parent_drift_and_duplicate_refuse(self):
        with patch.object(self.t,'validate_archive',side_effect=archive_transport):
            session=self.session()
            for revision,digest in ((253,sha(self.original)),(254,'0'*64)):
                with self.assertRaises(ValueError):session.execute('current-refresh-bind',revision,digest)
        changed=copy.deepcopy(self.q);changed['tasks'][self.t.TASKS[0]]['lease']={'active':True};self.write(self.qpath,changed)
        with self.assertRaises(ValueError):self.execute('current-refresh-bind')
        self.qpath.write_bytes(self.original)
        changed=copy.deepcopy(self.q);changed[self.t.PARENT]={'tampered':True};self.write(self.qpath,changed)
        with self.assertRaises(ValueError):self.execute('current-refresh-bind')
        self.qpath.write_bytes(self.original);self.execute('current-refresh-bind')
        after=self.qpath.read_bytes()
        with self.assertRaises(ValueError):self.execute('current-refresh-bind')
        self.assertEqual(self.qpath.read_bytes(),after)
    def test_RUNNING_recovery_and_receipt_collision_refuse(self):
        self.execute('current-refresh-bind');(self.receipts/'COMMAND.json').write_bytes(b'collision')
        before=self.qpath.read_bytes()
        with self.assertRaises(ValueError):self.execute('current-refresh-build')
        self.assertEqual(self.qpath.read_bytes(),before);(self.receipts/'COMMAND.json').unlink()
        with patch('subprocess.run',side_effect=OSError('synthetic interrupted transport')):
            with self.assertRaises(OSError):self.execute('current-refresh-build')
        q=self.r.read_json(self.qpath);self.assertEqual(q[self.t.REFRESH]['transitions'][-1]['state'],'RUNNING')
        before=self.qpath.read_bytes()
        with self.assertRaises(ValueError):self.execute('current-refresh-build')
        self.assertEqual(self.qpath.read_bytes(),before)
    def test_FAILED_actual_exit_preserved_no_success_or_replay(self):
        self.execute('current-refresh-bind')
        with patch('subprocess.run',return_value=subprocess.CompletedProcess([],9,b'',b'synthetic actual nonzero')):
            q=self.execute('current-refresh-build')
        self.assertEqual(q[self.t.REFRESH]['transitions'][-1]['state'],'FAILED')
        receipt=json.loads((self.receipts/'COMMAND.json').read_bytes());self.assertEqual(receipt['exit_code'],9)
        self.assertNotIn('accepted',receipt.values());before=self.qpath.read_bytes()
        with self.assertRaises(ValueError):self.execute('current-refresh-build')
        self.assertEqual(self.qpath.read_bytes(),before)
    def test_history_record_tamper_rejected(self):
        q=self.execute('current-refresh-bind');history=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        for edit in ('context','prestate','transition'):
            v=copy.deepcopy(q)
            if edit=='context':v[self.t.REFRESH]['context']['sha256']='0'*64
            elif edit=='prestate':v[self.t.REFRESH]['current_pre_hashes'][next(iter(self.current))]='0'*64
            else:v[self.t.REFRESH]['transitions'][0]['previous_sha256']='0'*64
            with self.assertRaises(ValueError):self.t.refresh_record(history,v)
    def test_real_archive_function_routes_only_readonly_and_rejects_hash_drift(self):
        binding=self.c['predecessor'];previous=copy.deepcopy(self.previous)
        previous['authorization_sha256']='historical-expired-only'
        q=copy.deepcopy(self.q);q[self.t.FIELD]['context_sha256']=objsha(previous)
        q[self.t.FIELD]['authorization_sha256']=previous['authorization_sha256']
        previous['current_post_hashes']=self.current
        # Bind the context after adding the historical package map.
        q[self.t.FIELD]['context_sha256']=objsha(previous)
        local={**binding,'previous_context':self.save('archive-context.json',previous),
            'queue_archive':self.save('archive-queue.json',q)}
        digest=local['queue_archive']['sha256']
        local['readonly_receipt']=self.save('actual-readonly-shape.json',{'exit_code':0,
            'queue_pre_sha256':digest,'queue_post_sha256':digest,
            'stdout':json.dumps({'mutation_authority':False,'revision':254,'active_attempt':None}),
            'argv':['inspect','--root-context',str(self.root/local['previous_context']['relative_path']),
                '--root-context-sha256',local['previous_context']['sha256'],'--expected-revision','254',
                '--expected-queue-sha256',digest]})
        history=SimpleNamespace(validate=lambda prior,check_metadata: self.assertFalse(check_metadata),base=lambda prior:prior)
        acceptance={'schema_version':'paishu/root-postbuild-completed-history-acceptance-v1','decision':'accepted',
            'queue_id':q['queue_id'],'queue_revision':254,'queue_raw_sha256':digest,
            'context_raw_sha256':local['previous_context']['sha256'],'epoch_sha256':objsha(q[self.t.FIELD]),
            'native_base_sha256':self.r.sha256_bytes(self.r.canonical_json(q)),'readonly_receipt':local['readonly_receipt'],
            'source_code_hashes':previous['source_code_hashes'],'live_code_hashes':previous['live_code_hashes'],
            'current_post_hashes':self.current,'mutation_authority':False}
        local['history_acceptance']=self.save('actual-history-acceptance-shape.json',acceptance)
        with patch.object(self.t,'archived_bridge',return_value=history) as transport:
            actual=self.t.validate_archive(self.r,self.root,local)
            self.assertEqual(actual[0],q);transport.assert_called_once()
        corrupt=copy.deepcopy(local);corrupt['queue_archive']['sha256']='0'*64
        with self.assertRaises(ValueError):self.t.validate_archive(self.r,self.root,corrupt)

    def test_actual_receipt_argv_stdio_exact_post_and_acceptance_flag_tamper(self):
        self.execute('current-refresh-bind');q=self.execute('current-refresh-build')
        history=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        original=(self.receipts/'COMMAND.json').read_bytes();receipt=json.loads(original)
        for field in ('argv','stdout_path','stdout_sha256','current_post_hashes','independent_acceptance_required','raw_memory_parity'):
            with self.subTest(field=field):
                value=copy.deepcopy(receipt)
                if field=='argv':value[field]=['fake-command']
                elif field=='stdout_path':value[field]=str(self.receipts/'stderr')
                elif field=='stdout_sha256':value[field]='0'*64
                elif field=='current_post_hashes':value[field].pop(next(iter(value[field])))
                elif field=='independent_acceptance_required':value[field]=False
                else:value[field]=True
                ref=self.save('refresh-execution/COMMAND.json',value)
                changed=copy.deepcopy(q);changed[self.t.REFRESH]['transitions'][-1]['receipt']=ref
                with self.assertRaises(ValueError):self.t.refresh_record(history,changed)
        (self.receipts/'COMMAND.json').write_bytes(original)
    def test_continue_requires_actual_success_and_independent_bound_build(self):
        q=self.execute('current-refresh-bind')
        bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r,current_upgrade=None)
        with self.assertRaisesRegex(ValueError,'refresh_actual_success_before_continue'):
            self.t.validate_refresh_acceptance(bridge,q)
        q=self.execute('current-refresh-build');ref=q[self.t.REFRESH]['transitions'][-1]['receipt']
        receipt=json.loads((self.receipts/'COMMAND.json').read_bytes())
        with self.assertRaisesRegex(ValueError,'refresh_independent_acceptance_binding'):
            self.t.validate_refresh_acceptance(bridge,q)
        accepted={'actual_build_command_sha256':ref['sha256'],'current_post_hashes':receipt['current_post_hashes'],
            'actual_build_result':{'outcome':'SUCCEEDED'}}
        bridge.current_upgrade=accepted;self.t.validate_refresh_acceptance(bridge,q)
        for field in ('actual_build_command_sha256','current_post_hashes','actual_build_result'):
            v=copy.deepcopy(accepted)
            if field=='actual_build_command_sha256':v[field]='0'*64
            elif field=='current_post_hashes':v[field][next(iter(v[field]))]='0'*64
            else:v[field]['outcome']='FAILED'
            bridge.current_upgrade=v
            with self.assertRaisesRegex(ValueError,'refresh_independent_acceptance_binding'):
                self.t.validate_refresh_acceptance(bridge,q)

    def test_platform_expiry_during_slow_record_check_zero_Queue_write(self):
        instant=dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        platform=json.loads((self.obs/'platform.json').read_bytes())
        platform['expires_at']=(instant+dt.timedelta(seconds=5)).isoformat()
        self.c['platform_evidence']=self.save('platform.json',platform);self.rebind_auth()
        clock=[instant];original=self.t.refresh_record;observed=[]
        def slow_check(bridge,q):
            result=original(bridge,q);observed.append(q[self.t.REFRESH]['transitions'][-1]['state'])
            clock[0]=instant+dt.timedelta(seconds=10)
            return result
        with patch.object(self.r,'now',side_effect=lambda:clock[0].isoformat()),patch.object(self.t,'refresh_record',side_effect=slow_check):
            with self.assertRaisesRegex(ValueError,'refresh_expired'):self.execute('current-refresh-bind')
        self.assertEqual(observed,['AUTHORIZED']);self.assertEqual(self.qpath.read_bytes(),self.original)
        self.assertFalse((self.receipts/'COMMAND.json').exists())

    def native_failure_fixture(self):
        failed=self.t.TASKS[0]
        self.q['tasks'][failed].update(status='FAILED',result={'outcome':'FAILED','original':True},
            command_evidence={'error_class':'state','error_code':'TASK_FAILED','old':'immutable'})
        self.q['tasks']['HISTORICAL-BLOCKED']={'status':'BLOCKED','attempts':0,'lease':None,
            'result':None,'command_evidence':None,'original':'blocked preserved'}
        self.q['events']=[{'seq':i,'timestamp':self.r.now(),'event':'TASK_FAILED' if i==7 else 'HISTORICAL_EVENT',
            'task_id':failed if i==7 else None,'detail':'synthetic redacted history'} for i in range(1,8)]
        self.r.refresh_failure_summary(self.q)
        self.write(self.qpath,self.q);self.original=self.qpath.read_bytes()
        self.c['expected_queue_sha256']=sha(self.original)
        self.c['predecessor']['queue_archive']=self.save('queue_archive.json',self.q)
        self.c['predecessor']['history_acceptance']=self.save('history_acceptance.json',
            {'synthetic_archive_sha256':self.c['predecessor']['queue_archive']['sha256']})
        self.sign()
    def test_native_failed_blocked_summary_CLI_refresh_preserves_all_records(self):
        self.native_failure_fixture();original=copy.deepcopy(self.q)
        self.assertEqual(len(original['failure_summary']['event_window']),5)
        for operation,state in (('current-refresh-bind','AUTHORIZED'),('current-refresh-build','SUCCEEDED')):
            command=self.cli(operation);self.assertEqual(command.returncode,0,command.stderr.decode())
            q=self.r.read_json(self.qpath);self.assertEqual(q[self.t.REFRESH]['transitions'][-1]['state'],state)
            expected=copy.deepcopy(q);self.r.refresh_failure_summary(expected)
            self.assertEqual(q['failure_summary'],expected['failure_summary'])
            self.assertEqual(q['failure_summary']['event_window'],self.r.diagnostic_event_window(q))
            self.assertNotEqual(q['failure_summary']['event_window'],original['failure_summary']['event_window'])
            self.assertEqual(q['failure_summary']['error_code'],'TASK_FAILED')
            normalized=copy.deepcopy(q);normalized.pop(self.t.REFRESH)
            for key in ('revision','updated_at','events','failure_summary'):normalized[key]=copy.deepcopy(original[key])
            self.assertEqual(normalized,original)
            self.assertEqual(q['tasks'],original['tasks'])
            self.assertEqual(q['events'][:7],original['events'])
            self.assertEqual((self.root/self.c['predecessor']['queue_archive']['relative_path']).read_bytes(),self.original)
    def test_native_summary_tamper_and_missing_presence_rejected(self):
        self.native_failure_fixture();q=self.execute('current-refresh-bind')
        bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        for variant in ('error_code','error_class','last_failed_task','window','deleted','extra_field'):
            with self.subTest(variant=variant):
                changed=copy.deepcopy(q)
                if variant=='deleted':changed.pop('failure_summary')
                elif variant=='window':changed['failure_summary']['event_window']=[]
                elif variant=='extra_field':changed['failure_summary']['fake_summary']=True
                else:changed['failure_summary'][variant]='FORGED_VALUE'
                with self.assertRaisesRegex(ValueError,'refresh_failure_summary_derived'):
                    self.t.refresh_record(bridge,changed)
        self.assertEqual(q['tasks'],self.q['tasks'])
    def test_summary_forged_presence_without_native_failure_rejected(self):
        self.assertNotIn('failure_summary',self.q)
        q=self.execute('current-refresh-bind');q['failure_summary']={'error_class':'state','error_code':'TASK_FAILED',
            'last_failed_task':self.t.TASKS[0],'event_window':[]}
        bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        with self.assertRaisesRegex(ValueError,'refresh_failure_summary_derived'):
            self.t.refresh_record(bridge,q)

    def failed_retry_fixture(self):
        self.native_failure_fixture()
        # The failed command is actual CLI/subprocess transport with zero
        # Current publication, not a fabricated FAILED receipt.
        builder=self.root/'scripts/build_current_package.py'
        data=builder.read_text().replace("for p in v:Path(p).write_bytes",
            "if Path('fail-before-publish.flag').exists():\n print('synthetic failed build before publish',file=sys.stderr);sys.exit(9)\nfor p in v:Path(p).write_bytes")
        builder.write_text(data);self.c['source_code_hashes']['scripts/build_current_package.py']=sha(builder.read_bytes());self.sign()
        flag=self.root/'fail-before-publish.flag';flag.write_bytes(b'fixture')
        first=self.cli('current-refresh-bind');self.assertEqual(first.returncode,0,first.stderr.decode())
        second=self.cli('current-refresh-build');self.assertEqual(second.returncode,0,second.stderr.decode())
        prior=self.r.read_json(self.qpath);self.assertEqual(prior[self.t.REFRESH]['transitions'][-1]['state'],'FAILED')
        receipt=json.loads((self.receipts/'COMMAND.json').read_bytes())
        self.assertEqual(receipt['exit_code'],9);self.assertEqual(receipt['current_pre_hashes'],receipt['current_post_hashes'])
        flag.unlink();self.failed_raw=self.qpath.read_bytes();self.failed=copy.deepcopy(prior)
        self.old_context_ref=copy.deepcopy(self.ctx);self.old_context_bytes=(self.root/self.ctx['relative_path']).read_bytes()
        self.old_command_raw=(self.receipts/'COMMAND.json').read_bytes();self.old_receipts=self.receipts
        self.ref_prefix='retry-';self.receipts=self.obs/'retry-execution';self.receipts.mkdir()
        self.c['receipt_directory']=str(self.receipts.relative_to(self.root))
        self.c['expected_revision']=prior['revision'];self.c['expected_queue_sha256']=sha(self.failed_raw)
        failed_archive=self.obs/'failed-archive.json'
        failed_archive.write_bytes(self.failed_raw);failed_archive.chmod(0o600)
        self.c['predecessor']['queue_archive']={'relative_path':str(failed_archive.relative_to(self.root)),
            'sha256':sha(self.failed_raw)}
        self.c['predecessor']['history_acceptance']=self.save('history_acceptance.json',{'synthetic_archive_sha256':sha(self.failed_raw)})
        actual_contract=Path(os.environ['PAISHU_REFRESH_RETRY_CONTRACT_CANDIDATE'])
        contract=self.root/'scripts/current_package_contract.py';self.old_contract_raw=contract.read_bytes()
        contract.write_bytes(actual_contract.read_bytes());self.c['source_code_hashes']['scripts/current_package_contract.py']=sha(contract.read_bytes())
        envelope=json.loads((self.root/self.envelope['relative_path']).read_bytes())
        envelope['implementation_hashes']['scripts/current_package_contract.py']=sha(contract.read_bytes())
        self.envelope=self.save('fresh-envelope.json',envelope)
        self.c['root_profile_context']['envelope_relative_path']=self.envelope['relative_path']
        self.c['root_profile_context']['envelope_sha256']=self.envelope['sha256'];self.sign()
        return prior
    def test_retry_actual_failed_CLI_repaired_contract_success_keeps_parent(self):
        prior=self.failed_retry_fixture()
        a=self.cli('current-refresh-retry-bind');self.assertEqual(a.returncode,0,a.stderr.decode())
        bound=self.r.read_json(self.qpath);self.assertEqual(bound[self.t.REFRESH]['transitions'][-1]['state'],'AUTHORIZED')
        self.assertEqual(bound[self.t.REFRESH]['predecessor']['queue_archive']['sha256'],sha(self.failed_raw))
        b=self.cli('current-refresh-build');self.assertEqual(b.returncode,0,b.stderr.decode())
        q=self.r.read_json(self.qpath);self.assertEqual(q[self.t.REFRESH]['transitions'][-1]['state'],'SUCCEEDED')
        for key in ('tasks','counts',self.t.FIELD,self.t.PARENT,self.t.TERMINAL):self.assertEqual(q[key],prior[key])
        self.assertEqual((self.root/self.c['predecessor']['queue_archive']['relative_path']).read_bytes(),self.failed_raw)
        self.assertEqual((self.root/self.old_context_ref['relative_path']).read_bytes(),self.old_context_bytes)
        self.assertEqual((self.old_receipts/'COMMAND.json').read_bytes(),self.old_command_raw)
        bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        self.t.refresh_record(bridge,q)

    def test_retry_rejects_no_repair_reused_bindings_and_nonfailed_parent(self):
        prior=self.failed_retry_fixture();bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        c=copy.deepcopy(self.c)
        old=json.loads(self.old_context_bytes)
        c['source_code_hashes']=copy.deepcopy(old['source_code_hashes'])
        with self.assertRaisesRegex(ValueError,'refresh_retry_actual_execution_source_repair_required'):
            self.t.refresh_retry_parent(bridge,prior,c,self.ctx)
        with self.assertRaisesRegex(ValueError,'refresh_retry_fresh_bindings_required'):
            self.t.refresh_retry_parent(bridge,prior,self.c,self.old_context_ref)
        for field in ('authorization','platform_evidence','receipt_directory'):
            c=copy.deepcopy(self.c);c[field]=copy.deepcopy(old[field])
            with self.assertRaisesRegex(ValueError,'refresh_retry_fresh_bindings_required'):
                self.t.refresh_retry_parent(bridge,prior,c,self.ctx)
        for rows in (prior[self.t.REFRESH]['transitions'][:1],prior[self.t.REFRESH]['transitions'][:2]):
            changed=copy.deepcopy(prior);changed[self.t.REFRESH]['transitions']=copy.deepcopy(rows)
            with self.assertRaisesRegex(ValueError,'refresh_retry_failed_parent_required'):
                self.t.refresh_retry_parent(bridge,changed,self.c,self.ctx)
        changed=copy.deepcopy(prior);changed[self.t.REFRESH]['transitions'][-1]['state']='SUCCEEDED'
        with self.assertRaisesRegex(ValueError,'refresh_retry_failed_parent_required'):
            self.t.refresh_retry_parent(bridge,changed,self.c,self.ctx)
        self.assertEqual(self.qpath.read_bytes(),self.failed_raw)
    def test_retry_Current_lease_CAS_stale_authority_and_raw_drift_refuse(self):
        prior=self.failed_retry_fixture();bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        changed=copy.deepcopy(prior);changed['tasks'][self.t.TASKS[0]]['lease']={'active':True}
        with self.assertRaisesRegex(ValueError,'refresh_retry_active_lease'):
            self.t.refresh_retry_parent(bridge,changed,self.c,self.ctx)
        target=Path(next(iter(self.current)));raw=target.read_bytes();target.write_bytes(b'changed actual Current')
        with self.assertRaises(ValueError):self.execute('current-refresh-retry-bind')
        target.write_bytes(raw)
        with patch.object(self.t,'validate_archive',side_effect=archive_transport):
            session=self.session()
            for revision,digest in ((256,sha(self.failed_raw)),(257,'0'*64)):
                with self.assertRaises(ValueError):session.execute('current-refresh-retry-bind',revision,digest)
        auth=self.root/self.c['authorization']['relative_path'];raw=auth.read_bytes();value=json.loads(raw)
        value.update(issued_at='2020-01-01T00:00:00+00:00',expires_at='2020-01-02T00:00:00+00:00')
        auth.write_bytes(packed(value));self.c['authorization']['sha256']=sha(auth.read_bytes());self.ctx=self.save('refresh-context.json',self.c)
        with self.assertRaisesRegex(ValueError,'refresh_expired'):self.execute('current-refresh-retry-bind')
        self.assertEqual(self.qpath.read_bytes(),self.failed_raw)
    def test_retry_receipt_stdio_forged_failure_and_cycle_depth_refuse(self):
        prior=self.failed_retry_fixture();bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        receipt=json.loads(self.old_command_raw);receipt['exit_code']=0
        changed=copy.deepcopy(prior);changed[self.t.REFRESH]['transitions'][-1]['receipt']=self.save('forged-zero-COMMAND.json',receipt)
        with self.assertRaisesRegex(ValueError,'refresh_actual_receipt'):
            self.t.refresh_record(bridge,changed)
        for name in ('COMMAND.json','stdout','stderr'):
            path=self.old_receipts/name;raw=path.read_bytes();path.write_bytes(raw+b' tamper')
            with self.assertRaises(ValueError):self.execute('current-refresh-retry-bind')
            path.write_bytes(raw)
        old_digest=prior[self.t.REFRESH]['predecessor']['queue_archive']['sha256']
        for seen in ((old_digest,),tuple(str(i).zfill(64) for i in range(8))):
            with self.assertRaisesRegex(ValueError,'refresh_history_cycle_or_depth'):
                self.t.refresh_record(bridge,prior,seen)
        self.assertEqual(self.qpath.read_bytes(),self.failed_raw)
        self.assertEqual((self.root/self.old_context_ref['relative_path']).read_bytes(),self.old_context_bytes)
        self.assertEqual((self.old_receipts/'COMMAND.json').read_bytes(),self.old_command_raw)

    def test_real_V8_profile_binding_resume_guard_rebind_and_readonly(self):
        import current_profile_v8 as v8,postbuild_resume as pb,current_package_contract as contract
        manifest=self.root/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json'
        value={'counts':{k:1 for k in ('live_codex_skills','portable_codex_skills','portable_canonical_skill_files','portable_canonical_top_level_skill_dirs')}}
        self.write(manifest,value);note=contract.render_condensed_runtime_memory(value).encode()
        row={'path':'CURRENT_PACKAGE_RUNTIME.md','type':'file','mode':420,'size':len(note),'sha256':sha(note)}
        source=self.root/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json'
        self.write(source,{'schema_version':'paishu/current-package-source-v1','profile':'current',
            'authority_scope':'package-derived condensed runtime memory source','inventory_digest':objsha([row]),
            'rows':[row],'supersedes':[],'mutation_authority':False})
        profile=v8.CurrentProfileV8(self.r,self.root,self.envelope['relative_path'],self.envelope['sha256'])
        binding=profile.profile_binding();legacy=self.r.v5_profile_binding(self.root,profile.policy())
        actual_contract=sha((self.root/'scripts/current_package_contract.py').read_bytes())
        self.assertNotEqual(actual_contract,legacy['contract_sha256']);self.assertEqual(binding['contract_sha256'],actual_contract)
        self.assertEqual({k:v for k,v in binding.items() if k!='contract_sha256'},
                         {k:v for k,v in legacy.items() if k!='contract_sha256'})
        q=copy.deepcopy(self.q)
        for key in (self.t.FIELD,self.t.PARENT,self.t.TERMINAL):q.pop(key,None)
        q.update(state='RUNNING',current_stage='VERIFY',target_mode='REMEDIATE',cancel_requested=False)
        for i,(task,handler) in enumerate(zip(pb.TASKS,pb.HANDLERS)):
            q['tasks'][task]['definition']={'id':task,'stage':'VERIFY','action_class':'A1','handler':handler,
                'depends_on':[pb.BUILD] if i==0 else [pb.TASKS[i-1]],'kind':'command' if handler else 'aggregate',
                'max_attempts':2,'timeout_seconds':10,'required':True}
        q['tasks'][pb.TASKS[0]].update(status='FAILED',attempts=1)
        q['tasks']['VERIFY-RESTORE']['status']='SUCCEEDED'
        def snapshot(marker):
            portable=[{'path':'synthetic-memory.md','kind':'file','mode':420,'size':1,'sha256':'0'*64}]
            live=copy.deepcopy(portable);live[0]['sha256']=marker*64;diff=self.r.expected_raw_memory_diffs(portable,live)
            return {'portable_entries':portable,'live_entries':live,'raw_diff':diff,'raw_difference_count':len(diff),
                'raw_diff_sha256':self.r.sha256_bytes(self.r.canonical_json(diff)),'raw_memory_parity':False}
        old,new=snapshot('a'),snapshot('b')
        settlement={'schema_version':v8.SCHEMA,'agent_runtime_mutation':False,'observed_changes':False,
            'actor_attribution':'unknown','before':old,'after':old,'settlement_status':'current_profile_ready',
            'successor_required':False,'durable_memory_union_authorized':False,'audit_evidence_refs':['old-before','old-after'],
            'profile_binding':legacy,'source_selection':profile.source_binding(),'current_pre_hashes':self.current}
        q['tasks'][pb.SETTLEMENT]={'status':'SUCCEEDED','lease':None,'result':{'memory_settlement':settlement}}
        self.write(self.qpath,q)
        for name in ('audit_portable_runtime.py','audit_asset_pack_freshness.py','verify_colleague_pack_checksum.sh','final_release_check.sh'):
            target=self.root/'scripts'/name;target.write_text('# synthetic handler source\n')
            self.c['source_code_hashes'][str(target.relative_to(self.root))]=sha(target.read_bytes())
        ctx={'project_root':str(self.root),'queue_path':str(self.qpath),'queue_id':q['queue_id'],
            'evidence_directory':str(self.obs),'revision':q['revision'],'queue_pre_sha256':sha(self.qpath.read_bytes()),
            'tasks':list(pb.TASKS),'definition_sha256':{t:objsha(q['tasks'][t]['definition']) for t in pb.TASKS},
            'current_post_hashes':self.current,'source_code_hashes':self.c['source_code_hashes'],
            'live_code_hashes':self.c['live_code_hashes'],'live_projection_root':str(self.live),
            'metadata_transport':'host-supported-metadata-only','engine_sha256':self.r.engine_sha256(),
            'root_profile_context':self.c['root_profile_context'],'root_profile_sha256':self.envelope['sha256'],
            'historical_settlement_sha256':self.r.sha256_bytes(self.r.canonical_json(settlement)),
            'new_current_pre_hashes':self.current,'new_pair_evidence_refs':['actual-new-before','actual-new-after'],
            'authorization_relative_path':str((self.obs/'verify-auth.json').relative_to(self.root))}
        auth={'schema_version':pb.AUTH_SCHEMA,'decision':'approved','scope':'postbuild-fixed-verify-only',
            'context_sha256':objsha(ctx),'host_memory_write_authorized':False,'source_current_write_authorized':False,
            'public_distribution_authorized':False,**self.period}
        ap=self.root/ctx['authorization_relative_path'];self.write(ap,auth);ctx['authorization_sha256']=sha(ap.read_bytes())
        self.r.V8_ROOT_PROFILE_CONTEXT=dict(self.c['root_profile_context'])
        # Only the metadata transport is synthetic. V8 profile, V5 manifest
        # verification, guard/rebind and registered profile pins remain real.
        with patch.object(self.r,'current_profile_memory_snapshot',return_value=new):
            controller=pb.PostbuildResume(self.r,ctx)
            rebound=controller.rebind(q,ctx['queue_pre_sha256'])
            self.assertEqual(rebound[pb.FIELD]['settlement']['profile_binding'],binding)
            controller.guard(q,rebound[pb.FIELD]['settlement'])
            self.assertEqual(rebound[pb.FIELD]['attempts'],[])
            hooks={k:getattr(self.r,k,None) for k in ('V8_ROOT_PROFILE_CONTEXT','POSTBUILD_NATIVE_BRIDGE')}
            readonly=pb.PostbuildResume(self.r,ctx,readonly_inspection=True)
            readonly.guard(q,rebound[pb.FIELD]['settlement'],check_metadata=False)
            ro_profile=v8.CurrentProfileV8(self.r,self.root,self.envelope['relative_path'],self.envelope['sha256'],readonly_inspection=True)
            self.assertEqual(ro_profile.profile_binding(),binding)
            self.assertTrue(all(getattr(self.r,k,None)==v for k,v in hooks.items()))
        # The old V5 contract constant is intact; actual manifest tampering
        # still refuses the V8 method despite its fresh Root contract hash.
        raw=source.read_bytes();bad=json.loads(raw);bad['rows'][0]['size']+=1;self.write(source,bad)
        with self.assertRaises(ValueError):profile.profile_binding()
        source.write_bytes(raw)
        for target in (self.root/self.envelope['relative_path'],self.root/self.policy['relative_path'],self.root/'scripts/current_package_contract.py'):
            original=target.read_bytes();target.write_bytes(original+b' drift')
            with self.assertRaises(ValueError):profile.profile_binding()
            target.write_bytes(original)
        expired=json.loads((self.root/self.envelope['relative_path']).read_bytes())
        expired.update(issued_at='2020-01-01T00:00:00+00:00',expires_at='2020-01-02T00:00:00+00:00')
        expired_ref=self.save('readonly-expired-envelope.json',expired)
        readonly_profile=v8.CurrentProfileV8(self.r,self.root,expired_ref['relative_path'],expired_ref['sha256'],readonly_inspection=True)
        self.assertEqual(readonly_profile.profile_binding(),binding)
        with self.assertRaises(ValueError):readonly_profile._execution_authority()

    def successful_upgrade_fixture(self):
        self.native_failure_fixture()
        for operation in ('current-refresh-bind','current-refresh-build'):
            result=self.cli(operation);self.assertEqual(result.returncode,0,result.stderr.decode())
        prior=self.r.read_json(self.qpath);self.assertEqual(prior[self.t.REFRESH]['transitions'][-1]['state'],'SUCCEEDED')
        receipt=json.loads((self.receipts/'COMMAND.json').read_bytes());self.success_raw=self.qpath.read_bytes()
        self.success_prior=copy.deepcopy(prior);self.old_context_ref=copy.deepcopy(self.ctx)
        self.old_context_bytes=(self.root/self.ctx['relative_path']).read_bytes();self.old_receipts=self.receipts
        self.old_command_raw=(self.receipts/'COMMAND.json').read_bytes();self.old_sources=copy.deepcopy(self.c['source_code_hashes'])
        self.current=copy.deepcopy(receipt['current_post_hashes']);self.c['current_pre_hashes']=copy.deepcopy(self.current)
        self.ref_prefix='upgrade-';self.receipts=self.obs/'upgrade-execution';self.receipts.mkdir()
        self.c['receipt_directory']=str(self.receipts.relative_to(self.root));self.c['expected_revision']=prior['revision']
        self.c['expected_queue_sha256']=sha(self.success_raw)
        path=self.obs/'upgrade-success-archive.json';path.write_bytes(self.success_raw);path.chmod(0o600)
        self.c['predecessor']['queue_archive']={'relative_path':str(path.relative_to(self.root)),'sha256':sha(self.success_raw)}
        self.c['predecessor']['history_acceptance']=self.save('history_acceptance.json',{'synthetic_archive_sha256':sha(self.success_raw)})
        builder=self.root/'scripts/build_current_package.py';builder.write_text(builder.read_text().replace("b'new Current fixture'","b'upgraded Current fixture'"))
        self.c['source_code_hashes']['scripts/build_current_package.py']=sha(builder.read_bytes());self.sign()
        return prior
    def test_actual_success_CLI_fresh_Source_upgrade_keeps_success_parent(self):
        prior=self.successful_upgrade_fixture()
        for operation in ('current-refresh-upgrade-bind','current-refresh-build'):
            result=self.cli(operation);self.assertEqual(result.returncode,0,result.stderr.decode())
        q=self.r.read_json(self.qpath);self.assertEqual(q[self.t.REFRESH]['transitions'][-1]['state'],'SUCCEEDED')
        receipt=json.loads((self.receipts/'COMMAND.json').read_bytes());self.assertNotEqual(receipt['current_pre_hashes'],receipt['current_post_hashes'])
        for key in ('tasks','counts',self.t.FIELD,self.t.PARENT,self.t.TERMINAL):self.assertEqual(q[key],prior[key])
        self.assertEqual((self.root/self.c['predecessor']['queue_archive']['relative_path']).read_bytes(),self.success_raw)
        self.assertEqual((self.root/self.old_context_ref['relative_path']).read_bytes(),self.old_context_bytes)
        self.assertEqual((self.old_receipts/'COMMAND.json').read_bytes(),self.old_command_raw)
        self.t.refresh_record(SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r),q)

    def test_upgrade_rejects_unchanged_Source_reused_bindings_non_success(self):
        prior=self.successful_upgrade_fixture();bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        c=copy.deepcopy(self.c);c['source_code_hashes']=copy.deepcopy(self.old_sources)
        with self.assertRaisesRegex(ValueError,'refresh_upgrade_actual_execution_source_change_required'):
            self.t.refresh_upgrade_parent(bridge,prior,c,self.ctx)
        with self.assertRaisesRegex(ValueError,'refresh_upgrade_fresh_bindings_required'):
            self.t.refresh_upgrade_parent(bridge,prior,self.c,self.old_context_ref)
        old=json.loads(self.old_context_bytes)
        for key in ('authorization','platform_evidence','receipt_directory'):
            c=copy.deepcopy(self.c);c[key]=copy.deepcopy(old[key])
            with self.assertRaisesRegex(ValueError,'refresh_upgrade_fresh_bindings_required'):
                self.t.refresh_upgrade_parent(bridge,prior,c,self.ctx)
        for rows in (prior[self.t.REFRESH]['transitions'][:2],):
            q=copy.deepcopy(prior);q[self.t.REFRESH]['transitions']=copy.deepcopy(rows)
            with self.assertRaisesRegex(ValueError,'refresh_upgrade_successful_parent_required'):
                self.t.refresh_upgrade_parent(bridge,q,self.c,self.ctx)
        q=copy.deepcopy(prior);q[self.t.REFRESH]['transitions'][-1]['state']='FAILED'
        with self.assertRaisesRegex(ValueError,'refresh_upgrade_successful_parent_required'):
            self.t.refresh_upgrade_parent(bridge,q,self.c,self.ctx)
        self.assertEqual(self.qpath.read_bytes(),self.success_raw)
    def test_upgrade_Current_lease_CAS_expiry_and_explicit_operation(self):
        prior=self.successful_upgrade_fixture();bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        q=copy.deepcopy(prior);q['tasks'][self.t.TASKS[0]]['lease']={'active':True}
        with self.assertRaisesRegex(ValueError,'refresh_upgrade_active_lease'):
            self.t.refresh_upgrade_parent(bridge,q,self.c,self.ctx)
        target=Path(next(iter(self.current)));raw=target.read_bytes();target.write_bytes(b'Current drift')
        with self.assertRaises(ValueError):self.execute('current-refresh-upgrade-bind')
        target.write_bytes(raw)
        with patch.object(self.t,'validate_archive',side_effect=archive_transport):
            session=self.session()
            for revision,digest in ((256,sha(self.success_raw)),(257,'0'*64)):
                with self.assertRaises(ValueError):session.execute('current-refresh-upgrade-bind',revision,digest)
        for operation in ('current-refresh-bind','current-refresh-retry-bind'):
            with self.assertRaisesRegex(ValueError,'refresh_parent_explicit_operation_required'):self.execute(operation)
        auth=self.root/self.c['authorization']['relative_path'];value=json.loads(auth.read_bytes())
        value.update(issued_at='2020-01-01T00:00:00+00:00',expires_at='2020-01-02T00:00:00+00:00')
        auth.write_bytes(packed(value));self.c['authorization']['sha256']=sha(auth.read_bytes());self.ctx=self.save('refresh-context.json',self.c)
        with self.assertRaisesRegex(ValueError,'refresh_expired'):self.execute('current-refresh-upgrade-bind')
        self.assertEqual(self.qpath.read_bytes(),self.success_raw)
    def test_upgrade_forged_success_stdio_cycle_and_depth_refuse(self):
        prior=self.successful_upgrade_fixture();bridge=SimpleNamespace(ctl=SimpleNamespace(project=self.root),r=self.r)
        receipt=json.loads(self.old_command_raw);receipt['exit_code']=9
        q=copy.deepcopy(prior);q[self.t.REFRESH]['transitions'][-1]['receipt']=self.save('forged-success-COMMAND.json',receipt)
        with self.assertRaisesRegex(ValueError,'refresh_actual_receipt'):self.t.refresh_record(bridge,q)
        for name in ('COMMAND.json','stdout','stderr'):
            target=self.old_receipts/name;raw=target.read_bytes();target.write_bytes(raw+b' tamper')
            with self.assertRaises(ValueError):self.execute('current-refresh-upgrade-bind')
            target.write_bytes(raw)
        digest=prior[self.t.REFRESH]['predecessor']['queue_archive']['sha256']
        for seen in ((digest,),tuple(str(i).zfill(64) for i in range(8))):
            with self.assertRaisesRegex(ValueError,'refresh_history_cycle_or_depth'):
                self.t.refresh_record(bridge,prior,seen)
        self.assertEqual(self.qpath.read_bytes(),self.success_raw)
        self.assertEqual((self.root/self.old_context_ref['relative_path']).read_bytes(),self.old_context_bytes)
        self.assertEqual((self.old_receipts/'COMMAND.json').read_bytes(),self.old_command_raw)

if __name__=='__main__':unittest.main()
