# AI Export 20260727 Governance

## Read When

复核、提炼、移动或同步 `AIEXP-20260727` 外部 AI 导出包相关资料时读取。

## Owner

项目助手 + Knowledge Base Architect + 主持人。

## Update Trigger

发现敏感字段、修改脱敏规则、人工复核状态变化、正式生成 SOP/案例/研究/治理知识资产时更新。

## Validation

脱敏索引不得含邮箱、手机号、原始 UUID、原始消息正文、thinking 正文、tool result 正文或附件抽取正文。正式提炼资产必须另建在对应知识库分类下，并标注来源、状态、权限和复审日期。

## Data Classes

| 来源 | 风险 | 当前处理 |
|---|---|---|
| `users.json` | 账号身份字段 | 只记录聚合数量，不生成逐条索引 |
| `memories.json` | 长期记忆和 account_uuid | 不自动合并，只作为待人工复核源 |
| `conversations.json` | 原始对话、工具结果、thinking、附件抽取内容 | 只生成脱敏元数据索引 |
| 附件信息 | 文件名可能敏感，正文可能敏感 | 文件名脱敏并哈希，不保留正文 |

## Access Tier

`confidential`。默认只在本地项目内复核，不对外、不进入默认检索、不进入派生向量库。

## Lifecycle

- 当前状态：`review`
- 可选下一状态：`active` 仅适用于从本包提炼出的新知识资产，不适用于原始包本身。
- 复审周期：首次人工 triage 后再定。
- 废弃策略：原始源如果未来不用，必须另起有界清理请求；本文件不授权删除。

## Extraction Rules

1. 只从脱敏索引选择候选对话。
2. 需要读原文时，只读对应候选的最小范围。
3. 不保留账号身份、原始 UUID、手机号、邮箱、私密身份标识。
4. thinking 和 tool result 只作为过程线索，不作为已验证事实。
5. Runtime / Skill / Agent 相关内容必须以当前 Portable 权威和项目审计为准，旧 AI 对话只能标 `待审核`。
6. 生成正式知识资产时，按目标类型进入 `02_SOP`、`05_CASES`、`06_RESEARCH` 或 `10_GOVERNANCE`。
7. 每个正式资产都要有 `README.md`、`kb/`、`metadata.yml`、`governance.md`，并标 `source_ref`、`access_tier`、`status` 和 `last_reviewed`。

## Open Review Queue

- `runtime_skill_governance`: 优先核验是否与当前 PAISHU Runtime 仍一致。
- `coding_build_debug`: 可提炼为 debug report 或工程经验卡片。
- `content_office_assets`: 可提炼为 Office/PDF/PPT/SOP 案例或模板。
- `business_ecommerce_growth`: 可提炼为商业方法论、案例或研究条目。
- `manual_review`: 先看标题和摘要，不直接读取全文。

## Forbidden Actions

- 不得整包导入 PAISHU 长记忆。
- 不得把 `memories.json` 覆盖或合并到当前用户画像。
- 不得把 `conversations.json` 原文整体写入 RAG、Obsidian、Portable Runtime 或 Live Runtime。
- 不得在未复核时执行 `paishu-global-v2` 向量同步。
- 不得把外部 AI 的判断当成事实或项目审计结果。
