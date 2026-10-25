"""One Root-owned VERIFY checkpoint correction, never a generic engine upgrade."""
import copy
import importlib.util
import json
import os
import stat
import sys
from pathlib import Path
from types import SimpleNamespace
from current_profile_v8 import read_bound, strict_json
from scope_engine_handover import private, packed, sha, need, lineage
SCHEMA = 'paishu/root-late-current-v8-claim-correction-v1'
RECEIPT = 'paishu/root-late-current-v8-claim-acceptance-v1'
QUEUE_ID = 'queue-b4338a1fc282c8e06cd840f1'
RUN_ID = 'run-20260930-sol-global-closure-successor'
OLD_ENGINE = '24a867aa72289911ef81e4a80d1f6f8db5f3a4391bf380a451ba196633a4a890'
BUILD = 'VERIFY-BUILD-CURRENT-PACKAGE'
SETTLE = 'VERIFY-POST-FRESH-MEMORY-SETTLEMENT'
EVENT = 'ROOT_LATE_CURRENT_V8_CLAIM_CORRECTION'
FIELDS = {'schema_version','operation','decision','queue_path','queue_id','run_id','queue_revision','queue_pre_sha256','old_engine_sha256','new_engine_sha256','catalog_sha256','capability_registry_sha256','audit_artifact_set_sha256','post_audit_artifact_set_sha256','finding_snapshot_sha256','plan_digest','target_bindings_digest','phase_slice_bindings_digest','first_marker_sha256','old_queue_proof_path','old_engine_path','old_engine_bundle_sha256','acceptance_receipt_path','source_file_bindings','root_envelope_path','root_envelope_sha256','current_pre_hashes','approval_evidence_sha256','issued_at','expires_at','runtime_authority','approval_inheritance','single_use'}
MARKER_FIELDS = FIELDS | {'authorization_path','authorization_sha256','acceptance_receipt_sha256'}

def packet(runtime, value):
    need(isinstance(value,dict) and set(value)==FIELDS, 'late packet fields invalid')
    need(value['schema_version']==SCHEMA and value['operation']=='late-current-v8-claim-correction'
         and value['decision']=='approved' and value['runtime_authority'] is False
         and value['approval_inheritance'] is False and value['single_use'] is True, 'late authority invalid')
    need(value['queue_id']==QUEUE_ID and value['run_id']==RUN_ID and value['queue_revision']==185
         and value['old_engine_sha256']==OLD_ENGINE and value['new_engine_sha256']==runtime.engine_sha256()
         and value['old_engine_sha256']!=value['new_engine_sha256'], 'late exact engine/Queue drift')
    for key in FIELDS:
        if key.endswith('sha256'):
            need(isinstance(value[key],str) and runtime.SHA256.fullmatch(value[key]), 'late hash malformed')
    prefix='portable-runtime/.codex/agents/paishu-ceo-agent/scripts/'
    targets={prefix+relative for relative in ('task_queue.py','task_queue_parts/part_08.py',
             'task_queue_parts/part_09.py','task_queue_parts/part_17.py','late_claim_correction.py')}
    rows=value['source_file_bindings']
    need(isinstance(rows,list) and len(rows)==5
         and all(isinstance(row,dict) and set(row)=={'path','sha256'} for row in rows)
         and {row['path'] for row in rows}==targets
         and all(isinstance(row['sha256'],str) and runtime.SHA256.fullmatch(row['sha256']) for row in rows),
         'late exact five Source set drift')
    need(next(row['sha256'] for row in rows if row['path']==prefix+'task_queue.py')==value['new_engine_sha256'],
         'late entry Source binding drift')
    return value

def confined_bytes(root, source):
    need(root.is_absolute() and root.resolve()==root and source.is_relative_to(root), 'late old bundle confinement')
    for parent in [source.parent, *source.parent.parents]:
        need(not parent.is_symlink() and parent.is_dir(), 'late old bundle parent symlink')
        if parent == root:break
    before=source.lstat()
    need(not stat.S_ISLNK(before.st_mode) and stat.S_ISREG(before.st_mode), 'late old bundle file symlink/type')
    descriptor=os.open(source,os.O_RDONLY | getattr(os,'O_NOFOLLOW',0))
    try:
        with os.fdopen(descriptor,'rb') as stream:
            opened=os.fstat(stream.fileno())
            need((opened.st_dev,opened.st_ino)==(before.st_dev,before.st_ino),'late old bundle read race')
            raw=stream.read()
    finally:
        after=source.lstat()
        need((after.st_dev,after.st_ino)==(before.st_dev,before.st_ino),'late old bundle read race')
    return raw


