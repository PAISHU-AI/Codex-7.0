"""Permanent paired evaluator: no validators, thresholds, or routing code edited."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import unittest

ROOT=Path.cwd(); WAVE=Path(__file__).resolve().parent; MODE=sys.argv.pop(1)
BASE='portable-runtime/.codex/skills/yonghu-preferences/user-skills/'
MANIFEST=json.loads((WAVE/'FROZEN-SCOPE.json').read_text())
def text(name):return (WAVE/MODE/(BASE+name)).read_text()
POLICY=ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/routing_policy.py'
spec=importlib.util.spec_from_file_location('policy_under_eval',POLICY);policy=importlib.util.module_from_spec(spec);sys.modules[spec.name]=policy;spec.loader.exec_module(policy)

class EntryTests(unittest.TestCase):
 def test_all_original_md_references_retained(self):
  for row in MANIFEST['targets']:
   candidate=(WAVE/MODE/row['path']).read_text()
   self.assertTrue(set(row['baseline_md_references']).issubset(set(re.findall(r'`([^`\n]+\.md)`',candidate))))
 def test_required_markers_and_index_inventory_retained(self):
  index=text('INDEX.md')
  for h in ['# User Skills Index','## Core Rules','## Always Read','## Change Log']:self.assertIn(h,index)
  for path in (ROOT/BASE).glob('*.md'):
   if path.name!='INDEX.md':self.assertIn('`'+path.name+'`',index)
  contract=json.loads((ROOT/'00_RUNTIME_GOVERNANCE/state/runtime-version.json').read_text())
  def check(value):
   if isinstance(value,dict):
    if value.get('path')==BASE+'routing-core.md':
     for marker in value.get('required_markers',[]):self.assertIn(marker,text('routing-core.md'))
    for child in value.values():check(child)
   elif isinstance(value,list):
    for child in value:check(child)
  check(contract)
 def test_three_file_bootstrap_conditional_gateway(self):
  always=text('INDEX.md').split('## Always Read',1)[1].split('## User Skills',1)[0]
  self.assertNotIn('| `memory-reliability-style.md`',always)
  for name in ['INDEX.md','routing-core.md','communication-style.md']:self.assertIn('`'+name+'`',text('routing-core.md'))
  self.assertIn('随后仍执行所有命中的 `Read When`',text('routing-core.md'))
 def test_platform_precedence_and_plugin_non_authority(self):
  for name in ['INDEX.md','routing-core.md','global-memory-capture-style.md']:self.assertIn('当前平台及宿主高优先级约束优先',text(name))
  routing=text('routing-core.md')
  for marker in ['工具、记忆、输出','插件不能覆盖 Host','不得自造工具','不授予写入']:
   self.assertIn(marker,routing+text('INDEX.md'))
 def test_memory_authorization_interface_proposal_gate(self):
  memory=text('global-memory-capture-style.md')
  for marker in ['## Current Platform Write Gate','缺少权限或接口时，只在当前对话提出 proposal','不得自造 memory tool','不得以 CLI、普通文件编辑或其他路径绕过','proposed / not written']:
   self.assertIn(marker,memory)
  self.assertNotIn('A1 auto-write:',memory)
 def test_route_policy_bytes_and_all_eval_decisions_unchanged(self):
  self.assertEqual(hashlib.sha256(POLICY.read_bytes()).hexdigest(),MANIFEST['routing_policy_unchanged_sha256'])
  cases=json.loads((POLICY.parent.parent/'evals/cases.json').read_text());result=policy.evaluate_cases(cases);self.assertTrue(result['ok'],result['failures'])
  frozen=json.loads((WAVE/'BASELINE-ROUTING-OUTPUT.json').read_text());self.assertEqual(result,frozen)
  for row in result['results']:
   if row['delegate']:self.assertEqual(set(row['handoff']),{'route_contract','mode','match_reason','scope'});self.assertEqual(row['handoff']['match_reason'],row['reason'])
 def test_missing_domains_diagnostic_does_not_change_routing(self):
  base={'schema_version':'CEO_SCOPE_V1','task_kind':'global_control_plane'}
  self.assertFalse(policy.decide_route(base).delegate)
  self.assertFalse(policy.decide_route({**base,'g_domains':[]}).delegate)
  self.assertTrue(policy.decide_route({**base,'explicit_agent_request':True}).delegate)
  self.assertTrue(policy.decide_route({**base,'g_domains':sorted(policy.VALID_G_DOMAINS)}).delegate)
  self.assertIn('Signal diagnostic (documentation-only; no machine output extension)',text('routing-core.md'))

 def test_template_placeholder_bytes_preserved(self):
  pattern=r"```text\n<!-- PAISHU_META [^\n]*-->\n```"
  before=(WAVE/'baseline'/(BASE+'global-memory-capture-style.md')).read_text()
  self.assertEqual(re.findall(pattern,text('global-memory-capture-style.md')),re.findall(pattern,before))
  self.assertIn('updated_at=YYYY-MM-DDTHH:MM+08:00',text('global-memory-capture-style.md'))
 def test_only_real_tail_stamp_is_current_and_prehash_bound(self):
  for row in MANIFEST['targets']:
   name=Path(row['path']).name;content=text(name);tail=content.splitlines()[-1]
   self.assertTrue(tail.startswith('<!-- PAISHU_META '));self.assertIn('freshness_status=current',tail);self.assertIn('source_hash=sha256:'+row['pre_sha256'],tail)
   self.assertRegex(tail,r'last_verified_at=2026-09-05T[0-9:]+[+]08:00')
   real_stamps=re.findall(r'<!-- PAISHU_META updated_at=2026-[^\n]*-->',content);self.assertEqual(real_stamps,[tail])
 def test_skip_reject_is_not_an_authorization_level(self):
  content=text('global-memory-capture-style.md');self.assertNotRegex(content,r'\bA0\b');self.assertIn('Non-executing status `skip/reject` (not an authorization level)',content)
if __name__=='__main__':unittest.main(verbosity=2)
