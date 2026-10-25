# HEALTH r04 下一批 9 ID 有界来源—主张集成验收

- Primary 验收时点：2026-09-26T16:28:41+08:00；唯一 operational Primary：CIO；`mutation_authority=false`。本件是原有全库治理 lineage 的新增证据，不改变正式卡、登记 SOURCE、四索引、`review/internal`、Owner 接受或任何检索／发布状态。
- 冻结简报 `HEALTH_R04_NEXT_BATCH_SELECTION__20260926.md` 真 SHA-256 `60620127acc47c18ebb305460254317efe9cb3c0d5688f00c5edeb42ea7adb86`；前态 r04 JSON 真 SHA-256 `ba6ac390f71e86e600337113ee83bbe9fe610bba44b8379c407209dde726fa5d`、r08 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`、总控真 SHA-256 `ea39c6f3b7f06de9cd081c79b487b95bed910e33fe85c33cf1f8fc5a67b7b846`，验收时仍匹配。
- A 子报告 `HEALTH_R04_NEXT9_A_SOURCE_CLAIM_AUDIT__20260926.md` 真 SHA-256 `79923069dee8aaf5c02fb42de41cc2036cb7db744ce19da9c04f5e2299532bb2`；B 子报告 `HEALTH_R04_NEXT9_B_SOURCE_CLAIM_AUDIT__20260926.md` 真 SHA-256 `acbdf0d8d8e0d82f7ea2cbe4445b3af1ca1cb4cb0e55b9e54690e452385ce467`；C 子报告 `HEALTH_R04_NEXT9_C_SOURCE_CLAIM_AUDIT__20260926.md` 真 SHA-256 `bedb63bc55a8ac33e0b77c604df598ba69e24c861519cca91832c114f9d71c0f`。三组 3/3/3 互斥，9/9 正式 MD 与 9/9 已登记 SOURCE 的当前真 SHA 与冻结简报一致。逐 ID 全路径、URL、实际读取页行和版权缺口见子报告；搜索摘要和同题相邻材料没有冒充原表。

## Primary 逐 ID 接受边界

| 组／完整 ID | 审计到的代表主张与安全使用 | 仍为 hold／exclude 的部分；权利边界 | 子报告精确定位 |
| --- | --- | --- | --- |
| A01 `KB-71-HEALTH-REPORT-FBD789507EB0` | 2022、2024 财税一方公告支持个人养老金年缴费税前扣除限额 12,000 元、投资收益暂不征税和领取环节 3% 的制度描述；`supported/high/qualified`，均需标政策时点及个人适用条件。 | 2023 年试点地域描述不能作现时政策，`misleading/exclude`；安永原 PDF 版次与再用许可未核。 | A L22–30，E1–E2 L15–16 |
| A02 `KB-71-HEALTH-REPORT-FA4EEB656625` | 国家统计局七普支持 2020-11-01 65 岁及以上约 1.906 亿、13.50%，`supported/high/qualified`。 | 2035 结余耗尽仅 2019 城镇企业职工基金基准情景预测，研究原书未读；作为必然停发 `misleading/exclude`。海通研报版权限制不等于许可。 | A L32–39，E3–E6 L17–20 |
| A03 `KB-71-HEALTH-REPORT-A4898BF39511` | 贝恩转述的 2035 预测可作为带研究对象/情景的历史归因，`partial/medium/qualified`；七普 2020 人口另有官方原表。 | 2019 精算原书、贝恩同版和 Euromonitor 2040 模型未读；不得说养老金确定耗尽、届时停发。贝恩版权明确保留。 | A L41–48，E3–E6 L17–20 |
| B04 `KB-71-HEALTH-REPORT-AC1743F11B55` | 市监总局和食品安全法实施条例支持普通食品、保健食品及营养声称的法定区分；截至审计日 GB 28050-2011 仍处过渡适用期，窄版次陈述 `supported/high/qualified`。 | 把营养成分作用声称与保健功能混为一谈的原句 `misleading/high/exclude`；具体产品许可、标签标准原文和商业报告许可未全核，不能代法律意见。 | B 第 04 节，C04.1–04.4 |
| B05 `KB-71-HEALTH-REPORT-BD3C5608CBCA` | 旧转载可说明券商当年表达过 2020 市场规模预测；仅历史观点归因 `partial/medium/qualified`。 | 180/1000/760 亿元实绩及 2014 基础数没有一方原表，`insufficient/not_assessed/hold`；不可作为医学疗效或投资收益。 | B 第 05 节，C05.1–05.3 |
| B06 `KB-71-HEALTH-REPORT-D2A4AF05DC64` | IFAH 年报一方实际读到 2012 年全球动物保健销售中伴侣动物约 41% 的历史口径，`supported/high/qualified` 且需标 Vetnosis 上游。 | 不能据此证实旧券商“国外 40%”的精确出处，更不能外推中国现时市场、疫苗政策或荐股；原报告及数据版权许可未核。 | B 第 06 节，C06.1–06.2 |
| C07 `KB-71-HEALTH-REPORT-B0095196DBE3` | 国家统计局 2018 原表支持居民人均医疗保健消费 1,685 元、占 8.5%，`supported/high/qualified`。 | 2.4 万亿只是以年末人口粗乘约 2.3512 万亿的历史粗算，不能等同广义健康市场或现值；第三方报告许可未核。 | C 第 07 节，C07a–b |
| C08 `KB-71-HEALTH-REPORT-D4BC0154DD28` | 转写可定位 2019 年券商引用 Wind 的 55 只／170 亿元；“近 70%”另是已披露中报的 35 只基金占比的基金间平均。 | 同期 Wind/基金原表未读，精确数字 `insufficient/not_assessed/hold`；协会不同截点 51/152 不能直接替代。非当前规模、收益或投资建议。 | C 第 08 节，C08a–b |
| C09 `KB-71-HEALTH-REPORT-AE395EC66595` | 新调查 87.3% 是 2021 年照料地点选择指标，已读但与旧研报模式存量不同。 | 旧 96/1/3 缺 2016 原调查分母、题目和城乡加权，`insufficient/not_assessed/hold`；不得把居住／偏好写成现时专业服务覆盖。 | C 第 09 节，C09 |

## 字段接收与下一安全动作

- r05 机器台账只可将 A01–A03、B04、B06、C07 的 `representative_claim_checked` 新设 true，意为有实际外部一方资料参与有界主张审查，**不等于原句完整支持**。B05 仅有转载重复预测、C08 同期精确数据缺、C09 旧 96% 原调查缺，三项目标主张仍 null，但都纳入已审排重，不称“从未看过”。
- 九项 `rights_checked=true` 仅表明风险/许可不确定性已审，`rights_clearance=null`；本组没有读到与登记旧 PDF 逐字节同版的原发文件，`first_party_version_checked` 不因政策公告、人口公报、IFAH 相邻年报或国家统计局原表而升 true。`original_byte_match` 保持 r04 原值；`current_applicability_checked` 和 `owner_accepted` 全部保持 null。
- 先按具体 ID 寻其未读的一方原表、精算参数、现行法定标准或可比数据；旧 PDF 仅在特定图表、OCR、版次或版权争议确需时有界寻回。Root 可独立验收本治理证据，并决定下一批或正式 Owner 决策，但本报告不给出整文可用、版权许可或 `active` 建议。

<!-- PAISHU_META created_at=2026-09-26T16:28:41+08:00 updated_at=2026-09-26T16:28:41+08:00 last_verified_at=2026-09-26T16:28:41+08:00 authority_scope=project-governance-evidence source_hash=sha256:ba6ac390f71e86e600337113ee83bbe9fe610bba44b8379c407209dde726fa5d freshness_status=current supersedes=none superseded_by=none -->
