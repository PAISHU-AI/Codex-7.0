# RAG Cards

## Card 1: 角色编排框架的核心字段是什么？

核心字段是 Role、Task、Constraint、Tool/Skill 和 Output。Role 定职责边界，Task 定输入与完成标准，Constraint 定安全和事实边界，Tool/Skill 定可调用能力，Output 定交付与未验证项。

## Card 2: 这个研究卡能当成当前外部产品事实吗？

不能。来源上下文不完整，外部产品能力、API、角色模型和集成方式全部需要重新核验。本卡只保留抽象研究价值。

## Card 3: 多 Skill 调用的主要风险是什么？

主要风险是触发过宽、职责重叠、权威不清、provider adapter 占领通用意图，以及 Skill 越权修改 Runtime。
