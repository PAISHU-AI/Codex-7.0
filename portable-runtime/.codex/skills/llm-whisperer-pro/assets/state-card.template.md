# 紧凑任务状态卡（可复用模板）

仅在多轮任务、上下文整理或交接时使用；默认留作工作材料，不自动出现在用户的纯提示词交付中。不得存隐藏系统文本、密钥、私人无关材料或内部思维链。

```text
revision: {{revision}}
当前目标: {{goal}}
受众: {{audience}}
语域与解释深度: {{register}}
来源使用模式: {{source_mode}}
有效约束（id / 内容 / 范围 / 来源位置及原权限 / 状态）: {{active_constraints}}
最小来源索引: {{source_index}}
已完成动作与产物引用: {{completed}}
下一步: {{next_action}}
剩余预算: {{budget_remaining}}
已替代条款及替代依据: {{superseded}}
未解决冲突与缺口: {{unresolved}}
```

## 变量约定

revision 是本任务的状态修订序号；goal 是最新合法任务目标；audience/register 为当前读者与表达要求。source_mode 选择 SOURCE_ONLY、SOURCE_PLUS_RESEARCH 或 NO_SOURCE。

active_constraints 只收有来源的有效要求；source_index 指真实可取得的消息/文件及位置，不能捏造编号。completed 记录已执行副作用与结果，next_action 只记录尚未完成动作。budget_remaining 采用任务实际预算；superseded 保留被替代条款的历史索引但不继续执行；unresolved 记录未知和真实冲突。

所有变量需绑定后才能当执行态卡片。没有值的 completed/superseded/unresolved 可填“无”；缺少来源或预算配置时填“未知/未配置”，不得假装已经确认。卡片不自行授予授权或建立永久记忆。

© 2026 PAISHU. All rights reserved.
