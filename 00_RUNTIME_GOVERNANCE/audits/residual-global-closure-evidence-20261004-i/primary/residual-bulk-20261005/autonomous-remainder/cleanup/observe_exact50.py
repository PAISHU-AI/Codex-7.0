"""One foreground, exact-allowlist metadata observation; no cleanup surface."""
import os, stat, json, hashlib, time, datetime
from pathlib import Path
from collections import Counter

ROOT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
OUT = Path(__file__).parent
SOURCE = ROOT/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
EXPECTED = {'BULK-PROJECT-CLOSEOUT.stdout':'be55b48a00161ce116fa2ed0001139be0edc34020c9d9178fdc172a96e0dc0fb','ROOT-BULK-PROJECT-CLOSEOUT-RECEIPT.json':'5e707e458d0a47b9b42f03711d25e97947753bdc49d6bb2d9fabe20288d980ae'}
canon=lambda o: json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'))
sha=lambda b: hashlib.sha256(b).hexdigest()
finger=lambda s: dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,nlink=s.st_nlink,allocated_bytes=s.st_blocks*512)
sources=[]
for name,expected in EXPECTED.items():
    p=SOURCE/name
    assert not p.is_symlink()
    b=p.read_bytes()
    assert sha(b)==expected, 'source drift'
    sources.append(dict(path=str(p),sha256=expected))
