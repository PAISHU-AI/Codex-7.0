---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-02-AI-READING-PROTOCOL-38EAC8DABD17"
knowledge_id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-02-AI-READING-PROTOCOL-38EAC8DABD17"
title: "AI 读取协议"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260924-001-01", "SRC-20260924-001-02"]
source_ref: "00_知识源文件_SOURCE/SRC-20260924-001/markdown-first-knowledge-ingestion-standard.md"
source_date: null
effective_from: null
generated_at: "2026-09-28"
updated_at: "2026-09-28"
last_verified_at: null
last_reviewed: "2026-07-29"
review_due_at: "2026-09-17"
effective_until: null
tags: ["知识库架构", "knowledge-retrieval", "RAG", "元数据治理", "AI读取协议", "向量投影边界", "JD-92", "internal", "待复核"]
supersedes: "10_知识文档_KB/02-ai-reading-protocol-38eac8dabd17__20260917.md"
superseded_by: null
---

# AI 读取协议

## Applicable scope

本协议用于在 PAISHU 项目注册的 `knowledge-retrieval/` 中查找、判断、引用和复用知识。它是待复核知识候选，不替代项目当前规则，也不因本次换版成为 `active`。项目助手与知识库架构师负责执行本地读取流程；知识库唯一负责人为 PAISHU。

## Core knowledge

### 读取原则

采用“扁平召回 → 分层确认 → 精准回源”：检索结果只帮助定位候选，事实、权限和适用性以当前正式知识文件、四索引及登记来源为准。目录名、文件名中最大的日期、向量片段或记忆摘要均不能单独证明权威性。来源：`SRC-20260917-001-01`、`SRC-20260924-001-02`。

### 标准读取顺序

1. 明确任务主题、受众、交付物、适用范围和风险等级。
2. 从注册知识根与 `KNOWLEDGE_INDEX.md`、`SOURCE_INDEX.md`、`VERSION_INDEX.md`、`TAG_INDEX.md` 扁平召回候选；必要时辅以 `rg`、RAG 卡或受治理的向量检索。排除 WORKSPACE、ARCHIVE、EXPORT、暂存、源证据和派生投影的重复内容。
3. 读取根目录、分类及候选资产的 `README.md`，确认资产边界；通过 KNOWLEDGE_INDEX 的 `current_file` 与 VERSION_INDEX 的 `is_current` 确认当前正式版本。
4. 打开 `10_知识文档_KB/*.md`，检查 frontmatter 的 `status`、`freshness_status`、`access_tier`、`source_ids`、`source_ref`、日期及正文的适用/限制。需要治理边界时再读 `20_治理索引_GOVERNANCE/GOVERNANCE.md`。
5. 引用数字、日期、作者、规则，处理冲突、版权、权限或高风险结论，以及校验向量片段时，回到 `00_知识源文件_SOURCE/` 的登记原件并核对 SOURCE_INDEX 的路径与真实 SHA-256。无法取得原件或所需页位时明确报告缺口，不以另一版本或相似材料冒充。
6. 回答时注明当前知识文件与位置、资料日期、核验状态、来源编号及适用范围；冲突则并列说明来源与待核实点。缺信息直接说未找到或未核实。

### 何时读索引、元数据、治理和来源

- 不确定知识是否存在、位置不明或跨分类时，先查四索引，再看 README 和当前正文。
- 判断能否用于公开内容、客户交付、合规或系统动作时，先看当前 MD 的状态、密级、日期及 GOV 治理说明；`review_due_at` 逾期只是待复核，不自动失效。
- 判断是否已向量同步或能否编译为 `.skill` 时，需另外核对现行投影清单、服务/编译证据和所需授权；知识正文中的历史描述不等于运行状态。
- 任何事实、权利或来源争议均回到登记 SOURCE；`last_verified_at` 仅在负责人核对来源和当前适用性后更新。

### 历史布局兼容

旧资产的 `metadata.yml`、`governance.md`、`kb/*.md`、`source/*` 可以读取以解释历史资料，但不是新建或实质更新知识的标准落盘位置。新契约使用 `00_知识源文件_SOURCE/`、`10_知识文档_KB/`、`20_治理索引_GOVERNANCE/` 三层及四索引，原件与正式知识 MD 不同目录。来源：`SRC-20260924-001-02`。

## Evidence and source mapping

- `SRC-20260917-001-01`：旧版读取协议的历史来源，只支持原有“召回、分层确认、回源”方法及旧布局的历史语境。
- `SRC-20260924-001-01`：知识根 README 的登记快照，支持当前源权威、向量仅为派生投影及 Skill 编译边界。
- `SRC-20260924-001-02`：Markdown-first 标准的登记快照，支持三层、四索引、源指纹、版本、日期及回答要求。三份 SOURCE 均在 SOURCE_INDEX 登记，原字节不得随本修订改动。

## Conflicts, uncertainty, and missing information

旧版正文内的 `status: active` 是旧资料中的历史自述，与正式 frontmatter 的 `review` 冲突；本版不沿用该自述作为当前状态。旧版以 `metadata.yml` 和 `kb/*.md` 为标准读取路径，也与现行 Markdown-first 合同不符。此次只纠正可由已登记现行规范支持的读取口径，未完成整文当前适用性及运行服务验收；`last_verified_at` 维持 null。

## Usage boundary

本版仍为 `review/internal/pending_review`。不得凭本版激活知识、公开引用未经核实的事实、向 Provider 发送正文、写入向量，或改动 Portable、Live、Current。旧版与原件保留作历史证据。

## Review record

2026-09-28：以同一资产已登记的新规范 SOURCE 修正旧读取路径，保留旧版血缘和有效方法；PAISHU 对本版现时适用性的正式核验尚未完成。

<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:ba93246b8ab1c24b8ffc1f4b3d1a84f61729a16f5aa08e63811a10d645b15551 freshness_status=pending_review supersedes=10_知识文档_KB/02-ai-reading-protocol-38eac8dabd17__20260917.md superseded_by=none -->