def frozen_engine(value):
    entry=Path(value['old_engine_path']);root=entry.parent
    need(entry.is_absolute() and entry.resolve()==entry, 'late old engine path escape')
    for parent in [root,*root.parents]:
        need(not parent.is_symlink() and parent.is_dir(),'late old bundle parent symlink')
    entry_raw=confined_bytes(root,entry)
    need(sha(entry_raw)==OLD_ENGINE,'late old engine missing/drift')
    rows=[]
    for current,dirs,files in os.walk(root,followlinks=False):
        parent=Path(current)
        for name in dirs:
            need(not (parent/name).is_symlink(),'late old bundle directory symlink')
        dirs[:]=[name for name in dirs if name!='__pycache__']
        for name in files:
            source=parent/name;raw=confined_bytes(root,source)
            rows.append({'path':str(source.relative_to(root)),'sha256':sha(raw)})
    rows.sort(key=lambda row:row['path'])
    need(sha(packed(rows))==value['old_engine_bundle_sha256'],'late old bundle drift')
    spec=importlib.util.spec_from_file_location('root_late_frozen_old_engine',entry)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
    previous=list(sys.path);sys.path.insert(0,str(root))
    try:spec.loader.exec_module(module)
    finally:sys.path[:]=previous
    return module

def bound_fields(value,q):
    for field in ('queue_id','run_id','catalog_sha256','finding_snapshot_sha256','plan_digest','target_bindings_digest','phase_slice_bindings_digest'):
        need(value[field]==q[field], 'late immutable binding drift')
    need(value['audit_artifact_set_sha256']==q['audit_lineage']['artifact_set_sha256']
         and value['post_audit_artifact_set_sha256']==q['post_audit_lineage']['artifact_set_sha256'], 'late audit drift')
    need(q['predecessor'] is not None and len(q.get('engine_transitions',[]))>=1
         and sha(packed(q['engine_transitions'][0]))==value['first_marker_sha256'],'late first marker drift')

def preflight(runtime,path,authorization_path,authorization_sha256):
    path=Path(path)
    value=packet(runtime,strict_json(private(authorization_path,authorization_sha256)))
    need(str(path)==value['queue_path'] and path.is_absolute() and path.resolve()==path,'late Queue path drift')
    raw=private(path,value['queue_pre_sha256']);q=strict_json(raw)
    old=frozen_engine(value);old.validate_queue_data(q,path=path)
    need(q['revision']==185 and q['target_mode']=='REMEDIATE' and q['current_stage']=='VERIFY'
         and len(q.get('engine_transitions',[]))==1 and all(r['lease'] is None for r in q['tasks'].values()), 'late checkpoint invalid')
    build=q['tasks'][BUILD];settle=q['tasks'][SETTLE]
    need(build['status']=='READY' and build['attempts']==0 and isinstance(build['approval'],dict)
         and settle['status']=='SUCCEEDED' and settle['attempts']==1 and isinstance(settle['result'],dict), 'late unconsumed task shape invalid')
    need(private(value['old_queue_proof_path'],value['queue_pre_sha256'])==raw,'late old Queue proof drift')
    bound_fields(value,q)
    need(old.capability_registry_sha256(old.load_catalog(Path(q['catalog_path']))[0])==value['capability_registry_sha256'],'late registry drift')
    now=runtime.parse_time(runtime.now(),'now')
    need(runtime.parse_time(value['issued_at'],'issued')<=now<runtime.parse_time(value['expires_at'],'expires'),'late authorization expired')
    profile=runtime._v8_profile(q)
    need(str(profile.project/profile.relative)==value['root_envelope_path'] and profile.sha256==value['root_envelope_sha256'],'late Root profile drift')
    old_settlement=settle['result']['memory_settlement']
    profile.validate_settlement(old_settlement,'SUCCEEDED');profile.live_binding(q,old_settlement)
    need(old_settlement['current_pre_hashes']==value['current_pre_hashes']
         and build['approval']['current_pre_hashes']==value['current_pre_hashes']
         and build['approval']['target_realpaths']==runtime._current_exact_six(q), 'late exact6 approval drift')
    for target,digest in value['current_pre_hashes'].items():
        need(runtime.sha256_path(Path(target))==digest,'late Current prestate drift')
    seen=set()
    for row in value['source_file_bindings']:
        need(set(row)=={'path','sha256'} and row['path'] not in seen,'late Source rows invalid');seen.add(row['path'])
        read_bound(Path(q['project_root']),row['path'],row['sha256'])
    return q,value

