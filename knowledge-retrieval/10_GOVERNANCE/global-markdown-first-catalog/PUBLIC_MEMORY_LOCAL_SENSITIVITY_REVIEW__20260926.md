# 唯一 public/review 记忆卡本地敏感性审查（仅风险定位）

- 审查日：2026-09-26。唯一对象：`KB-93-PAISHU-MEMORY-PAISHU-MEMORY-CARD-C40F693FA50A`；`mutation_authority=false`。本报告只记录风险类别、局部行定位、字节指纹和 Owner 决策问题，不摘录卡片或来源正文、不复制个人事实、不对外检索或发送内容，也未读取其他 25 件 confidential 的正文。
- 冻结前态实算：`FULL_CORPUS_REMAINDER_SWEEP__20260926.json` SHA-256 `b60315f71eb0e50c12208122e2a75d41f4b5f18dc1679bb1cd33fdabc5e667a0`；`FULL_LIBRARY_CLOSURE_CONTROL__20260926.md` SHA-256 `92624db2ee79620c67daff22e9ac9a61a6c0af5de60e247b2b8149ee8a5cde2c`；r08 `FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。均未漂移。

## 对象、读取范围和现状

- 正式 MD：`knowledge-retrieval/90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/paishu-memory/10_知识文档_KB/paishu-memory-card-c40f693fa50a__20260917.md`，实算 SHA-256 `229cdb099da7fe154f9256c9741df1521ca6b1e5d4d13001ddb593456959b1b7`，与 r08 一致。仅由本地进程检查 frontmatter L1–25、正文 L27–137 的结构和预设风险类别；没有向工具结果输出原句。
- 登记 SOURCE：`SRC-20260917-001-01`，`knowledge-retrieval/90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/paishu-memory/00_知识源文件_SOURCE/SRC-20260917-001/paishu-memory.md`，实算 SHA-256 `742b3047319ce654002fefa72aec4bb8771a6c6ed1823a6b7efdac7dc2824748`；只在本地扫描 L1–82 的结构、风险词类及直接标识符模式。资产 SOURCE_INDEX L5 与全局 SOURCE_INDEX L847 均登记同一来源及 `public` 层级；来源存在及哈希匹配不等于已经取得对外公开许可。
- 卡片 frontmatter L7–12：`status=review`、`freshness_status=pending_review`、`access_tier=public`、源 ID 已登记；L18 `last_verified_at=null`，L20 的 `review_due_at` 已过。r08 中未登记已发布外部 ID；`public` 是当前访问元数据，不能解释成已审核可公开、可检索或可外发。

## 本地风险定位（不含正文）

| 类别 | 决定依据定位 | 边界与处置 |
| --- | --- | --- |
| 访问级别与审查状态未闭合 | MD frontmatter L7–12、L18–21；资产及全局 KNOWLEDGE_INDEX 见下 | `public` 与 `review/pending_review` 可以在结构上并存，但不能推导内容、权利、时效或隐私已被 Owner 接受；`hold`。过期 review 日期只要求复核，不证明内容失效。 |
| 内部运行与知识治理上下文的披露可能性 | MD L27–47、L48–66、L67–90、L91–115、L116–137；SOURCE L19、L24–32、L45–47、L52–69、L78–80 | 本地分类扫描在这些区间命中 Agent/Skill 或运行载体相关术语。这些可能是可公开通用方法，也可能透露 PAISHU 内部操作与消费者边界；未做实质外发最小化，不能由主题相似性自动放行。 |
| 用户／客户情境和受限处理规则可能混杂 | SOURCE L24–32、L55；MD L91–115 的治理/来源定位 | 本地只记录用户、客户及受限级别相关风险词类，未输出具体句子或身份事实。需 Owner 确认这些是抽象示例、真实操作事实还是不可公开材料；不得由关键字自动判定确有 PII，也不得据此断言无敏感信息。 |
| 直接标识符筛查有限 | MD L1–137、SOURCE L1–82 | 本地模式扫描未检出标准邮箱、11 位手机号或网页链接的直接模式；这仅是有限机器检查，不覆盖姓名、间接识别、内部路径、客户案例、许可与语义性秘密，不授公开结论。 |
| 来源权利及版本／适用性 | MD frontmatter L13–24、SOURCE 登记行；上述操作段落 | SOURCE 是已登记 Markdown 文本，SHA 证明字节，不证明是否由用户授权公开、是否为原生/改写、是否当前适用。`last_verified_at=null`；本轮未进行来源内容的逐句事实审查或完整版权链鉴定。 |

风险判定是 `partial / medium / hold`：已证实元数据和相关区间存在，需要 Owner 做语义性公开边界决定；未证实具体个人信息泄露，亦不证明内容安全可公开。不得把本报告作为访问级别自动变更、激活或发布凭据。

## 可能受影响的消费者与索引类别

- 资产内四索引：`20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` L5（SHA `155ec4eb5c5f7fab7d1189c01ae65e10e668a9e8909767fae42dc3d4f2384aeb`）、`SOURCE_INDEX.md` L5（SHA `0afcc7706780bdd99ae53fbd440e794ff9f00b9e0755533ccec65b0b0c19edbd`）、`VERSION_INDEX.md` L5（SHA `d8773fd183328757874fbac00353074ad7e905bcc59250d39653df3f95d80065`）、`TAG_INDEX.md` L5–7（SHA `7b8066e1d798dab9ed36ba0854220c7ce6848d55f94d927763150db6797fdda5`）。这些是检索/版本/来源关系的消费入口；未写入任何一个。
- 全局四索引：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/KNOWLEDGE_INDEX.md` L756（SHA `b3dd439a799c6b0648177c2465d50b8b3632e78850c81e60b346533e55c285bf`）、`SOURCE_INDEX.md` L847（SHA `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`）、`VERSION_INDEX.md` L775（SHA `acdfd9d6ef34e086a87445f956aff91433fb6af0301e47786205241cf4e53c53`）、`TAG_INDEX.md` L65/L108/L254（SHA `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`）。如 Owner 后续决定降级，正式 MD 与这些索引、来源登记、派生检索消费者必须列为同一精确计划的影响面；本轮未执行。
- 潜在下游：知识索引查询、检索上下文包及任何未来对外内容引用。当前 `review` 不应直接作为可发布事实；本次没有读写数据库、向量、Provider、Portable、Live 或 Current，也未声称已向其同步。

## 交 Owner 的两选与必要问题

1. `public → internal`（仅候选）：若 Owner 逐段确认没有需更严格隔离的个人/客户事实，但不愿将内部执行方法及版本细节公开，应在独立精确方案中同步处理 MD、来源与索引的访问层级，并验证检索消费者权限。此处不作决定。
2. `public → restricted`（仅候选语义）：若 Owner 认定含不可公开的个人/客户事实、内部秘密或来源禁止传播内容，应采用系统**实际受支持**的更严格访问枚举与隔离机制；现存 r08 枚举显示 `confidential`，不能未经 schema/Owner 确认直接写入字面 `restricted`。此处不作决定，也不把仅命中风险词类当成事实泄露。

Owner 需判断：哪些段落只属通用方法，哪些是 PAISHU 内部运行事实；SOURCE 的发布和改写授权是什么；是否需删敏/拆分为 public 摘要与内层原件；如需变更，准确目标与 MD/SOURCE/索引 pre-hash 是否仍与本报告一致；改级别后谁验证检索过滤与下游引用。未获回答前维持 `review/public` 的现状记录，但下游使用为 `hold`，不自动激活、公开发布或更改任何状态。
