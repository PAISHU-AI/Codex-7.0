"""Local deterministic regression tests, not model behavior evaluations."""
from __future__ import annotations
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'check_skill.py'
spec = importlib.util.spec_from_file_location('check_skill', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def front(name='sample-skill'):
    return f'---\nname: {name}\ndescription: "测试使用条件"\nmetadata:\n  version: "1.0.0"\n  language: "zh-CN"\n---\n\n# 入口\n\n明确的执行规则。\n'


def case(i, trigger=True):
    run={'status':'not_run','model':None,'run_date':None,'actual_output':None,'result':None}
    return {'id':f'T{i:02d}','user_request':'创作一个新方案','preconditions':['材料可读'],'should_trigger':trigger,'expected_behavior':['交付文本'],'forbidden_behavior':['不伪造'],'acceptance_assertions':['文本存在'],'tags':['test'],'execution':{'baseline':dict(run),'with_skill':dict(run)}}


def cases():
    return {'schema_version':'1.0.0','skill_name':'sample-skill','cases':[case(i,i<4) for i in range(1,7)]}


class ParserTests(unittest.TestCase):
    def test_valid_frontmatter(self):
        data, body = module.parse_frontmatter(front())
        self.assertEqual(data['metadata']['version'],'1.0.0')
        self.assertIn('执行规则',body)
    def test_missing_frontmatter(self):
        with self.assertRaises(ValueError): module.parse_frontmatter('# Missing')
    def test_duplicate_key(self):
        with self.assertRaises(ValueError): module.parse_frontmatter(front().replace('metadata:', 'name: another\nmetadata:'))
    def test_metadata_must_be_string(self):
        with self.assertRaises(ValueError): module.parse_frontmatter(front().replace('"1.0.0"','1'))
    def test_bom_rejected(self):
        with self.assertRaises(ValueError): module.parse_frontmatter('\ufeff'+front())
    def test_unsupported_yaml_explicit(self):
        with self.assertRaises(ValueError): module.parse_frontmatter(front().replace('description: "测试使用条件"','description: >\n  内容'))


class CaseTests(unittest.TestCase):
    def test_valid_cases(self): self.assertEqual(module.validate_cases(cases()),[])
    def test_duplicate_ids(self):
        data=cases(); data['cases'][1]['id']=data['cases'][0]['id']
        self.assertTrue(module.validate_cases(data))
    def test_string_bool_rejected(self):
        data=cases(); data['cases'][0]['should_trigger']='yes'
        self.assertTrue(module.validate_cases(data))
    def test_run_claim_needs_evidence(self):
        data=cases(); data['cases'][0]['execution']['with_skill']['status']='pass'
        self.assertTrue(module.validate_cases(data))
    def test_not_run_cannot_contain_output(self):
        data=cases(); data['cases'][0]['execution']['with_skill']['actual_output']='伪造结果'
        self.assertTrue(module.validate_cases(data))


class TimelineTests(unittest.TestCase):
    def timeline(self):
        return {'total_seconds':15,'shots':[{'shot_id':'S01','start':0,'end':5},{'shot_id':'S02','start':5,'end':10},{'shot_id':'S03','start':10,'end':15}], 'video_prompts':[{'shot_id':'S01','prompt':'主体翻页。'},{'shot_id':'S02','prompt':'镜头靠近。'},{'shot_id':'S03','prompt':'停住。'}]}
    def test_valid_timeline(self): self.assertEqual(module.validate_timeline(self.timeline()),[])
    def test_gap_detected(self):
        t=self.timeline();t['shots'][1]['start']=6
        self.assertTrue(module.validate_timeline(t))
    def test_overrun_detected(self):
        t=self.timeline();t['shots'][-1]['end']=16
        self.assertTrue(module.validate_timeline(t))
    def test_missing_prompt_detected(self):
        t=self.timeline();t['video_prompts'].pop()
        self.assertTrue(module.validate_timeline(t))
    def test_nan_rejected(self):
        t=self.timeline();t['shots'][0]['end']=float('nan')
        self.assertTrue(module.validate_timeline(t))
    def test_video_total_below_10_rejected(self):
        t=self.timeline(); t['total_seconds']=9; t['shots']=[{'shot_id':'S01','start':0,'end':9}]; t['video_prompts']=[{'shot_id':'S01','prompt':'主体移动。','asset_refs':['@素材1']}]
        self.assertTrue(module.validate_timeline(t))
    def test_video_total_above_30_rejected(self):
        t=self.timeline(); t['total_seconds']=31; t['shots']=[{'shot_id':'S01','start':0,'end':31}]; t['video_prompts']=[{'shot_id':'S01','prompt':'主体移动。','asset_refs':['@素材1']}]
        self.assertTrue(module.validate_timeline(t))
    def test_referenced_video_prompt_requires_at_asset_binding(self):
        t=self.timeline(); t['actual_references']=[{'asset_id':'asset-1','mention':'@素材1','status':'actual_readable'}]; t['video_prompts'][0]['asset_refs']=[]
        self.assertTrue(module.validate_timeline(t))


class TreeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'sample-skill';self.root.mkdir()
        (self.root/'SKILL.md').write_text(front(),encoding='utf-8')
        (self.root/'evals').mkdir();(self.root/'evals/behavior-cases.json').write_text(json.dumps(cases()),encoding='utf-8')
    def test_valid_tree_without_manifest(self):
        self.assertEqual(module.validate_tree(self.root,False)['errors'],[])
    def test_name_mismatch(self):
        (self.root/'SKILL.md').write_text(front('other-name'),encoding='utf-8')
        self.assertTrue(module.validate_tree(self.root,False)['errors'])
    def test_missing_local_resource(self):
        with (self.root/'SKILL.md').open('a',encoding='utf-8') as f:f.write('\n[missing](references/missing.md)\n')
        self.assertTrue(module.validate_tree(self.root,False)['errors'])
    def test_link_escaping_root(self):
        with (self.root/'SKILL.md').open('a',encoding='utf-8') as f:f.write('\n[escape](../../private.txt)\n')
        self.assertTrue(module.validate_tree(self.root,False)['errors'])
    def test_symlink_rejected(self):
        (self.root/'link').symlink_to(self.root/'SKILL.md')
        self.assertTrue(module.validate_tree(self.root,False)['errors'])
    def test_manifest_and_tampering(self):
        files={p.relative_to(self.root).as_posix():{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in self.root.rglob('*') if p.is_file()}
        (self.root/'MANIFEST.json').write_text(json.dumps({'schema_version':'1.0.0','files':files}),encoding='utf-8')
        self.assertEqual(module.validate_tree(self.root,True)['errors'],[])
        with (self.root/'SKILL.md').open('a',encoding='utf-8') as f:f.write('\nchanged\n')
        self.assertTrue(module.validate_tree(self.root,True)['errors'])
    def test_cli_nonzero_missing_root(self):
        proc=subprocess.run([sys.executable,'-B',str(SCRIPT),str(self.root/'absent')],capture_output=True,text=True)
        self.assertNotEqual(proc.returncode,0)
    def test_cli_valid(self):
        proc=subprocess.run([sys.executable,'-B',str(SCRIPT),str(self.root),'--skip-manifest'],capture_output=True,text=True)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
        self.assertEqual(json.loads(proc.stdout)['errors'],[])

if __name__=='__main__': unittest.main()
