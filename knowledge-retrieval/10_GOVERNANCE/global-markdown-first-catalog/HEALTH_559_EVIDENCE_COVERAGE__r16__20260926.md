# 健康 559 逐 ID 证据覆盖 r16（2026-09-26）

本文件为 [r16 JSON](HEALTH_559_EVIDENCE_COVERAGE__r16__20260926.json) 的人读摘要，`mutation_authority=false`。唯一有效选择 [r15→r16 冻结表](HEALTH_R15_NEXT15_SELECTION__20260926.md)真 SHA-256 `feda116ddef543a5be738cc092b1e89f85663eb6314a04f4b44a4ba4176d7347`；原 r15 JSON 真 SHA-256 `353cc09703c8f8c7ff8394bfaa567ad91341fa68292cd210e27a255cdc65928b` 保持原字节。新 r16 JSON 真 SHA-256 `e4312a3ed9eda02c673c36379afc5915e9664ec4c56345d29de66468d174fa51`。

## 增量与计数边界

- 健康分母仍 559 个 `review/internal`，567 条登记 SOURCE 关联/564 个去重 SOURCE 路径；15 个新目标与 r15 已审 206 完整 ID 零交集。r15→r16 **只改变 15 个目标 record，其余 544 深度相等**。已审排重集 206→221／559。
- `representative_claim_checked=true` 143→151（+8），仅表示已实际读取外部正文核某拆分子命题、归因或反证，不代表八篇全文核准，也不等于八套独立底层数据。`rights_checked=true` 230→245（+15），仅权利风险审阅，许可仍 0；`first_party_version_checked=true` 15→15（+0）。历史 PDF 缺失与当前新 PDF/网页可得分列，发行人/研究机构署名的第三方托管件不得冒旧原件同版。
- 新输入 [A 组](HEALTH_R15_NEXT15_A_SOURCE_CLAIM_AUDIT__20260926.md)、[B 组](HEALTH_R15_NEXT15_B_SOURCE_CLAIM_AUDIT__20260926.md)、[C 组](HEALTH_R15_NEXT15_C_SOURCE_CLAIM_AUDIT__20260926.md)和[集成验收](HEALTH_R15_NEXT15_INTEGRATED_ACCEPTANCE__20260926.md)的真 SHA 分别为 `4b2e83008a423e3ec0869a46934ee4f44016061026bf33901aaba728e35447fa`、`e8422a9a366f1d0bd9357218d95f24de5ebe92aeec8040ac8dc5bb9253d20ae2`、`cc0fddad98c9ad9fad2a30c9ba9d9c986a83b1e28d46b6a395c1ad80ef102ec1`、`ac211d44d661a8379580b7c280941d22ed3059b5bedea6d6fd490775209c08a1`。与选择文件一起入 r16 `input_reports`；独立读回复算旧新全部 **108/108 输入报告**、559/559 正式 MD、567/567 SOURCE 关联真实 SHA 均相符。
- 15 份正式 `status=review`、`access_tier=internal`、`last_verified_at=null`；`original_byte_match`、整文现时适用与 PAISHU 正式接受均未因本批变真。`scoped_source_audit_ids` 312→327 是有界审计覆盖，并非可用知识数。

## 风险优先级与去重

1. `KB-71-HEALTH-REPORT-3707FD4ADF67` 的**当前转写**将婴幼儿谷类辅食镉临时限量写成 `0.006 mg/kg`，而实读深圳市市场监管局 2018 官方公告解说为 `0.06 mg/kg`，相差十倍。原转写数值 `refuted/exclude`，不得进入婴幼儿食品安全判断；旧 PDF 不在，不能判定是原文印错还是 OCR 错，也未擅改正式 MD。国家卫健委原页本轮 412 未读，报告明确该访问缺口。
2. `KB-71-HEALTH-REPORT-4003198227BB` 来源卡误记“中国平安”，转写末页责任主体是“平安证券股份有限公司”，且限定客户传播；需另起精确、授权的元数据修订，不能从邮件域名推成发行者。
3. `KB-71-HEALTH-REPORT-8BD9A20D52C1` 旧研报的 2023 市场规模“亿美元”与其图表“亿元”相冲突，原可传播数值 `misleading/exclude`；`KB-71-HEALTH-REPORT-74B77D7B546B` 的 160 亿元项目金额只有标题及受损 OCR，缺一方备案，保持 hold。
4. 珀莱雅合资事件及西王 Kerr 交易在旧专项已核，本批相邻 ID 不重复计一方公告；两份阿里系线上研报可能共享同一平台数据，未读原表时不能当独立样本。C14 的国金署名第三方托管 PDF 只证其当年阿里系样本表述，不证全国全渠道、平台原表或旧 PDF 字节；2011 万科考察面积与 2014 年报数字时点/范围不同，不强判真伪。

本版只新增治理证据，未修改正式 KB、SOURCE、四大索引、状态、访问层级、数据库、向量、集合、Provider、Portable、Live、Current，亦未删除或外部发布。Markdown-first、知识 Skill、在线只读 G10 的当轮复验结果须随后记录；r16 台账本身不授激活、许可或向量写入。

<!-- PAISHU_META created_at=2026-09-26T23:21:52+08:00 updated_at=2026-09-26T23:21:52+08:00 last_verified_at=2026-09-26T23:21:52+08:00 authority_scope=project source_hash=sha256:e4312a3ed9eda02c673c36379afc5915e9664ec4c56345d29de66468d174fa51 freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r15__20260926.json superseded_by=none -->
