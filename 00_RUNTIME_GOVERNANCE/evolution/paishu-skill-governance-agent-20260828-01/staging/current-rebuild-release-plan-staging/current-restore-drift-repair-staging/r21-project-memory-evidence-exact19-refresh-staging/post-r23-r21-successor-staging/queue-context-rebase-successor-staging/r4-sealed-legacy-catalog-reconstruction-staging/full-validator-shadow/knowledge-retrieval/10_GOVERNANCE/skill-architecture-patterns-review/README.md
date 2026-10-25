# Skill 架构模式审查资产

Read When: 当你需要审查、设计或提炼 Skill 多文件架构、主控制器与参考附件边界、打包形态、版本升级和交付验收规则时读取。

Owner: PAISHU Rule Governor + Knowledge Base Architect。

Update Trigger: Skill 文件结构、Codex skill 发现规则、Portable Runtime 权威路径、skill 打包/安装边界或治理验证脚本变化时更新。

Validation: 使用前必须对照当前 `portable-runtime/.codex/skills/`、项目 `AGENTS.md` 和当前有效 skill 治理规则；本资产不能直接覆盖 Portable/Live。

## 资产说明

本资产由 AI 导出对话 `AIEXP-20260727-CONV-0235` 脱敏提炼而来。源对话围绕 skill-writer 升级、多文件 Skill 架构、参考附件型架构和视频生成 Skill 打包展开，最终可复用价值在于：

- 区分单文件、压缩包、文件夹 Skill 的交付边界。
- 明确 `SKILL.md` 主控制器与次级参考文件的职责分工。
- 建立“主控入口 + 模块/参考附件 + 示例/案例”的结构模式。
- 给出从旧版 Skill 升级到 Pro/Max 版本时的审查步骤。
- 保持 review-only，不触碰当前 PAISHU Portable Runtime。

## 文件结构

- `source/source-reference.md`：脱敏来源说明。
- `source/extraction-pack-reference.md`：候选包引用。
- `kb/skill-architecture-patterns.md`：治理知识正文。
- `kb/rag-cards.md`：检索友好卡片。
- `metadata.yml`：治理元数据。
- `governance.md`：维护、权限和复审规则。

## 当前状态

`review / confidential / 已脱敏`。未同步向量，未编译 `.skill`，未修改 Portable/Live。
