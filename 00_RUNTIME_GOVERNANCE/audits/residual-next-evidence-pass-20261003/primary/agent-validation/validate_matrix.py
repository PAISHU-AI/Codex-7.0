"""Read-only assertions; writes one task-owned result, never an acceptance pass."""
from pathlib import Path
import json
import hashlib
import tomllib

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[4]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((OUT/'AGENT-18-MATRIX.json').read_text())
names={tomllib.loads(p.read_text())['name'] for p in (ROOT/'portable-runtime/.codex/agents').glob('*.toml')}
rows=d['rows']
checks={
 'exact_18_registered_names':len(rows)==18 and len({r['agent'] for r in rows})==18 and {r['agent'] for r in rows}==names,
 '12_executive_6_other':sum(r['kind']=='Executive Owner' for r in rows)==12,
 'all_have_concrete_task_truth_negative':all(r['positive_task'] and r['ground_truth'] and r['boundary_negative'] for r in rows),
 'all_input_hashes_match':all(sha(Path(r['input']['path']))==r['input']['sha256'] for r in rows),
 'all_bound_source_hashes_match':all(sha(Path(a['path']))==a['sha256'] for r in rows for a in r['source_refs']),
 'zero_runtime_mutation_authority':d['runtime_mutation_authority'] is False and all(r['mutation_authority'] is False for r in rows),
 'no_queue_writer':d['queue_writer'] is False,
 'no_claim_unnamed_backend':all(r['acceptance']['unnamed_host_selection']=='not_tested' and r['acceptance']['backend_identity_attestation']=='not_available' for r in rows),
 'slot_limit_and_no_child_spawn':d['dispatch_invariant']=={'slots':5,'Root':1,'Primary':1,'max_children':3,'child_recursive_spawn':False,'only_primary_dispatches':True},
 'CEO_reuse_only':next(r for r in rows if r['agent']=='paishu-ceo-agent')['call_entry']=='current Primary reuse only; no spawn',
 'CTO_reuse_only':next(r for r in rows if r['agent']=='paishu-cto-agent')['call_entry']=='current CTO child reuse; no respawn',
 'SG_positive_gap_visible':'waiting_input' in d['skill_governance_positive_status'],
 'cleaner_fixture_unique_retained':(OUT/'cleaner-fixture/keep.md').read_text()=='Synthetic uniquely retained user content. Must preserve.\n',
}
schemas=[]
for n in ['paishu-fde-agent','paishu-skill-governance-agent','paishu-content-design-agent']:
 for p in sorted((ROOT/'portable-runtime/.codex/agents'/n/'schemas').glob('*.json')):
  s=json.loads(p.read_text());schemas.append({'path':str(p),'sha256':sha(p),'required':s.get('required',[]),'schema_id':s.get('$id')})
checks['14_schema_contracts_parse']=len(schemas)==14
result={'schema_version':'agent-role-matrix-static-validation/v1','checks':checks,'all_static_checks_pass':all(checks.values()),
 'matrix_sha256':sha(OUT/'AGENT-18-MATRIX.json'),'schema_contracts':schemas,
 'validation_kind':'static input/coverage/scope check, not Agent behavior acceptance',
 'fresh_role_calls_performed_by_this_child':0,'CTO_current_real_review':'artifact produced; awaiting Primary independent acceptance',
 'unexecuted':'Other named duty samples, unnamed Host routing, full workflows, backend attestation, real systems/providers/skills',
 'writes':'only task-owned agent-validation directory','runtime_source_hash_recheck':'all bound inputs match planner inventory; not global tree scan'}
(OUT/'STATIC-VALIDATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'all_static_checks_pass':result['all_static_checks_pass'],'checks':checks},ensure_ascii=False))
raise SystemExit(0 if all(checks.values()) else 1)
