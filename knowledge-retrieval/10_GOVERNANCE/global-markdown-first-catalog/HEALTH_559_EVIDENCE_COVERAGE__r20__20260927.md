# 健康 559 逐 ID 证据覆盖 r20（2026-09-27）

本文件是同名 [r20 JSON](HEALTH_559_EVIDENCE_COVERAGE__r20__20260927.json) 的人读摘要，`mutation_authority=false`。JSON `generated_at=2026-09-27T01:11:03+08:00`、真 SHA-256 `03a071897b75d727db1173c2cbce1008fdc9f3cc96d0b1890651563af13aa75f`；[r19 JSON 前态](HEALTH_559_EVIDENCE_COVERAGE__r19__20260927.json)真 SHA-256 `3c9adad6e9e476c4e4d0613e6c369dfe56c89bbf7da130374ad677a171a77578` 原字节不变。唯一 [r19→r20 冻结选择](HEALTH_R19_NEXT24_SELECTION__20260927.md)真 SHA-256 `08371441398130c41ef43793df78ebaf7ca93a3acb67927844762b1f09fc2437`。知识库负责人 PAISHU。

## 分母、增量及可用性边界

- 健康分母依旧 559 个 `review/internal`，登记 SOURCE 567 条关联/564 个去重对象。r19→r20 只 24 目标 record 改变、535 非目标深度相等；已审排重 **266→290/559**。`scoped_source_audit_ids` 372→396 是有界审计覆盖，不是整文有效知识数。
- `representative_claim_checked=true` 178→193（+15）只及实际读到一方正文的局部历史事实或对旧错句的限定反证；不是 15 篇全文合格、15 份相互独立原始观测、现时适用或获发布权。`rights_checked=true` 290→314（+24）只指权利风险已审，商业/外部再用许可未证；`first_party_version_checked=true` 仍 15，本轮旧 PDF 同版新增 0。24 项正式 `status=review`、`access_tier=internal`、`last_verified_at=null` 不变。
- [A 组](HEALTH_R19_NEXT24_A_SOURCE_CLAIM_AUDIT__20260927.md)、[B 组（Primary 修复版）](HEALTH_R19_NEXT24_B_SOURCE_CLAIM_AUDIT__20260927.md)、[C 组](HEALTH_R19_NEXT24_C_SOURCE_CLAIM_AUDIT__20260927.md)及[集成验收](HEALTH_R19_NEXT24_INTEGRATED_ACCEPTANCE__20260927.md)真 SHA 分别为 `82c5efedec332fbf7fc6c23b5069a6ea56175079f36d14d007d3d92f62616a5b`、`b9e48f900bd0a0b26e276a7ab10a40221f865c7877be4c1f7fa8f7f63d04ba67`、`2c2df0d623771bc22367e5ee53bd4a6238806bf85ef946920316fae80de890cf`、`c924eb142b4804fb02106a63e369ebceaefe230876f097586ac407d61752f4cf`。选择及四报告纳入 r20 `input_reports`，B 初稿 SHA 不入。
- 独立读回复算 **559/559 正式 MD、567/567 SOURCE 关联、128/128 旧新输入报告**现时真 SHA 均符；24 目标路径/正文指纹/SOURCE 关联/访问级别与 r19 相同。SOURCE 是保留转写，不是已缺失历史 PDF；今日可读新一方资料既不能反推旧 PDF 原字节，也不授研报、讲稿、图像外用权。

## 高优先级风险与后续精准处置

1. `EF8D4300607F` 的半年净利润旧句 **39.6 亿元**，H&H 2017 中报为 **396,630 千元≈3.9663 亿元**，旧句数量级约十倍错，`refuted/exclude`；同卡内层错误列“商务部”为发行机构、券商转写显示安信国际，封面 2016/2017 日期互撞。需独立精确计划修订正式卡及受影响索引，不由本证据台账静默更正。`57EE1DE73B8D` 投资拟签与后续交割不能倒灌；`BB24B34E34ED` 公司披露体育协议签约不证明所有冰雪赛事“独家”影像/标识权。
2. `8E95141F9BFD` 内层误把京东当发行者，旧中信周报把当时**拟投 GNC**写成已完成；其后分批交割属于不同时间，原完成体 `misleading/exclude`。此卡与 `CA061C585F1C`、`FE70D537B394` 三份转写都夹第三方扫码引流页，非纯净券商原版。`CA061C585F1C` 文内 71,003→97,746 实算增 **37.66%** 而非 31.13%，原百分比 `refuted/exclude`，但上游健身房原数仍缺独立底表。
3. `FE70D537B394` 旧句“所有线上商户须登记”漏《电子商务法》的法定例外，`misleading/exclude`；医保骗保条款限定盗刷医保凭证等行为，并非药店保健食品一律禁售。`887C849A14C2` 278 页 OCR 的旧审批模式不得当现行制度；`9CBA0C2D47C0` 今日非发行人副本 16 页与旧转换 17 页不能判同版。所有阿里/京东月报无平台原订单、统一类别及退款口径，不拼接成全国序列或现时投资判断。
4. `CB79BB2DF657` 带姓名的讲稿仅本地核，无本人/机构同版、图片权利或项目医疗成效；`9B6CAF6F3E43` 华创署名第三方托管 PDF 20 页只证其旧阿里样本估算，本地转换 21 页混插广告，不授平台底表/同版/重发权。`3086BB3ADF3F` 等旧医药 OCR 不能把工业与上市公司两个分母互换；`25E936BE77EF` 卫健委快讯仅转引媒体药价风声，不是正式降价方案；七普人口后验不追认旧投资预测。高影响使用继续 `hold`。

本轮只新增治理证据，未改正式 KB、已登记 SOURCE、四索引、status/access、数据库、向量、集合、Provider、Portable、Live、Current，未删除或对外发布。Markdown-first 验证 80 资产/782 正式 MD/853 SOURCE/320 索引、0 error（既有 `review_source_access_mismatches=1` 待另案）；知识 Skill 0 error；在线只读 G10 0 Finding/0 mutation、80 正式发布投影且 missing/enabled-extra/changed 均 0。本证据台账不授权正式修订、许可、激活或向量写入。

<!-- PAISHU_META created_at=2026-09-27T01:11:58+08:00 updated_at=2026-09-27T01:11:58+08:00 last_verified_at=2026-09-27T01:11:58+08:00 authority_scope=project source_hash=sha256:03a071897b75d727db1173c2cbce1008fdc9f3cc96d0b1890651563af13aa75f freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r19__20260927.json superseded_by=none -->
