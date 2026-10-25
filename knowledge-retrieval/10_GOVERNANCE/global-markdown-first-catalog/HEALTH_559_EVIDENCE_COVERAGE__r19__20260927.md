# 健康 559 逐 ID 证据覆盖 r19（2026-09-27）

本文件是同名 [r19 JSON](HEALTH_559_EVIDENCE_COVERAGE__r19__20260927.json) 的人读摘要，`mutation_authority=false`。JSON `generated_at=2026-09-27T00:29:13+08:00`、真 SHA-256 `3c9adad6e9e476c4e4d0613e6c369dfe56c89bbf7da130374ad677a171a77578`；[r18 JSON 前态](HEALTH_559_EVIDENCE_COVERAGE__r18__20260927.json)真 SHA-256 `fe37a90cec996247f80e2e4be360623f16952aa9b904d8278cc12ea09a42118c` 原字节不变。唯一有效的 [r02 冻结选择](HEALTH_R18_NEXT15_SELECTION__r02__20260927.md)真 SHA-256 `6429d50ceee6e0e7041f896f49cac75b6c5f4b0afd9997d226c64db156b24af5`；旧初选因 B08 与已审 CBNData 底层重复而失效，原字节保留但未入本版输入清单。知识库负责人 PAISHU。

## 分母、增量和有效性边界

- 健康分母仍为 559 个 `review/internal`，登记 SOURCE 567 条关联/564 个去重文件。r18→r19 仅 15 目标 record 改变、544 非目标深度相等；已审排重 **251→266/559**。`scoped_source_audit_ids` 357→372 是逐项有界审计覆盖，不等于整篇可用。
- `representative_claim_checked=true` 167→178（+11）只针对实际读到一方正文的窄历史事实或旧原句反证，不是 11 篇全文合格，也不把共享公告/统计累加为独立数据。`rights_checked=true` 275→290（+15）仅指风险已审、再用许可未得；`first_party_version_checked=true` 仍 15，本轮旧 PDF 同版新增 0。正式 `last_verified_at`、PAISHU 接受及整文现时适用性均未刷新。
- [A](HEALTH_R18_NEXT15_R02_A_SOURCE_CLAIM_AUDIT__20260927.md)、[B（Primary 首验修复版）](HEALTH_R18_NEXT15_R02_B_SOURCE_CLAIM_AUDIT__20260927.md)、[C](HEALTH_R18_NEXT15_R02_C_SOURCE_CLAIM_AUDIT__20260927.md) 和[集成验收](HEALTH_R18_NEXT15_R02_INTEGRATED_ACCEPTANCE__20260927.md)真 SHA 分别为 `b1da3f33e37f57feef0f3cc3925e9782fa7fd3a53b9726501422b0adc9e4836d`、`898f7cc0a1bad31fa64ff7d411df56fcea4dc04c8cb23c7573c9f197dbde7b38`、`d89bc873773e1e3ee5039e364d6a637ae91a32bac2efc3b4184ec866c9880f67`、`9818c0a2132536d563e8039ab8b140d1ba88e47185877d5c7fd22ab1c7e9fc0d`。r02 选择及四报告纳入 r19 `input_reports`，旧初选与 B 初稿 SHA 不纳入。
- 独立读回复算 559/559 正式 MD、567/567 SOURCE 关联及 123/123 旧新输入报告真 SHA 全符；15 目标状态仍 `review/internal`，路径/正文指纹/SOURCE 关联/访问级别与 r18 相同。登记 SOURCE 是转写 MD，不是已缺失的历史 PDF；可读新报告不自动证原版/版权。

## 优先风险与下一处置

1. `B6FBAA6CF3D0` 金达威旧文把 2018H1 “胶囊系列”产品收入 2.7819 亿元、集团占比 20.91% 当全部保健品业务并约称 22%，分类与分母错，原句 `misleading/exclude`。`C5C53E403CF5` 集团实绩可核，保健品分部 3.4 亿/0.63 亿缺原表，内层发行方“待核验”而 SOURCE 署财富证券，需另订精确元数据计划。
2. `2591909B5278` 2015-06 封面署齐鲁证券，不应把之后的中泰证券作当时发行名；把 2015-04 制度方向写成部门办法已经实施也不符 2016-07-01 施行时间。`A46575E911B7` “药店一律不得销售保健食品”与 2017 重庆食药监局许可/兼营实况及 2018-02 辽宁省主管部门“大药房选购”提示冲突，药店子句 `misleading/high/exclude`；医院规则未由此裁定。B 报告初稿仅用 2025 消费提示反证 2018 旧句，Primary 按首验失败补同期一方证据、修复报告并重新取 SHA。
3. `9846A7B33EDB` 第三方同题 PDF 今日实读 41 页、内印 43 页、历史转写记 46 页，旧原件同版/版权未证；`E8C58976165B` 阿里 2019Q4/12 月渠道数缺原平台底表，不能称全国。`02E036C96BFF` 2011 医药投资研报 OCR 数受损，禁擅修和现时投资沿用。
4. `7768570A3B66` 慧享福/策颐年报与两个未选编号为同一报告，七普人口只证统计时点、不证地产/照护盈利；`862F99365E98` 标题“60页”与旧转换 68 页冲突且无作者/图权/项目后验；`CEDB49BE78C1` 2009H1 医药板块 1088 亿缺发行人全集底表。高影响金融、医学和政策问题不授 `usable`，无底表/旧 PDF/权利仍 hold。

本轮仅新增治理证据；未改正式 KB、已登记 SOURCE、四索引、status/access、数据库、向量、集合、Provider、Portable、Live、Current，未删除或外部发布。Markdown-first 验证 80 资产/782 正式 MD/853 SOURCE/320 索引、0 error（既有 `review_source_access_mismatches=1` 仍为另案）；知识 Skill 0 error；在线只读 G10 0 Finding/0 mutation、80 正式发布投影及 missing/enabled-extra/changed 均 0。本证据台账不授权正式修订、许可、激活或向量写入。

<!-- PAISHU_META created_at=2026-09-27T00:30:05+08:00 updated_at=2026-09-27T00:30:05+08:00 last_verified_at=2026-09-27T00:30:05+08:00 authority_scope=project source_hash=sha256:3c9adad6e9e476c4e4d0613e6c369dfe56c89bbf7da130374ad677a171a77578 freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r18__20260927.json superseded_by=none -->
