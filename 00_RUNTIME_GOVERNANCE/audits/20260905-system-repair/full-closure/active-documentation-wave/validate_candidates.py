from pathlib import Path
import ast,contextlib,hashlib,importlib.util,io,json,re,difflib,subprocess
wave=Path(__file__).resolve().parent
project=next(p for p in wave.parents if (p/'00_RUNTIME_GOVERNANCE/state/runtime-version.json').is_file())
candidate=wave/'candidate';freeze=json.loads((wave/'FROZEN-TARGETS.json').read_text());version=json.loads((project/'00_RUNTIME_GOVERNANCE/state/runtime-version.json').read_text())
checks={};rows=[];diffs=[]
for row in freeze['targets']:
 source=project/row['target'];target=candidate/row['target'];before=source.read_text();after=target.read_text()
 rows.append({**row,'candidate':str(target.relative_to(project)),'posthash':hashlib.sha256(target.read_bytes()).hexdigest(),'source_prehash_unchanged':hashlib.sha256(source.read_bytes()).hexdigest()==row['prehash']})
 diffs+=list(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile=row['target'],tofile='candidate/'+row['target']))
 for i,block in enumerate(re.findall(r'```bash\n(.*?)\n```',after,re.S)):
  if 'build_current_package.py' in block:
   result=subprocess.run(['bash','-n'],input=block,text=True,capture_output=True);checks[row['target']+':build_block_syntax']=result.returncode==0
texts={r['target']:(candidate/r['target']).read_text() for r in rows}
checks['runtime_version_unchanged']=version['runtime_version']=='6.0.4' and version['compatibility_version']=='6.0'
checks['no_bare_build_in_changed_docs']=all(not re.search(r'^python3\s+scripts/build_current_package\.py\s*$',t,re.M) for t in texts.values())
checks['three_call_sites_approved_prestate']=all('--expected-prestate "$PAISHU_APPROVED_CURRENT_PRESTATE"' in texts[p] and 'exported unchanged from the approved Queue' in texts[p] for p in ['README.md','docs/release/V6.0_HARDENING.md','docs/V6.0_BILINGUAL_USER_MANUAL.md'])
checks['correct_guard_option']='--union-first-guard-only' not in texts['RESTORE_ON_NEW_MAC.md'] and '--portable-authority-guard-only' in texts['RESTORE_ON_NEW_MAC.md']
checks['old_help_behavior_removed']='regardless of\n  `--help`' not in texts['docs/release/V6.0_HARDENING.md']
checks['active_boundaries']=all('observe-only' in texts[p] and 'memory_restored=false' in texts[p] for p in ['AGENTS.md','skill_system/codex-v5/codex-prompt-v6.0-runtime.md','skill_system/codex-v5/codex-prompt-v6.0-full.md'])
rt=texts['skill_system/codex-v5/codex-prompt-v6.0-runtime.md'];checks['runtime_restore_marker_preserved']='portable-runtime/.codex/skills' in rt and '$HOME/.codex/skills' in rt
checks['old_memory_copy_removed']='将 `portable-runtime/.codex/memories` 复制到 `$HOME/.codex/memories`' not in rt
checks['exact_changed_targets']=len(rows)==8 and all(r['source_prehash_unchanged'] for r in rows)
# The existing version auditor runs unchanged, with only active prompt reads overlaid.
spec=importlib.util.spec_from_file_location('runtime_version_candidate_audit',project/'scripts/audit_runtime_version_contract.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.PROMPT_DIR=candidate/'skill_system/codex-v5'
buffer=io.StringIO();exit_code=0
try:
 with contextlib.redirect_stdout(buffer):module.main()
except SystemExit as exc:exit_code=exc.code
raw=buffer.getvalue();result=json.loads(raw);checks['existing_runtime_version_auditor_candidate_overlay']=exit_code==0 and result.get('ok') is True
(wave/'VERSION-AUDIT.json').write_text(json.dumps({'overlay':'candidate active prompt pair only; all other version/dependency inputs remain current source','exit_code':exit_code,'result':result},ensure_ascii=False,indent=2)+'\n')
(wave/'CHANGES.diff').write_text(''.join(diffs))
(wave/'CANDIDATE-RECEIPT.json').write_text(json.dumps({'mutation_authority':False,'source_apply':False,'targets':rows,'runtime_version':version['runtime_version'],'compatibility_version':version['compatibility_version'],'checks':checks,'ok':all(checks.values()),'current_migration_note':'The separately frozen restore-observe-only-wave migration candidate is not overwritten by this wave; apply together or review its lineage independently.'},ensure_ascii=False,indent=2)+'\n')
print(json.dumps(checks,indent=2));raise SystemExit(0 if all(checks.values()) else 1)
