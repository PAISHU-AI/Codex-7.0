# 健康行业 Wave36：第二组十八 ID 一方来源审计集成验收

- 验收日：2026-09-26（Asia/Shanghai）；知识库唯一负责人 PAISHU；CIO 信息治理主责。`mutation_authority=false`。
- 最终执行绑定：[Wave36 协同简报](HEALTH_WAVE36_COORDINATION_BRIEF__20260926.md)真实 SHA-256 `ea43c844d091bb197659aa0153b99c3174935e7ce76c02552801506f9647e5eb`；r08 JSON 真实 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。初稿 `3ffe8f...` 因命中两项已有人审语义矩阵的 ID，在派发前作废，未执行。本批与[前一 Wave18](HEALTH_WAVE18_ACCEPTANCE__20260926.md)互斥；“Wave36”只是第二组 18 项的证据交付序号，不表示 36 项已激活。
- 任务性质：每篇只核**一个关键代表主张及其来源/版本/权利边界**。18 篇全文、全部图表、历史 PDF 原页与现时适用性没有因此通过正式复核。

## 一、三组交付与身份/字节验收

| 组 | 本组且仅本组六个 ID 后缀 | 治理报告及当前真 SHA-256 | 主责验收 |
| --- | --- | --- | --- |
| A | `15B69147515F`、`16CA714B14D2`、`1A6469B740E8`、`1DF48C46AF40`、`219E23A62A0C`、`21898D5DAC8F` | [A 组](HEALTH_WAVE36_A_FIRST_PARTY_AUDIT__20260926.md) · `4f75f09345170b1d22463c4e03cb3b41a3d767a5ebbf2df7784efe140e68affc` | 六个正式 MD/六个登记转写真 SHA 对账，权利和发行归因冲突分流。 |
| B | `3AD0DC416B10`、`10DA5FD368D6`、`1B45FFA14AE3`、`2594EFD924EC`、`356F2C3279C5`、`36FE4369C504` | [B 组](HEALTH_WAVE36_B_FIRST_PARTY_AUDIT__20260926.md) · `cd197f6bfb119177ff9efa5ce0b46299ff24838019de16cd12f497ef79d134e4` | 六个正式 MD/六个登记转写真 SHA 对账，PII 与旧医疗话术单列。 |
| C | `011666CBDA17`、`015A3C384E00`、`07B86EEF724B`、`099F04E5BA0C`、`0AC5ECC9A054`、`0F639F7487B8` | [C 组](HEALTH_WAVE36_C_FIRST_PARTY_AUDIT__20260926.md) · `4772e1af425f250cbe7d5a854f07f3d7b3380adb16702adf37368187291b8490` | 六个正式 MD/六个登记转写真 SHA 对账，政策、财报与市场预测分开。 |

主责复算并核对：三个报告的逐 ID 小节各为 **6 个且只含本组目标**，并集 **18/18 唯一**、交集 0；18/18 当前正式 MD 真 SHA 同时匹配最终简报和 r08；18/18 登记 SOURCE 真 SHA 同时匹配资产和全局 SOURCE_INDEX 的资产限定路径与哈希。18/18 当前 frontmatter 均保持 `review/internal/last_verified_at=null`，r08 处置仍为 `review_health_pdf_missing`。每个目标对应一份现存 SOURCE Markdown 转写，非原 PDF；18 个登记历史 PDF 路径均缺失，其历史 SHA/页数不能称本轮从原件实测。三报告尾部 `PAISHU_META source_hash` 均绑定最终简报真 SHA。

## 二、最需要控制的使用风险

