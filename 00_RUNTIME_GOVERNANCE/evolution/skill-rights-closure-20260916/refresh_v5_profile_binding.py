#!/usr/bin/env python3
import importlib.util,json,sys
from pathlib import Path
qp=Path(sys.argv[1]).resolve();ep=Path(sys.argv[2]).resolve();rev=int(sys.argv[3]);s=importlib.util.spec_from_file_location('q',ep);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def op(q):
 rec=q['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT'];sett=rec['result']['memory_settlement'];build=q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']
 if rec['status']!='SUCCEEDED' or build['status']!='WAITING_APPROVAL' or build.get('approval') is not None:raise m.QueueError('profile refresh source state invalid')
 policy=m.v5_selected_policy(Path(q['project_root']),sett);sett['profile_binding']=m.v5_profile_binding(Path(q['project_root']),policy);m.validate_current_profile_live_binding(q,sett);m.append_event(q,'V5_PROFILE_INPUT_BINDING_REFRESHED','VERIFY-POST-FRESH-MEMORY-SETTLEMENT','memory_bytes_changed=false; build_reapproval_pending=true')
q,_=m.mutate(qp,rev,op);print(json.dumps({'ok':True,'revision':q['revision']}))
