import importlib.util,json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('kg',Path(__file__).resolve().parents[1]/'scripts/knowledge_governance.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Pruning(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve()
  self.real=self.root/'knowledge';self.real.mkdir();self.excluded=self.root/'00_RUNTIME_GOVERNANCE/evolution';self.excluded.mkdir(parents=True)
  marker={'schema_version':m.MARKER_SCHEMA,'id':'real','metadata_globs':['**/metadata.yml'],'exclude_globs':[],'vector_projections':[]}
  (self.real/m.MARKER_NAME).write_text(json.dumps(marker));(self.excluded/m.MARKER_NAME).write_text(json.dumps(marker))
 def guard(self):
  original=os.scandir;blocked=self.excluded
  def scan(path):
   if Path(path)==blocked:raise AssertionError('excluded directory enumerated')
   return original(path)
  return patch('os.scandir',side_effect=scan)
 def test_root_discovery_prunes_before_io(self):
  with self.guard():roots,findings=m.discover_roots(self.root)
  self.assertEqual(['real'],[r['id'] for r in roots]);self.assertEqual([],findings)
 def test_unregistered_metadata_prunes_before_io(self):
  other=self.root/'unregistered';other.mkdir();(other/'metadata.yml').write_text('id: other');(self.excluded/'metadata.yml').write_text('id: excluded')
  with self.guard():findings=m.find_unregistered_candidates(self.root,[{'root':self.real}])
  self.assertEqual(['unregistered'],findings[0]['evidence']['candidate_parents'])
 def test_symlink_directory_not_traversed(self):
  (self.root/'alias').symlink_to(self.real,target_is_directory=True)
  roots,findings=m.discover_roots(self.root)
  self.assertEqual(['real'],[r['id'] for r in roots]);self.assertEqual([],findings)
 def test_permission_failure_not_success(self):
  original=os.scandir
  def scan(path):
   if Path(path)==self.real:raise PermissionError('fixture denied')
   return original(path)
  with patch('os.scandir',side_effect=scan), self.assertRaises(OSError):m.discover_roots(self.root)
if __name__=='__main__':unittest.main()
