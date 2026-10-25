# 健康高风险 Next12：三组逐 ID 审计的 CIO 集成验收

- 验收时点：2026-09-26T15:03:04+08:00（Asia/Shanghai）。operational Primary：CIO；知识库唯一 Owner：PAISHU；`mutation_authority=false`。
- 冻结边界：[协调简报](HEALTH_NEXT18_COORDINATION_BRIEF__20260926.md)真 SHA-256 `2501d8fd492fe60a5286c7287dcd883cf575e568276f2591e589c44ad2c378d3`；仅其 12 个完整 `review/internal` ID，三组 4/4/4 互斥。本验收没有权限使正式知识成为 active、改变访问级别或再发布。
- 当前前态：r08 JSON 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；全局 `catalog.json` 真 SHA-256 `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f`；知识根 marker 真 SHA-256 `fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413`；本资产 SOURCE_INDEX 真 SHA-256 `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052`。四值与冻结/既有台账前态相符。

## 子报告与独立验收

| 组 | 唯一写入报告及真 SHA-256 | 目标和本地字节复算 | Primary 接受结果 |
| --- | --- | --- | --- |
| A | [A 组第一方审计](HEALTH_NEXT12_A_FIRST_PARTY_AUDIT__20260926.md) `a12468a0ee76885e3747894ebd00d6a499de2444d2e51dd1765cdfe5b94718ef` | 4 个完整 ID，4/4 当前正式 MD、5/5 登记 SOURCE 真 SHA 对冻结简报、r08、两级 SOURCE_INDEX 一致。 | 接受限定主张审计；一方医保原页、NLM 原研究摘要、WCRF 发布方 PDF、商务部跨境通知分别支持其窄判定。 |
| B | [B 组第一方审计](HEALTH_NEXT12_B_FIRST_PARTY_AUDIT__20260926.md) `41709ed656168e0b4ce6eb4e1beb911b250f213364cf85fe4098ae6260368a6d` | 4 个完整 ID，4/4 MD、4/4 登记 SOURCE 真 SHA 一致。 | 接受历史观点与现行规则分离；总局食品规则、司法部第 818 号条例和药监解读仅约束其各自范围，不支撑万亿规模或疗效/荐股。 |
| C | [C 组第一方审计](HEALTH_NEXT12_C_FIRST_PARTY_AUDIT__20260926.md) `0f6a274dc0f0af3d1bad25774c895e8ac318e8339f79b0c6b58d5f5efb1fbfcf` | 4 个完整 ID，4/4 MD、4/4 登记 SOURCE 真 SHA 一致。 | 接受历史模型、统计时点与地域界限；湖北卫健委发布会、协会/人社部资料、IMF 版、医保局白名单原页各有明确证据能力与缺口。 |

Primary 逐项核了三个报告的完整 ID、正式 MD/SOURCE 真 SHA、主张定位、外部来源实际读取范围、判定与 `use_policy`、权利和未核范围；三份报告不交叉认领 ID，也未改正式资产。独立抽查国家医保局 2020 年互联网复诊原页、NLM MEDLINE 的 Heilbronn 摘要、司法部第 818 号条例和国家医保局 2026 药店白名单原页，均支持报告的**限定**结论。抽查不是对 12 篇全文和所有外链的重新逐字审计；未读/访问失败的材料维持 hold。

## 每个完整 ID 的采纳边界

