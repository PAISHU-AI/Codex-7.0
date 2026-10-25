import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/governance_plan.py'
spec = importlib.util.spec_from_file_location('planner', SCRIPT)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='kba-test-')
        self.root = Path(self.temp.name).resolve()
        self.addCleanup(self.temp.cleanup)
        files = []
        for ident,kind in [('S','source'),('O','knowledge'),('N','knowledge'),('I','index'),('R','review'),('D','knowledge'),('V','projection')]:
            p = self.root / (ident+'.md')
            p.write_text('# synthetic ' + ident,encoding='utf-8')
            files.append({'id':ident,'kind':kind,'path':p.name,'sha256':m.digest(p.read_bytes())})
        self.packet = {'schema':m.SCHEMA,'scope':'synthetic refund policy','as_of':'2026-09-28',
                       'files':files,'existing':[{'id':'old','file_id':'O','source_ids':['S'],'applicability':'product A'}],
                       'incoming':[{'id':'new','file_id':'N','source_ids':['S'],'applicability':'product A','supersedes':['old']}],
                       'search':{'index_ids':['I'],'examined_ids':['old'],'queries':['refund duration'],'coverage':'bounded'},
                       'decisions':[{'id':'new','action':'replace','targets':['old'],'evidence_ids':['S','R'],
                                     'review_file_id':'R','reviewer':'synthetic owner','rationale':'source explicitly replaces old policy',
                                     'checks':{'source_authority':True,'applicability':True,'claim_comparison':True,'explicit_supersession':True}}],
                       'dependencies':[['S','O'],['O','D'],['D','V'],['V','O']]}

    def build(self):
        (self.root/'packet.json').write_text(json.dumps(self.packet),encoding='utf-8')
        return m.build(self.root,'packet.json')

    def test_reviewed_replace_and_transitive_cycle(self):
        result=self.build()
        self.assertEqual(result['status'],'reviewed_candidate')
        self.assertEqual(result['affected_file_ids'],['D','O','S','V'])
        self.assertFalse(result['mutation_authority'])
        self.assertEqual(result['impact_coverage'],'declared_edges_only')

    def test_missing_review_never_auto_accepts(self):
        del self.packet['decisions'][0]['reviewer']
        self.assertIn('owner_review_missing', self.build()['decisions'][0]['issues'])

    def test_newer_date_alone_not_supersession(self):
        self.packet['incoming'][0]['supersedes']=[]
        self.packet['incoming'][0]['effective_from']='2026-09-27'
        self.assertIn('supersession_unproven',self.build()['decisions'][0]['issues'])

    def test_review_due_does_not_expire(self):
        self.packet['incoming'][0]['review_due_at']='2026-09-01'
        issues=self.build()['decisions'][0]['issues']
        self.assertIn('review_due_not_expired',issues)
        self.assertNotIn('explicitly_expired',issues)

    def test_future_effective_is_not_current(self):
        self.packet['incoming'][0]['effective_from']='2026-10-01'
        self.assertIn('not_yet_effective',self.build()['decisions'][0]['issues'])

    def test_partial_search_stays_partial(self):
        self.packet['search']['coverage']='partial'
        self.assertEqual(self.build()['status'],'needs_review')

    def test_all_semantic_classes_supported_not_inferred(self):
        for action in m.ACTIONS:
            with self.subTest(action=action):
                self.packet['decisions'][0]['action']=action
                self.packet['decisions'][0]['targets']=[] if action=='add' else ['old']
                result=self.build()
                self.assertEqual(result['decisions'][0]['action'],action)
                self.assertEqual(result['semantic_execution'],'external_owner_receipts_not_authenticated')

    def test_scope_conflict_and_supplement_need_checks(self):
        for action,issue in [('coexist','scope_distinction_unreviewed'),('supplement','compatibility_unreviewed')]:
            self.packet['decisions'][0]['action']=action
            self.assertIn(issue,self.build()['decisions'][0]['issues'])

    def test_hash_drift_fails(self):
        (self.root/'S.md').write_text('changed')
        with self.assertRaisesRegex(ValueError,'evidence drift'):
            self.build()

    def test_symlink_fails(self):
        (self.root/'S.md').unlink()
        (self.root/'S.md').symlink_to(self.root/'O.md')
        with self.assertRaisesRegex(ValueError,'symlink'):
            self.build()

    def test_path_escape_fails(self):
        self.packet['files'][0]['path']='../outside'
        with self.assertRaisesRegex(ValueError,'unsafe'):
            self.build()

    def test_duplicate_ids_fail(self):
        self.packet['files'].append(copy.deepcopy(self.packet['files'][0]))
        with self.assertRaisesRegex(ValueError,'duplicate id'):
            self.build()

    def test_knowledge_binary_not_accepted(self):
        self.packet['files'][1]['path']='O.pdf'
        (self.root/'O.md').rename(self.root/'O.pdf')
        with self.assertRaisesRegex(ValueError,'Markdown'):
            self.build()

    def test_missing_dependency_endpoint_fails(self):
        self.packet['dependencies'].append(['S','missing'])
        with self.assertRaisesRegex(ValueError,'unbound dependency'):
            self.build()

    def test_cli_verifies_then_rejects_packet_drift_and_plan_tamper(self):
        result=self.build()
        plan=self.root/'plan.json'
        plan.write_text(json.dumps(result))
        command=[sys.executable,'-B',str(SCRIPT),'verify','--root',str(self.root),'--packet','packet.json','--plan','plan.json']
        self.assertEqual(subprocess.run(command,capture_output=True).returncode,0)
        result['status']='approved'
        plan.write_text(json.dumps(result))
        self.assertEqual(subprocess.run(command,capture_output=True).returncode,2)
        result=self.build(); plan.write_text(json.dumps(result))
        self.packet['scope']='different'; self.build()
        self.assertEqual(subprocess.run(command,capture_output=True).returncode,2)

    def test_read_only_bytes_and_inventory(self):
        self.build()
        before={p.name:p.read_bytes() for p in self.root.iterdir()}
        m.build(self.root,'packet.json')
        self.assertEqual(before,{p.name:p.read_bytes() for p in self.root.iterdir()})

    def test_malformed_packet_cli_returns_blocked_json(self):
        for invalid in ([], None, {"schema": m.SCHEMA, "as_of":"2026-09-28", "scope":"x", "files":None}):
            (self.root/'packet.json').write_text(json.dumps(invalid))
            out=subprocess.run([sys.executable,'-B',str(SCRIPT),'plan','--root',str(self.root),'--packet','packet.json'],capture_output=True,text=True)
            self.assertEqual(out.returncode,2)
            self.assertEqual(json.loads(out.stdout)['status'],'blocked')

    def test_search_and_checks_bad_types_block(self):
        self.packet['search']=[]
        with self.assertRaisesRegex(ValueError,'search must be object'):
            self.build()
        self.setUp()
        self.packet['decisions'][0]['checks']=[]
        with self.assertRaisesRegex(ValueError,'checks must be object'):
            self.build()

    def test_oversized_input_fails(self):
        (self.root/'packet.json').write_bytes(b' '* (m.MAX_BYTES+1))
        with self.assertRaisesRegex(ValueError,'size limit'):
            m.build(self.root,'packet.json')

    def test_unknown_empty_applicability_never_complete(self):
        self.packet['incoming'][0]['applicability']=''
        self.packet['decisions'][0]['action']='unknown'
        issues=self.build()['decisions'][0]['issues']
        self.assertIn('applicability_unknown',issues)
        self.assertIn('semantic_resolution_required',issues)


if __name__=='__main__':
    unittest.main()
