# Skill 工厂化生命周期审查资产

Read When: 创建、升级、吸收或审查 Skill 工厂化流程、包结构、验证门禁、交付边界和生命周期规则前读取。

Owner: PAISHU Rule Governor + Knowledge Base Architect。

Update Trigger: Skill Factory 流程、Portable Runtime 权威路径、promotion 审批、validation gate 或 release closeout 规则变化时更新。

Validation: 使用前必须对照当前 `portable-runtime/.codex/skills/`、项目 `AGENTS.md`、当前 skill 治理规则和验证脚本；本资产不能直接覆盖 Portable/Live。

## 资产说明

本资产由 AI 导出对话 `AIEXP-20260727-CONV-0217` 脱敏提炼而来。源对话围绕 Skill 工厂化创建、升级、审核和交付展开；本资产只保留可复用的治理框架，不保留附件正文、tool result、thinking 或 runtime 状态判断。

核心价值：

- 建立从需求 intake 到 Skill 交付的生命周期检查点。
- 区分候选机制、review 资产、installable Skill 和 Portable promotion。
- 把验证门禁前置到创建过程，而不是交付后补救。
- 防止旧对话中的 Skill 方案绕过当前 PAISHU Portable-first 规则。

## 文件结构

- `source/source-reference.md`：脱敏来源说明。
- `source/extraction-pack-reference.md`：候选包引用。
- `kb/skill-factory-lifecycle.md`：治理知识正文。
- `kb/rag-cards.md`：检索友好卡片。
- `metadata.yml`：治理元数据。
- `governance.md`：维护、权限和复审规则。

## 当前状态

`review / confidential / 已脱敏`。未同步向量，未编译 `.skill`，未修改 Portable/Live。
