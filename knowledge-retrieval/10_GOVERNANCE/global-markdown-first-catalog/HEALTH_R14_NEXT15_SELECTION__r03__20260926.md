# 健康 559 r14→r15 最终修订选择 r03：15 项互斥来源与代表主张审计

- 冻结时间：2026-09-26T22:47:31+08:00；负责人 PAISHU；CIO Primary；`mutation_authority=false`。
- 前态 r14 JSON 真 SHA-256 `1baf8eb8213d9920ed54cbfbebd39e5c52056a8d899b7386d9e252e8c94b4c1d`；全库 r08 JSON 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；Root 总控本次冻结前真 SHA-256 `08a07a3a37270f4813d209c80d75ecd78bc3fe4261673507e62d6316818560db`。
- 前版 `HEALTH_R14_NEXT15_SELECTION__r02__20260926.md` 真 SHA-256 `694880fb458578468a23fe834aedda72ece1362808b0deef99a2153dc00c35ba` **不再可作为执行绑定**，保留原字节作选择过程证据。r02 所列 A01–A05、B06–B09、C11–C15 共 14 行完整 ID、文件名、MD/SOURCE 编号及 SHA 在本版原样引用且实算未漂移；本版只将 B10 替换为新 ID。更早无 `r02` 后缀的初版也已失效，原因及命中旧专项路径见 r02。

## B10 唯一变更：同底层报告碰撞退出

r02 的 B10 `KB-71-HEALTH-REPORT-E209D5109DA6` 与 Batch42 已审 `KB-71-HEALTH-REPORT-02B5484048DA` 虽有不同的历史 PDF 声明 SHA、不同登记转写 SHA，却同为杭州贝壳研究院《2021社区居家养老现状与需求报告》。本次复核两份登记转写的封面、摘要、四章目录和代表主张相同，去空白正文相似度 0.9802；后者已见 [Batch42 来源审计](HEALTH_BEIKE_REHAB_TWO_REPORT_SOURCE_REVIEW_BATCH42__20260926.md)。不同字节不代表独立来源或新知识主张，故 E209 不计本批新增外核，且未写 B10 旧审计。

替代 B10：

| 字段 | 精确前态 |
| --- | --- |
| 完整 ID | `KB-71-HEALTH-REPORT-800A59B0EF49` |
| 当前正式 MD | `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/浅析中国城镇养老行业-800a59b0ef49-d8b81f00f38f__20260917.md` |
| MD 真 SHA-256 | `d96d050392b6f8c3112ad2083ca4cfb471d11a9e133602b980a5c38fa49f03cd` |
| 已登记 SOURCE ID | `SRC-20260917-001-0403` |
| SOURCE 转写位置 | `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/浅析中国城镇养老行业-800a59b0ef49.md` |
| SOURCE 真 SHA-256 | `efd08da973640c580e5a2f66105c3f9d97c0bb52ce3202896e79871b1ca2f50c` |
| 当前状态/访问 | `review/internal`、`last_verified_at=null`；登记 SOURCE 是旧 PDF 转写，非原件字节。 |
| 代表风险 | 城镇养老市场/政策历史估计与当前适用性；优先核一方统计、政策及发布身份，不能由题名“浅析”推定作者或时期。 |

## 最终互斥组与排重门

| 组 | 完整 knowledge_id（以下尾码均冠 `KB-71-HEALTH-REPORT-`） | 组写面 |
| --- | --- | --- |
| A | `24E59CF38171`, `2A74EC676207`, `42E095FC8724`, `7769DE9099A0`, `D579DF700953` | `HEALTH_R14_NEXT15_R02_A_SOURCE_CLAIM_AUDIT__20260926.md` |
| B | `543751973D2C`, `2571A407DF4B`, `60068B7D4B26`, `C3036DE03523`, `800A59B0EF49` | `HEALTH_R14_NEXT15_R02_B_SOURCE_CLAIM_AUDIT__20260926.md` |
| C | `BA4E904E2DF2`, `C80D31C5BF53`, `D55EE03FDE74`, `FDC6D66DE752`, `24B1473EFADE` | `HEALTH_R14_NEXT15_R02_C_SOURCE_CLAIM_AUDIT__20260926.md` |

这 15 个完整 ID 唯一，互斥且不在 r14 已审 191 集。CIO 以尾码和完整 ID 扫描整个 `knowledge-retrieval/` 的非通用治理报告（563 份候选，排除了目录、索引、LANDING_RECEIPT、格式/时间机器扫描及常规 KREV），15 项均未命中既有逐项一方/来源专项；B10 新 ID 亦无既有专项命中。仅以同题相似不能合并 ID，但不能把同一报告的两份转写各算一次新一方发现；B10 排除基于正文/目录比较，不是单看文件名。15/15 MD 与 15/15 登记 SOURCE 的 SHA 均从现存字节实算并对 r14 `path`、`source_links` 及两指纹相符。

三报告最终均必须绑定**本 r03 文件真 SHA**，不引用 r02 为有效执行计划。A/B/C 写面互斥且路径仍为空；CIO 只写本修订选择、`HEALTH_R14_NEXT15_R02_INTEGRATED_ACCEPTANCE__20260926.md` 与 r15 JSON/MD，Root 独占总控。若任一组发现同源旧专项或前态漂移，停该 ID 并再冻结，不用同题网页强行补数。核已读一方正文/局部页、版次、日期、样本和权利；旧 PDF 缺失与当前新来源分列，高影响原句不授 `usable`。正式 KB/SOURCE/四索引/status/access、数据库/向量/集合/Provider/Portable/Live/Current 禁写。

验收：r15 只改以上 15 目标 record，其余 544 深度相等；559 MD、567 SOURCE 与全部 `input_reports` 真 SHA 对账；Markdown-first、知识 Skill 和只读 G10。

<!-- PAISHU_META created_at=2026-09-26T22:47:31+08:00 updated_at=2026-09-26T22:47:31+08:00 last_verified_at=2026-09-26T22:47:31+08:00 authority_scope=project source_hash=sha256:1baf8eb8213d9920ed54cbfbebd39e5c52056a8d899b7386d9e252e8c94b4c1d freshness_status=blocked-review supersedes=HEALTH_R14_NEXT15_SELECTION__r02__20260926.md superseded_by=none -->
