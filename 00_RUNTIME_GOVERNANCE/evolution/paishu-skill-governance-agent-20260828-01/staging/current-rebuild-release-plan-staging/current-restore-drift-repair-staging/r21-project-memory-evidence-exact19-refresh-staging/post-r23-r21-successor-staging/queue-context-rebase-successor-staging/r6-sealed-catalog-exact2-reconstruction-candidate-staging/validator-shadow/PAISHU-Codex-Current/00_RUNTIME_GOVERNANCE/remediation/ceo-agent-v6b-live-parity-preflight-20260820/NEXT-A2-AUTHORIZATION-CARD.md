# PAISHU 三文件 Live 同步授权卡

当前计划只把 Canonical Portable 中已经验证的三份 CEO Agent Queue 文件，逐字节同步到对应的 Live 路径：

1. `contracts/status-audit-remediate-queue.md`
2. `scripts/task_queue.py`
3. `tests/test_task_queue.py`

不会修改全局 `~/.codex/AGENTS.md`、其他 Agent 文件、Skills、memories 或 Current，也不会执行清理、provider 或远程操作。

批准后仍会先复核本卡绑定的 Queue、Audit、Finding、计划摘要、三项 Live pre-hash 和独立平台权限；任何漂移都会停止并重新出计划。

请选择：

- `1`：批准执行这三份文件的 Portable→Live 精确同步，并在验证后停止在 Current 之前。
- `2`：暂不执行，只保留当前审计和冻结计划。
