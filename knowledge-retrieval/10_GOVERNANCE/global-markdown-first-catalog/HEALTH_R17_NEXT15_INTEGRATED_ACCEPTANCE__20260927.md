# 健康 559 r17→r18：15 ID 来源／主张审计集成验收

- 验收及落盘时间：2026-09-27T00:03:09+08:00；唯一知识库负责人 PAISHU；CIO Primary；`mutation_authority=false`。选择在 26 日生成，[冻结选择](HEALTH_R17_NEXT15_SELECTION__20260926.md)当前真 SHA-256 `285e928d784b88992e450bb8a6fd70a01436631d17f90da8f11179bce293bd2b`；[r17 JSON 前态](HEALTH_559_EVIDENCE_COVERAGE__r17__20260926.json)真 SHA-256 `842679791e6f37c7b6f52aa3b52e3668346938f1ac6ff9b4927f44ae855e0647`。跨 26→27 日只影响新报告及 r18 命名/生成日期，不改前态与 26 日历史总控。
- A/B/C 各自仅写一个互斥组报告，CIO 复读机器表、代表句、版权与一方定位后接受；子 Agent 完成不自动等于验收。报告现时真 SHA：[A（27 日）](HEALTH_R17_NEXT15_A_SOURCE_CLAIM_AUDIT__20260927.md) `43c4832becbf36322c9c2bae40081bce8f18815371b7b51d96e131e68a9ad0e4`；[B（26 日）](HEALTH_R17_NEXT15_B_SOURCE_CLAIM_AUDIT__20260926.md) `d6497bb7eeebe02e262701d0eb662bf22e2ff3f7fc5a1f5dd226606468047e4a`；[C（27 日）](HEALTH_R17_NEXT15_C_SOURCE_CLAIM_AUDIT__20260927.md) `c33f863e511dab5218c104b202b3490cc7c718ab75a173b1863da8535aee293e`。

## 互斥、字节及机器判定

15 完整 ID 唯一，A/B/C 组间零交集，与 r17 已审 236 集零交集。选择前横扫整个知识根旧逐项专项，并排除已审同题、同事件和被引用的上游报告；报告阶段再次核同底层转写：A01/F31094760700、A04/B366195B4661、B07/ADDCD8585EEF、C12/AC18A9F13071 各是一份已选与一份未审卡片的同底层关系，不得把另一编号记作新的发行方版次。A02/8D2015D613DB 属西王同一重整事件的不同时间研报，公告仅计同一历史事件；A01 与 C15 都涉及金达威但研报不是同版。全 15 正式 MD 与全 15 登记 SOURCE 转写实算 SHA 符 r17；历史 PDF 全缺，当前可读公司/政府网页与 PDF 均不能替代旧研报字节或自动授再用权。

| 组 | 完整 ID 尾码（统一前缀 `KB-71-HEALTH-REPORT-`） | 一方正文窄子主张／反证 | 旧报告同版 | 权利风险已审 |
| --- | --- | ---: | ---: | ---: |
| A | `3DE1CA153433`, `45546FAA8D0B`, `5DF57703E174`, `13A5967C3CAE`, `6200B8DDE4A4` | 5/5 | 0/5 | 5/5 |
| B | `5833CAFAFB4A`, `6754655AB52C`, `9A14A1DCF62C`, `970B816F96E5`, `A1B1CFE58191` | 1/5 | 0/5 | 5/5 |
| C | `53770E3FEA7C`, `5727D5774516`, `E0C33A431197`, `67F52163C493`, `C320F183D20E` | 3/5 | 0/5 | 5/5 |

总计 `direct_external_subclaim=true` 9/15，是九张卡各自被实际读取的一方正文支持或反证的**限定局部**，并非九篇全文正确或九份独立底层观测；`first_party_same_version=true` 0/15，`rights_risk_reviewed=true` 15/15 仅风险已审，公开阅读、许可、对外/Provider/向量处理权不等价。医学/金融/法律及营销使用不授 `usable`，无原表/同版为 `insufficient/not_assessed/hold`。正式知识 15/15 继续 `review/internal`，不刷新 `last_verified_at`。

## 优先风险与后续精确处置

1. `3DE1CA153433` 正式 MD 的 `publisher/source_institution=罗兰贝格` 与 SOURCE 中“中国中投证券财富研究部”调研来源冲突；罗兰贝格是被引市场预测来源，不应标作研报发行者。须另行绑定版本/前态/索引影响的正式元数据修正计划；本批未改正式文件。
2. `45546FAA8D0B` 2018-06-27 券商报告将 6 月 26 日债权人表决写成“集团债务担保问题得到解决”，但西王 2018-050 董事会公告载明计划须经法院批准、法院 **7 月 16 日**才批准。原“6 月 27 日已最终解决” `refuted/high/exclude`，不能用后事倒灌前日；实际清偿/责任还需合同与后续财报。
3. `67F52163C493` 旧研报把截至 2017-11 全国保健食品生产许可证 **2317 件**写作“**2317 家**生产厂商”；一方统计的单位与时点不支持企业数。错误单位 `misleading/high/exclude`。`C320F183D20E` 研报 2020E 营收 4155 百万元、净利 1239 百万元**高于**后续年报实绩 3504.407/959.208 百万元；预测不能作为已实现值。C 组最终口头摘要曾把高低关系说反，Primary 以其报告正文和公司年报所列数字为准，在此明确纠正。
4. `5833CAFAFB4A` 旧调查全 OCR 严重破损；`9A14A1DCF62C` 第三方同题 39 页与本转写 42 页不一致；`970B816F96E5` 118 页地产演示缺责任机构/项目后验；`A1B1CFE58191` 门店利润仅计划假设且有功效风险。`6754655AB52C` CBNData 官网可读 2015 报告页面及 20 页阅读器，但旧 PDF 同版与外用权未确证，网页载禁止未经许可转载/商用。均保持 hold。
5. A 组公司年报/季报仅核历史**合并**或列示分部事实，不证 Q10、玉米油、保健品单独利润、投资回报、产品疗效或券商预测。C12 后出台的动物疫病规划只能说明后续政策，不能追认先前预测；C13 的 2021 化妆品功效评价规范不能倒套 2019 某品牌疗效。

r18 仅应使选中 15 条 record 改变、其余 544 条深度相等；预期 `representative_claim_checked=true` 158→167（+9）、`rights_checked=true` 260→275（+15）、`first_party_version_checked=true` 仍 15；逐项已审排重 236→251，`scoped_source_audit_ids` 342→357。559 正式 MD、567 SOURCE 关联和所有旧新 `input_reports` 需由 r18 生成器实算；Markdown-first、知识 Skill 和在线只读 G10 应在生成后复验。此证据不授权正式 KB/SOURCE/四索引/status/access、数据库、向量、集合、Provider、Portable、Live、Current、删除或外部发布写入。

<!-- PAISHU_META created_at=2026-09-27T00:03:09+08:00 updated_at=2026-09-27T00:03:09+08:00 last_verified_at=2026-09-27T00:03:09+08:00 authority_scope=project source_hash=sha256:842679791e6f37c7b6f52aa3b52e3668346938f1ac6ff9b4927f44ae855e0647 freshness_status=blocked-review supersedes=none superseded_by=none -->
