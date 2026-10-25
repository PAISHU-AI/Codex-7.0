from __future__ import annotations
import hashlib, importlib.util, json
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
MODULE_PATH=ROOT/'scripts/rights_source_selection.py'
POLICY_PATH=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-rights-closure-20260916/V7-RIGHTS-SOURCE-INCLUSION-CLEANROOM-v1.json'
SPEC=importlib.util.spec_from_file_location('rights_selection',MODULE_PATH);RIGHTS=importlib.util.module_from_spec(SPEC);assert SPEC and SPEC.loader;SPEC.loader.exec_module(RIGHTS)
class CleanRoomRightsSelectionTests(unittest.TestCase):
 def setUp(self):
  self.digest=hashlib.sha256(POLICY_PATH.read_bytes()).hexdigest();self.selection=RIGHTS.Selection(ROOT,POLICY_PATH,self.digest)
 def test_reviewed_cleanroom_policy_has_no_exclusions(self):
  self.assertEqual(RIGHTS.ROOTS,());self.assertEqual(RIGHTS.NAMES,());self.assertEqual(self.selection.policy['decision'],'include_reviewed_cleanroom');self.assertEqual(self.selection.policy['excluded'],[]);self.assertEqual(self.selection.raw_portable_count,349);self.assertEqual(self.selection.selected_skill_count,349)
 def test_four_cleanroom_skills_have_mit_and_attribution(self):
  records={row['name']:row for row in json.loads((ROOT/RIGHTS.REVIEW).read_text())['records']}
  for name in ('graphic-design-rules','logo-designer','vi-system-designer','visual-asset-card'):
   row=records[name];self.assertEqual(row['license'],'MIT');self.assertEqual(row['redistribution_status'],'reviewed-license-and-attribution');self.assertTrue(row['license_evidence'].endswith('/LICENSE'));self.assertTrue(row['attribution_evidence'].endswith('source-attribution.md'))
 def test_selected_inventory_is_full_portable_inventory(self):
  names={row['path'].split('/')[0] for row in RIGHTS.selected_inventory(ROOT) if row['path'].endswith('/SKILL.md') and row['path'].count('/')==1};self.assertEqual(len(names),349)
  for name in ('graphic-design-rules','logo-designer','vi-system-designer','visual-asset-card'):self.assertIn(name,names)
 def test_index_projection_is_identity(self):
  raw=(ROOT/RIGHTS.INDEX).read_bytes();self.assertEqual(RIGHTS.project_index(raw),raw)
 def test_public_preflight_accepts_reviewed_sources(self):self.assertIsNone(RIGHTS.public_preflight(ROOT))
 def test_policy_recheck_is_stable(self):
  refreshed=self.selection.recheck();self.assertEqual(refreshed.digest,self.digest);self.assertEqual(refreshed.policy['selected_source_inventory_sha256'],self.selection.policy['selected_source_inventory_sha256'])
 def test_bad_policy_digest_fails_closed(self):
  with self.assertRaises(ValueError):RIGHTS.Selection(ROOT,POLICY_PATH,'0'*64)
 def test_source_review_drift_fails_closed(self):
  policy=dict(self.selection.policy);policy['source_review_manifest_sha256']='0'*64;temporary=ROOT/'00_RUNTIME_GOVERNANCE/evolution/skill-rights-closure-20260916/.bad-policy.json';temporary.write_bytes(RIGHTS.packed(policy)+b'\n')
  try:
   with self.assertRaises(ValueError):RIGHTS.Selection(ROOT,temporary,hashlib.sha256(temporary.read_bytes()).hexdigest())
  finally:temporary.unlink(missing_ok=True)
if __name__=='__main__':unittest.main()
