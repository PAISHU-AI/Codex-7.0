# Governance

## Status

- Current status: `review`
- Access tier: `confidential`
- Desensitization: `已脱敏`
- Vector projection: `not-requested`
- Runtime mutation: `none`

## Allowed Use

- 可用于审查 Skill 创建、升级、吸收和 lifecycle 设计。
- 可用于生成候选检查清单、复审问题和后续治理任务。
- 可作为 PAISHU-owned 方法素材，但不得直接作为 active runtime instruction。

## Not Allowed

- 不得据此安装、删除、移动或同步任何 Skill。
- 不得据此修改 Portable Runtime、Live Runtime、Current package 或 Agent 配置。
- 不得把源对话中的工具输出、附件、命令或平台状态当作当前事实。
- 不得把本 review asset 编译为 `.skill` 后直接分发。

## Review Checklist

- 使用前复核当前 `AGENTS.md` 和 Portable-first 规则。
- Runtime 使用前运行当前项目验证脚本。
- 外部 provider、平台或模型能力使用前重新核验。
- 如发现旧对话材料含 secret、账号、个人身份或机构敏感信息，停止使用并重新脱敏。
