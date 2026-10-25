# Root精确恢复及后续生产步骤

仅给现成入口与JSON字段，不创建第二执行框架。候选所有修改仅在审计子目录。
原实际release exit124/TimeoutExpired、旧token、claimed/expires时间与所有COMMAND/stdio保留。
本操作恢复范围只覆盖实际非零COMMAND失败；成功exit0不能被恢复为成功或凭此补验收。

1. Root保存R234原Queue完整字节0600快照（不是重新JSON序列化）。
   精确rawSHA=62ab2700a3436a47db225cf8a0ab768bdcc448832773692c5ed168342ab693a7。
   旧VC132cc272…58a997原件0改，原Current e874…84905六件暂保持。
2. 独立验收后Root按FINAL-SOURCE6-MAP/FINAL-LIVE6-MAP晋级与同步。
   此时旧Current明确stale，无包通过声明。Root-owned validator暂不晋级。
3. Root基于DRAFT-R234-RECOVERY-PACKET.json填实际完整38 Source/旧Live pins的新SHA。
   允许变更仅本次6target（四脚本+contract+test）；其它Source/Live必须与旧VC相同。
   engine_sha256由正式新SDK函数得，Current6必须仍旧VC e874实际字节。
   Root存两个新的全metadata稳定快照、SHA；Root自行按已有用户授权设置approved、
   当前UTC整秒issued_at和有界expires_at。草稿不是执行授权。

```bash
/opt/homebrew/opt/python@3.14/bin/python3.14 -B   portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_cli.py   recover-expired-attempt --root-context <O下0600新Root-recovery-packet.json>   --root-context-sha256 <raw-packet-SHA> --expected-revision 234   --expected-queue-sha256 62ab2700a3436a47db225cf8a0ab768bdcc448832773692c5ed168342ab693a7
```

保存实际receipt字段：argv、exit_code、queue_pre_sha256、queue_post_sha256、stdout、stderr，
并保存其rawSHA。stdout是真实report（revision、queue_sha256、active_attempt=null、
settled_status=FAILED、actual_exit_code=124、recovery_context_sha256、actual_command_ref等）。
预计只R234→R235一次修订；以真实结果为准。失败与所有四项旧pass保持，active释放，
不重跑release，不增加任何SUCCEEDED或COMPLETE。

4. 恢复后可用真实历史只读入口；此入口不安装旧凭据、不把旧Source当现在pins：

```bash
/opt/homebrew/opt/python@3.14/bin/python3.14 -B   portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_cli.py inspect   --historical-archive --root-context <原ROOT-TERMINAL-20261007-VERIFICATION-CONTEXT.json>   --root-context-sha256 132cc2724e1edfcc8ef3714e351bf852bdf86ff4e13f81e7bfc362162b58a997   --expected-revision <真实恢复revision> --expected-queue-sha256 <真实恢复rawSHA>
```

report必须historical_archive=true、physical_source_live_current_verified=false、
mutation_authority=false；它不是新Current/Source执行许可。后续prepare的failed分支
predecessor.readonly_receipt引用实际recover receipt，按恢复packet/旧raw/COMMAND/stdio/时间
逐字验证，不用把recover伪装成inspect，也不将5项称successful_six/complete。
另存上述actual archive-inspect receipt作为只读补充证据即可。

5. Root应用自有第7 Source target scripts/validate_paishu_ceo_agent.py：仅timeout消息常量共享。
   pre1a00b86b…a3de0b6，postfab6264c…2442732，预算仍600，Live不新增目标。
   用受支持入口做正式布局完整CEO suite预检，生产context由函数内部清理，
   historical V3 fixture由原函数供应；不是skip，也不替代之后新包release。

```bash
/opt/homebrew/opt/python@3.14/bin/python3.14 -B -c \
'import sys,json;sys.path.insert(0,"scripts");import validate_paishu_ceo_agent as v;n,e=v.run_tests();print(json.dumps({"count":n,"error":e},ensure_ascii=False));raise SystemExit(e is not None)'
```

保存tested正式Source hashes、stdout/stderr/exit/实际count/墙钟。若不通过在build前修复。
现有project evidence Source交集按Root实查已全部失效，为no-op；不新增capture/invalidation。
仍可跑原readonly audit_project_memory_evidence.py验证。

6. 沿现有exact_manifest_transaction.make_plan/preview/apply刷新冻结derived14；
   Root独立许可后真实Current exact6构建、CRC及新Source7投影，不能沿用e874通过。
7. Root保存恢复后FAILED Queue完整字节0600及原旧VC；创建typed history acceptance，
   schema仍paishu/root-postbuild-completed-history-acceptance-v1（兼容名称），
   但只代表settled_failed旧history读取接受，不称complete/successful_six。
   其字段queue_revision/rawSHA/context_rawSHA/epochSHA/native_baseSHA/source/live/current
   都来自被封存失败原件和旧VC；readonly_receipt字段指第3步actual recovery receipt。
8. 原prepare_source_upgrade_draft.py --lifecycle-request --lifecycle-request-sha256
   --output-directory吐未批准draft；predecessor四ref仍queue_archive/previous_context/
   readonly_receipt/history_acceptance。Root绑定实际新Current、fresh稳定pair/完整delta、
   actorunknown、raw/globalfalse和新验证凭据。旧失败只密封，不改旧VC。
   现有completed-epoch-replace只接受前驱全SUCCEEDED、尾FAILED且actual recovery证明完整，
   新attempts/本地history为空。源码升级后重新真实fixed6，不继承旧四项或旧7。
9. 真实新build+新六COMMAND独立接受后，复用同run旧一次closeout事实，terminal-partial。
   global/raw parity继续false，G08保留，所有旧失败与正规continue入口仍在。

测试边界：实际SDK/CLI/CAS/history与私有receipt；V8/Host memory传输仍为synthetic。
不宣称本候选9tests等于正式全CEO或真实生产release通过。
