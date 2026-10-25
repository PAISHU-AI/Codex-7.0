#!/usr/bin/env python3
import importlib.util,json,os
from datetime import datetime
from pathlib import Path
ROOT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
Q=(ROOT/'00_RUNTIME_GOVERNANCE/queues/queue-20260822-160500-progressive-routing-full-closure-successor.json').resolve()
POST=(ROOT/'00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260822-163000').resolve()
ENGINE=(ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py').resolve()
OUT=(ROOT/'00_RUNTIME_GOVERNANCE/audits/progressive-routing-supporting-candidate-20260822-061733/FULL-CLOSURE-CONTINUATION-AUTHORIZATION.json').resolve()
s=importlib.util.spec_from_file_location('tq',ENGINE); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
q=m.load_queue(Q); value={'schema_version':m.CONTINUATION_AUTH_SCHEMA,'operation':m.CONTINUATION_OPERATION,'decision':'approved','approver':'paishu-owner','rationale':'Continue the exact fresh three-Finding Audit into REMEDIATE; mutation authority remains separately bound to the approved 99-target proposal.'}
value.update(m.continuation_authorization_bindings(q,POST,Q)); value.update({'remediation_authority':False,'plan_digest':None,'target_bindings_digest':None,'issued_at':datetime.now().astimezone().isoformat(timespec='seconds'),'expires_on_drift':True,'external_side_effect':False,'data_leaves_device':False,'sensitive_data_included':False,'raw_session_content_included':False})
fd=os.open(OUT,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600); os.write(fd,(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()); os.close(fd); os.chmod(OUT,0o600)
print(json.dumps({'path':str(OUT),'revision':q['revision']}))
