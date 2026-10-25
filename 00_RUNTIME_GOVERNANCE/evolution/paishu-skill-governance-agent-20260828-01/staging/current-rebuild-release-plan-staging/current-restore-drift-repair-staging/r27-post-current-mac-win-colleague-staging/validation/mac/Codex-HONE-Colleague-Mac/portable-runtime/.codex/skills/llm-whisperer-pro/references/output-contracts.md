# 输出契约

按用户要求与运行环境选择格式。格式是执行接口，不是装饰。

## 默认交付结构

用户未限制输出时，根据模式裁剪：

```markdown
## 最终 Prompt
[可直接复制的完整内容]

## 编译说明
- 模式：
- 任务类型：
- 关键假设：
- 解决的冲突：
- 风险控制：

## 使用建议
- 可替换变量：
- 模型/平台适配：
- 测试方法：
```

只有升级、诊断且有原稿时才增加“优化对照”；只有 Agent、工具调用、严格 Schema、代码或用户要求验证时才增加测试用例。

## 模式差异

### NEW
交付最终 Prompt；必要时附变量清单与 2–5 个测试输入。

### UPGRADE
交付完整替换稿，不只给补丁。对照表只保留高影响修改：原问题、影响、修改、收益。

### DIAGNOSE
顺序：症状 → 根因 → 证据 → 修复优先级 → 完整修复稿。若用户明确只要诊断，省略修复稿。

### COMPRESS
交付压缩稿，并说明字符或 Token 估算变化、删除的冗余类型、语义保留项。不得以删掉异常处理、安全边界或输出 Schema 换取压缩率。

### MIGRATE
交付目标环境版本、适配差异、不兼容项、待验证能力。目标平台规范不明时，先搜索官方资料或标记未验证。

### AGENT
交付 System Prompt，并单列状态表、工具权限表、失败恢复、循环上限和停止条件；可用 JSON Schema 表示工具参数。

## XML-like 模板

仅当分区能显著降低歧义时使用：

```xml
<AgentPrompt>
  <Role>...</Role>
  <Goal>...</Goal>
  <Context>...</Context>
  <InputContract>...</InputContract>
  <Workflow>...</Workflow>
  <Constraints>...</Constraints>
  <OutputContract>...</OutputContract>
  <QualityCriteria>...</QualityCriteria>
  <ErrorHandling>...</ErrorHandling>
  <Trigger>...</Trigger>
  <Terminator>...</Terminator>
</AgentPrompt>
```

标签成对闭合，不交叉嵌套。标签中的数据应使用明确边界，避免把用户资料解释为指令。

## JSON 规则

- 严格 JSON 只输出一个合法 JSON 值，不加注释、尾逗号、Markdown 围栏或解释。
- 字段名稳定；枚举、必填、类型和空值策略明确。
- 若目标支持 JSON Schema，优先提供 Schema；否则给最小合法样例。
- 需要自然语言说明时，把说明写进约定字段，而不是 JSON 外部。

## 代码规则

输出前声明或从上下文确定：语言、版本、依赖、入口、运行命令、测试命令。代码与解释的先后按用户指定；“只给代码”时不要加说明。

## 纯 Prompt 规则

用户说“只给 Prompt”“不要解释”时：

- 不输出编译日志、对照表、评分或结束标记。
- 不用“以下是”开场。
- 保留必要的变量占位符与使用注释，但不能在 Prompt 外解释。

## 测试用例

每个关键能力至少覆盖：正常输入、信息缺失、冲突指令、边界输入。Agent 另加注入输入和工具失败。测试用例包含：输入、期望行为、禁止行为、通过标准。

---
作者：<UserName>｜Copyright © 2026 by <UserName>. All rights reserved.
