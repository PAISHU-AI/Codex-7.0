from pathlib import Path
import json,hashlib,shutil,tempfile,subprocess,importlib.util,copy
root=Path.cwd();out=root/'00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/package-restore-self-containment';base='portable-runtime/.codex/agents/paishu-ceo-agent/';registry=json.loads((root/base/'contracts/progressive-routing-registry.json').read_text());projection=base+'references/progressive-routing-registry.md'
with tempfile.TemporaryDirectory(prefix='paishu-public-package-') as temporary:
 project=Path(temporary).resolve();needed={node['canonical_source_path'] for node in registry['nodes']}|{'00_RUNTIME_GOVERNANCE/state/runtime-version.json',base+'scripts/validate_progressive_routing.py',base+'contracts/executable-task-catalog.json',base+'contracts/internal-capability-registry.json',base+'contracts/schemas/progressive-routing-registry-v1.schema.json',base+'contracts/schemas/progressive-routing-node-receipt-l1-v1.schema.json',base+'contracts/schemas/progressive-routing-node-receipt-l2-v1.schema.json',base+'tests/test_progressive_routing.py',base+'evals/FROZEN-SHADOW-TASKSET.jsonl',projection}
 for rel in needed:
  candidate=out/'candidate'/rel;source=candidate if candidate.exists() else root/rel;dest=project/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
 for skill in ['skill-forge','ad-copywriter','master-voice-writer','sdse-strategic-diagnosis']:
  rel='portable-runtime/.codex/skills/'+skill;dest=project/rel
  if not dest.exists():shutil.copytree(root/rel,dest)
 original=copy.deepcopy(registry)
 for node in registry['nodes']:
  node['source_sha256']=hashlib.sha256((project/node['canonical_source_path']).read_bytes()).hexdigest();node['human_projection_path']=projection
 def topology(r):
  x=copy.deepcopy(r)
  for n in x['nodes']:n.pop('source_sha256');n.pop('human_projection_path')
  return x
 assert topology(registry)==topology(original)
 target=project/base/'contracts/progressive-routing-registry.json';target.write_text(json.dumps(registry,indent=2)+'\n')
 assert not (project/'00_RUNTIME_GOVERNANCE/audits').exists()
 result=subprocess.run(['python3','-B',str(project/base/'tests/test_progressive_routing.py'),'-v'],capture_output=True,text=True,timeout=90)
 (out/'projected-package-tests.txt').write_text(result.stdout+result.stderr)
 # Real strict validator remains enabled: one-byte source drift must fail.
 (project/'AGENTS.md').write_bytes((project/'AGENTS.md').read_bytes()+b'\n')
 negative=subprocess.run(['python3','-B',str(project/base/'scripts/validate_progressive_routing.py'),'--format','json'],capture_output=True,text=True);payload=json.loads(negative.stdout);assert negative.returncode!=0 and any('source hash mismatch: host.bootstrap' in e for e in payload['errors'])
 (out/'package-dependency-validation.json').write_text(json.dumps({'projected_fixture_only':True,'full_progressive_test_returncode':result.returncode,'audits_directory_present':False,'node_count':len(registry['nodes']),'edge_count':len(registry['edges']),'non_binding_structure_unchanged':True,'one_byte_source_drift_rejected':True,'parent_rebind_required':projection,'files_copied':sorted(needed)},indent=2)+'\n')
 print('test_exit',result.returncode);print((result.stdout+result.stderr)[-550:])
