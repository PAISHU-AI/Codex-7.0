# POST-A2B Host-side-effect Root-cause Audit

## 结论

当前证据把机制高置信度定位为 Codex Host 管理的 Memory consolidation/pruning 生命周期，而不是 A2b、exact61、exact2 项目事务脚本或独立后台脚本。但日志没有逐文件 syscall/audit 记录，因此执行者归因保持 `manual_check`，不伪造完全证明。

关键修正：Memory 根目录和 rollout_summaries 的 `03:04:41` mtime 由 A2b 自身的同目录临时文件、原子替换和锁清理即可解释，不能作为 exact63 同秒删除证据。独立时间证据是 Host `memory_consolidate_global` 在 `03:02:27–03:02:28` 完成。

## 强证据

- 当前 Portable/Live 为 `324/261`，63 项全部位于 `rollout_summaries/`。
- Host `memories_1.sqlite` 含 143 条 stage1 outputs；当前 Live 也恰为 143 个 rollout 文件。
- 139 个带 thread identity 的 Live rollout 全部命中 Host stage1 数据库；零个落在数据库外。
- 当前 Host 配置确为 `features.memories=true`、`generate_memories=false`、`use_memories=true`，但一个持久化 global consolidation job 仍在 03:02 完成。
- Codex 二进制包含 `memory_stage1`、`memory_consolidate_global`、`memory startup pruned` 以及 retention/startup 上限字段。
- 当前无 pending/running/leased Memory job；未发现独立 memory worker argv，活跃 Codex 进程持有 managed Memory SQLite。

## 停点

没有发现可验证的 Host hold/pause/transactional-mirror 入口。因此第三次直接补写 exact63 仍可能再次被 Host 管理集合裁剪。本审计不授权重建、Current 或 release。

下一步只能先做一次 supported Host restart/reinitialization 后的只读 quiescence probe；证明配置在 Memory startup 前生效、无新的 consolidation job、Live 261 路径稳定后，才能重新冻结 exact63 计划。
