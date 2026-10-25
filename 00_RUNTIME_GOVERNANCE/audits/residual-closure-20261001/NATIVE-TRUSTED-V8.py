"""Root-approved currenttask V8 context, never inherited historical authority."""
import runpy,os,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
n=runpy.run_path(str(HERE/'NATIVE-DRIVER.py'))
PROJECT=n['PROJECT'];QUEUE=n['QUEUE'];REPORT=n['REPORT'];engine=n['engine'];queue=n['queue']
ENVELOPE_REL='00_RUNTIME_GOVERNANCE/audits/residual-closure-20261001/root-observations/ROOT-RESIDUAL-CURRENT-V8-ENVELOPE-APPROVED.json'
ENVELOPE_SHA='7ce05fc880e7c289958a541ab30ca420c2e1e471ab01a3bafb728cc51574b5a5'
assert hashlib.sha256((PROJECT/ENVELOPE_REL).read_bytes()).hexdigest()==ENVELOPE_SHA
os.environ.update(PAISHU_CURRENT_PROFILE_PROJECT=str(PROJECT),PAISHU_CURRENT_PROFILE_QUEUE_ID='queue-b4338a1fc282c8e06cd840f1',PAISHU_CURRENT_PROFILE_ENVELOPE=ENVELOPE_REL,PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256=ENVELOPE_SHA)
