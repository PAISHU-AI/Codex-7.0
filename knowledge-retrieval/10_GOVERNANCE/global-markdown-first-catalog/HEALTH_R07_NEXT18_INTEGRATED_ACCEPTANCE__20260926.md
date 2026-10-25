# 健康 559 r07 Next18：CIO 集成验收（2026-09-26）

## 结果与边界

本批 18 个 `review/internal` ID 的代表主张/来源/时点/权利风险定点审计已完成，**正式状态或访问变更 0、整文现行适用性通过 0、版权许可取得 0、Owner 接受 0**。所有 18 项整体 `use_policy=hold`；个别窄历史事实的 `qualified` 仅是子命题，不能扩展到整卡、现行医学/政策/投资使用。旧 PDF 普遍缺失不是统一完成门；新可得官网页/PDF也不等于历史原件同字节。

- 冻结选择 [`HEALTH_R07_NEXT18_SELECTION__20260926.md`](HEALTH_R07_NEXT18_SELECTION__20260926.md) 实算 SHA-256 `c48d516974cd86f178bb2d72692afd826c90e0548dbc705d4b2ea5eb70fa71c0`；A/B/C 按 01–06／07–12／13–18 分组，18/18 完整 ID 唯一、互斥，对 r07 已审 68 无交集。选择时及本验收时 18 MD+18 登记 SOURCE 当前 SHA 逐项实算 36/36 相符；登记 SOURCE 是转写，不是 PDF 同版证明。
- 前态 r07 JSON SHA `d789d1fa2aa273ebd34faddaa1c202c4d2791f475454fe71025baf13d0a03b55`、全量 sweep SHA `b60315f71eb0e50c12208122e2a75d41f4b5f18dc1679bb1cd33fdabc5e667a0`、全库 r08 SHA `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609` 仍按冻结值；本轮不写它们。
- Primary 首轮验收发现子报告判定/置信度/用途词不合 `verifying-information-sources` 契约，已由 Primary **定点修复同三文件**，未让子Agent等价重试、未改事实主张或外部读取范围。最终报告字节指纹见下表。

| 子报告及唯一写面 | Primary 验收后真 SHA-256 | 实际读取/失败边界 |
| --- | --- | --- |
| [`HEALTH_R07_NEXT18_A_SOURCE_CLAIM_AUDIT__20260926.md`](HEALTH_R07_NEXT18_A_SOURCE_CLAIM_AUDIT__20260926.md) | `1c817c87238df56c346ce1bfd5189c1f0a173eae496f498252a7d209ac975929` | 六医学/投资项。实读 FDA 产品登记/审评、IBM 原发 PDF、监管部门刊载 NMPA 公告；卫健委 412/PDF 超时、湖南政策超时。单一产品获批不能证明行业爆发、普遍疗效或荐股回报。 |
| [`HEALTH_R07_NEXT18_B_SOURCE_CLAIM_AUDIT__20260926.md`](HEALTH_R07_NEXT18_B_SOURCE_CLAIM_AUDIT__20260926.md) | `93de12704a02e0bdc7969a14f72839e14140900e01d3e9c4b017a1f095466719` | 六养老政策/养老金项。实读国务院历史页、官方老龄报告、财政部决算、新疆卫健委正式刊载；CAFF50 月刊同版/原证券模型多处未读。2023“创建1000”是目标，官方后续命名999；研究测算“-4504亿”不是财政官方账面赤字。 |
| [`HEALTH_R07_NEXT18_C_SOURCE_CLAIM_AUDIT__20260926.md`](HEALTH_R07_NEXT18_C_SOURCE_CLAIM_AUDIT__20260926.md) | `104aac468529355b5fe9ff2fb0a4865ef93b64d9977fd4d4c32ca1726baa966f` | 六老龄/营养调查项。实读平安发布页、富达2020 PDF/发布页、FDA问答；卫健委页打不开、益普索/出版社/券商同版缺口明确。公开可读网页不改变六正式卡 `access_tier=internal`。 |

## 18 项窄结论与台账回填门

