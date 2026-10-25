"""New independently Root-approved V8 context; no historical authority inheritance."""
import runpy,os,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
n=runpy.run_path(str(HERE/'FRESH-NATIVE-DRIVER.py'))
PROJECT=n['PROJECT'];QUEUE=n['QUEUE'];REPORT=HERE;engine=n['engine'];queue=n['queue']
ENVELOPE_REL='00_RUNTIME_GOVERNANCE/audits/global-role-coverage-20261002/root-observations/ROOT-RESUME-04-CURRENT-SOURCE-V8-ENVELOPE.json'
ENVELOPE_SHA='138f646acc556dcbf37897a275691120d96cdf1127e893db7154686ec5415f9b'
assert hashlib.sha256((PROJECT/ENVELOPE_REL).read_bytes()).hexdigest()==ENVELOPE_SHA
os.environ.update(PAISHU_CURRENT_PROFILE_PROJECT=str(PROJECT),PAISHU_CURRENT_PROFILE_QUEUE_ID='queue-b4338a1fc282c8e06cd840f1',PAISHU_CURRENT_PROFILE_ENVELOPE=ENVELOPE_REL,PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256=ENVELOPE_SHA)
