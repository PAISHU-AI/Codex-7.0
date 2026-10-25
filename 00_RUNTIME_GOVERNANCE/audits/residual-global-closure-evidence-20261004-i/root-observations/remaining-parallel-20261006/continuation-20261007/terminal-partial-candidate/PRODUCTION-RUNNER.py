#!/usr/bin/env python3
"""只读部署准备器；不执行事务、不签Root授权、不写正式目标。

Root逐步直接调用既有事务、generator、builder与三个lifecycle CLI。
此文件只校验最终map/候选原始字节，并输出可审步骤和接口，不构成
第二控制平面。精确运行input由Root独立最终化，生产回执由Root保存。
"""
import argparse,hashlib,json,sys
from pathlib import Path

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bound(path,digest):
    p=Path(path);need(p.is_absolute() and p.resolve()==p and p.is_file() and not p.is_symlink(),'unsafe bound file')
    need(sha(p)==digest,'raw SHA mismatch');return p

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply-map',required=True)
    parser.add_argument('--apply-map-sha256',required=True);args=parser.parse_args()
    mp=bound(args.apply_map,args.apply_map_sha256);m=json.loads(mp.read_bytes());rows=m['targets'];need(len(rows)==7,'exact seven')
    for r in rows:
        bound(r['source'],r['candidate_post_sha256'])
        dest=Path(r['destination']);need(not dest.is_symlink(),'destination symlink')
        need((sha(dest) if dest.is_file() else None)==r['expected_pre_sha256'],'formal target prestate drift')
    root=Path(str(rows[0]['destination']).split('/portable-runtime/')[0]);agent=root/'portable-runtime/.codex/agents/paishu-ceo-agent'
    helper=agent/'scripts/prepare_source_upgrade_draft.py';cli=agent/'scripts/postbuild_resume_cli.py'
    steps=[
      {'stage':'Source7','entrypoint':'Root既有精确前后SHA文件事务/平台工具','input':'已独立验收的最终exact7 APPLY-MAP；每行source/destination/expected_pre_sha256/candidate_post_sha256','side_effect':'只写七个Canonical目标；不是被冻结native任务claim/complete'},
      {'stage':'Live7','entrypoint':'Root既有精确byte mirror事务/平台工具','input':'LIVE-MAP exact7，含contract与Agent/tests；Source先应用实核，Livepre独立平台许可','side_effect':'只镜像对应Live7，保留全部现有pins并添加新module'},
      {'stage':'Derived14；Source7既有capture交集no-op','entrypoint':str(agent/'scripts/exact_manifest_transaction.py'),
       'argv_template':[str(Path(sys.executable).resolve()),'-B',str(agent/'scripts/exact_manifest_transaction.py'),'apply','--plan','<Root-exact14-plan>','--authorization','<Root-exact14-authorization>'],
       'input':'make_plan(project,generator,targets,generator_sha,queue_binding)→preview→Root单独批准→apply；generator实际为scripts/generate_runtime_governance_manifests.py；本次Source7只有两个早已失效capture，其余5无capture，登记no-op不重跑旧ScriptBehavior-v2或写ledger；只读baseline入口scripts/audit_project_memory_evidence.py'},
      {'stage':'Current实际构建','entrypoint':str(root/'scripts/build_current_package.py'),
       'argv_template':[str(Path(sys.executable).resolve()),'-B',str(root/'scripts/build_current_package.py'),'--expected-prestate','<Root-current-exact6-prestate>','--source-selection','<Root-current-internal-source-policy>','--source-selection-sha256','<actual-policy-SHA>','--source-selection-v3'],
       'input':'Root准确6preSHA/平台许可，Source与Live/derived新证据；实际build command结果、newCurrent6/fullCRC/projection独立验收'},
      {'stage':'准备fresh pair/proof/context','entrypoint':str(helper),
       'argv_template':[str(Path(sys.executable).resolve()),'-B',str(helper),'--lifecycle-request','<Root-private-request>','--lifecycle-request-sha256','<raw-request-SHA>','--output-directory','<Root-new-draft-directory>'],
       'input':'0600request准确schema见PRODUCTION-STEPS.md与newmodule；只输出4个DRAFT，不批准；Root独立history→proof→verification-context/auth→lifecycle-context/auth，UTC整秒签fresh授权；旧过期context仅archive校验'},
      {'stage':'completed-epoch-replace','entrypoint':str(cli),'argv_template':[str(Path(sys.executable).resolve()),'-B',str(cli),'completed-epoch-replace','--root-context','<fresh-lifecycle-context>','--root-context-sha256','<raw-context-SHA>','--expected-revision','<actual-current-revision>','--expected-queue-sha256','<actual-Queue-SHA>'],'input':'完整sealed历史原件、实际readonly、fresh完整delta/稳定pair、newSource/Live/actualnewCurrent；新六门为空，不继承旧green'},
      {'stage':'六门串行','entrypoint':str(cli),'argv_template':[str(Path(sys.executable).resolve()),'-B',str(cli),'attempt','--root-context','<fresh-verification-context>','--root-context-sha256','<raw-context-SHA>','--expected-revision','<fresh-read-revision>','--expected-queue-sha256','<fresh-read-Queue-SHA>','--task-id','<fixed-task-id>'],'task_ids':['VERIFY-RUNTIME-PARITY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE','VERIFY-FINAL-STATUS'],'input':'每一项读取新的exact CAS；保存COMMAND/stdio SHA和Source/Current绑定；真实7独立接受；global/rawfalse'},
      {'stage':'terminal-partial','entrypoint':str(cli),'argv_template':[str(Path(sys.executable).resolve()),'-B',str(cli),'terminal-partial','--root-context','<fresh-terminal-lifecycle-context>','--root-context-sha256','<raw-context-SHA>','--expected-revision','<actual-revision>','--expected-queue-sha256','<actual-Queue-SHA>'],'input':'绑定新epoch实际build+六COMMAND及独立7验收；同run既有收尾可重用；G08原ID/evidence保留。只PARTIAL，不global闭环；如pair漂移Root换新exact证据，不加adapter'}]
    print(json.dumps({'schema':'paishu/read-only-production-preparation/v1','status':'review-only-no-execution','apply_map_sha256':args.apply_map_sha256,'exact_targets':7,'steps':steps,'formal_writes':False,'Root_authority_generated':False,'extra_control_plane':False},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
