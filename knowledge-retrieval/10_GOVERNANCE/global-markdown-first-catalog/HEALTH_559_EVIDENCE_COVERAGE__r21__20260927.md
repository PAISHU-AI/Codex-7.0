# 健康 559 逐 ID 证据覆盖 r21（2026-09-27）

本文件是同名 [r21 JSON](HEALTH_559_EVIDENCE_COVERAGE__r21__20260927.json) 的人读摘要；知识库唯一负责人 PAISHU，`mutation_authority=false`。JSON `generated_at=2026-09-27T01:45:39+08:00`、现时真 SHA-256 `61f5fb4fc83f4d8f238f452a5e7ad6093550739d8590e87be9fb67b66ffb3b66`；[r20 前态](HEALTH_559_EVIDENCE_COVERAGE__r20__20260927.json)真 SHA-256 `03a071897b75d727db1173c2cbce1008fdc9f3cc96d0b1890651563af13aa75f` 原字节不变。[唯一有效 r02 选择](HEALTH_R20_NEXT29_SELECTION__r02__20260927.md)真 SHA-256 `b545a2c9b1d88d0b79b31b586e457553e97fd9b01e7e3f8b1fda0189b7851578`；旧初选因一项 SOURCE 指纹抄漏而失效，未进入 `input_reports`。

## 分母、增量与可用性边界

- 健康分母 559 个当前 `review/internal`；登记 SOURCE 567 条关联/564 个去重对象。r20→r21 **仅 29 个目标 record 改变、530 个非目标深度相等**；逐项已审排重 **290→319/559**，仍有 **240 项尚未逐项审**。另 `representative_claim_checked=null` 仍 354 项，包含已审但证据不足者，不能等同未处理数。`scoped_source_audit_ids` 396→425 只是有界审计覆盖，不是已激活数。
- `representative_claim_checked=true` 193→205（+12）只及拆分后的历史窄事实或一方反证，不是 12 篇全文正确、12 个独立底表、现时可用或获外发权。`rights_checked=true` 314→343（+29）仅指风险已审，不是许可；`first_party_version_checked=true` 仍 15，29 项历史原件同版新增 **0**；`current_applicability_checked=true` 和 `owner_accepted=true` 仍 **0/559**。本批 29 项正式 status/access/正文/来源不变，不刷新正式 `last_verified_at`。
- [A 组](HEALTH_R20_NEXT29_R02_A_SOURCE_CLAIM_AUDIT__20260927.md)、[B 组](HEALTH_R20_NEXT29_R02_B_SOURCE_CLAIM_AUDIT__20260927.md)、[C 组](HEALTH_R20_NEXT29_R02_C_SOURCE_CLAIM_AUDIT__20260927.md)及[集成验收](HEALTH_R20_NEXT29_R02_INTEGRATED_ACCEPTANCE__20260927.md)真 SHA 分别为 `d1fa07bf0fba4080149d3a128349daa43c8cef6100b53372c359812b222f102a`、`49903a4473618721688f8293129edc78730808822d48d4ca94f89afb1985a1b7`、`434f332ebec2ba6de6702be913e50b59c69872e6aae6d4339d07a50e24521a59`、`1109effce2b57673f10e59f0de1c7025ca082b0b972423b28d899905e13c6c03`。有效选择与四报告已纳入 r21 `input_reports`；**133/133** 真 SHA 已读回核对。
- 559/559 正式 MD、567/567 SOURCE 关联真 SHA 及 29 个目标的路径、访问层、status 与前态精确一致。SOURCE 是现存转写 MD，不是已缺的历史 PDF；C29 历史原件另为多 URL TXT。今日可得一方资料不反推旧字节/同版或商业版权。

## 需另案精准处置的风险

1. A03 `6052FD7046D0` 选择焦点误写“2018 中期”，报告封面是 **2017H1**；以 2018 半年报比较列窄核历史集团收入，不构成旧报告同版。A05 `961B969E5417` 旧 Q4 净利 **2.29 亿**与发行人年报列 **2.3373 亿**不符，旧精确句 `refuted/exclude`；A07 的约 2.34 亿仅同一财报近似。A08 `480400226336` 2018Q3 预告金额落在实际数范围内，但重述后最终同比 **+40.00%**，旧同比区间不可照搬。精准正文/索引修订须绑定目标与前态，非本证据写面。
2. B17/B18 `BC627B5B2825`/`CCF2642C9C0C` 可从 SOURCE 封面辨**川财证券**，正式卡发行者待核；B19 `EE4CFD7EBF7A` 宽题实为带第三方水印的长江证券旧**疫苗**研报，不能当纯净一方版或现时医疗法规/疗效依据。B12 `2804305211C5` 报告与引入图表有双层版权。券商阿里月报缺平台原始底表，不能拼为全国市场趋势。
3. C21 `2CD014833717` IBM 官网八页中文报告只支持当年受访高管的观点比例，不支持医疗效果或今日需求，也未对上旧 PDF 字节；C26 `CDF5A52EFD07` 是教育康复**送审稿**，C28 `CF2C580C1BD1` 是 2010 项目介绍，C29 `3FE40F44D1CC` 是乱码多网址 TXT，均不得当正式标准、现行项目服务或单一发行报告。A09/C20 OCR 乱码以及 C22–C25 旧投资/医学预测继续 `hold`。

验证：独立读回 29 目标/530 非目标、559 MD、567 SOURCE、133 `input_reports` 全部通过；Markdown-first **80 资产/782 正式 MD/853 SOURCE/320 索引，0 error**（既有 `review_source_access_mismatches=1` 不纳入本普通批）；知识 Skill 0 error；在线只读 G10 **0 Finding/0 mutation**、80 发布投影，missing/enabled-extra/changed 均 0。本轮仅新增治理证据，未改正式 KB、SOURCE、四索引、status/access、数据库、向量、集合、Provider、Portable、Live、Current，也未删除或外部发布；不因本台账自动激活知识。

<!-- PAISHU_META created_at=2026-09-27T01:47:39+08:00 updated_at=2026-09-27T01:47:47+08:00 last_verified_at=2026-09-27T01:47:47+08:00 authority_scope=project source_hash=sha256:61f5fb4fc83f4d8f238f452a5e7ad6093550739d8590e87be9fb67b66ffb3b66 freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r20__20260927.json superseded_by=none -->