| 风险项 | 已取得的有界结论 | 当前处置 |
| --- | --- | --- |
| 发行方归因与分发限制 | `1DF48C46AF40` 外层来源卡标“中国平安”，转写研报头、分析师域名及多处署名却指向兴业证券；平安是研究对象之一。转写约 38 处带“请勿外传”类分发标记，标记是否来自发行方还是下载平台尚未裁定。A 组另外四份证券转写含书面授权/不得再分发条款；`219E23A62A0C` 多数页为 OCR，发行方/权利未证。 | 不把平安当已核作者；上述材料均保留本地 `rights hold`，不公开复制、不向 Provider 外送；不自行修改 `internal`。 |
| 个人联系信息 | `3AD0DC416B10` 旧路演首页含个人直联信息；大学一方页面只能窄证 2017 年项目研发，不能证临床疗效或商业医疗使用。报告只保留风险位置，未复制号码或邮箱。 | 本地敏感待核，不外送整篇；先做隐私、权利和医疗证据审查。 |
| 医疗/营养功效及政策时效 | `2594EFD924EC` 旧 OCR 将疫苗行政类别写成普遍疗效优劣；现行疫苗法分类不是疗效等级。2017 跨境零售进口过渡安排也不能表述为任何保健品可无条件进口、转售。 | 两种误导性下游话术均 `exclude`；具体产品、地区、日期、批准说明书和正式规则另核。 |
| 预测和实绩混写 | A 组养老基金 `4%–8%` 是 2019 年预期，不是实现收益；B 组千亿市场、10–15% 净利是旧投资情景。C 组西王食品 2018 年报营养补给品分部仅同比约 `0.15%`，不足以把旧券商“拐点/双位数增长”推广为全分部已实现；珀莱雅公司年报线上销售与阿里系 2019 年 10 月 GMV 不是同一口径。 | 只带机构、年份、样本/分部与“预测”限定引用；后验不能跨口径替代，未核主张 `hold`。 |

本批实际可读的一方材料包括监管/政府原文、大学发布记录、上市公司/交易所披露与公司年报；A/B/C 报告逐 ID 提供已读 URL、适用年份、代表主张判定、`use_policy`、版权和剩余缺口。B 组一份上市公司披露 PDF 实测 51 页，C 组三份公司披露 PDF 实测 9/172/192 页，真实 SHA 均在各组报告；它们是**独立新文献**，不是缺失的旧券商 PDF，公开可读不等于已获全文再版或 Provider 外送许可。某些事项仅找到二次引用、第三方线索或访问受限页面，已明确 `insufficient/hold`，未把检索摘要冒充原文。

## 三、写入边界与剩余门

- 本批只新增 A/B/C 三份有界治理报告和本集成验收；未修改正式知识 MD、登记 SOURCE、四索引、根 marker、r08、访问级别、数据库、活动向量、集合、Provider、Portable、Live 或 Current。18 份继续 `review/internal/pending_review`，`last_verified_at` 未刷新，未进入活动 internal 向量。
- 写前后最终简报、r08、根 marker、资产 KNOWLEDGE_INDEX、资产 SOURCE_INDEX 真 SHA 均未漂移；本批全库 Markdown-first 验证由分组执行者各自取得 80 资产、853 SOURCE、782 正式 MD、320 索引、0 error。Root/Host 仍需按简报独立复验写后 Markdown-first 与在线 G10，本记录不预填 Root 尚未运行的结果。
- 未闭合：18 篇全文与旧 PDF 原页、源/报告同版身份、发行及二次传播授权、`1DF48C46AF40` 归因/分发标记、`3AD0DC416B10` PII、OCR 损失、医疗/金融敏感内容、市场预测同口径后验，以及 PAISHU 对来源和当前适用性的正式核对。若做正式版次或状态处置，须逐 ID 冻结当时前态，登记新来源真 SHA，确定权利和敏感级别，完成备份/权限门；本证据批次不授予这些动作。

<!-- PAISHU_META created_at=2026-09-26T11:39:34+08:00 updated_at=2026-09-26T11:39:50+08:00 last_verified_at=2026-09-26T11:39:50+08:00 authority_scope=project-governance-evidence source_hash=sha256:ea43c844d091bb197659aa0153b99c3174935e7ce76c02552801506f9647e5eb freshness_status=current supersedes=none superseded_by=none -->