lines=(SOURCE/'BULK-PROJECT-CLOSEOUT.stdout').read_text().splitlines()
rels=[s[len('cleanup_candidate='):] for s in lines if s.startswith('cleanup_candidate=')]
assert len(rels)==len(set(rels))==50
assert all(not Path(s).is_absolute() and '..' not in Path(s).parts for s in rels)
start=time.monotonic(); now=datetime.datetime.now(datetime.timezone.utc).isoformat()
run='exact50-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
rst=os.lstat(ROOT); items=[]; errors=[]
flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
for rel in rels:
    item=dict(path=str(ROOT/rel),relative_path=rel,root_path=str(ROOT),open_file_state='unknown',reference_state='unknown',git_state='unknown',mutation_authority=False)
    category='os_metadata' if Path(rel).name=='.DS_Store' else 'build_or_cache'
    item['category']=category
    item['id']='item-'+sha(canon(dict(category=category,path=item['path'],schema='paishu-cleaner/item-id-v2')).encode())[:24]
    item['id_schema']='paishu-cleaner/item-id-v2'
    high=Path(rel).parts[0] in ('knowledge-retrieval','PAISHU Knowledge Base')
    item['ordinary_cleanup_priority']=None if high else 'P3'
    item['priority']=None if high else 'P3'
    item['disposition']='excluded_governed_asset_metadata_only' if high else 'report_only_incomplete_evidence'
    item['regenerability']='not_applicable_os_metadata' if category=='os_metadata' else 'possible_python_or_test_cache; source/config not inspected; unverified'
    item['possible_use']='Finder folder metadata' if category=='os_metadata' else 'Python imports/test runner cache; present use unknown'
    item['directory_tree_fingerprint']=None
    item['directory_membership']='not_enumerated'
    fds=[]; bindings=[]; holds=[]
    try:
        if time.monotonic()-start>60: raise RuntimeError('budget exhausted')
        fd=os.open(ROOT,flags); fds.append(fd)
        assert finger(os.fstat(fd))==finger(rst), 'root drift'
        for part in Path(rel).parts[:-1]:
            for hold in ('.paishu-keep','.cleaner-keep','.keep'):
                try: os.stat(hold,dir_fd=fd,follow_symlinks=False); holds.append(hold)
                except FileNotFoundError: pass
            s=os.stat(part,dir_fd=fd,follow_symlinks=False)
            assert stat.S_ISDIR(s.st_mode) and s.st_dev==rst.st_dev, 'ancestor link/type/device blocked'
            child=os.open(part,flags,dir_fd=fd)
            assert finger(os.fstat(child))==finger(s), 'ancestor drift'
            bindings.append((fd,part,s)); fds.append(child); fd=child
        for hold in ('.paishu-keep','.cleaner-keep','.keep'):
            try: os.stat(hold,dir_fd=fd,follow_symlinks=False); holds.append(hold)
            except FileNotFoundError: pass
        s=os.stat(Path(rel).name,dir_fd=fd,follow_symlinks=False)
        item.update(exists=True,type='regular_file' if stat.S_ISREG(s.st_mode) else 'directory' if stat.S_ISDIR(s.st_mode) else 'symlink' if stat.S_ISLNK(s.st_mode) else 'other',fingerprint=finger(s),mode_octal=oct(stat.S_IMODE(s.st_mode)),content_sha256=None,holds_detected=holds)
        item['prehash_kind']='lstat_metadata_sha256'
        item['prehash']=sha(canon(finger(s)).encode())
        item['realpath']=item['path'] if not stat.S_ISLNK(s.st_mode) else None
        if s.st_dev!=rst.st_dev or stat.S_ISLNK(s.st_mode) or holds or not(stat.S_ISDIR(s.st_mode) or stat.S_ISREG(s.st_mode)):
            item.update(priority=None if high else 'P4',ordinary_cleanup_priority=None if high else 'P4',disposition='preserve_safety_exclusion')
        elif not high and stat.S_ISREG(s.st_mode) and Path(rel).suffix=='.pyc' and s.st_nlink==1:
            filefd=os.open(Path(rel).name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd); fds.append(filefd)
            assert finger(os.fstat(filefd))==finger(s) and stat.S_ISREG(os.fstat(filefd).st_mode)
            h=hashlib.sha256()
            while True:
                b=os.read(filefd,1024*1024)
                if not b: break
                h.update(b)
            assert finger(os.fstat(filefd))==finger(s)
            assert finger(os.stat(Path(rel).name,dir_fd=fd,follow_symlinks=False))==finger(s)
            item['content_sha256']=h.hexdigest(); item['prehash_kind']='content_sha256'; item['prehash']=h.hexdigest()
        for parent,name,bound in bindings:
            assert finger(os.stat(name,dir_fd=parent,follow_symlinks=False))==finger(bound), 'ancestor post-read drift'
    except FileNotFoundError:
        item.update(exists=False,type='missing',fingerprint=None,prehash=None,disposition='missing_noop_no_inferred_deletion')
    except Exception as exc:
        errors.append(dict(path=item['path'],error=str(exc)))
        item.update(disposition='blocked_observation',observation_error=str(exc))
    finally:
        for fd in reversed(fds): os.close(fd)
    item['legacy_v1_id']=sha(('P3\0'+category+'\0'+item['path']+'\0None').encode())[:24]
    items.append(item)