本表“外部主张证据”是有实际正文且与该 ID 代表主张的至少一个拆分子命题直接相关；`true` 不表示原句全支持。未达到该门的 ID 即使已审也保留 `null`，并列为“已审但证据不足”，不得称为从未看过。版次栏仅在同题一方原发报告的身份/版次被实际读取并与现存转写窄主张比对时为 `true`；不代表旧 PDF 同字节。权利栏 `true` 仅表示限制/不确定性已逐项审视，不是许可。每项的报告行、原文位置、URL/读取范围与未核项见唯一子报告。

| 序 | ID 后缀 | 原命题的有界判断 / 整卡用途 | 外部主张证据 | 一方报告版次 | 权利风险 |
| --- | --- | --- | --- | --- | --- |
| 01 | `636CF4D68D40` | “爆发前夜”是旧预测；一款批准不证行业/荐股；hold | null | null | true |
| 02 | `7093EDAB6A81` | 162种降价口径无可读原表，评级是旧意见；hold | null | null | true |
| 03 | `7838892601C4` | FDA 器械个例不证广义分类/儿童疗效/市场；hold | null | null | true |
| 04 | `799CF7912004` | 一款 CAR-T 获批不证普遍疗效/市场/荐股；hold | null | null | true |
| 05 | `CB82FA6E8071` | 2020 诊断方案原文未读，营收属预测；hold | null | null | true |
| 06 | `C62A22645357` | IBM 2016 受访者看法可窄引，临床同效降本未证；hold | true | true | true |
| 07 | `65BC52E9022A` | 艾瑞 2021 居家养老趋势是预测，原发同版未读；hold | null | null | true |
| 08 | `8ABE33670872` | 2022 个人养老金方向属历史政策，非2026全套细则；hold | true | null | true |
| 09 | `B0208DF235FF` | 2023 创建1000是目标，命名999不等于目标已成；hold | true | null | true |
| 10 | `DD420F03264E` | 扣财政补贴研究测算与官方账面正结余须分开；hold | true | null | true |
| 11 | `DEB5806BA8AD` | 入市“解决缺口/利好”因果和收益未证；hold | null | null | true |
| 12 | `CFD271787FB6` | 2012 基药目录存在；后续配套政策预测未证；hold | null | null | true |
| 13 | `A4A504F12148` | 平安转述9073，官方原句/调查口径仍缺；hold | true | null | true |
| 14 | `A55565315C6C` | 消费者免疫力态度非饮料临床效果，原调查未读；hold | null | null | true |
| 15 | `AB9E48B828E9` | 4000亿是假设性旧规模，不是实绩；hold | null | null | true |
| 16 | `D639DB33C8F6` | 老龄化不直接证明社区有效付费需求；hold | null | null | true |
| 17 | `6F5DD5F8A1AE` | FDA支持不同监管框架；五年翻倍/因果和跨国类比未证；hold | true | null | true |
| 18 | `9D0165B6C4C3` | 富达2020在线受访者51%自报储蓄，非全国现况；hold | true | true | true |

新增有界外部主张证据 `7`，原发报告版次身份 `2`，权利风险审视 `18`；历史 PDF 字节同一、整文当前适用、Owner 接受与对外许可均 `0`。r08 健康台账应只增量改这 18 条，余 541 条深度相等；全库 658 sweep 不回写。对仍为 `null` 的本 18 ID，必须有精确审计排重标记和报告行定位，不能写“尚未审过”。

## 残余门与下一安全动作

医学/政策/金融高风险旧预测仍须以适用时点一方资料和专业复核约束；原发行方同版、具体表图/分母、版权/传播许可多数未闭合。下一步是按子报告逐 ID 的最小缺口取得可读原发/官方正文或保持 hold，之后由 PAISHU 决定正式修订、权限和下游使用。本阶段不改正式 KB/SOURCE/四索引/status/access、数据库、向量、Provider、Portable、Live、Current，也不让已通过的格式/G10 取代这些门。

<!-- PAISHU_META created_at=2026-09-26T18:55:48+08:00 updated_at=2026-09-26T18:55:48+08:00 last_verified_at=2026-09-26T18:55:48+08:00 authority_scope=project source_hash=sha256:d789d1fa2aa273ebd34faddaa1c202c4d2791f475454fe71025baf13d0a03b55 freshness_status=blocked-review supersedes=none superseded_by=none -->
