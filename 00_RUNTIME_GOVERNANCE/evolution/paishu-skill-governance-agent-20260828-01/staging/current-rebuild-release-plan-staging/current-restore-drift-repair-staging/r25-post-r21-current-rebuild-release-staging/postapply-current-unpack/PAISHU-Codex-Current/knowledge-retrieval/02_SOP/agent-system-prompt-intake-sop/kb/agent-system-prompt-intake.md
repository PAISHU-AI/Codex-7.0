# Agent System Prompt Intake SOP

## 1. 采集字段

- Agent 名称。
- 使用平台。
- 目标用户。
- 核心任务。
- 输入材料。
- 可调用工具或 Skill。
- 禁止动作。
- 输出格式。
- 成功标准。
- 需要追问的缺口。

## 2. 两轮采集法

第一轮只问定位：

1. 这个 Agent 主要替谁完成什么任务？
2. 最终输出交付给谁使用？

第二轮只问边界：

1. 能调用哪些工具或知识库？
2. 哪些动作必须禁止或先确认？

## 3. Prompt 骨架

```text
Role:
Mission:
Inputs:
Workflow:
Tools / Skills:
Boundaries:
Output Contract:
Validation:
Fallback:
```

## 4. QA

- 是否把人格表演写成职责。
- 是否缺少拒绝边界。
- 是否暗含远程登录、删除、发布或安装。
- 是否把平台能力当成通用能力。
- 是否缺少验收标准。
