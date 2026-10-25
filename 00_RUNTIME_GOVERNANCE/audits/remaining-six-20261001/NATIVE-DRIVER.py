"""Fresh canonical remaining-lifecycle successor. No historical handler override."""
import os,sys,importlib.util
from pathlib import Path
PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
QUEUE=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20261001-sol-remaining-lifecycle-successor.json'
REPORT=PROJECT/'00_RUNTIME_GOVERNANCE/audits/remaining-six-20261001'
for key in ('PAISHU_CURRENT_PROFILE_PROJECT','PAISHU_CURRENT_PROFILE_QUEUE_ID','PAISHU_CURRENT_PROFILE_ENVELOPE','PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256','PAISHU_CURRENT_PROFILE_QUEUE','PAISHU_RIGHTS_SELECTION','PAISHU_RIGHTS_SELECTION_SHA256','PAISHU_RIGHTS_SELECTION_SCOPE','PAISHU_R16_GUARD_ACTIVE'):os.environ.pop(key,None)
entry=PROJECT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sys.path[:0]=[str(entry.parent),str(PROJECT/'scripts')]
os.environ['PYTHONPATH']=os.pathsep.join([str(entry.parent),str(PROJECT/'scripts')])
import hashlib
os.environ['PAISHU_PACKAGE_SOURCE_SHA256']=hashlib.sha256((PROJECT/'00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json').read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('remaining_native_canonical',entry);engine=importlib.util.module_from_spec(spec);sys.modules[spec.name]=engine;spec.loader.exec_module(engine)
def queue():return engine.load_queue(QUEUE)