roots=[dict(path=str(ROOT),realpath=str(ROOT),device=rst.st_dev,inode=rst.st_ino)]
payload=dict(schema='paishu-cleaner/p0-plan-v2',run_id=run,session_id='residual-primary-v3',batch_id='autonomous-exact50-s1',scan_tier='S1_FAST',zone_ids=['exact50-allowlist'],roots=roots,fixed_targets=[])
digest=sha(canon(payload).encode())
counts=Counter(i['priority'] or 'excluded_governed' for i in items)
report=dict(schema='paishu-cleaner/scan-report-v2',producer='paishu-cleaner-agent exact allowlist observation adapter',registered_cli_scan_executed=False,engine_input_eligible=False,mode='SCAN',scan_tier='S1_FAST',run_id=run,session_id=payload['session_id'],batch_id=payload['batch_id'],created_at=now,status='partial',target_metadata_coverage_complete=not errors,ordinary_engine_scan_complete=False,mutation_authority=False,cleanup_writes_performed=False,writes_performed=False,actual_released_allocated_bytes=0,roots=roots,zones=[dict(id='exact50-allowlist',recursive_scan=False,exact_paths=50)],source_bindings=sources,settings=dict(follow_symlinks=False,cross_mounts=False,recursive_scan=False,max_entries=50,time_budget_seconds=60,duplicate_scan_enabled=False,reference_audit_enabled=False),summary=dict(total_candidates=50,candidate_counts=dict(counts),scan_incomplete=True,scan_error_count=len(errors),budget=dict(status='complete' if not errors else 'partial',entries_seen=50,elapsed_seconds=time.monotonic()-start),estimated_space=dict(P0_fixed_plan_bytes=0,actionable_bytes=0,observed_regular_allocated_bytes=sum(i.get('fingerprint',{}).get('allocated_bytes',0) for i in items if i.get('type')=='regular_file'),directory_tree_bytes=None,label='observed bytes are not reclaimable estimate; directory totals not traversed')),items=items,scan_errors=errors,reference_audit=dict(status='unknown',reason='exact50 metadata-only scope; no source/config/reference reads'),deep_scan_queue=[dict(id=i['id'],path=i['path'],reason='open/reference/regeneration unknown; no automatic escalation') for i in items if i['priority']=='P3'],schema_migration=dict(item_id_schema='paishu-cleaner/item-id-v2',legacy_read_only=True,id_migrations=[dict(v2_id=i['id'],legacy_v1_id=i['legacy_v1_id']) for i in items]),p0_plan=dict(**payload,plan_sha256=digest,confirm_token=None,approval_ready=False,reason='empty P0; observation adapter not registered CLI approval source'))
plan=dict(schema='paishu-cleaner/blocked-cleanup-plan-v1',run_id=run,source_plan_sha256=digest,status='blocked',mutation_authority=False,platform_permission=False,approved=False,executable=False,executable_commands=[],fixed_targets=[],reason='registered_cli_mutation_authority_false; approved-pycache API is unpromoted candidate; exact-allowlist CLI scan unavailable',actual_released_allocated_bytes=0,writes_performed=False,next_safe_action='Owner may accept this bounded evidence; any capability promotion is a separate governance task. No approval or permission alone activates candidate API.')
for name,obj in [('SCAN-REPORT-v2.json',report),('BLOCKED-CLEANUP-PLAN.json',plan)]:
    with (OUT/name).open('x') as f: json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')
md=['# Exact 50 S1 metadata observation','',f'Run ID: `{run}`',f'P0 plan SHA-256: `{digest}`','',f'Counts: {dict(counts)}','', 'Status: partial observation / blocked cleanup. Registered CLI scan not executed: its root traversal cannot honor the exact 50-path scope. This adapter output is not eligible as an engine approval report.','', 'All open-file, reference and source regeneration states remain unknown. Governed knowledge/memory paths are excluded outside ordinary P0-P4. No directory members or source bodies were read. Hashing is restricted to listed regular single-link .pyc bytes.','', 'Estimated actionable bytes: 0. Actual released allocated bytes: 0. Cleanup writes: false. Only owned report artifacts were created.','', '| Priority | Disposition | Path | Exists | Type | Prehash |','|---|---|---|---|---|---|']
for i in items: md.append('| '+ ' | '.join(str(i.get(k,'unknown')).replace('|','\\|') for k in ('priority','disposition','relative_path','exists','type','prehash'))+' |')
with (OUT/'SCAN-REPORT-v2.md').open('x') as f: f.write('\n'.join(md)+'\n')
print(json.dumps(dict(run_id=run,counts=dict(counts),errors=errors,plan_sha256=digest,report_sha256=sha((OUT/'SCAN-REPORT-v2.json').read_bytes()),blocked_plan_sha256=sha((OUT/'BLOCKED-CLEANUP-PLAN.json').read_bytes()),cleanup_writes_performed=False),ensure_ascii=False))
