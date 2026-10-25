# 打造第二大脑方法论知识资产治理说明

## Read When

修改、公开引用、章节级扩展、向量发布、编译为 `.skill`、或把本资产用于 PAISHU 内容生产/知识库设计时。

## Owner

Knowledge Base Architect + PAISHU Knowledge Steward.

## Update Trigger

新增用户读书笔记、补充原书章节摘录、发现公开来源变化、产生 PAISHU 实践案例、或需要将本资产提升为 active / vector-published / installable skill 时。

## Validation

运行 YAML 解析、知识治理审计、版权边界检查；公开使用前重新核验作者、书名、出版信息、方法术语和引用范围。

## Source Boundary

- 本次落盘不是原书全文、章节摘抄或逐页解构。
- 公开来源只用于核对书目信息、核心方法名和作者公开解释。
- 知识正文是面向 PAISHU 工作流的原创蒸馏和适配，不复制原书长文本。
- 用户若提供自有读书笔记、摘录或购书授权材料，可追加为 `source/reading-notes-*` 并把对应条目提升为更高置信度。

## Lifecycle

- 当前状态：`review`。
- 当前置信度：`medium`，原因是没有完整章节级用户源材料。
- 默认访问级别：`internal`。
- 复审周期：每 12 个月，或每次补充原书笔记/工作流实践后。
- 对外发布：必须先做事实核验和版权复核，避免把公开方法总结误写成原书原文。

## Vector Projection

- `paishu-kb health` 已确认本机服务可用。
- 本次未执行向量入库/同步，因为 vector ingestion 会改变 `paishu-global-v2` 状态，需要单独授权。
- 若 PAISHU 授权后续同步，应新增 `10_GOVERNANCE/vector-publish/` 发布入口、更新 manifest、运行 source/projection/retrieval parity 和 smoke search。

## Skill Optimization Review

本次不修改 skill，理由：

- `knowledge-base-architect` 已支持方法论 Wiki、研究百科、RAG 卡片和治理元数据。
- 当前需求是单本书的方法论落盘，不构成 repeated-work Skill evolution。
- 直接改 Portable / Live skill 属于 runtime 变更，需冻结计划、pre-hash、授权和 release gate，不应被“可以优化”自动触发。

可作为后续候选的优化：

- 给 `knowledge-base-architect` 增加“书籍方法论蒸馏 profile”：书目信息、公开来源、版权边界、核心模型、PAISHU 适配、RAG 问答卡、读书实践复审。
- 给内容生产链增加“第二大脑 grounding 检索入口”：写知识管理、Obsidian、AI 记忆、个人知识库文章时优先读取本资产。
- 若连续多本书进入同一结构，再评估是否编译为 `book-methodology-distillation` 类 `.skill`。

## Open Items

- 【待补充】用户的原书章节笔记、个人划线和实践记录。
- 【待补充】PAISHU 当前 Obsidian vault 的 PARA 分类实际目录样例。
- 【待审核】将 `Review` 作为 CODE 的扩展环节时，需要标注为作者后续公开观点或 PAISHU 扩展，而不是原书 2022 核心四步。
- 【待审核】公开传播时对中文书名、译者、出版社和页码信息重新核验。

<!-- PAISHU_META updated_at=2026-07-29T17:00+08:00 last_verified_at=2026-07-29T17:00+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

