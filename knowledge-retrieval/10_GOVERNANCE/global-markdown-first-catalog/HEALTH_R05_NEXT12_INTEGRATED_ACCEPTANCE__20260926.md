# HEALTH r05 下一批 12 ID 有界来源—主张集成验收

- Primary 验收时点：2026-09-26T16:55:51+08:00；唯一 operational Primary：CIO；`mutation_authority=false`。沿用现有全库治理 lineage；仅新增治理证据，不改变正式知识、登记 SOURCE、四索引、`review/internal`、Owner 接受、权限或任何检索／发布状态。
- 冻结简报 `HEALTH_R05_NEXT_BATCH_SELECTION__20260926.md` 实算 SHA-256 `268113360f8f129a903f3490c19e6e1be80819495ceb14f9fc98364e9117d377`。绑定前态 r05 JSON `8263be81ea129e0fe3ba41ee7a09e0f6b5aebe32e5a235b762a7dbfc20e73bf8`、r08 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`、总控 `bfd984556a49291c8c19086c7e1d99cb0a9567e5f5e6507e1f2e2406d11e9da0`，验收时均仍匹配。
- A 子报告 `HEALTH_R05_NEXT12_A_SOURCE_CLAIM_AUDIT__20260926.md` 实算 SHA-256 `33786664489de1d0eb9eada5281fb0a2b146e80f06cdaaf32eadb36223d99808`；B 子报告 `HEALTH_R05_NEXT12_B_SOURCE_CLAIM_AUDIT__20260926.md` 实算 SHA-256 `c8b2218fd76008b5f00aa64ff2dc3799aea135f4ed40d75cfa8809363ad4126a`；C 子报告 `HEALTH_R05_NEXT12_C_SOURCE_CLAIM_AUDIT__20260926.md` 实算 SHA-256 `d57d7899c06129677613f7dbcb4666adcf94e75ab9f70b467767e3ac3e8302ed`。三组 4/4/4 互斥；12/12 正式 MD 与 12/12 已登记 SOURCE 当前真 SHA 与冻结简报一致。逐项完整路径、实际读到的一方 URL/页行、版本、权利和未核范围见子报告。
- 首轮 Primary 验收发现 B 组口头回报的 SHA 缺少前缀 `c8`，而报告磁盘字节为上列 `c8b2218f...`。我直接重算并修复集成引用与后续 r06 输入，不以错误口头值通过；B 报告正文未需改动。没有把子 Agent 结论直接视作正式资产验收。

## 逐 ID 接受边界

| 组／完整 ID | 有界主张处置 | 仍未核、权利和下一安全动作 | 子报告定位 |
| --- | --- | --- | --- |
| A01 `KB-71-HEALTH-REPORT-2EA0B634F501` | 医院存档 PDF 可读到 2018–2020 母婴计划及目标，原国家卫健委页访问失败，`partial/medium/qualified` 仅历史计划目标；目标不是已达结果。 | 2020 实绩、2026 有效方案和投资受益未核；国联证券版权/客户限制，临床及荐股用途 hold。 | A 第 01 节，E1–E2 |
| A02 `KB-71-HEALTH-REPORT-152729EB46AE` | 农业农村部原发支持“先打后补”有条件实施，`partial/medium/qualified`；政策存在不推出市场规模。 | 2020 口蹄疫市场苗 72.15 亿元与约 51 亿元为券商预测，缺同口径销售底表，`insufficient/not_assessed/hold`；疫苗效力与投资未证。 | A 第 02 节，E3 |
| A03 `KB-71-HEALTH-REPORT-95D639EEE62F` | 发改委 2015 文件支持**绝大部分**药品政府定价取消的历史窄事实，`supported/high/qualified`；2022 网售药规章是后续版次。 | 全部药价放开或处方药无条件网售的写法 `misleading/exclude`；2015 个股收益因果、当前具体品类合规与研报版权未核。 | A 第 03 节，E4–E5 |
| A04 `KB-71-HEALTH-REPORT-85B2ECAF9975` | 2017 医院体检人次公立 83%／民营 17% 仅见券商转写，卫健委体检年鉴原表本轮不可读，`insufficient/not_assessed/hold`。 | 不得用医院**诊疗**人次 85.8%／14.2% 替代体检口径；需按医院公私分子／分母重算，太平洋证券图表版权未许可。 | A 第 04 节，E6 |
| B05 `KB-71-HEALTH-REPORT-53462841F2ED` | 益普索转写可见对 2,000 名经筛选妈妈的问卷态度，约 93%“孩子不好好吃饭”原发同版未读，精确值 `insufficient/not_assessed/hold`。 | 全国妈妈比例、儿童营养患病率、补充剂有效性均不可外推；益普索明确专有/禁复制，需合法同版与方法附录。 | B 第 05 节 |
| B06 `KB-71-HEALTH-REPORT-BBF49AB39853` | 2025 社媒“口服抗衰”声量增长缺魔镜原始平台数据，`insufficient/not_assessed/hold`；总局政策不能代产品试验。 | 热度或购买推为疗效/安全 `misleading/exclude`；NPA/FDA 事件因果仅旧报告推测，出版社/平台权利未核。 | B 第 06 节 |
| B07 `KB-71-HEALTH-REPORT-F5B70452FC8B` | 博观署名 47 页镜像 PDF 实读：2023 模型 3506 亿、2024E 3950 亿、2025E 4394 亿；只可作“报告预测”的历史归因 `partial/medium/qualified`，镜像非原发同字节。 | 2025 已实现规模、Euromonitor 底表、67.4 亿美元进口分类及海关口径均 `hold`；博观和商业数据版权未许可。 | B 第 07 节 |
| B08 `KB-71-HEALTH-REPORT-D478AD002ADC` | 四川省市监局/消委会原发正文支持三地线上自选样本 18,789 中 13,852／73.72% 偏好居家上门，`supported/high/qualified`。 | 全国老人服务覆盖或当前使用率外推 `misleading/exclude`；附件原页、加权、问卷隐私和再用许可未核。 | B 第 08 节 |
| C09 `KB-71-HEALTH-REPORT-F13A36E2E6D6` | 国家统计局 2023 年末 65 岁及以上 21,676 万／15.4%，`supported/high/qualified`，不作 2026 现值。 | “14%统一国际标准”权威定义未核，`hold`；复旦报告其他样本与版权未核。 | C 第 09 节 |
| C10 `KB-71-HEALTH-REPORT-AEB0755C51D8` | 基金业协会托管的 CAFF50 原报告 PDF 实读方法页与数值页：有效样本 10,269 中 89.92% 自报参保，`supported/high/qualified` 仅样本内。 | 非全国农村行政参保率；问卷级权重/非应答、原本地旧 PDF 字节和外发许可未核。在线版原发内容身份已读，不等于旧同字节。 | C 第 10 节 |
| C11 `KB-71-HEALTH-REPORT-DEF276EB2734` | 4.94% 不愿参与个人养老金仅见转写；CAFF50 原 PDF 被验证码挡住，`insufficient/not_assessed/hold`。 | 另一题仲裁/诉讼亦为 4.94%，绝不能混分母；不是实际开户或缴费率，需发行方图51与问卷原件。 | C 第 11 节 |
| C12 `KB-71-HEALTH-REPORT-D27AE443BBBD` | NCREIF 2019Q1 seniors-housing 十年 11.7%及 6.9/5.0 组件底表未读，`insufficient/not_assessed/hold`；相邻季度/十年数据不可代。 | 6.9+5.0 与 11.7 算术不齐，需指数算法和原图；写成美国 REIT 或中国保险社区保收益 `misleading/exclude`。NCREIF 禁再分发，旧卡责任署名待核。 | C 第 12 节 |

## r06 字段接收规则

- 仅 A01、A03、B07、B08、C09、C10 的 `representative_claim_checked` 可设 true，分别只表示实际外部材料参与了**有界**代表主张核查：医院存档政策文本、发改委/市监总局原发、博观署名可读镜像、四川消委会原发、国家统计局原表、CAFF50 报告一方托管 PDF。B07 的 true 只证明报告预测文本身份，不证明市场实绩；A01 的 true 不代表国家卫健委原发布页已读。其余六项即使已经审过，目标精确数字/原表仍 null，并纳入排重。
- `first_party_version_checked` 只对 C10 可由 null 升 true：协会网站实际托管并读到 CAFF50 同题报告完整 PDF 的版次/方法/数值页；此为在线一方托管版身份核查，**不**代表已删除的旧本地 PDF 字节匹配。其它 11 项不因官方统计、后续政策、第三方镜像或发行方目录而升同版。
- 十二项均可设 `rights_checked=true`，只表示各报告讨论过版权/再用限制，`rights_clearance=null`；`original_byte_match` 沿用前版；整文 `current_applicability_checked` 与 `owner_accepted` 仍 null。r06 仅改 12 ID、另 547 深度相等，旧 r05 原字节保留。正式状态/权限/向量/服务须另立授权事务，不能由本集成报告直接推进。

<!-- PAISHU_META created_at=2026-09-26T16:55:51+08:00 updated_at=2026-09-26T16:55:51+08:00 last_verified_at=2026-09-26T16:55:51+08:00 authority_scope=project-governance-evidence source_hash=sha256:8263be81ea129e0fe3ba41ee7a09e0f6b5aebe32e5a235b762a7dbfc20e73bf8 freshness_status=current supersedes=none superseded_by=none -->