| 完整 ID | 接受的窄结论 | 当前使用限制和未核阻断 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-A49E639618BC` | 2020 疫情期政策允许符合资格、定点、协议及地区条件的常见病/慢病互联网复诊纳入医保：`supported/qualified`。 | “2026 任何互联网医院均可报销”属 `misleading/exclude`；具体地区、项目和服务协议未核。 |
| `KB-71-HEALTH-REPORT-8CBF9789DEBC` | MEDLINE 摘要核到研究人数/时期，但低 GI 对 HbA1c 的组间差异未显著。 | 旧转写“低 GI 相对高 GI 改善”比较疗效 `misleading/exclude`；Miller 元分析数值与讲义页图未核，`hold`，不得作医疗建议。 |
| `KB-71-HEALTH-REPORT-7CA415CC1CD4` | 2018 WCRF/AICR 报告序言确有群体风险下降观点：`supported/qualified`。 | 一方新登记 PDF 与官网现流同字节，**不等于已删除旧 PDF 同字节**；个人保证式癌症风险表述 `exclude`，版权及适用人群待核。 |
| `KB-71-HEALTH-REPORT-83D024A7FA19` | 跨境零售进口仅在清单/个人自用等条件下有部分首次进口手续豁免。 | 研报“跨境可绕过保健食品监管/宣传” `misleading/exclude`；具体商品、宣传与平台规则须逐案合规核。 |
| `KB-71-HEALTH-REPORT-9567B4E1CF59` | “万亿赛道”可归因于 2023 转写所载市场判断：`qualified`。 | 2026 实际万亿规模、平台当前入驻或营销豁免没有数据支持，`insufficient/hold`。 |
| `KB-71-HEALTH-REPORT-3002EE0094DE` | 2017 证券周报把相关审批文本称为“征求意见稿”；只可按旧周报归因。 | 征求稿不等于现行正式规则，更不证明疗效或荐股收益；无条件现行化 `exclude`，原发征求稿未读。 |
| `KB-71-HEALTH-REPORT-51805B87200B` | “2018 年 1447 亿元”明确是旧证券报告的预测：`qualified`。 | 不得当 2018 实绩；国药监管机关被误列为证券报告 publisher，身份冲突待修；CAR-T 许可、疗效与投资前景均未全核。 |
| `KB-71-HEALTH-REPORT-CA6CB1871FFF` | 2016 “监管可能收紧”是证券分析师当时的预测：`qualified`。 | 不得作 2026 监管框架、临床疗效或荐股结果；跨监管路径泛化 `exclude`。 |
| `KB-71-HEALTH-REPORT-190CF04603B9` | “缺口约 4000 台”是 2020 券商模型估算，算式 5318−1296≈4022：`partial/qualified` 历史归因。 | 湖北一方资料只支持当时紧缺，不证官方实测缺口；2026 供需/临床配置外推 `exclude`。 |
| `KB-71-HEALTH-REPORT-8CB313BB9B63` | 协会官网 PDF 与人社部近时点材料支持 2024 个人养老金**参加人数**超过 7000 万：`supported/qualified`。 | 不能替换成缴费/投资人数或 2026 最新数；官网 29/35 页版次及旧 PDF 差异未核。 |
| `KB-71-HEALTH-REPORT-9615906D404C` | IMF 原发 16 页报告支持安道尔 65+ 占比 2010 年约 11%、2024 年约 15%：`supported/qualified`。 | 不能外推中国养老金财政；25 页同题版不是旧 16 页 PDF 同字节复原。 |
| `KB-71-HEALTH-REPORT-B9B5BCEF99C8` | 2018 “医保刷保健品地区约 10%”仅为券商转述，缺样本/分母：`insufficient/hold`。 | 2026 国家医保局白名单禁止保健品纳入；旧评论不得作现行合规依据。旧元数据误把财政部列证券报告作者，需单独修订。 |

上述 `qualified` 只允许带机构、历史时点、地域、定义与限定条件引用窄事实；高风险医学、医保合规、金融投资仍需专业复核，不授予 `usable`。所有旧正式知识均保持 `review/pending_review/internal`、`last_verified_at=null`。12 篇不是全文事实、图表、版权或现时适用性验收。

## 权利、原件与残余任务

- 12 个当前 ID 共关联 13 条已登记 SOURCE；11 个 ID 的 SOURCE 只是历史 PDF 删除后保留的转写。WCRF 项另有新登记出版者 PDF；只确认其当前官网流字节，不回填旧原件。证券研报、讲义、平台行业报告与出版者 PDF 的可阅读性均不等于转载、商业复制或 Provider/向量处理许可。
- 无个人病历或原始问卷等本轮可见个体敏感信息；但医保待遇、糖尿病/癌症/细胞治疗、养老金与投资、保健食品合规均为高影响信息。元数据中两处错误出版主体（`51805B87200B`、`B9B5BCEF99C8`）只登记为待修 Finding，不在本轮修改。
- 安全后继不是普遍追寻已删除 PDF：先据现存转写、已读一方政策/研究和明确时点核主张；仅遇图表/数字/OCR/版本或版权争议时有界寻原件/同版。若拟更新正式 KB、SOURCE、四索引或状态，另由 Root 冻结精确事务、前态、Owner 决定和必要授权；本批不写这些目标。

本报告验收的是三份有界审计证据及其 12 ID 互斥覆盖，不是全库 `review` 闭环。未修改正式 KB、已登记 SOURCE、四索引、全局目录、r08、根 marker、数据库、向量、Provider、Portable、Live 或 Current。

## 写后只读验证

- Markdown-first：`ok=true`、80 资产、853 SOURCE、782 正式 MD、320 索引、`errors=[]`；既有风险计数 `review_third_party_inserts=74`、`review_source_access_mismatches=1` 未被结构检查抹除。
- 知识 Skill 闭环：`ok=true`、`errors=[]`，只证明规则与三 Skill 链结构一致。
- 在线 G10：`audit_mode=read_only`、`ok=true`、0 Finding、0 mutation，活动来源/数据库 80/80，`changed_documents=missing_documents=enabled_extras=0`。上述校验不授予 review 知识事实、权利或向量发布许可。

<!-- PAISHU_META created_at=2026-09-26T15:03:04+08:00 updated_at=2026-09-26T15:04:33+08:00 last_verified_at=2026-09-26T15:04:33+08:00 authority_scope=project-governance-evidence source_hash=sha256:2501d8fd492fe60a5286c7287dcd883cf575e568276f2591e589c44ad2c378d3 freshness_status=current supersedes=none superseded_by=none -->
