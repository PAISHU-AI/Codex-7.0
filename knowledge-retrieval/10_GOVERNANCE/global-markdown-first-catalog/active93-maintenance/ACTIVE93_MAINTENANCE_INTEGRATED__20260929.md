# 现行 93 项 active 知识维护批量审计 · 集成验收

## 结论与范围

截至 2026-09-29（Asia/Shanghai），现行 r22 的 **93 个 active 完整 knowledge_id** 已按 `internal` 偶数位 40、`internal` 奇数位 40、`confidential` 本机 13 三个互斥写面完成维护结构核验。三份逐 ID 报告的集合精确等于 r22 的 93 项，无重漏；对按完整 ID 升序、每行一个 ID 且末尾 LF 的集合取 SHA-256，结果为 `8fcba2f7e14cd22a7bcb1491afbac17470c7e279e1612f640dcb32ffd3d4db23`。

这是**现行身份、索引、来源字节、维护期限及本地发布清单的一致性审计**，不是对 93 份正文的现实准确性、权利、隐私、适用性或在线向量内容的重新批准；既有 `active` 身份与 `last_verified_at` 没有因本报告刷新。正式知识库仍为 93 active、658 review、12 deprecated；本批未改变任何正式状态。报告的 `mutation_authority=false`。

| 分区 | 完整 ID | 逐 ID 证据 | 报告真实 SHA-256 |
| --- | ---: | --- | --- |
| internal：完整 ID 升序 0-based `i%2=0` | 40 | [PART0](ACTIVE93_INTERNAL_PART0__20260929.md) | `74b4d7ab6e83bade43cd82f4d5e45af2b77d73636bd6e03a74e513bf78722cf3` |
| internal：完整 ID 升序 0-based `i%2=1` | 40 | [PART1](ACTIVE93_INTERNAL_PART1__20260929.md) | `ab5ee70f0a0c8c3a1bd025feb10bd43082224ddb017f4d029a0ec7b199a2c35d` |
| confidential：仅本机元数据与登记字节 | 13 | [LOCAL13](ACTIVE93_CONFIDENTIAL_LOCAL__20260929.md) | `f5bc07705c9e1a65b60dfc79e5865d993de18abf0e35cea33af40828fa3a74b1` |

## 冻结输入与独立复算

- 冻结 r22：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json`，写前/写后真实 SHA-256 均为 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；筛选恰为 80 internal + 13 confidential。
- 唯一正式 internal 发布清单：`knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json`，真实 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。80 个 internal 项在清单中逐一唯一命中，external_id、路径、现行 MD SHA、`active/internal` 一致；13 个 confidential 与清单交集为 0。此为**本地清单**对账，在线数据库/服务由 Root 另行只读 G10 验收，不在此报告中预称通过。
- Primary 对三份报告中的完整 ID 再抽取并与 r22 三分区精确集合比较：`40/40`、`40/40`、`13/13`，三个集合两两互斥。随后独立逐项重算 **93/93** 份现行 MD 真 SHA-256；核前言 `id/knowledge_id/owner=PAISHU/status=active/access_tier/source_ids`；核资产本地四索引与全局 KNOWLEDGE、VERSION、TAG 当前关联。该组检查均为 93/93 一致、0 精确不匹配 ID。
- 按 93 份正式 MD 的 `source_ids` 逐条查资产局部和全局 SOURCE_INDEX：共 **310 次**知识→登记 SOURCE 引用，涉及 **121 个去重登记文件路径**；每个相对路径、索引 SHA、真实文件 SHA、登记密级及反向知识关联均一致。310 次引用分为 292 次 internal 与 18 次 confidential；SOURCE 缺失、不能计算指纹、指纹不符、密级冲突均为 0。只对 confidential 源字节做哈希，没有读取、提取或外送正文。
- 全局索引本次读取的真 SHA：`KNOWLEDGE_INDEX.md`=`77e96aa9ae70510363a38c0beff2d5460ae2b32e89ae7ff79f7f1792f42a2176`，`SOURCE_INDEX.md`=`f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`，`VERSION_INDEX.md`=`e7c9f166ac4a066787151d14060e25a9da4a7042339fb125c9a2763133e5d5be`，`TAG_INDEX.md`=`11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`。
- 写后运行 `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：80 资产、853 SOURCE、1148 正式 MD、320 索引，`errors=[]`；既存的 58 项第三方插页标记与 1 项 review 来源访问级别差异继续单列，**不属于本批 93 项发现被清零**。`python3 -B scripts/validate_knowledge_skill_closed_loop.py` 返回 `ok=true/errors=[]`。两项验证只证明各自规则范围；在线 G10 留给 Root 独立执行。

## 维护日期与使用边界

| 检查点 | 2026-09-29 结果 | 正确解释 |
| --- | ---: | --- |
| `review_due_at` 已过/今日到期 | 0/0 | 93 项均未到期；将来过期仅进入待复核，不自动失效。 |
| `effective_until` 有值/明确已过 | 0/0 | 93 项此字段均为 null；本次未找到以此字段支持的明确失效。 |
| `source_date=null` | 34 | 不把 MD 生成日、索引日或新网页日期伪装成原件日期。 |
| 2026-10-21 首批待复核 | 5 | 五个完整 ID 见下；只是计划日期，不是平台规则现行有效的证明。 |

复核日期分布：2026-10-21 五项、2026-12-20 二十一项、2026-12-21 十六项、2027-03-23 四十七项、2027-03-24 三项、2027-09-21 一项。全部 93 份现行 MD 的 `generated_at` 为 2026-09-17；该字段不代表原件日期或今天内容更新。动态外部平台规则、产品/服务状态及其他高影响主张，仍须在对应复核前按具体命题和一方当前来源核验；元数据齐全不授予事实通行状态。

最早五项的精确 ID：

1. `KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120`
2. `KB-71-ECOMMERCE-PLATFORM-MATRIX-01-WEIXIN-SHOP-VS-MICROCOMMERCE-CE466662D1B1`
3. `KB-71-ECOMMERCE-PLATFORM-MATRIX-02-PLATFORM-ROLE-SCORECARD-3CDEAAB232ED`
4. `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-COMPLIANCE-BOUNDARY-F16F22D2DDAE`
5. `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-PLATFORM-RULE-ENTRY-MAP-F1D496B77091`

## 最小下一动作与禁止推断

- 对上述五项在约定复核日前，以确切适用平台/地区/版本拆分当前动态主张，读取平台一方规则或正式更新记录并留证；这不是本批已完成的事实审查，也不自动改状态或 `last_verified_at`。其他知识在各自复核日及触发事件到来时按 ID 复核，不重复跑本次 93 项结构检查。
- 若某项拟改正式状态、正文、密级或向量，需另有精确目标、现时前态、来源与权利/隐私判断、PAISHU 对具体版本的接受以及平台权限；本报告不授予这些动作。没有因日期未到就推断“整文今天有效”，也没有因 658 项 review 仍在治理就重跑 658 项分流。
- 本轮唯一新增写面是本目录四份治理证据。未修改正式 KB、SOURCE、四索引、status、`last_verified_at`、access tier、数据库、向量、集合、Provider、Portable、Live 或 Current；没有删除或外送 confidential 内容。
