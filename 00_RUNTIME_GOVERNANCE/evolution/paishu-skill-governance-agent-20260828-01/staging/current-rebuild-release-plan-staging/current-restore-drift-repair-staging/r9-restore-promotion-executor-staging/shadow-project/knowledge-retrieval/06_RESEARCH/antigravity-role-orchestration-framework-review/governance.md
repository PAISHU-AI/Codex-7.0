# Governance

## Status

- Current status: `review`
- Access tier: `confidential`
- Desensitization: `已脱敏`
- Confidence: `low`
- Vector projection: `not-requested`
- Runtime mutation: `none`

## Allowed Use

- 可用于研究角色编排、多 Skill 调用和外部框架适配问题。
- 可用于生成待核验问题清单。
- 可作为 provider-neutral 抽象素材。

## Not Allowed

- 不得据此声称外部产品当前支持某能力。
- 不得创建 active adapter、Skill、Agent 或 Runtime 路由。
- 不得执行登录、上传、远程调用或安装。
- 不得把旧对话中的产品说明当作官方文档。

## Review Checklist

- 使用前查当前官方文档。
- 判断是否只需吸收抽象 schema。
- 若涉及 provider，必须走显式 adapter 边界。
- 若涉及 Runtime，必须回到 Portable-first 审批和验证。
