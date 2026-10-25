from execute_upgraded_current_v6 import *

def main():
    q=json.loads(QUEUE.read_bytes());rows=q['postbuild_resume']['attempts']
    assert len(rows)==6 and all(x['status']=='SUCCEEDED' for x in rows)
    review=json.loads((HERE/'PRIMARY-FIXED6-V4-REVIEW.json').read_bytes());assert review['status']=='scope_pass'
    prior=OBS/'ROOT-TERMINAL-20261007-INDEPENDENT-CLOSEOUT-ACCEPTANCE.json'
    assert digest(prior)=='9968d87c8e7e9c109f6b468be91a3631fe6b8007a3508a72ecfd6a8fb22952ee'
    old=json.loads(prior.read_bytes());assert old['queue_id']==q['queue_id'] and old['run_id']==q['run_id']
    for ref in old['artifact_refs'].values():assert digest(PROJECT/ref['relative_path'])==ref['sha256']
    content='# Current 内部交付验收与独立收口\n\n'
    content+='实际构建、独立Source/包一致性以及本轮六项原生验收通过；完整994项测试套件通过。\n'
    content+='Source44/Live29已绑定；未把旧阶段结果继承为新成功。\n'
    content+='本文件为terminal交易之前的固定交付事实；原生terminal另凭真实回执验收。\n'
    content+='同一run的fingerprint/record/query/route/handoff复用已验收历史原件，未重新计数或宣称新查询。\n'
    content+='本轮另实际执行项目post-delivery hook，仅生成proposal及只读残留报告。\n'
    content+='G08、raw_memory_parity、memory_settlement_accepted及global_accepted均未通过。\n'
    content+='七份已放弃旧版本不追索；现存独有记忆和失败历史保留。\n\n'
    content+=f"Queue revision: {q['revision']}\nQueue SHA256: {digest(QUEUE)}\n"
    summary=HERE/'INDEPENDENT-SEVEN-CLOSEOUT-SUMMARY-V8.md'
    fd=os.open(summary,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as w:w.write(content)
    argv=['bash',str(PROJECT/'scripts/post_delivery_closeout.sh'),'--title','Current 续接修复与七项内部交付验收','--summary','完成构建快照重绑定、正常失败后的受控重建与多级续接、测试缓存隔离；新包与本轮六项原生验收完成。G08原始字节一致性仍未通过。','--deliverable',str(summary),'--validation','完整994项套件与路由评估通过；实际新Current构建、独立实物及源码freshness、本轮fixed6均有真实回执。','--memory','项目内可复用执行信号：构建后必须使用新快照和独立Root绑定；失败/成功子事务按原件保留，新阶段重新验收；测试临时SDK导入必须恢复调用者模块缓存。']
    env=dict(os.environ);env['PYTHON_BIN']=PYTHON;env['PYTHONDONTWRITEBYTECODE']='1'
    result=subprocess.run(argv,cwd=PROJECT,env=env,capture_output=True)
    hook=save(HERE/'POST-DELIVERY-V8-HOOK-RECEIPT.json',{'argv':argv,'exit_code':result.returncode,'stdout':result.stdout.decode(),'stderr':result.stderr.decode(),'host_memory_written':False,'cleanup_mutation':False})
    assert result.returncode==0,result.stderr.decode()
    old['artifact_refs']['project_hook']=hook
    old['artifact_refs']['summary']={'relative_path':str(summary.relative_to(PROJECT)),'sha256':digest(summary)}
    out=save(HERE/'INDEPENDENT-CLOSEOUT-V8.json',old)
    print(json.dumps({'closeout':out,'hook':hook,'stdout':result.stdout.decode()}))

if __name__=='__main__':main()
