# 最早到期 5 项 active 知识 · 现时性有界复核集成

- 负责人：PAISHU；执行 Owner：CCO；核验日：2026-09-29（Asia/Shanghai）；模式：`REVIEW`；`mutation_authority=false`。
- 范围：仅下表 5 个完整 `knowledge_id`。按 ID 升序、每行一个、末尾 LF 的集合 SHA-256 为 `9e92cb822bc778fca0ccfe077910d0382eab3b9b6e8c79b89b121174fee007e8`。5 项仍是 `active/internal`、已列入既有发布清单，`review_due_at=2026-10-21`；本报告**不**刷新正式 `last_verified_at`，不构成全库或五篇整文重新批准。
- 冻结前态：r22 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；总控页 B0 真 SHA-256 `6ee3ca508d64c075d9b9841335dc4bdd000d0bc7600d9ab5115a3612e1d3abda`；上一轮 [ACTIVE93 结构报告](../ACTIVE93_MAINTENANCE_INTEGRATED__20260929.md) 真 SHA-256 `93f973bd0961a36144884f10f9d26691bdc8f11c7965319861dc0f052991616f`。
- 子证据：[平台 3 项](PLATFORM3__20260929.md) 真 SHA-256 `7bdcde9332ec79b0d580379613d84b30c7620cdf508c551278ac106b8de461bc`；[合规 2 项](COMPLIANCE2__20260929.md) 真 SHA-256 `09a641762828049cbd370c2be9d7bdf608ed6af046fd1aa8eacf67acdc5b7b20`。两报告各自列正式 MD、登记 SOURCE、资产/全局索引的实算 SHA、官方 URL、可读位置与日期；Primary 独立重算 5/5 MD、6 个跨资产去重 SOURCE 字节，均与 r22、SOURCE_INDEX 相符。未外送本地正文。

## 增量，而非重跑旧审批

相对 2026-09-21 已登记证据，本轮仅有 **2 种实质增量证据信号**，影响下表 3 个 ID 的窄命题：

