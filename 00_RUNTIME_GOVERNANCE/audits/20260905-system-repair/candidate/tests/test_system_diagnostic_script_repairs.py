import ast,importlib.util,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
TREE=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(TREE/'scripts'))
import current_package_contract as contract
import audit_asset_pack_freshness as freshness
class RepairTests(unittest.TestCase):
 def test_precise_candidate_boundary(self):
  for p in ['00_RUNTIME_GOVERNANCE/remediation/candidate/staging-tree','00_RUNTIME_GOVERNANCE/remediation/run/a/candidate/staging-tree/prompt.txt']:
   self.assertTrue(contract.is_current_source_excluded(Path(p).parts),p)
  for p in ['00_RUNTIME_GOVERNANCE/remediation/run/receipt.json','00_RUNTIME_GOVERNANCE/remediation/run/candidate/manifest.json','00_RUNTIME_GOVERNANCE/remediation/run/candidate/staging-tree-notes/a','docs/candidate/staging-tree/a','00_RUNTIME_GOVERNANCE/remediation/run/staging-tree/a']:
   self.assertFalse(contract.is_current_source_excluded(Path(p).parts),p)
 def fixture(self,root):
  for rel in ['docs/a.md','00_RUNTIME_GOVERNANCE/queues/deep/a','00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json','portable-runtime/.codex/memories/deep/a','docs/.git/deep/a']:
   p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('{}')
 def test_inventory_and_missing_remain_correct(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);self.fixture(root)
   with patch.object(freshness,'INCLUDED_PATHS',('docs','00_RUNTIME_GOVERNANCE','portable-runtime','missing')),patch.object(freshness,'GENERATED_PACKAGE_FILES',{}):
    inventory,missing=freshness.source_contract_inventory(root)
   self.assertEqual(missing,['missing']);self.assertEqual(set(inventory),{'docs/a.md','00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json',freshness.CONDENSED_MEMORY_RELATIVE_PATH})
 def test_prunes_before_enumerating(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);self.fixture(root)
   import os
   original=os.scandir; visited=[]
   def scan(path):
    rel=Path(path).relative_to(root);visited.append(str(rel))
    if any(p in {'queues','.git','memories'} for p in rel.parts):raise AssertionError('entered excluded subtree: '+str(rel))
    return original(path)
   with patch.object(freshness,'INCLUDED_PATHS',('docs','00_RUNTIME_GOVERNANCE','portable-runtime')),patch.object(freshness,'GENERATED_PACKAGE_FILES',{}),patch('os.scandir',scan):
    freshness.source_contract_inventory(root)
   self.assertTrue(visited)
 def test_diff_compatibility_and_totals(self):
  tree=ast.parse((TREE/'scripts/audit_portable_runtime.py').read_text())
  results=[n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='result' for t in n.targets) and isinstance(n.value,ast.Dict)]
  result=next(n.value for n in results if any(isinstance(k,ast.Constant) and k.value=='diffs' for k in n.value.keys))
  fields={k.value:v for k,v in zip(result.keys,result.values) if isinstance(k,ast.Constant)}
  self.assertIn('diff_summary',fields)
  for count in [0,1,50,51,107]:
   env={'full_diffs':{'codex_memories':['x']*count}}
   summary=eval(compile(ast.Expression(fields['diff_summary']),'report','eval'),env)
   diffs=eval(compile(ast.Expression(fields['diffs']),'report','eval'),env)
   self.assertEqual(summary['codex_memories'],{'total':count,'returned':min(50,count),'truncated':count>50})
   self.assertEqual(len(diffs['codex_memories']),min(50,count))
 def test_custom_agent_policy_receives_untruncated_diffs(self):
  tree=ast.parse((TREE/'scripts/audit_portable_runtime.py').read_text())
  assignment=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='raw_custom_agent_diffs' for t in n.targets))
  self.assertIsInstance(assignment.value,ast.Call)
 def test_preservation_fifty_accepted_then_blocking(self):
  import hashlib
  tree=ast.parse((TREE/'scripts/audit_portable_runtime.py').read_text())
  names={'live_only_diff_relative_path','filter_preserved_custom_agent_diffs'}
  functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
  assignment=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='raw_custom_agent_diffs' for t in n.targets))
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);lines=[];rows={}
   for index in range(50):
    name=f'preserved-{index}.toml';(root/name).write_text('safe');lines.append(f'Only in {root}: {name}');rows[name]={'expected_sha256':hashlib.sha256(b'safe').hexdigest(),'max_bytes':4}
   lines.append('Files changed and must block')
   env={'Path':Path,'LIVE_CUSTOM_AGENTS':root,'PORTABLE_CUSTOM_AGENTS':root/'unused','DIFF_EXCLUDES':[], 'run_diff':lambda *a,**kw:lines,'sha256_file':lambda p:hashlib.sha256(p.read_bytes()).hexdigest()}
   exec(compile(ast.Module(body=functions+[assignment],type_ignores=[]),'extracted','exec'),env)
   blocked,accepted,errors=env['filter_preserved_custom_agent_diffs'](env['raw_custom_agent_diffs'],{'preserved_live_only_files':list(rows),'preserved_live_only_file_contracts':rows})
   self.assertEqual(accepted,lines[:50]);self.assertEqual(blocked,[lines[50]]);self.assertEqual(errors,[])
 def closeout_fixture(self, root):
  paths=['src/.DS_Store','src/__pycache__/nested/x.pyc','src/__pycache__/nested/y.txt','src/a.pyo','src/.git/deep/a.pyc','.git/deep/a.pyc','portable-runtime/x/a.pyc','src/portable-runtime/x/a.pyc','输出/x/a.pyc','缓存/x/a.pyc','output/x/a.pyc']
  for rel in paths:
   p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('x')
 def test_closeout_outputs_all_flag_combinations(self):
  import clean_after_delivery as closeout
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);self.closeout_fixture(root)
   (root/'linked').symlink_to(root/'src',target_is_directory=True)
   for output in [False,True]:
    for runtime in [False,True]:
     with patch.object(closeout,'PROJECT',root):actual=closeout.collect_targets(output,runtime)
     expected=['src/.DS_Store','src/__pycache__','src/__pycache__/nested/x.pyc','src/a.pyo']
     if output:expected+=['输出/x/a.pyc','缓存/x/a.pyc','output/x/a.pyc']
     if runtime:expected+=['portable-runtime/x/a.pyc','src/portable-runtime/x/a.pyc']
     self.assertEqual(actual,sorted({root/p for p in expected},key=lambda p:(len(p.parts),str(p)),reverse=True))
 def test_closeout_prunes_directories_before_scan(self):
  import os, clean_after_delivery as closeout
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);self.closeout_fixture(root);original=os.scandir
   def scan(path):
    parts=Path(path).relative_to(root).parts
    if any(p in {'.git','portable-runtime','输出','缓存','output'} for p in parts):raise AssertionError('entered excluded subtree')
    return original(path)
   with patch.object(closeout,'PROJECT',root),patch('os.scandir',scan):closeout.collect_targets(False,False)
 def test_closeout_protected_roots_are_never_enumerated(self):
  import os, clean_after_delivery as closeout
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);self.closeout_fixture(root)
   protected={'00_RUNTIME_GOVERNANCE','skill_system','docs','scripts','memory_staging'}
   for name in protected:
    for zone in ['audits','evolution','deep']:
     p=root/name/zone/'fixture'/'x.pyc';p.parent.mkdir(parents=True,exist_ok=True);p.write_text('x')
   original=os.scandir
   def scan(path):
    parts=Path(path).relative_to(root).parts
    if parts and parts[0] in protected:raise AssertionError('entered protected root: '+parts[0])
    return original(path)
   for output in [False,True]:
    for runtime in [False,True]:
     with patch.object(closeout,'PROJECT',root),patch('os.scandir',scan):
      result=closeout.collect_targets(output,runtime)
     self.assertFalse(any(p.relative_to(root).parts[0] in protected for p in result))
if __name__=='__main__':unittest.main(verbosity=2)
