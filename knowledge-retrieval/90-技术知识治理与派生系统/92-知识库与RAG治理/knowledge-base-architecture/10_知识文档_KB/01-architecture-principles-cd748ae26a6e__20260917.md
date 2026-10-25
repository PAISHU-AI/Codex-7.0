---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-01-ARCHITECTURE-PRINCIPLES-CD748AE26A6E"
knowledge_id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-01-ARCHITECTURE-PRINCIPLES-CD748AE26A6E"
title: "知识库架构原则"
version: "1.0"
status: "deprecated"
freshness_status: "deprecated"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: null
last_reviewed: "2026-09-23"
review_due_at: "2026-09-17"
effective_until: null
tags: ["知识库架构", "knowledge-retrieval", "RAG", "元数据治理", "AI读取协议", "向量投影边界", "JD-92", "internal", "已弃用"]
supersedes: null
superseded_by: null
---

# 知识库架构原则

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/92-知识库与RAG治理/knowledge-base-architecture`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# 知识库架构原则

## Read When

当你需要决定知识库目录结构、资产粒度、分类方式、命名规则或“扁平 vs 分层”策略时读取。

## Owner

Project assistant + Knowledge Base Architect.

## Update Trigger

知识分类、注册知识根、资产粒度、目录命名、源/正文分离规则或知识库读写流程变化时更新。

## Validation

检查 `knowledge-retrieval/README.md` 的 Category Map 与本文件一致；新增资产后运行 `python3 scripts/audit_knowledge_governance.py`。

## 核心定义

知识库架构，是让知识同时满足人类维护、AI 召回、源头追溯和长期治理的一组结构规则。它不是单纯的文件夹美化，也不是把所有资料丢进向量库。

元数据：{id: GOV-KB-ARCH-001 | owner: PAISHU | status: active | source: SRC-GOV-KB-ARCH-001 | tier: internal}

## 总原则

PAISHU 本地知识库采用混合架构：

- 存储上分层：一级分类负责语义边界，资产文件夹负责主题边界。
- 召回上扁平：搜索、RAG 卡、metadata 和索引让 AI 快速命中候选。
- 阅读上回源：候选命中后读取资产 README、metadata、governance、kb 正文；涉及事实、权限和冲突时再读 source。
- 治理上分权：源资产是权威，向量库只是投影，`.skill` 只是可安装封装。

## 一级分类原则

默认一级分类沿用 `knowledge-retrieval/README.md`：

| 分类 | 放什么 |
|---|---|
| `00_INBOX/` | 临时入口和待分类材料。 |
| `01_FAQ/` | 问答、客服、异议处理、常见问题。 |
| `02_SOP/` | 流程、操作手册、执行规范、playbook。 |
| `03_PEOPLE/` | 人物、角色、专家、利益相关方目录。 |
| `04_PRODUCTS/` | 产品、服务、SKU、功能、价格包。 |
| `05_CASES/` | 案例、项目、复盘、样例、证据。 |
| `06_RESEARCH/` | 研究、百科、领域知识、方法论。 |
| `07_POLICIES/` | 政策、制度、合规、法律边界。 |
| `08_TECH_INTERFACES/` | API、接口、事件、技术契约。 |
| `09_RAG_MATERIALS/` | 检索专用材料、问答底料、chunk 源包。 |
| `10_GOVERNANCE/` | 元数据、生命周期、质量、权限、治理规则。 |
| `99_COMPILED_SKILLS/` | 已编译或待交付的知识 `.skill` 包。 |

## 资产粒度

一个正式资产应对应一个可复用知识单元。判断标准：

- 能被未来任务单独引用。
- 有稳定主题和受众。
- 有来源或明确的治理出处。
- 可以定义 owner、状态、复审周期和权限。
- 与相邻资产有清晰边界。

不应把每个小想法都建成独立资产。临时碎片先进入 `00_INBOX/` 或现有资产的 `kb/` 待整理区。

## 层级深度

推荐深度：

```text
knowledge-retrieval/<category>/<asset>/{README.md, source/, kb/, metadata.yml, governance.md}
```

原则：

- 分类层级尽量不超过 4 层。
- 同级目录保持 3-9 个主要单元，过多就分组或建索引。
- `source/` 保存来源和出处；`kb/` 保存清洗后的可读知识。
- 不把所有知识文件堆在根目录；也不为展示整齐制造空层级。

## 命名规则

- 文件夹用稳定英文 slug，便于脚本、链接和跨平台迁移。
- 标题可以用中文，便于人读。
- RAG 卡和正文保留中文同义问法，便于自然语言命中。
- 不用日期作为资产主名，除非主题本身是事件或报告。

## 反模式

- 全扁平：短期好搜，长期难治理、难溯源、难批量复审。
- 全层级：看起来严谨，但 AI 读取成本高，跨主题检索差。
- 只入向量库：没有源文件和 metadata，无法复审，也无法可信引用。
- 只有源文件：没有清洗正文和 RAG 卡，AI 每次都要重新理解。
- 无状态资产：不知道是 active、review、draft 还是 confidential，容易误用。

<!-- PAISHU_META updated_at=2026-07-29T18:50+08:00 last_verified_at=2026-07-29T18:50+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy KB: `kb/01-architecture-principles.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
