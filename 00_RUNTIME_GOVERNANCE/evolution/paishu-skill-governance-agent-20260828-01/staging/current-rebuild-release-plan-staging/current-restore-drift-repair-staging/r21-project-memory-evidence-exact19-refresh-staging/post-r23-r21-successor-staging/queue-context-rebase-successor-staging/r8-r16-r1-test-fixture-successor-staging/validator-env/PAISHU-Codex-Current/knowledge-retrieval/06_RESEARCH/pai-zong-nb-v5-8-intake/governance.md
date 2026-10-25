# PAI-zong-NB v5.8 选择性摄取治理说明

Read When: 修改、引用、发布或尝试把本知识资产编译为 Skill 前。
Owner: `paishu-ceo-agent` (`ceo-skill-factory`) + Rule Governor.
Update Trigger: 许可、来源、来源哈希、canonical owner、分类结论或知识内容变化。
Validation: 来源正文不在本目录；两条知识卡均有独立来源哈希、适用边界、示例和禁止项；任何 Runtime 提升另走哈希绑定审批。

## License And Provenance Boundary

- 两个来源目录均无相邻许可证，也没有足以支持再分发的固定 upstream URL/commit 证据。
- 本目录仅保存来源标识与 SHA-256；不复制来源表达、代码、模板、命令、示例或文件结构。
- 知识正文以 PAISHU 现有治理术语重新建模，属于 `learn-clean-room` / `fuse-into-governed-knowledge`，不是来源 Skill 的安装副本。
- 若未来补齐许可证，也必须重新比较 canonical owner、重复证据与 held-out 增益；许可证补齐本身不等于可安装。

## Use Boundary

- 记忆系统卡片用于判断信息应进入用户偏好、项目事实、受治理知识、临时缓存还是外部服务；它不授权接入外部服务、保存私密数据或改变全局记忆规则。
- UX 卡片用于形成待验证假设；只有可复现的任务摩擦和观察证据才能成为 Finding 或工单。
- 浏览器测试、远程 issue 创建、账号登录、安装、MCP/Plugin 接入、Live 同步和 Current 重建均不在本资产授权范围内。

## Lifecycle

- 状态流转：`active -> review -> deprecated`。
- 来源哈希或 canonical 能力变化时进入 `review`；不允许在未复审时继续声称当前适配。
- 复审周期：来源或 canonical 变化触发；最长 12 个月。
- 如发现与现有 PAISHU 规则冲突，以当前 canonical Portable、项目规则和 CEO Agent 合同为准。

## Pending Items

- 【待审核】来源许可证与固定 upstream provenance 仍未补齐。
- 【待审核】两条方法信号尚未达到 Skill Factory 的三次出现、两个独立运行门槛，因此不得编译或提升为新 Skill。

