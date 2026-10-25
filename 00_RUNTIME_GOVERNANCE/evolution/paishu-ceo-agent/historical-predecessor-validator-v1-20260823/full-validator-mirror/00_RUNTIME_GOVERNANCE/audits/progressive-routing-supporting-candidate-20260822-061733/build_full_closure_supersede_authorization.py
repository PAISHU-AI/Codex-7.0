#!/usr/bin/env python3
import hashlib, json
from datetime import datetime
from pathlib import Path

ROOT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
QUEUE = ROOT / '00_RUNTIME_GOVERNANCE/queues/queue-20260822-071658-progressive-routing-g06-successor.json'
OUT = ROOT / '00_RUNTIME_GOVERNANCE/audits/progressive-routing-supporting-candidate-20260822-061733/FULL-CLOSURE-SUPERSEDE-AUTHORIZATION.json'
q = json.loads(QUEUE.read_text())
canonical = lambda v: (json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False) + '\n').encode()
h = lambda b: hashlib.sha256(b).hexdigest()
sentence = "我批准按 FULL-CLOSURE-FINAL-A2-PROPOSAL 的分阶段边界继续同一 Queue lineage：绑定 predecessor Queue queue-6b1f72a1c5752c433a764046 rev172 SHA-256 8eb7b8ddaf886aad29f4dd5e5a36b0b5383fd41f7e593a4c7c6c0f1a5a289b29、完整 target-set digest 9693e2fe51f656a3c47abf28d24a7af3123b7e99fb14ef5f96b518a42d967f78、plan digest 2283a551902b4b93b9eda27eb8aadbe12a27347995c15fbe9606f5615998f76d；先创建提案指定的唯一 fresh successor 并完成 fresh STATUS/G01-G15 AUDIT 与全部 prehash 复验，再依次执行 14 个 Portable-first Memory/Skill A1 targets、14 个 manifest A2 targets、65 个 Live A2 targets 和 6 个 Current A2 targets；每个 A2 阶段仍需适用平台权限，任一 Queue/catalog/registry/engine/source/target/prehash/digest/freshness 漂移即授权失效；不得删除、安装、调用 provider、发布、改权限、执行 restore apply 或把 print-image-reconstruction 纳入 public/colleague redistribution。"
preserved=[]
for task_id, task in sorted(q['tasks'].items()):
    if task.get('status') == 'SUCCEEDED' and task.get('result') is not None:
        preserved.append({'task_id': task_id, 'result_sha256': h(canonical(task['result']))})
auth = {
  'schema_version':'paishu-ceo-agent/queue-supersede-authorization-v2',
  'operation':'supersede','decision':'approved','approver':'paishu-owner',
  'rationale':'Hash-bound supersede rev172 PARTIAL/CLOSEOUT and create exactly one fresh same-Queue-ID REMEDIATE successor for the approved 99-target full closure.',
  'queue_id':q['queue_id'],'run_id':q['run_id'],'queue_path':str(QUEUE),
  'binding_revision':172,'queue_pre_sha256':h(QUEUE.read_bytes()),
  'catalog_sha256':q['catalog_sha256'],
  'capability_registry_sha256':'73fd39009a4cd0ed556d4ddfaf375c225549f85b92c9905a7134e51f0608fe71',
  'engine_sha256':'22a44e0d2d7d8ae7ebdecc57b37d0c8afeb6692f718922e1ce52b69e0c23ecd0',
  'audit_id':q['audit_lineage']['audit_id'],'audit_artifact_set_sha256':q['audit_lineage']['artifact_set_sha256'],
  'finding_snapshot_sha256':q['finding_snapshot_sha256'],'plan_digest':q['plan_digest'],
  'target_bindings_digest':q['target_bindings_digest'],'phase_slice_bindings_digest':q['phase_slice_bindings_digest'],
  'preserved_successful_result_hashes':preserved,
  'approval_evidence_summary':sentence,'approval_evidence_sha256':h(sentence.encode()),
  'issued_at':datetime.now().astimezone().isoformat(timespec='seconds'),'expires_on_drift':True,
  'external_side_effect':False,'data_leaves_device':False,'sensitive_data_included':False,'raw_session_content_included':False
}
OUT.write_text(json.dumps(auth,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'path':str(OUT),'sha256':h(OUT.read_bytes()),'preserved':len(preserved)}))
