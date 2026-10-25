# LIMITED247 当前短卡复核：三分区统一保守验收

- 核验日：2026-09-29（Asia/Shanghai）；唯一知识库负责人：PAISHU；`mutation_authority=false`。本报告是对已有有限历史短卡的**范围、时点、权利与安全边界**复核，不重审原 PDF、既有短命题的事实真伪，也不自动更改正式知识。
- 精确前态：r22 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 `REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json` SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；写前控制页 `FULL_LIBRARY_CLOSURE_CONTROL__20260929.md` SHA-256 `6391aa2586f4a0db97a5e17c23e47694e5a7e1a4a62c942df377d91b89f8aeb7`（只读状态检查点，不授变更权限）。
- 完整 ID 集合：r22 `review_health_pdf_missing` 且 r07 `local_next_action=whole_document_current_applicability_rights_privacy_owner_review`，**247/247 `limited_claim_current_revision=true`**；与 HEALTH48、HEALTH485 第一波238项互斥。按完整 ID 升序 0-based `i%3` 分为 83/82/82，ID 列表及逐项短卡现行 MD、登记 SOURCE 真 SHA / locator 见 [分区0](LIMITED247_PART0__20260929.md) SHA `28cec883369b457370d9d38e0c354e0cdafdaf1749ed81ab3c24c49caefaeb3c`、[分区1](LIMITED247_PART1__20260929.md) SHA `5b584dc1f1fd9dc4ce192cffe2589f00efa10256a4cb1bf58ce4ab663b674851`、[分区2](LIMITED247_PART2__20260929.md) SHA `da7f51509a38eaad6aafab3acbce09b53a0c4d04651d069d65752ded07ee5f4c`。247完整ID按升序加换行的UTF-8 SHA-256：`248179804add0ddb03197eef75f8158a673720ea96b3ec5c0ac88451bd53e8c8`。
- 我独立重建分区集合并复核 247 份当前 MD 与247份登记 SOURCE 真 SHA，均与 r07 一致。七项 `u7_l12_local_recheck`（mod0=2、mod1=1、mod2=4）仅本机元数据/哈希，不读 SOURCE 正文、不外搜私有题名。其余240项有当前短卡 SOURCE 行位，逐个只读定位±2行的明确联系形态：**1项命中**并停读（`KB-71-HEALTH-REPORT-4E7A066F3B67`）；另239项该狭义模式未命中，但不因此获得整文隐私放行。三个分区均未外网检索，因为没有可直接改变当前短卡结论的已界定一方新来源；`external_currentness_lookup=not_run`，不编造 URL、页数或发布日期。

## 统一语义门与结果

所有247份正式短卡当前均 `review/internal`、owner `PAISHU`、`source_date=null`、`last_verified_at=null`；文件生成日期不是报告资料日期。每个非安全停读短卡在适用范围/核心知识/使用边界中已有“当时陈述/转引或有限历史判断”、来源行位、不得当2026现时事实或医/财建议、原件同版/再用权/隐私/现时适用/负责人接受待核。**这些结构性限定可支持本地历史转写定位，不证明历史作者说法客观正确。**

为让三分区使用同一保守判据，Primary 对子报告采用以下主因顺序：u7本地停读 → SOURCE邻近联系形态 → 占位片段`no_retain`待决 → Core“某年”或 Scope“发表日未核”→ Core 的具体百分比/亿元/亿人口未有一方底表 → 仅本地历史定位 `qualified`。主因互斥；有交叉只计一次。具体数字 hold 是不允许复述为事实，并非判数字虚假或撤销已有转写行位证据。

| 分区 | ID | 短卡窄义 `qualified_local_locator_only` | 窄义 `hold` | 整文结论 |
| --- | ---: | ---: | ---: | --- |
| mod0 | 83 | 42 | 41：资料期含糊35、具体数字2、u7停读2、邻近联系形态1、占位no_retain待决1 | 83/83 `review/hold` |
| mod1 | 82 | **48** | **34**：资料期含糊29、具体数字4、u7停读1 | 82/82 `review/hold` |
| mod2 | 82 | 38 | 44：资料期含糊36、具体数字4、u7停读4 | 82/82 `review/hold` |
| 合计 | **247** | **128** | **119**：资料期含糊100、具体数字10、u7停读7、邻近联系1、占位片段1 | **247/247 activation_ready=false** |

分区1原报告把81个非u7项都称为 `qualified_narrow_local_historical`，因其只验“历史归因+局部安全”；本集成额外落实资料期/数字复述门，**仅在集成验收口径中**把以下33个ID降为窄义hold，不改原报告或正式短卡。分区2已采用同一较严门；分区0报告亦采用此门。这不是对历史报告原文作事实反证，更不是将其判为失效。

| 分区1被保守降级的完整 knowledge_id | 主因 | 保留边界 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-0685AEF1DC2F` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-099F04E5BA0C` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-0BC1709E8F3A` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-13A5967C3CAE` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-1B45FFA14AE3` | `numeric_unverified_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-21A89477CB99` | `numeric_unverified_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-2A0DDCAAF699` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-2CD014833717` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-3DF206B48D04` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-48AB1826FA7C` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-4B662C929A8E` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-543751973D2C` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-58CB231C7174` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-6B95D90ACDB7` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-6EA492F23F59` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-782D26F5AAEF` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-83AEA1970625` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-8B8A91060F13` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-8E374F7C36FD` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-99B52B013697` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-9F2399F92D0B` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-AFF988F22ECF` | `numeric_unverified_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-B1854784BD0F` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-C320F183D20E` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-C5EE805CB25F` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-CB9F6586E287` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-CDF5A52EFD07` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-D27AE443BBBD` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-DD420F03264E` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-E414F334DCC1` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-EF8D4300607F` | `numeric_unverified_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-F30AAE4B1B90` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |
| `KB-71-HEALTH-REPORT-F4FE944C7E28` | `ambiguous_time_hold` | 仅保留既有短卡的本地来源定位；不将含糊资料期或未一方核的数字作为事实复述。 |

## 治理边界与下一安全动作

- `qualified=128` 仅表示可在本地授权复核时按已有 SOURCE 行位找到“历史材料当时如何说”；不得把这128条数字、医疗/财务建议、产品效果或平台规则当2026事实，亦不意味着旧 PDF 字节同版、商业再发布/外部 Provider 许可、整文隐私或 PAISHU 正式接受。正式状态/访问级别/核验日期/向量均不变，`exclude=0`；证据缺口不是反证。
- 119个窄义hold的最小补证：100项真实发表/资料期，10项数字的一方原图/底表/分母，7项安全停读的本机权限/隐私核查，1项联系邻域脱敏与原件权利，1项占位片段的局部不保留裁定。对已明确历史时间的短卡仍需当前用途、版权和 owner 接受；不能通过重新排版刷新 `last_verified_at`。
- 子报告提及的9处重复标点仅为格式瑕疵线索，本波不改正文、不让排版问题刷新知识有效性。全部正式KB、SOURCE、四索引、控制页、状态、密级、向量、数据库、集合、Provider、Portable、Live、Current均未修改。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=partial supersedes=none superseded_by=none -->

