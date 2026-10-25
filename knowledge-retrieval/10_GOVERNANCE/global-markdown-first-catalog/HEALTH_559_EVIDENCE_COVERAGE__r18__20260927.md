# 健康 559 逐 ID 证据覆盖 r18（2026-09-27）

本文件是同名 [r18 JSON](HEALTH_559_EVIDENCE_COVERAGE__r18__20260927.json) 的人读摘要，`mutation_authority=false`。JSON `generated_at=2026-09-27T00:04:32+08:00`、真 SHA-256 `fe37a90cec996247f80e2e4be360623f16952aa9b904d8278cc12ea09a42118c`。其 [r17 JSON 前态（26 日）](HEALTH_559_EVIDENCE_COVERAGE__r17__20260926.json)真 SHA-256 `842679791e6f37c7b6f52aa3b52e3668346938f1ac6ff9b4927f44ae855e0647` 原字节不变；跨日选择仍是 [26 日冻结选择](HEALTH_R17_NEXT15_SELECTION__20260926.md)，真 SHA-256 `285e928d784b88992e450bb8a6fd70a01436631d17f90da8f11179bce293bd2b`。唯一知识库负责人 PAISHU。

## 分母、增量与边界

- 健康分母仍 559 个 `review/internal`；登记 SOURCE 567 条关联/564 个去重文件。本轮新 15 完整 ID 与前 236 已审及旧逐项专项排重，r17→r18 **15 目标 record 改变、544 非目标深度相等**；已审排重 236→**251/559**。`scoped_source_audit_ids` 342→357 是局部审计覆盖，不是可用知识数。
- `representative_claim_checked=true` 158→167（+9），仅实际读到一方正文的拆分历史子主张或反证，不等于九篇全文核准、九个独立底层观测或现时适用。`rights_checked=true` 260→275（+15）只表风险已审，外部再用许可仍未建立；`first_party_version_checked=true` 仍 15，本轮旧 PDF 同版新增 0。整文现时适用及 PAISHU 正式接受仍未建立。
- 新输入为 [A 组（27 日）](HEALTH_R17_NEXT15_A_SOURCE_CLAIM_AUDIT__20260927.md)、[B 组（26 日）](HEALTH_R17_NEXT15_B_SOURCE_CLAIM_AUDIT__20260926.md)、[C 组（27 日）](HEALTH_R17_NEXT15_C_SOURCE_CLAIM_AUDIT__20260927.md)和[27 日集成验收](HEALTH_R17_NEXT15_INTEGRATED_ACCEPTANCE__20260927.md)，真 SHA 分别为 `43c4832becbf36322c9c2bae40081bce8f18815371b7b51d96e131e68a9ad0e4`、`d6497bb7eeebe02e262701d0eb662bf22e2ff3f7fc5a1f5dd226606468047e4a`、`c33f863e511dab5218c104b202b3490cc7c718ab75a173b1863da8535aee293e`、`a1ea283792ea4dd2e7dd5f0a2a39f9abd7f2b28437d62f5d94fd8cecf32545c8`。与选择一起纳入 r18 `input_reports`；生成器实算 118/118 输入报告、559/559 正式 MD、567/567 SOURCE 关联真 SHA。
- 15 正式知识继续 `review/internal/last_verified_at=null`；登记 SOURCE 是现存转写，历史 PDF 不在，不能声称原 PDF 页数/指纹本轮重新实测。公开政府/公司材料不改变第三方研报版权、商业外发或 Provider 处理权。

## 优先处置风险

1. `3DE1CA153433` 的正式 `publisher/source_institution` 误把被引的罗兰贝格列为研报发行者；SOURCE 指中国中投证券财富研究部。需另订精确、前态绑定的正式元数据修正，不在本轮直接改正式 KB/索引。
2. `45546FAA8D0B` 2018-06-27 研报把 6 月 26 日债权人表决写成担保已“解决”，但董事会公告载法院批准为 **7 月 16 日**。原“6 月 27 日即最终解决” `refuted/exclude`；实际债务责任/清偿另核。`67F52163C493` 将截至 2017-11 的 **2317 件生产许可证**错置为 **2317 家厂商**，错误单位 `misleading/exclude`。
3. `C320F183D20E` 旧研报 2020E 收入/净利 **4155/1239 百万元，高于**后续年报同口径实绩 **3504.407/959.208 百万元**；预测不是实绩。A 组 2015/2017 公司合并财务窄事实不证明 Q10、玉米油、保健品分部利润或产品功效。后续政策不能倒灌旧研报时间点。
4. `5833CAFAFB4A` 全 OCR 损坏，`9A14A1DCF62C` 同题第三方 39 页与转写 42 页冲突，`970B816F96E5` 地产演示缺责任机构及项目后验，`A1B1CFE58191` 门店利润为旧计划假设而非 PAISHU 实绩。`6754655AB52C` 一方 CBNData 2015 网页与 20 页阅读器可读，但未证旧 PDF 同版，也明示禁止未经许可转载/商业使用。上述均 hold。
5. 同底层不同编号及同一公司公告/旧政策已在[集成验收](HEALTH_R17_NEXT15_INTEGRATED_ACCEPTANCE__20260927.md)逐项列明；不靠近似文本激活知识，不把共用数据源累加为多份独立报告。

本版只新增治理证据，未改正式 KB、登记 SOURCE、四索引、status/access、数据库、向量、集合、Provider、Portable、Live、Current，也未删除或对外发布。独立读回确认目标 15/15 改、非目标 544/544 深度相等，559/559 正式 MD、567/567 SOURCE 关联和 118/118 输入报告真 SHA 均符。Markdown-first 验证 80 资产/782 正式 MD/853 SOURCE/320 索引、0 error（既有 `review_source_access_mismatches=1` 仍待另处置）；知识 Skill 0 error；在线只读 G10 0 Finding/0 mutation、80 发布投影、missing/enabled-extra/changed 均 0。本证据台账不授正式修订、许可、激活或向量写入。

<!-- PAISHU_META created_at=2026-09-27T00:04:32+08:00 updated_at=2026-09-27T00:06:37+08:00 last_verified_at=2026-09-27T00:06:37+08:00 authority_scope=project source_hash=sha256:fe37a90cec996247f80e2e4be360623f16952aa3b904d8278cc12ea09a42118c freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r17__20260926.json superseded_by=none -->
