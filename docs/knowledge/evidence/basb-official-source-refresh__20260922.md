# Building a Second Brain 官方来源刷新证据

## 核验范围

- 核验日期：`2026-09-22`
- 知识库负责人：`PAISHU`
- 目标资产：`knowledge-retrieval/70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology`
- 核验模式：官方原始网页正文读取 + 本地治理状态复核
- 当前动作边界：只形成证据；本文件本身不批准知识激活、向量写入、公开发布或版权使用。

## 实际读取来源

| 来源 | HTTP | 页面明示发布日期 | 实际读取范围 | 临时抓取字节 | 临时抓取 SHA-256 |
| --- | --- | --- | --- | ---: | --- |
| https://fortelabs.com/blog/basboverview/ | 200 | 2023-05-01 | 完整 HTML；正文包含第二大脑定位、CODE、按行动组织、渐进蒸馏、Express 与 Intermediate Packets | 274067 | `fd77acadf3ae02c4f01bac048e852995a629f1828ce3babf5822b97aa06e5492` |
| https://fortelabs.com/blog/organize-your-bookmarks-with-the-para-method-for-lightning-fast-web-browsing/ | 200 | 2023-08-20 | 完整 HTML；正文明确 PARA 四项及 actionability 原则 | 217775 | `d6a8a1f24ceed0d30f53430207dcf21323b17ee3a3e64079d3977762774ae539` |
| https://fortelabs.com/blog/progressive-summarization-a-practical-technique-for-designing-discoverable-notes/ | 200 | 2017-12-27 | 完整 HTML；正文明确 opportunistic compression 与分层总结 | 216762 | `ddd000678644b218269664be0b32f2e9614e6322a7b23e5352df047e4e94c90a` |

说明：网页字节只保存在临时目录用于本次核验，没有复制进知识库 SOURCE，也不作为可分发网页副本。上表哈希只证明本次读取字节，不证明网页永久不变。

## 主张判定

| 主张 | 判定 | 使用策略 | 依据与边界 |
| --- | --- | --- | --- |
| CODE 是 Capture、Organize、Distill、Express 四步 | supported | usable | Forte Labs 官方概览正文直接支持。 |
| PARA 是 Projects、Areas、Resources、Archives，并强调按可行动性组织 | supported | usable | Forte Labs 官方 PARA 正文直接支持。 |
| 渐进式总结使用分层、机会式压缩，不要求一次完成全部整理 | supported | usable | Forte Labs 官方渐进式总结正文直接支持。 |
| PAISHU 的 RAG、Obsidian、Runtime、三分区知识架构是 Forte 原方法原文 | refuted | exclude | 这些内容属于 PAISHU 内部综合与系统适配，必须单独归属。 |
| 官方公开网页授予复制书籍、课程或付费内容的权利 | insufficient | hold | 公开可读不等于取得再分发许可；本轮未取得版权授权文件。 |

## 当前适用性问题

8 份待复核文档的核心方法内容大体可由官方页面和 PAISHU 内部综合解释，但正文仍保存历史迁移时期的旧命名，包括：

- 旧向量集合名 `paishu-global-v2`；当前授权目标为 `paishu-global-v4-siliconflow-qwen3-text06b`。
- 旧物理目录名 `source/`、`kb/`、`metadata.yml` 和 `06_RESEARCH`；当前正式契约为 `00_知识源文件_SOURCE/`、`10_知识文档_KB/`、`20_治理索引_GOVERNANCE/` 与 Johnny.Decimal 语义地址。
- “PAISHU 综合方法”与“Forte 官方定义”在部分段落中相邻出现，激活时必须增加归属覆盖层，不能把两者混写成作者原意。

## 建议的激活门

只有逐份 Owner 结论明确后，才允许执行以下最小写入：

1. 核心正文保持不变，避免破坏迁移保真证据。
2. 在 `Applicable scope` 增加当前适用性覆盖层，明确旧命名仅为历史保留文本。
3. 增加 `verification_scope`、`use_policy=qualified`、`rights_term_scope=internal_governance_boundary`。
4. 对真实缺口使用 `known_gaps_preserved=true`；模板性待补说明才可使用 `intentional_placeholders=true`。
5. 对“质量报告”“RAG 问答卡”“术语表”的同名项记录 `title_collision_scope=distinct_semantic_assets_confirmed`。
6. 只有完成来源、适用性、待补标记、同名范围和版权边界审查的文档才能进入 active；其他文档继续 `review/pending_review`。
7. 向量层只接受 active/current/internal 文档，且仍是可重建派生投影。

## 限制

- 未读取或复制《Building a Second Brain》书籍全文、课程或付费材料。
- 未验证中文译本的译者、出版社和页码。
- 未取得公开再分发授权。
- 本证据支持方法术语和限定内部适配，不支持把本地扩展归因给 Tiago Forte。

<!-- PAISHU_META updated_at=2026-09-22 last_verified_at=2026-09-22 authority_scope=project source_hash=derived freshness_status=current supersedes=none superseded_by=none -->
