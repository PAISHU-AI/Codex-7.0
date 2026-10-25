# Cleaner engine self-open forward-fix v2 candidate

状态：`WAITING_APPROVAL`。本事务只创建冻结候选，没有 promotion、Live 同步、Current 重建、Queue/Memory 写入或任何缓存删除。

## 根因与修复

已提升的 `apply-approved-pycache-v1` 在同一循环内先检查一个目标的 open state，再长期保留该文件及其祖先 FD。处理后续 `__pycache__` 目录时，`lsof +D` 因而看到 apply 进程自身先前打开的 FD，将 10 项计划错误阻断为 open。

候选改为严格两阶段 whole-plan preflight：

1. Phase A 在 apply 调用未持有任何 target/ancestor FD 时，对全部剩余 files + directories 运行真实 open checker。external open、checker error、`lsof` unavailable、timeout 或 indeterminate 均在第一次删除前整批失败。
2. Phase B 仅在 Phase A 全部 conclusively closed 后，打开 no-follow file/dir/ancestor FD，复验 containment、device、inode、mode、size、nlink、完整 SHA-256、ancestor binding 与目录 exact members。
3. Phase B 不再对 apply 自己持有的 FD 运行 open checker；同时未加入 PID 白名单，当前进程预先独立持有目标以及 mixed self + external 情形仍会被 Phase A 阻断。

文件删除顺序、empty `rmdir`、partial-failure completed-prefix receipt、同计划 receipt resume 与 already-applied idempotence 均保持原严格契约。

## 验证结果

- Full Cleaner suite：114/114 passed。
- Focused approved-pycache：16/16 passed。
- Routing policy：11/11 passed。
- Agent definition：6/6 passed。
- Static shadow：AST、exact-three-file diff、staging/integration parity、Phase A/Phase B ordering、no PID ignore 全部通过。
- 真实 `lsof` held-out：engine-held six-file/ancestor FD 不误报；独立外部 file holder、directory holder、mixed current-process + external holder 全部阻断。
- unavailable/timeout/indeterminate、extra entry、fingerprint drift 均证明 6 files + 4 directories 为 10/10 zero-write。

## 失效边界

旧 Run、Batch、plan、target-set、用户批准、platform permission receipt 与冻结 driver 全部失效，不得复用。它们绑定的是旧 executable semantics；本候选若未来获批提升，必须先验证 Portable，再另行绑定 Live parity、fresh Cleaner SCAN、新 plan、新精确删除批准、新 platform permission 与新 driver。

旧 10 项实际目标经只读核对仍为 10/10 present，删除数为 0。本候选测试使用 `-B` 和 `PYTHONDONTWRITEBYTECODE=1`，且未删除任何既有或候选缓存。
