# realistic-human-doll-swap

版本：2.1.0

这是一个用于生成“写实真人娃娃万物替换视频提示词”的通用 Agent Skill。

## 本次升级重点

- 输出格式改为：**最终提示词必须放在 Markdown 文本代码块中**。
- 明确目标来源支持两类：**@上传目标图** 与 **纯文字定义的非上传物**。
- 标准时间线工作区间改为：**15–30 秒**。

## 目录

- `SKILL.md`：主技能入口。
- `references/`：状态模型、动作规则、时间线与验收规范。
- `assets/request-template.md`：调用模板。
- `assets/examples/`：四个完整成品示例。
- `evals/scenarios.json`：行为验收场景。
- `qa/validation-report.md`：静态验证结果。

## 使用提示

把主体图和本次变化目标说清楚，然后要求“只输出放在代码文本块中的完整中文视频提示词”。
