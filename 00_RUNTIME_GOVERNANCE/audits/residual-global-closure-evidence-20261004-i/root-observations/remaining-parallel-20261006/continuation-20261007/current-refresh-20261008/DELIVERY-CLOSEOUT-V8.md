# Current 工程交付与全局剩余项 — 2026-10-09

本轮可执行工程交付已完成。实际构建、六项原生验收、独立复核、项目交付hook与原生收尾均已执行。
全局技术验收仍有一项未通过：G08-DURABLE-MEMORY-PARITY。

## 当前状态

- Queue：`queue-b4338a1fc282c8e06cd840f1`，revision `288`。
- 原生状态：`PARTIAL / CLOSEOUT`；无活动尝试、无活动租约。
- Queue SHA-256：`5a2a63448766f5cc3fa955b4ac4d995798fa2f2e16fee5b00c59ab93aeb7a127`。
- `global_accepted=false`、`raw_memory_parity=false`、`memory_settlement_accepted=false`。
- R287六项本轮真实验收全部SUCCEEDED；没有把旧失败改成成功或继承旧成功。

## 已完成的修复与验证

1. 实现并验证构建后的快照刷新、重新绑定和续接。
   支持正常验收失败后的受控重建，以及成功子事务后的源码升级；
   每次使用新的精确前置状态和独立接受，原失败、原命令与输出保持。
2. 修复恢复、发布和包校验器的旧契约引用；修复测试临时模块导入污染调用者缓存的问题。
   完整994项套件通过，35项路由评估与8项治理评估通过；对应真实输出已保存。
3. 新Current完成真实构建。独立验证恰六件表面交付物、12,144个ZIP成员、无重名，
   源码与包内容一致；本次固定绑定44份Source和29份Live文件。
4. 六项原生验收通过：运行时对应、隔离恢复、包新鲜度、校验和、发布、最终状态。
   前五项为外部子进程；最后项为协议内真实状态结算，不冒充外部命令。
5. 交付hook已实际生成项目记忆提案与只读残留报告。
   三项残留仍是此前已保留的对象；本次没有清理或Host记忆覆盖。

## 当前交付

- ZIP：`输出/资产包工作区/Current/PAISHU-Codex-Current.zip`
- SHA-256：`04b92ef7a6f4b775ee7710f25a0a3031a5982dc68896bb687f92e1635c58e569`
- 适用范围：本次Current内部交付。此验收不授予公开分发、外部账号或其他生产环境权限。

## 唯一保留的技术验收项

G08的原验收条件保持：Privacy scan, candidate provenance, and exact Portable/Live memory parity pass.
收尾采样仍有 236 条原始差异记录；这不等于丢失了 236 份资料。
七份用户已放弃的旧版本不追索；现有独有资料、备份和历史失败证据保留。

项目层的快照续接缺陷已经修复。Host记忆受当前宿主更新接口和上级写入边界管理，
本轮可使用的持久更新方式仍是ad_hoc说明；它不能指定生成态文件逐字节替换，也不提供可验证的强制整合完成。
项目中存在直接写入逻辑，不代表该逻辑获得了对宿主管理记忆的合法调用能力。

解除条件：获得受支持、允许精确处理这些管理态文件的宿主通道，或宿主整合产生满足要求的可验证结果；
随后基于当前实物核验隐私、来源和精确字节一致性，并通过原生验收。
不重复索要已有授权，不删除独有记忆，不减少验收要求，也不把PARTIAL改称全局100%。

## 验收证据

- [NATIVE-TERMINAL-V4-ACTUAL.json](NATIVE-TERMINAL-V4-ACTUAL.json)
- [CURRENT-SEVEN-ACCEPTANCE-V8.json](CURRENT-SEVEN-ACCEPTANCE-V8.json)
- [PRIMARY-FIXED6-V4-REVIEW.json](PRIMARY-FIXED6-V4-REVIEW.json)
- [NEW-CURRENT-ACCEPTANCE-V8.json](NEW-CURRENT-ACCEPTANCE-V8.json)
- [CONSUMER-VALIDATOR-FULL-V5-ACTUAL.json](CONSUMER-VALIDATOR-FULL-V5-ACTUAL.json)
- [POST-DELIVERY-V8-HOOK-RECEIPT.json](POST-DELIVERY-V8-HOOK-RECEIPT.json)
- [INDEPENDENT-CLOSEOUT-V8.json](INDEPENDENT-CLOSEOUT-V8.json)
- [TERMINAL-V4-MEMORY-AFTER.json](TERMINAL-V4-MEMORY-AFTER.json)

- [最终状态读回](ROOT-FINAL-READBACK-V8.json)

<!-- PAISHU_META updated_at=2026-10-08T20:23:11.813744+00:00 last_verified_at=2026-10-08T20:23:11.813744+00:00 authority_scope=project-audit source_hash=sha256:90891717e50666e70a56488420cc04d035c1f58631f828e8cdda30527eb4a24b freshness_status=current supersedes=interim-Current-R271-status superseded_by=none -->