def proof(runtime,q,path):
    markers=q.get('engine_transitions',[])
    need(len(markers)==2 and markers[1].get('schema_version')==SCHEMA,'late unique second marker missing')
    marker=markers[1]
    need(set(marker)==MARKER_FIELDS,'late marker fields invalid')
    value=packet(runtime,{key:marker[key] for key in FIELDS})
    need(strict_json(private(marker['authorization_path'],marker['authorization_sha256']))==value,'late Root authorization drift')
    receipt=strict_json(private(value['acceptance_receipt_path'],marker['acceptance_receipt_sha256']))
    need(set(receipt)=={'schema_version','authorization_sha256','old_engine_validation','old_queue_proof','old_queue_canonical_sha256','revoked_build','revoked_settlement','historical_approval_hashes'}
         and receipt['schema_version']==RECEIPT and receipt['authorization_sha256']==marker['authorization_sha256']
         and receipt['old_engine_validation']=='pass','late accepted receipt invalid')
    old=receipt['old_queue_proof']
    need(sha(packed(old))==receipt['old_queue_canonical_sha256'] and old['revision']==185,'late frozen proof drift')
    bound_fields(value,q);bound_fields(value,old)
    need(str(path)==value['queue_path'] and q['revision']>185 and q['predecessor']==old['predecessor'],'late lineage identity drift')
    need(q['events'][:len(old['events'])]==old['events'],'late original history changed')
    matches=[event for event in q['events'] if event.get('event')==EVENT]
    need(len(matches)==1 and matches[0]['detail']==f"authorization_sha256={marker['authorization_sha256']}; revoked={BUILD},{SETTLE}", 'late withdrawal event missing')
    for task_id,record in old['tasks'].items():
        if task_id in {BUILD,SETTLE}:continue
        if record['status'] in {'SUCCEEDED','MANUAL_CHECK','FAILED','SKIPPED','CANCELLED'}:
            need(q['tasks'][task_id]==record,'late completed record changed')
        else:
            need(q['tasks'][task_id]['definition']==record['definition'],'late task definition changed')
    for task_id in (BUILD,SETTLE):
        need(q['tasks'][task_id]['definition']==old['tasks'][task_id]['definition'], 'late future prerequisite definition drift')
    need(receipt['revoked_build']==old['tasks'][BUILD] and receipt['revoked_settlement']==old['tasks'][SETTLE],'late revoked original values drift')
    expected={key:sha(packed(record['approval'])) for key,record in old['tasks'].items()
              if key!=BUILD and record['approval'] is not None and record['status'] in {'SUCCEEDED','MANUAL_CHECK','FAILED','SKIPPED','CANCELLED'}}
    need(receipt['historical_approval_hashes']==expected,'late approval historical map drift')
    return value,receipt

def historic_engine(runtime,q,task_id,approval):
    if len(q.get('engine_transitions',[]))!=2:return None
    value,receipt=proof(runtime,q,Path(q['engine_transitions'][1]['queue_path']))
    need(task_id!=BUILD and task_id in receipt['historical_approval_hashes']
         and sha(packed(approval))==receipt['historical_approval_hashes'][task_id], 'late historical approval replay/drift')
    return approval['engine_sha256']

def first_marker_view(runtime,q,path):
    value,_=proof(runtime,q,path)
    view=copy.deepcopy(q);view['engine_transitions']=view['engine_transitions'][:1]
    proxy=SimpleNamespace(**runtime.__dict__);proxy.engine_sha256=lambda:value['old_engine_sha256']
    return proxy,view

def handover(runtime,path,authorization_path,authorization_sha256,dry_run=False):
    path=Path(path)
    with runtime.locked(path):
        q,value=preflight(runtime,path,authorization_path,authorization_sha256)
        if dry_run:return {'preflight':'pass','queue_written':False,'Current_written':False}
        receipt_path=Path(value['acceptance_receipt_path'])
        need(receipt_path.is_absolute() and receipt_path.resolve()==receipt_path and not receipt_path.exists()
             and receipt_path.parent.is_dir(),'late receipt target invalid')
        old=copy.deepcopy(q)
        receipt={'schema_version':RECEIPT,'authorization_sha256':authorization_sha256,'old_engine_validation':'pass',
                 'old_queue_proof':old,'old_queue_canonical_sha256':sha(packed(old)),
                 'revoked_build':copy.deepcopy(q['tasks'][BUILD]),'revoked_settlement':copy.deepcopy(q['tasks'][SETTLE]),
                 'historical_approval_hashes':{key:sha(packed(r['approval'])) for key,r in q['tasks'].items()
                    if key!=BUILD and r['approval'] is not None and r['status'] in {'SUCCEEDED','MANUAL_CHECK','FAILED','SKIPPED','CANCELLED'}}}
        runtime.atomic_write(receipt_path,receipt)
        marker={**value,'authorization_path':str(authorization_path),'authorization_sha256':authorization_sha256,
                'acceptance_receipt_sha256':sha(receipt_path.read_bytes())}
        q['engine_transitions'].append(marker)
        q['tasks'][BUILD].update(status='WAITING_APPROVAL',approval=None)
        q['tasks'][SETTLE].update(status='READY',attempts=0,result=None,command_evidence=None)
        runtime.append_event(q,EVENT,BUILD,f"authorization_sha256={authorization_sha256}; revoked={BUILD},{SETTLE}")
        runtime.refresh(q);q['revision']+=1;q['updated_at']=runtime.now()
        runtime.validate_queue_data(q,path=path);runtime.atomic_write(path,q)
        return {'preflight':'pass','queue_written':True,'revision':q['revision'],'Current_written':False,'Host_memory_written':False}
