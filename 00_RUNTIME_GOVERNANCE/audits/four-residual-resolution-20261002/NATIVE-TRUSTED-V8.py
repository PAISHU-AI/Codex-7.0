"""New independently Root-approved V8 context; no historical authority inheritance."""
import runpy,os,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
n=runpy.run_path(str(HERE/'FRESH-NATIVE-DRIVER.py'))
PROJECT=n['PROJECT'];QUEUE=n['QUEUE'];REPORT=HERE;engine=n['engine'];queue=n['queue']
ENVELOPE_REL='00_RUNTIME_GOVERNANCE/audits/four-residual-resolution-20261002/root-observations/ROOT-V8-ENVELOPE.json'
ENVELOPE_SHA='b156505a99299d1a15e21586027de7facac46b9eb48b225112fb39478db29145'
assert hashlib.sha256((PROJECT/ENVELOPE_REL).read_bytes()).hexdigest()==ENVELOPE_SHA
os.environ.update(PAISHU_CURRENT_PROFILE_PROJECT=str(PROJECT),PAISHU_CURRENT_PROFILE_QUEUE_ID='queue-b4338a1fc282c8e06cd840f1',PAISHU_CURRENT_PROFILE_ENVELOPE=ENVELOPE_REL,PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256=ENVELOPE_SHA)
