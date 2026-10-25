"""Create Root delivery records only after the genuine native H closeout."""
from pathlib import Path
import datetime
import hashlib
import json

p = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
a = p/'00_RUNTIME_GOVERNANCE/audits/residual-release-resume-20261004'
d = a/'root-observations'
qp = p/'00_RUNTIME_GOVERNANCE/queues/queue-20261004-release-native-resume-successor-h.json'
sha = lambda b: hashlib.sha256(b).hexdigest()
q = json.loads(qp.read_text())
required = ['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-REGISTRY-DISCOVERY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE']
assert q['state']=='PARTIAL' and q['current_stage']=='CLOSEOUT'
assert all(q['tasks'][k]['status']=='SUCCEEDED' for k in required)
assert not any(q['counts'][k] for k in ['FAILED','BLOCKED','RUNNING','READY','PENDING','WAITING_APPROVAL'])
assert not any(t['lease'] for t in q['tasks'].values())
assert q['tasks']['REMEDIATE-CLOSEOUT']['status']=='MANUAL_CHECK'
native = json.loads((a/'primary/lifecycle-h/H-FINAL-NATIVE-QUEUE-RECEIPT.json').read_text())
assert native['revision']==q['revision'] and native['queue_sha256']==sha(qp.read_bytes())
crc = json.loads((d/'ROOT-H-CURRENT-INDEPENDENT-CRC-SOURCE24-ACCEPTANCE.json').read_text())
assert all(sha(Path(name).read_bytes())==h for name,h in crc['current_post_hashes'].items())
assert sha((p/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json').read_bytes())=='fe8db308841b9e7ccc03a402ea678dd5a717142247b12c8927617505ce454dac'
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
proofs = ['ROOT-H-NATIVE-REQUIRED7-ACCEPTANCE-AND-CLOSEOUT-APPROVAL.json',
          'ROOT-H-CURRENT-INDEPENDENT-CRC-SOURCE24-ACCEPTANCE.json',
          'ROOT-H-DERIVED14-INDEPENDENT-PHYSICAL-ACCEPTANCE.json',
          'ROOT-H-ORDINARY-RESULT-REPAIR-ACCEPTANCE.json',
          'ROOT-H-LIMITED-REGISTRY-DISCOVERY-ACCEPTANCE.json',
          'ROOT-H-G189-PRESERVED-HISTORY-FINAL-CHECK.json',
          'ROOT-H-POST7-INDEPENDENT-ACCEPTANCE.json',
          'ROOT-H-PRIMARY-FINAL-PACKET-ACCEPTANCE.json']
accept = {'schema':'paishu/H-root-final-bounded-native-acceptance-v1',
          'observed_at':now,'accepted_scope':'H internal Current required7 and native evidence-only closeout',
          'accepted':True,'global_accepted':False,'global_status':'PARTIAL',
          'global_progress_stage_estimate':70,'queue_path':str(qp),'queue_sha256':sha(qp.read_bytes()),
          'revision':q['revision'],'state':q['state'],'stage':q['current_stage'],'counts':q['counts'],
          'required7':{k:q['tasks'][k]['status'] for k in required},'no_active_leases':True,
          'current_post_hashes':crc['current_post_hashes'],'zip_bytes':crc['zip_bytes'],'zip_members':crc['zip_members'],
          'Source953_STATUS_exit':0,'Source953_Release_standard_chain_also_passed':True,
          'derived14_atomic_replaces':14,'derived14_content_changed':2,'actual_Current_builds':1,
          'ordinary_result_shape_repair_no_rebuild':True,'native_Release_attempts':1,
          'raw_memory_difference_count':230,'raw_memory_parity':False,'memory_restored':False,
          'rights_counts':{'manual':206,'recorded':73,'reviewed_attribution':59},
          'whole_distribution_rights':False,'full18_workflows_backend_unnamed_OAuth_privacy_accepted':False,
          'H_Eyes_target_observation_failed_zero_file_reads':True,'Primary_and_Root_registry36_hash_repair':True,
          'old_G_failed1_and_blocked7_preserved':True,'proof_hashes':{n:sha((d/n).read_bytes()) for n in proofs},
          'scope_writes':{'Source_code_and_Skill_Agent_bodies':0,'Live':0,'HostMemory':0,'derived_metadata_targets':14,'Current_targets':6},
          'post_closeout_Host_DB_write':False,'public_distribution':False}
def save(path, text):
    assert not path.exists(),str(path)
    path.write_text(text)
accept_path = d/'ROOT-H-FINAL-BOUNDED-NATIVE-ACCEPTANCE.json'
save(accept_path,json.dumps(accept,indent=2)+'\n')
accept_sha = sha(accept_path.read_bytes())
body = f'''# 内部发布原生续行 H：限定范围验收

验证时间：{now}

本批内部 Current 构建、原生七项必需检查及证据收口已完成。
全局仍为 PARTIAL，阶段估算70%，global_accepted=false。

## 实际执行与验收

- 唯一同ID顺序继任队列 revision{q['revision']}，PARTIAL/CLOSEOUT；
  状态计数：{json.dumps(q['counts'],ensure_ascii=False)}；无活动租约或待执行任务。
- 旧G188原生终止到189/CANCELLED，全部102任务记录原内容保留；
  原发布FAILED attempt1及7项依赖BLOCKED没有改写、转绿或预算重置。
- 原生required7全部SUCCEEDED，新发布门唯一attempt1，实际exit0。
  Root通过真实native load、原始命令输出hash和新包独立验证接受该限定范围。
- H STATUS独立Source953检查通过，35/35路由、8/8治理用例通过。
  发布检查按标准链再次验证Source953；没有额外手动重复STATUS套件。
  STATUS输出没有skip count，不推断跳过项数量。
- mandatory14确实原子替换14项派生元数据，只有2项内容变化。
  初始审计仅G08 Finding；更新后的实际两项包投影差异才产生后置G15观察。
  Current是普通精确六件构建，没有虚构初始G15或委派阶段。
- 六件交付物只实际构建一次。首次native登记拒绝了委派专用结果字段；
  执行Primary修正普通结果形状并以原attempt完成，没有重建、改Source或重置预算。
- 新ZIP：{crc['zip_sha256']}，{crc['zip_bytes']} bytes，{crc['zip_members']} members。
  精确六件、完整CRC、安全唯一成员名、三侧车及24项来源投影均通过。
  338个选定Skill，包内Memory仅只读说明CURRENT_PACKAGE_RUNTIME.md。

## 持续保留的边界

- Host Memory325 Portable/173 Live，230原始差异；raw_memory_parity=false，零正文写入。
  内部managed profile通过不代替原始Memory对账，恢复memory_restored=false。
- SourceReview338项：206manual /73recorded /59reviewed-attribution；
  PAISHU MIT默认只覆盖自有或有权许可贡献，第三方LICENSE/NOTICE继续保留。
  全资产及原历史213项没有取得追溯或整包对外分发许可。
- H新Eyes身份发现确有实际调用，但其目标观察失败、目标文件读取0。
  Primary接管首次修复并真实核36文件，Root独立复核Source/Live一致。
  18全工作流、匿名选择、后台身份、外部账号资源授权及全局隐私仍未验收。
- selected code parity通过；Quark536仅元数据和3项目录模式差异仍保留，raw_disk_parity=false。
- Source代码、Skill/Agent正文、Live和Host Memory没有本批写入。
  旧外部六件处置仅复用历史接受，本批没有新的删除或对外发布。

## 故障与修复证据

保留了初次环境任务ID错误及v8能力误判的Primary修复；Root初次时间精度
候选拒绝；postprefix重复evidence refs拒绝；Eyes错误基线与0读取失败；
Root过早Current成功门拒绝及初次native校验缺V8环境拒绝；普通Current
委派专用结果字段拒绝。各次失败保留，修复按真实新证据接受。

发布输出的RESIDUE_NOT_DS_STORE被标准脚本登记为仅报告，不代表已清理。
项目交付hook只创建mutation_authority=false提案并报告候选，不同步Memory或删除。

Root最终接受：root-observations/{accept_path.name}
SHA-256：{accept_sha}
'''
summary = a/'SUMMARY.md'
save(summary,body)
delivery = {'schema':'paishu/H-bounded-delivery-receipt-v1','observed_at':now,'accepted':True,
            'global_accepted':False,'Root_acceptance_path':str(accept_path),'Root_acceptance_sha256':accept_sha,
            'summary_path':str(summary),'summary_sha256':sha(summary.read_bytes()),
            'native_queue_revision':q['revision'],'native_queue_sha256':sha(qp.read_bytes()),
            'current_post_hashes':crc['current_post_hashes'],'required7':accept['required7'],
            'public_distribution':False,'whole_distribution_rights':False,'raw_memory_parity':False}
save(a/'DELIVERY-RECEIPT.json',json.dumps(delivery,indent=2)+'\n')
header = p/'00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md'
old = header.read_bytes()
prefix = f'''# Latest verified internal native checkpoint — {now}

- H内部Current原生七门与证据收口已完成；Root限定接受，全局PARTIAL/70%阶段估算。
- 原生H Queue revision{q['revision']}，PARTIAL/CLOSEOUT；{json.dumps(q['counts'],ensure_ascii=False)}；
  无待执行、运行、待审批或活动租约；旧G189的FAILED1/1及7BLOCKED完整保留。
- mandatory14实际14原子替换/2内容变化；普通Current6只构建一次并合法登记。
  委派专用结果字段初次拒绝及普通结果修复保留，未修改Source或重置预算。
- 新Current {crc['zip_sha256']}；{crc['zip_bytes']}bytes/{crc['zip_members']}members/338Skills；
  exact6、CRC、三侧车、24来源投影通过；发布门首次exit0，未对外发布。
- Source953 STATUS与标准Release链验证通过；原始Memory230差异、raw parity false，零写入。
  来源206manual/73recorded/59reviewed；整包许可、后台身份、外部账号/全局隐私仍未验收。
- H Eyes目标观察失败0文件读取保留；Primary/Root36注册文件hash修复不代替18全工作流。
- 最新交付residual-release-resume-20261004/SUMMARY.md、DELIVERY-RECEIPT.json。
  Root最终受理{accept_sha}。

以下全部旧节点按各自时间窗口保留，旧IN_PROGRESS不能覆盖上方当前结论。

<!-- PAISHU_META updated_at={now} last_verified_at={now} authority_scope=project-audit source_hash=sha256:{accept_sha} freshness_status=current supersedes=previous-active-checkpoint-index superseded_by=none -->

'''.encode()
assert header.read_bytes()==old
header.write_bytes(prefix+old)
assert header.read_bytes()[len(prefix):]==old
save(d/'ROOT-H-FINAL-HEADER-PRESERVATION.json',json.dumps({'before_sha256':sha(old),'after_sha256':sha(header.read_bytes()),'old_bytes_preserved_as_suffix':True,'old_byte_count':len(old),'trace_guard_B1_to_B2':'no-op; audit history and exact factual boundaries retained','Source_Live_Current_HostMemory_writes':0},indent=2)+'\n')
print(json.dumps({'revision':q['revision'],'counts':q['counts'],'Root_acceptance_sha256':accept_sha,'summary_sha256':delivery['summary_sha256'],'global_accepted':False}))
