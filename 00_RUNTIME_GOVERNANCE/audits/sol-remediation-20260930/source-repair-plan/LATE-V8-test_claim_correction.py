import ast,copy,runpy,unittest
from pathlib import Path
from unittest.mock import patch
N=runpy.run_path('/private/tmp/paishu-sol-native-final.py');E=N['engine'];BASE=N['queue']();PATH=N['QUEUE']
SOURCE=Path('/private/tmp/paishu-sol-v8-claim-correction-20260930/scripts/task_queue_parts/part_09.py')
node=next(n for n in ast.parse(SOURCE.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='claim_task')
exec(compile(ast.Module(body=[node],type_ignores=[]),str(SOURCE),'exec'),E.__dict__)
class ClaimCorrectionTests(unittest.TestCase):
 def run_claim(self,queue):
  def mutation(path,rev,operation):
   self.assertEqual(path,PATH);self.assertEqual(rev,185)
   E.validate_queue_data(queue,path=PATH)
   operation(queue)
   E.refresh(queue)
   E.validate_queue_data(queue,path=PATH)
   return queue,None
  with patch.object(E,'mutate',side_effect=mutation):return E.claim_task(PATH,'VERIFY-BUILD-CURRENT-PACKAGE','bounded-isolated-claim-fixture',180,185)
 def test_real_root_bound_v8_claim_reaches_running(self):
  q=self.run_claim(copy.deepcopy(BASE));self.assertEqual(q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['status'],'RUNNING')
 def test_missing_settlement_rejected(self):
  q=copy.deepcopy(BASE);q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']=None
  with self.assertRaises(E.QueueError):self.run_claim(q)
 def test_source_inventory_drift_rejected(self):
  q=copy.deepcopy(BASE);q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']['source_selection']['selected_inventory_sha256']='0'*64
  with self.assertRaises((E.QueueError, ValueError)):self.run_claim(q)
 def test_missing_root_context_rejected(self):
  with patch.dict('os.environ',{},clear=True):
   with self.assertRaises(E.QueueError):self.run_claim(copy.deepcopy(BASE))
if __name__=='__main__':unittest.main()
