"""New independently Root-approved V8 context; no historical authority inheritance."""
import runpy,os,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
n=runpy.run_path(str(HERE/'FRESH-NATIVE-DRIVER.py'))
PROJECT=n['PROJECT'];QUEUE=n['QUEUE'];REPORT=HERE;engine=n['engine'];queue=n['queue']
ENVELOPE_REL='00_RUNTIME_GOVERNANCE/audits/paishu-mit-holder-default-20261003/root-observations/ROOT-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json'
ENVELOPE_SHA='fcd6f782429db1f95e2ec634424fad0f2c7b0bbd59c479fe0ab9ded9d879f5d3'
assert hashlib.sha256((PROJECT/ENVELOPE_REL).read_bytes()).hexdigest()==ENVELOPE_SHA
os.environ.update(PAISHU_CURRENT_PROFILE_PROJECT=str(PROJECT),PAISHU_CURRENT_PROFILE_QUEUE_ID='queue-b4338a1fc282c8e06cd840f1',PAISHU_CURRENT_PROFILE_ENVELOPE=ENVELOPE_REL,PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256=ENVELOPE_SHA)
