from pathlib import Path
import os,sys,unittest
root=Path.cwd();out=root/'00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/memory-settlement-evolution';rel='portable-runtime/.codex/agents/paishu-ceo-agent/'
os.environ['PAISHU_CURRENT_PROFILE_TEST_SOURCE']='/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/current-profile-wave/candidate/scripts/current_package_contract.py'
os.environ['PAISHU_QUEUE_ENGINE_UNDER_TEST']=str(out/'candidate'/rel/'scripts/task_queue.py')
namespace={'__name__':'memory_v3_candidate_tests','__file__':str(root/rel/'tests/test_task_queue.py')}
exec(compile((out/'candidate'/rel/'tests/test_task_queue.py').read_text(),namespace['__file__'],'exec'),namespace)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(namespace['CurrentProfileMemoryV3Tests']) if '--focused' in sys.argv else unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(value) for value in namespace.values() if isinstance(value,type) and issubclass(value,unittest.TestCase) and value is not unittest.TestCase)
result=unittest.TextTestRunner(verbosity=2).run(suite);sys.exit(not result.wasSuccessful())