1. [市场监管总局《网络交易监督管理办法》正式页面](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2025/art_4b47c79b8d994a42bba4835997688faa.html)页头标明 2025-04-03 发布、2021-03-15 原令及**2025-03-18 第 101 号令修正**；第二条限定中国境内网络交易。已登记 `SRC-20260921-002` 的 S2 却指向[2021 原页](https://www.samr.gov.cn/wljys/gzzd/art/2023/art_09c394cce74f424a8d82dbc4811a11ec.html)，该链接不能单独证明 2026 年的完整修正版本身份。这里发现的是**登记来源指针的版本不足**，不是证明整份合规检查卡失效；修正后施行日尚未单独从本页核实，记 `null`。新版网页尚未登记为 SOURCE，不能覆盖旧原件。
2. [腾讯云《小程序·小店解决方案》](https://cloud.tencent.com/solution/mpshop)的可见正文可读，明确将商品展示小程序的推荐/分类/详情与**跳转微信小店交易**区分；旧登记 `SRC-20260921-004` 对此页只有 `snippet_only`。这是同一一方方案页从摘要线索升级到可读正文，并非新的产品版本或微信小店商家规则。页面未明示发布、更新、生效日，均记 `null`。腾讯官方 PDF 直接读取失败，索引摘要不作 PDF 正文；旧“微信小商店”也不代替“微信小店”。

2026 年[《直播电商监督管理办法》](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2026/art_ce66ea61fcec4583b5dbd677f470088b.html)（页面 2026-01-07；2025-12-18 公布；2026-02-01 施行）和[《网络交易平台规则监督管理办法》](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2026/art_85b474fc5a08494bb60ca6a280b98d7d.html)（同日期谱系）已在 2026-09-21 SOURCE 登记；本次重读标 `no_new_evidence`，不能计作第二次独立或新的完整批准。天猫规则导航、抖音商家中心协议、1688 开放平台旧已读页面亦为 `no_new_evidence`。搜索摘要/JavaScript 门/超时页面只可作入口线索，不作决定性规则正文。

## 逐 ID 使用决定（本报告不改变正式状态）

| 完整 knowledge_id | 本轮具体命题与判定 | `use_policy` / 下一门 |
| --- | --- | --- |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120` | 多平台角色是 PAISHU 的内部候选模型；仅部分平台有可读一方正文，不能称九平台现行能力全部获证：`partial`。本轮 E4 仅使微信“小程序展示→小店交易”窄命题的证据等级提升。 | `qualified` 保留候选角色；具体平台能力、账号/类目/地区/导流规则 `insufficient/hold`。内部“不默认跨平台拼接”是控制建议 `not_factual/not_applicable`，不是已证全部平台统一禁令。 |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-01-WEIXIN-SHOP-VS-MICROCOMMERCE-CE466662D1B1` | 腾讯云方案支持微信小店作为交易节点、与展示小程序分离这一窄事实：`supported`；“传统微商”属本库模型泛称，不是腾讯正式法律分类：`partial`。 | 前者及模型区别均仅 `qualified`；类目、费率、触达、个人信息和店铺规则仍 `insufficient/hold`，需可读的微信小店现行规则正文与账号条件。 |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-02-PLATFORM-ROLE-SCORECARD-3CDEAAB232ED` | 权重、分值、真实业绩仍为占位，无新经营数据：`insufficient`；“最多三节点”若称普遍实证上限也 `insufficient`。本次对评分方法没有新有效性证据：`no_new_evidence`。 | 真实评分/排名及普遍上限 `hold`；作为内部资源约束建议属于 `not_factual/not_applicable`，不得冒充平台规定或已验证绩效规律。 |
| `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-COMPLIANCE-BOUNDARY-F16F22D2DDAE` | 内部检查领域仍可作有限清单：`supported`，但登记 2021 页足以证明现行完整《网络交易监督管理办法》版本身份的推断，已被 2025 修正页 `refuted`。 | 清单仅 `qualified`、按中国境内主体/场景和专业复核使用；旧版本身份推断 `exclude`。先登记新来源候选、比对修正条文与适用日，不能从版本指针问题自动撤销整份 active。 |
| `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-PLATFORM-RULE-ENTRY-MAP-F1D496B77091` | 逐平台/账号/类目/地区/活动查当前规则的原则仍可用；表内开放平台/API、商家入口和业务概览不等于可读的具体商家规则正文：`partial`。本轮未定位微信小店规则正文；旧两部 2026 通用规章重读 `no_new_evidence`。 | 导航可 `qualified`；任何具体准入、交易、内容、售后、导流或数据权限判断 `hold`，需要对应正式规则、版本、生效日和账号适用条件。 |

本轮可归为**2 个新证据信号、3 个 ID 的窄命题获得增量提示、2 个 ID 没有新增实质有效性证据**；这不是 3 篇整文重新核验通过。高风险法律/平台规则不授予无需复核的 `usable`。未查的具体平台规则、账号、行业许可、跨境法域、版权/再分发权与实际经营数据均继续 hold。

## 仅 README 的最小现时指针修订计划（尚未执行）

两个资产的 `README.md` 均仍写无时态的 `Current selection in registered corpus: not_authorized`，与当前正式 MD、r22、四索引的 `active/internal` 冲突，检索入口容易误导。两份 `20_治理索引_GOVERNANCE/GOVERNANCE.md` 明标 `Candidate Governance` / `landed_review_noncurrent`，是 2026-09-17 候选期历史记录，**保持原字节，不改写、不删除**。计划精确目标仅：

| README 目标（相对 `knowledge-retrieval/`） | 本次实算 B0 SHA-256 | 拟补现时指针 |
| --- | --- | --- |
| `70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix/README.md` | `50e0eadaf24039f8773a143053d5ed8ecb5d4ac499d4fccf1a9446af214e019c` | “2026-09-29：本资产 4 个正式 `active/internal` ID 为 `KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120`、`KB-71-ECOMMERCE-PLATFORM-MATRIX-01-WEIXIN-SHOP-VS-MICROCOMMERCE-CE466662D1B1`、`KB-71-ECOMMERCE-PLATFORM-MATRIX-02-PLATFORM-ROLE-SCORECARD-3CDEAAB232ED`、`KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E`。本次现时内容复核仅覆盖前 3 项，03 未在本批复核；现时选版以 r22 与本资产、全局四索引为准。原 `review_only/not_authorized` 仅述 2026-09-17 候选阶段。” |
| `80-政策风险权利与敏感边界/81-政策法规与平台规则/ecommerce-compliance-reference/README.md` | `50e0eadaf24039f8773a143053d5ed8ecb5d4ac499d4fccf1a9446af214e019c` | “2026-09-29：`KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-COMPLIANCE-BOUNDARY-F16F22D2DDAE`、`KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-PLATFORM-RULE-ENTRY-MAP-F1D496B77091` 的正式知识为 `active/internal`；现时选版以 r22 与本资产、全局四索引为准。原 `review_only/not_authorized` 仅述 2026-09-17 候选阶段。” |

执行前重新核两文件 B0、确认最新正式选版和四索引，再只修这两份 README 的现时措辞；不触碰旧 `GOVERNANCE.md`、正式 KB/SOURCE/索引、向量或状态。本报告只提出计划，不代表已获新的源文件登记、正式改版、向量更新或外部发布权限。

<!-- PAISHU_META updated_at=2026-09-29T14:06:24+08:00 last_verified_at=2026-09-29T14:06:24+08:00 authority_scope=project_governance_evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
