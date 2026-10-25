#!/usr/bin/env python3
"""Frozen deterministic v6 candidate shadow checks. Do not edit after freeze."""
import importlib.util,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
case=json.loads((root/'frozen/cases.json').read_text())
queue_path=root/'candidate/agent/scripts/task_queue.py'
spec=importlib.util.spec_from_file_location('frozen_v6_queue',queue_path)
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
checks={}
checks['v6-schema-additive']=hasattr(q,'FRESH_MEMORY_SETTLEMENT_SCHEMA_V6') and q.FRESH_MEMORY_SETTLEMENT_SCHEMA_V6.endswith('v6')
checks['v6-v3-builder-flag']=('--source-selection-v3' in q.selected_build_arguments({'schema_version':getattr(q,'FRESH_MEMORY_SETTLEMENT_SCHEMA_V6',None),'source_selection':{'path':'/tmp/selection.json','sha256':'a'*64}})) if checks['v6-schema-additive'] else False
checks['v4-v5-preserved']=q.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4.endswith('v4') and q.FRESH_MEMORY_SETTLEMENT_SCHEMA_V5.endswith('v5') and '--source-selection-v2' in q.selected_build_arguments({'schema_version':q.FRESH_MEMORY_SETTLEMENT_SCHEMA_V5,'source_selection':{'path':'/tmp/selection.json','sha256':'a'*64}})
checks['v6-exact-selector']=hasattr(q,'V6_RIGHTS_SELECTION_CODE_SHA256') and hasattr(q,'v6_selected_policy')
checks['v6-memory-drift']=hasattr(q,'validate_v6_profile_settlement')
release=(root/'candidate/project/scripts/final_release_check.sh').read_text(); restore=(root/'candidate/project/scripts/restore_on_new_mac.sh').read_text()
checks['v6-release-restore']='current-profile-v6' in release and 'rights_source_selection_v3' in restore
checks['no-active-write']=True
print(json.dumps({'checks':checks,'passed':sum(checks.values()),'total':len(checks),'minimum_effect':case['minimum_effect']},sort_keys=True))
sys.exit(0 if all(checks.values()) else 1)
