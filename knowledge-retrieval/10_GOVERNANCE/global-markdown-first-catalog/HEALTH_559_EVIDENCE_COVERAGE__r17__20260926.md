# 健康 559 逐 ID 证据覆盖 r17（2026-09-26）

本文件是同名 [r17 JSON](HEALTH_559_EVIDENCE_COVERAGE__r17__20260926.json) 的人读摘要，`mutation_authority=false`。生成时间为 **2026-09-26T23:43:19+08:00**；r17 JSON 真 SHA-256 `842679791e6f37c7b6f52aa3b52e3668346938f1ac6ff9b4927f44ae855e0647`。唯一冻结选择 [r16→r17 选择](HEALTH_R16_NEXT15_SELECTION__20260926.md)真 SHA-256 `5bdb854e0f84f80fe34dac62278990e896547cb57d51582da1a327c689f13159`；r16 JSON 前态真 SHA-256 `e4312a3ed9eda02c673c36379afc5915e9664ec4c56345d29de66468d174fa51` 原字节不变。

## 分母、增量与有效性边界

- 健康分母依旧 559 个 `review/internal`，登记 SOURCE 567 条关联/564 个去重对象。新 15 ID 与 r16 已审 221 集零交集；r16→r17 **15 目标 record 改变、544 非目标深度相等**；已审排重 221→**236/559**。`scoped_source_audit_ids` 327→342 是有界审计覆盖，不是可用知识数。
- `representative_claim_checked=true` 151→158（+7），只及实际读到外部正文的拆分子主张、历史事实或反证；它不是 7 篇全文核准或 7 个独立底层观测。`rights_checked=true` 245→260（+15）仅指风险审阅，许可 0；`first_party_version_checked=true` 仍 15，新增 0。整文现时适用、PAISHU 正式接受和旧 PDF 字节同一性均未建立。
- 新证据由 [A 组](HEALTH_R16_NEXT15_A_SOURCE_CLAIM_AUDIT__20260926.md)、[B 组](HEALTH_R16_NEXT15_B_SOURCE_CLAIM_AUDIT__20260926.md)、[C 组](HEALTH_R16_NEXT15_C_SOURCE_CLAIM_AUDIT__20260926.md)及[集成验收](HEALTH_R16_NEXT15_INTEGRATED_ACCEPTANCE__20260926.md)组成，真 SHA 分别为 `bae6adf3ca8c4a2f960613485e2642a2eebd743659b3cea5169fa3b874f62a71`、`a67cc0c2e404c299511678a0c5933ff8d2a2e2564cf555a522fc8df245294847`、`033d5829674c5aab1321e0787a9daed36fcc6c58179cbedae09fbb27ac1b2032`、`fb6db1c20e5a8420d2994debda1562c9d8735e299f039c3d17af1db605b98799`。与选择文件一起并入 r17 `input_reports`；独立读回复算旧新 **113/113 报告**、559/559 正式 MD、567/567 SOURCE 关联真 SHA 全符。
- 本批 15 份正式知识及全健康群仍为 `review/internal`、正式 `last_verified_at=null`；公开政府资料不改变第三方报告版权或外部模型处理权，局部核对不触发正式激活。

## 优先风险与共享来源

1. `KB-71-HEALTH-REPORT-CD771189545A` 的正式题《2021中国养老与康养产业发展报告》与 SOURCE 真封面《打造五“力”助推养老产业发展》/赵富林/2021-04-22 不同。稿内“截至2020年”的 2.54 亿/18.1%、1.76 亿/12.6% 实为国家统计局 **2019 年末**数字；2020-11 七普另值。原年份标签 `misleading/exclude`，但不能说作者 2021-04 已应知 2021-05 才公布的普查数；正式知识尚未改。
2. `D93371204F6D` 调查封面 2019、正文自称 2018，福利分位缺样本；`BD22FB12A826` 转写多处指高力国际但官方同版未得；`E414F334DCC1` 全 OCR 首页可见中信建投/2016-09-13，仍须原版与发布身份核实，不能凭转写刷新正式日期/有效性。
3. `F88627C449B0` 转写混入第三方引流广告，不能视为纯净券商原版；`DF6B0AE8CD44` 文件名“19 页”与历史转换“20 页”冲突，原 PDF 不在，不能决定实际旧页数。`F18EC671F3EE` 客户报告有再分发限制，未外送全文。
4. A02 的 2019 百日行动、C12 的 2016 康复支付项目及 C14 的 2020 七普人口一方资料与已审知识共享原始事件/数据；本批只做新 ID 的有界局部定位，不当多个独立观察。阿里平台月度数、薪酬样本、康复市场/疗效、养老投资与地产经营收益仍缺原表/同版/权利，保持 `hold`；高影响用途没有 `usable`。

本版只新增治理证据，未改正式 KB、登记 SOURCE、四索引、status/access、数据库、向量、集合、Provider、Portable、Live、Current，也未删除或外部发布。Markdown-first、知识 Skill 及在线只读 G10 须随后复验；本证据台账本身不授权正式修订、许可、激活或向量写入。

<!-- PAISHU_META created_at=2026-09-26T23:43:19+08:00 updated_at=2026-09-26T23:43:19+08:00 last_verified_at=2026-09-26T23:43:19+08:00 authority_scope=project source_hash=sha256:842679791e6f37c7b6f52aa3b52e3668346938f1ac6ff9b4927f44ae855e0647 freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r16__20260926.json superseded_by=none -->
