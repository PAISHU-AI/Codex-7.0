import hashlib,json,unittest
from pathlib import Path
ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');HERE=Path(__file__).resolve().parent
class Tests(unittest.TestCase):
 def test_base_hashes(self):
  pairs={'task-queue-overlay-candidate.json':ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py','catalog-overlay-candidate.json':ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json','registry-overlay-candidate.json':ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/contracts/internal-capability-registry.json','progressive-registry-overlay-candidate.json':ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/contracts/progressive-routing-registry.json'}
  for spec,path in pairs.items():
   value=json.loads((HERE/spec).read_text());expected=value.get('base_sha256') or value['base'][{'catalog-overlay-candidate.json':'catalog_sha256'}[spec]];self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),expected)
 def test_catalog_invariants(self):
  c=json.loads((ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json').read_text());self.assertEqual(c['catalog_version'],'1.4.0');self.assertEqual(len(c['tasks']),104);task=next(x for x in c['tasks'] if x['id']=='REMEDIATE-REFRESH-MANIFESTS');self.assertEqual(task['handler'],'generate-runtime-governance-manifests')
 def test_task_queue_source_anchors(self):
  text=(ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py').read_text();self.assertEqual(text.count('"generate-runtime-governance-manifests": _python("scripts/generate_runtime_governance_manifests.py")'),1);self.assertEqual(text.count('"generate-runtime-governance-manifests": "project-writer-manifests"'),1);self.assertIn('def execute_task(',text);self.assertIn('def validate_approval(',text)
 def test_current_A2_command_has_no_plan_authorization_interface(self):
  text=(ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py').read_text();segment=text[text.index('def execute_task('):text.index('def execute_capability_matrix_inspection')];self.assertNotIn('authorization_path',segment);self.assertNotIn('plan_path',segment)
 def test_overlay_locks_nonmanifest_semantics(self):
  value=json.loads((HERE/'task-queue-overlay-candidate.json').read_text());self.assertTrue(value['invariants']['non_manifest_handler_semantics_unchanged']);self.assertTrue(value['invariants']['approval_thresholds_unchanged'])
if __name__=='__main__':unittest.main()
