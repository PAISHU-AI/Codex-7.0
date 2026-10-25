"""Root-approved currenttask V8 context, never inherited historical authority."""
import runpy,os,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
n=runpy.run_path(str(HERE/'NATIVE-DRIVER.py'))
PROJECT=n['PROJECT'];QUEUE=n['QUEUE'];REPORT=n['REPORT'];engine=n['engine'];queue=n['queue']
ENVELOPE_REL='00_RUNTIME_GOVERNANCE/audits/remaining-six-20261001/root-observations/ROOT-REMAINING-CURRENT-V8-ENVELOPE-APPROVED.json'
ENVELOPE_SHA='bc267b1f1b5298ffe04babf81bf24eb5bdbeecb59d0360af51d1544d2f58b3e9'
assert hashlib.sha256((PROJECT/ENVELOPE_REL).read_bytes()).hexdigest()==ENVELOPE_SHA
os.environ.update(PAISHU_CURRENT_PROFILE_PROJECT=str(PROJECT),PAISHU_CURRENT_PROFILE_QUEUE_ID='queue-b4338a1fc282c8e06cd840f1',PAISHU_CURRENT_PROFILE_ENVELOPE=ENVELOPE_REL,PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256=ENVELOPE_SHA)
