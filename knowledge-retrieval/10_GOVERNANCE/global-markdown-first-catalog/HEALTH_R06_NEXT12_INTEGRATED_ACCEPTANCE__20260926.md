# HEALTH r06 下一批 12 ID 有界来源—主张集成验收

- Primary 验收时点：2026-09-26T17:15:35+08:00；唯一 operational Primary：CIO；`mutation_authority=false`。沿用既有全库治理 lineage；只新增治理证据，正式 KB、登记 SOURCE、四索引、`review/internal`、Owner 接受、权限、向量与服务均未改动。
- 冻结简报 `HEALTH_R06_NEXT_BATCH_SELECTION__20260926.md` 真 SHA-256 `8d6e61becccd4af6bba54db15be74ad6664bb8a779b677b4df47805c733676f8`。绑定前态 r06 JSON `ca77286ddad37ef80d89c2f851b3a40f00125ebb498e024e01643270f16ff4e3`、r08 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`、总控 `386b281318106cc01258e0aef7ab8235a88e788d21c8707620d6056da575378b`，验收时均匹配。
- A 子报告 `HEALTH_R06_NEXT12_A_SOURCE_CLAIM_AUDIT__20260926.md` 真 SHA-256 `9e9ace8ca0ccc2c849bb061555248f4accaece4c1e1850e124cb5506f457fdad`；B 子报告 `HEALTH_R06_NEXT12_B_SOURCE_CLAIM_AUDIT__20260926.md` 真 SHA-256 `838214dbead6f4f59e7ef0de9b4ccfa07e5a7f818c07fc6c9c568da6dd5f5bff`；C 子报告 `HEALTH_R06_NEXT12_C_SOURCE_CLAIM_AUDIT__20260926.md` 真 SHA-256 `d520dfefe36e034a4ea9c6aa9c5479704ca5bfa94e9fd4a55c6e8b37410432ed`。三组 4/4/4 互斥，12/12 当前正式 MD 和 12/12 登记 SOURCE 的 SHA 均与冻结清单一致。每 ID 完整路径、URL、实际页行、版次、权利及未核范围见子报告；搜索摘要没有充已读原文。

## 逐 ID 接受边界

| 组／完整 ID | 有界证据与安全使用 | 未核范围、风险与处置 | 子报告定位 |
| --- | --- | --- | --- |
| A01 `KB-71-HEALTH-REPORT-9BC8F2D6D770` | 发改委 2017 一方政策支持公立医院取消药品加成的历史窄事实，`partial/medium/qualified`。 | 同一政策降低检验价格，不能直接推 IVD 销量/利润受益；该确定性因果 `misleading/exclude`，各地后续价格和券商版权未核。 | A 第 01 节、E1 |
| A02 `KB-71-HEALTH-REPORT-D94C8BB92FA8` | 2015 YTD 动物保健/农林牧渔/沪深 300 涨幅只见 OCR 转写。 | 报告截止交易日、成分版次与一方同窗价格序列未得，精确 80.7%／26.19%／132% `insufficient/not_assessed/hold`；第三方水印非授权。 | A 第 02 节 |
| A03 `KB-71-HEALTH-REPORT-85E682816E7E` | 西王食品公司 2018-049 公告支持 2018H1 归母净利预告 2.0–2.1 亿及增幅区间；后续半年报披露约 2.0454 亿/35.13%，两者分别 `supported/high/qualified`。 | 半年报明确未经审计，不能称审定实绩；增长原因、保健/心血管功效和券商投资意见未核。 | A 第 03 节、E2–E3 |
| A04 `KB-71-HEALTH-REPORT-08BDA99F78EA` | 卫健委 2020 年第 9 号公告（2021 发布）支持**发酵法**透明质酸钠按限定品类、剂量和人群作新食品原料，`supported/medium/qualified`。 | “华熙生物为申报人”、表格视觉限量、任何口服美容/抗衰疗效或公司成长均未由公告证明；旧券商版权限制。 | A 第 04 节、E4–E5 |
| B05 `KB-71-HEALTH-REPORT-A4CA57CE8EF0` | ICI 2019 原发事实书支持 2018 **全部共同基金净资产**股票/债券/货币/混合 52/23/17/8，`supported/high/qualified`。 | DC/IRA 所持基金另为 56/15/5/24；把前组当养老金配置 `misleading/exclude`，非当前投资建议。 | B 第 05 节、E05.1–2 |
| B06 `KB-71-HEALTH-REPORT-F0EB337DA815` | 旧报告“未婚约 1.31 亿”由抽样外推且文本男性/女性数加总不齐。 | 统计年鉴原图超时未读，原值 `insufficient/not_assessed/hold`；线上职场样本“单身”不可当城市全人口率，相关住房因果未证。 | B 第 06 节、E06.1–2 |
| B07 `KB-71-HEALTH-REPORT-AFBEAE1117F4` | 国家统计局 2018 年末 65+ 16,658 万／约 11.94%，`supported/high/qualified`。 | 2050 4.87 亿／34.9%为旧 **60+** 预测，不能接在 65+ 分母后作同龄序列或既定未来；原模型和版权未核。 | B 第 07 节、E07.1–3 |
| B08 `KB-71-HEALTH-REPORT-E20D804D4556` | 麦肯锡相关英文原发版实读，确曾以其窄篮子写 4.4/1.6 万亿与约 7/3，`supported/high/qualified` 仅历史作者表述。 | 人社部 2017 全基本养老基金 5.0202 万亿、城镇职工子项 4.3885 万亿，4.4 不等于全第一柱；第二柱职业年金原表及旧中文同版未核，当前结构 hold。 | B 第 08 节、E08.1–2 |
| C09 `KB-71-HEALTH-REPORT-DCF9E1F05B4C` | 前瞻产业研究院自发页确认其“初步测算 2018 接近 2900 亿”陈述，`supported/medium/qualified` 只限预测归属。 | 不是 2018 实绩或 2026 现值；预测模型、销售分类和旧图表视觉/许可未核。 | C 第 09 节 |
| C10 `KB-71-HEALTH-REPORT-DEA062B80F05` | 飞瓜原发 41 页 PDF 明写只选有销量商品／动销样本，**非平台全量**，方法事实 `supported/high/qualified`。 | 将样本同比当全抖音滋补保健 GMV、用户需求或疗效 `misleading/exclude`；旧本地 PDF 字节、抽样覆盖及重发权未核。 | C 第 10 节 |
| C11 `KB-71-HEALTH-REPORT-EF34AD2FBB82` | 蝉妈妈转写称 2023 初抖音放宽品牌入驻。 | 当年前后平台规则原版/生效日未读，历史结论 `insufficient/not_assessed/hold`；现行抖店仍有食品证照和定向准入，不能说 2026 无条件可入驻。 | C 第 11 节 |
| C12 `KB-71-HEALTH-REPORT-38D92E371CE2` | Tastewise 2019 原发 PDF 将 23%限定为美国菜单/社媒观察中讨论 wellness 功能的**人数**变化，`supported/medium/qualified`。 | 不是菜单量、销售额、临床功效或 2026 增长；原社媒去重算法、旧字节与再用许可未核。 | C 第 12 节 |

## r07 字段接收规则

- 仅 A01、A03、A04、B05、B07、B08、C09、C10、C12 的 `representative_claim_checked` 可设 true，表示实际外部证据参与了**有界**主张核查，非原句整篇支持。A02、B06、C11 的目标精确数字/原规则仍 null，但均计入本批已审排重。
- `first_party_version_checked` 仅 C10 和 C12 可升 true：飞瓜、Tastewise 原发同题 PDF 的版次及目标页已实读，仍不能证明与已删除本地旧 PDF 同字节。ICI 一方数据、发改委/卫健委政策、公司公告、麦肯锡相关英文版不是本地第三方/中文旧报告同字节；其它 10 项同版字段保持 null。`original_byte_match` 不变。
- 12 项均可设 `rights_checked=true`，只表明权利风险已审，`rights_clearance=null`；整文 `current_applicability_checked` 与 `owner_accepted` 仍 null。r07 仅改本 12 ID，其余 547 条深度相等，r06 原字节保留。正式状态/权限/向量/服务须另立授权，不能由本报告直接推进。

<!-- PAISHU_META created_at=2026-09-26T17:15:35+08:00 updated_at=2026-09-26T17:15:35+08:00 last_verified_at=2026-09-26T17:15:35+08:00 authority_scope=project-governance-evidence source_hash=sha256:ca77286ddad37ef80d89c2f851b3a40f00125ebb498e024e01643270f16ff4e3 freshness_status=current supersedes=none superseded_by=none -->
