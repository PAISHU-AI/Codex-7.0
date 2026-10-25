# AI 导出数据整理审计报告 - 2026-07-27

## 结论

这个 ZIP 不是普通文件包，而是一个 AI 账号导出包，包含账号信息、长期记忆和完整对话记录。建议先作为“敏感原始导出源”隔离保存，再生成脱敏索引；不要直接导入 PAISHU 长记忆、Portable Runtime 或正式 RAG 知识库。

## 原始包

- 路径：`/Users/hinchamtsang/Desktop/data-d75c8491-b482-4fcb-8763-8a63ed31a916-1785137024-72bc5f16-batch-0000.zip`
- SHA-256：`d4934e221d26659b82dbfb7bec52f75b1a3533a4cab30f10504531eba29401d7`
- 压缩包大小：约 9.0 MB
- 解压 JSON 原始体量：约 46.0 MB

## 内容结构

| 文件 | 条目数 | 原始大小 | 敏感性 | 建议处理 |
|---|---:|---:|---|---|
| `users.json` | 1 | 154 bytes | 高：姓名、邮箱、手机号、账号 UUID | 不入库，仅留哈希和字段说明 |
| `memories.json` | 1 | 4733 bytes | 高：账号 UUID、长期记忆 | 逐条人工复核后只提炼可复用偏好 |
| `conversations.json` | 262 | 48183838 bytes | 高：完整对话、工具结果、附件抽取内容 | 先建脱敏索引，再挑选知识资产 |

## 统计摘要

- 对话数：262
- 消息数：1917
- 角色分布：{'human': 963, 'assistant': 954}
- 含附件对话：85
- 含 tool_use/tool_result 对话：62
- 含 thinking 内容对话：22
- 创建时间范围：2024-11-15 至 2026-03-03
- 单对话消息数：min 0 / median 4.0 / max 184

## 粗分类结果

以下只是基于标题与摘要关键词的粗分，不代表最终可入库结论：

| 类别 | 数量 | 整理去向 |
|---|---:|---|
| Runtime / Skill / Agent 治理 | 72 | 只抽取已验证规则；不得覆盖现有 Portable 权威 |
| 代码 / 构建 / 调试 | 19 | 可转为 debug report 或项目经验卡片 |
| 内容 / Office / PDF / PPT | 7 | 可转为内容生产 SOP、模板、案例 |
| 商业 / 电商 / 增长 | 7 | 可转为方法论、案例、研究条目 |
| 待人工复核 | 157 | 先看标题/摘要索引后再判定 |

## 推荐整理路径

### 第 1 层：原始源隔离

建议建立独立 intake 资产，不直接解散到知识库根目录：

```text
knowledge-retrieval/00_INBOX/ai-export-20260727/
  README.md
  source/
    original-export.zip
  indexes/
    sanitized-conversation-index.jsonl
    attachment-index.jsonl
  review/
    triage-board.md
  metadata.yml
  governance.md
```

### 第 2 层：脱敏索引

只保留对整理有用的元数据：conversation_uuid、创建/更新时间、标题摘要的脱敏版本、消息数、是否含附件、是否含工具结果、初步分类、review_status。不要写入邮箱、手机号、account_uuid、原文消息、thinking、tool_result 原文。

### 第 3 层：人工挑选可沉淀内容

建议优先筛三类：

1. `runtime_skill_governance`：只抽取和当前 PAISHU Runtime 已验证一致的规则，冲突内容标为 `待审核`。
2. `coding_build`：提炼成调试报告、复现条件、根因、修复、验证。
3. `content_office` / `business_ecommerce`：提炼成 SOP、案例、方法论或模板，不保留原始对话噪声。

### 第 4 层：正式入库

通过人工复核后，再按知识类型进入：

```text
knowledge-retrieval/02_SOP/
knowledge-retrieval/05_CASES/
knowledge-retrieval/06_RESEARCH/
knowledge-retrieval/10_GOVERNANCE/
```

每个正式资产保留 `README.md`、`kb/`、`metadata.yml`、`governance.md`，状态用 `draft/review/active`，敏感字段标 `已脱敏`。

## 不建议的做法

- 不要直接把 `memories.json` 合并进当前 PAISHU 长记忆。
- 不要把 `conversations.json` 原文整体放入 RAG 或 Obsidian。
- 不要把另一个 AI 的 thinking/tool_result 当作可验证事实。
- 不要把旧对话里的 runtime/skill 结论直接覆盖当前 Portable 权威。
- 不要把账号字段、手机号、邮箱、account_uuid 写入项目记忆或知识库正文。

## 下一步可执行方案

如果要继续整理，建议按这个顺序执行：

1. 复制原 ZIP 到 `knowledge-retrieval/00_INBOX/ai-export-20260727/source/`。
2. 生成 `sanitized-conversation-index.jsonl` 和 `attachment-index.jsonl`。
3. 生成 `review/triage-board.md`，把 262 条对话分为 `保留 / 提炼 / 待审核 / 丢弃` 四栏。
4. 你先看 triage board，确认哪些主题值得沉淀。
5. 再逐批提炼正式知识资产，每批都做脱敏和来源边界说明。

## 本次未执行

- 未解压或复制原始 JSON 到项目知识库。
- 未写入 PAISHU 长记忆、Portable Runtime、Live Runtime 或 Obsidian。
- 未执行向量同步。
- 未删除或移动桌面原始 ZIP。
