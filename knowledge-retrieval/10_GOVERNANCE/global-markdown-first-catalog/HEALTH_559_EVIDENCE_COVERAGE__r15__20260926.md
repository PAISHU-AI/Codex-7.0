# 健康 559 逐 ID 证据覆盖 r15（2026-09-26）

本文件是同名 r15 JSON 的人读摘要，`mutation_authority=false`。唯一有效选择是 [r03 修订选择](HEALTH_R14_NEXT15_SELECTION__r03__20260926.md)，SHA-256 `959c6398b1d95c43dd512af7bc695b20937991eecdc44c957cd834e0a42d8d5a`；初版选择和 r02 选择均保留但失效，不进入本版 `input_reports`。r14 JSON 前态 SHA-256 `1baf8eb8213d9920ed54cbfbebd39e5c52056a8d899b7386d9e252e8c94b4c1d` 原字节不变。本版 [r15 JSON](HEALTH_559_EVIDENCE_COVERAGE__r15__20260926.json)真 SHA-256 `353cc09703c8f8c7ff8394bfaa567ad91341fa68292cd210e27a255cdc65928b`。

## 分母、增量与安全边界

- 分母仍为 559 个 `review/internal`，567 条登记 SOURCE 关联、564 个去重 SOURCE 路径。15 项新 ID 已排除 r14 的 191 个已审 ID 及全根旧专项，r15 已审排重集为 **206/559**。按完整 ID 比对 r14→r15：**15/15 目标 record 改变、544/544 其他 record 深度相等**。
- `representative_claim_checked=true` 134→143（+9），仅代表某个可拆分的历史窄事实、机构自述或法规定义已从实际阅读的外部正文定点测试；不得理解为九篇报告被全文验证。A02 仅核第三方托管的发行者署名分发 PDF 身份，非发行者受控旧报告同版。`rights_checked=true` 215→230（+15），仅风险审阅，**无一项获商业再用/Provider 许可**；`first_party_version_checked=true` 仍 15，新增 0。15 项整文现时适用、PAISHU 正式接受仍全部未建立。
- 本批新证据来自 [A 组](HEALTH_R14_NEXT15_R02_A_SOURCE_CLAIM_AUDIT__20260926.md)、[B 组](HEALTH_R14_NEXT15_R02_B_SOURCE_CLAIM_AUDIT__20260926.md)、[C 组](HEALTH_R14_NEXT15_R02_C_SOURCE_CLAIM_AUDIT__20260926.md)和[集成验收](HEALTH_R14_NEXT15_R02_INTEGRATED_ACCEPTANCE__20260926.md)；真 SHA 分别为 `b3117b38dc08c17cba3ea84490203bda76dedb1c1a58c04ece7410b8cb289d92`、`c16b20cbc67cf8cc411b67f1d167d72787fa4ba0081715939fdb648b729d1025`、`3baec3b9f86567cb245bda3408be7d37c658b66c74703ab91adf7190d3053afc`、`e65728523bd28cbff5f11b43a0ebc6c3ce17aa6a3363bab5a935537b5447895f`。与选择 r03 一起追加至 JSON `input_reports`，既有 98 条输入不改。
- 机器构建及独立读回确认：559/559 正式 MD 真 SHA、567/567 SOURCE 关联真 SHA、103/103 `input_reports` 真 SHA 均匹配；状态/访问级别 559/559 保持 `review/internal`，`original_byte_match`、`current_applicability_checked`、`owner_accepted` 未因局部审计变真。登记 SOURCE 是历史衍生转写，不是历史 PDF 原件；较新一方网页/公司季报不能反向成为旧 PDF 的同版证据。

## 必须保留的风险

- `KB-71-HEALTH-REPORT-C80D31C5BF53`：旧正式 MD 将图表引用的国联证券误作整份并购优塾报告发布者；仅治理证据指出，未改正式元数据。
- `KB-71-HEALTH-REPORT-FDC6D66DE752`：食品材料中的肿瘤“辅助治疗”句不得作为可用医疗宣称；这不是对具体产品作临床疗效否定。
- `KB-71-HEALTH-REPORT-C3036DE03523`：`publication_date:2000` 与文内 2013–2014 资料冲突，且转写全 OCR；不自行推断正确日期。
- `KB-71-HEALTH-REPORT-543751973D2C`：2018 年实际股票仓位与后来的 70/30 战略基准须分开。其余未证财务、政策、疗效和投资推论均依各报告维持 `hold`/`exclude` 原句；外部正文可读并不授转载权。
- 已审 `KB-71-HEALTH-REPORT-02B5484048DA` 与本次候选 `KB-71-HEALTH-REPORT-E209D5109DA6` 同一底层杭州贝壳报告、不同字节转写；后者从本批退出，不作为新一方版本成果，也没有改其 r14 记录。

本版仅新增治理证据，未修改任何正式 KB、SOURCE、四索引、`last_verified_at`、status/access、数据库、向量、集合、Provider、Portable、Live 或 Current。全库正式状态和向量状态须以随后独立在线 G10 复验为准；本证据台账自身不授权激活、外送或发布。

<!-- PAISHU_META created_at=2026-09-26T22:59:41+08:00 updated_at=2026-09-26T22:59:41+08:00 last_verified_at=2026-09-26T22:59:41+08:00 authority_scope=project source_hash=sha256:353cc09703c8f8c7ff8394bfaa567ad91341fa68292cd210e27a255cdc65928b freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r14__20260926.json superseded_by=none -->
