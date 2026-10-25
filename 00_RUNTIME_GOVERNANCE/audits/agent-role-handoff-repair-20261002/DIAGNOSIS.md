# 角色交接身份差异：只读诊断

结论：上一轮 builtin worker 未提供显式 CustomAgent 身份覆写，
实际子会话继承 CEO developer 的解释有直接机理支持；当前宿主内部版本仍未知。
这是角色/合同不匹配，记录里没有平台权限拒绝，不是候选行为失败。

| 证据 | 实际结果 |
|---|---|
| 上次 API | agent_type=worker、fork_turns=none，native 返回句柄 |
| 上次子结果 | 回报实际 paishu-ceo-agent，拒绝窄 REVIEW；0case |
| 当前 API | 显式提供 paishu-cqo-agent 和 paishu-cto-agent 可选角色 |
| Canonical/Live | 两 Owner 的 TOML/runtime/contract 共6对应文件逐字相同 |
| CQO 合同 | 接受 CEO 有界交接，合法 REVIEW，质量接受门，不授源/发布权限 |
| 上游源码 | parent config先保留developer；builtin worker没有config_file，role override为空 |
| 显式角色 | 有developer_instructions的配置层会覆写parent developer |

[官方配置文档](https://learn.chatgpt.com/docs/agent-configuration/subagents)
[父配置与角色层源码](https://github.com/openai/codex/blob/main/codex-rs/core/src/agent/child_config.rs)
[worker与角色覆写源码](https://github.com/openai/codex/blob/main/codex-rs/core/src/agent/role.rs)
上游main只解释机制，不能证明当前安装二进制的精确实现或后台身份。

可支持的修复方案：Root先审核一次显式 registered paishu-cqo-agent REVIEW交接。
采用上一批选定28原+1纠正候选，不读取设计者答案；单turn只读纸面独立质量验收。
forknone、Sol6.1/medium、无config修改，不用普通worker假装CQO。
成功仍须实际Owner合同/哈希/输出检查；身份或cap首错立刻停，不换身份重试。
该调用不能安装、执行vendor/Git/keychain/signing、改Source/Live/Current/Memory/Queue。

本轮只写这个新审计目录，尚未派发；旧candidate/Queue199/Currenta5c不改。
