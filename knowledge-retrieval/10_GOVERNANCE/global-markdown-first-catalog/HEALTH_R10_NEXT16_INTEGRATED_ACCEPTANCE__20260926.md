# 健康 r10 Next16：CIO 有界审计集成验收（2026-09-26）

仅验收 16 个 `review/internal` ID 的代表主张、来源身份/时点与权利风险，`mutation_authority=false`。冻结选择 [`HEALTH_R10_NEXT16_SELECTION__20260926.md`](HEALTH_R10_NEXT16_SELECTION__20260926.md) 真 SHA-256 `fdccab49c065e55f5a633ca5690b7195510c270467aae26985535f8a1dae2ff2`；前态 r10 JSON SHA-256 `f02c9825da23ea47d1abd6f60dbf9b133c7c8e261b3b5e9dd816201098bada78`；全库 r08 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。A/B/C 为 5/6/5 个完整 ID、零交集；三组报告经 Primary 全文首验、逐个判定合法值及来源范围检查，且实算真 SHA：

| 子报告 | SHA-256 | 目标 |
| --- | --- | ---: |
| [`A`](HEALTH_R10_NEXT16_A_SOURCE_CLAIM_AUDIT__20260926.md) | `5dfccaccf866681daf9864c936eb9b3aef2ff65f5659fbc9faade7301ba4942d` | 5 |
| [`B`](HEALTH_R10_NEXT16_B_SOURCE_CLAIM_AUDIT__20260926.md) | `8fc1bf7147879dfe7a30bf411ce1a679e1fcc36e03fcb51f66d9b3484073a139` | 6 |
| [`C`](HEALTH_R10_NEXT16_C_SOURCE_CLAIM_AUDIT__20260926.md) | `9e7ddf82b16cc1deb861293b8ea63b718f78a96f4239c762059fc4ab3eb1b48b` | 5 |

三报告列逐 ID 当前 MD/登记 SOURCE SHA、主张页行、实际可读一方正文或访问失败、历史时点、版权/敏感边界与未核范围。16 正式 MD + 16 登记 SOURCE 与冻结表 32/32 相符。公开网页可读不改变正式 `access_tier=internal`；SOURCE Markdown 转写与原 PDF/DOCX 同字节未证明。历史 PDF 缺失没有被当作通用停止门，图表文本层/OCR 未见原图者不得升格为已核数字。全部高影响主张均无 `usable`，整卡保持 `review/hold`。

## 逐 ID 接受范围

表内短 ID 均加前缀 `KB-71-HEALTH-REPORT-`。`claim_evidence=true` 仅表明原代表主张的某个拆分子命题有实际读取的外部正文直接测试，可能是支持、限定或排除原句；其余即使已审也保持 `null`，不得说成从未看过。16 项历史一方同版报告身份均未证明，`first_party_version_checked` 本批均保持 `null`。

| 序/报告行 | ID 后缀 | 判定与用途边界 | `claim_evidence` | 最小未闭门 |
| --- | --- | --- | --- | --- |
| A01 L7–12 | `073BC7E2B200` | 后发人口抽样只证 2025 老龄结构；2021 报告的养老商业因果 `hold`，当已兑现收益 `exclude`。 | true | 报告原版、分行业支出/回报底表。 |
| A02 L14–19 | `10DA5FD368D6` | CMS 2020 星级发布日期/奖金制度窄 `qualified`；UBS 公司/消费者比率 `hold`。 | true | UBS 原版/抽样及 CMS 合同表。 |
| A03 L21–26 | `141E0EA82D50` | IBM 原发文字层有受访者意见归因，图像未见故侧栏精确图数及医疗效果 `hold`。 | true | 可视页、样本/问卷、具体干预对照。 |
| A04 L28–33 | `268190A94B58` | AgeClub 自有页证发布身份；护理员逾千万缺口及日本补贴仍 `hold`，官方共同发布归因 `exclude`。 | null | 人力缺口模型与日本主管部门原文。 |
| A05 L35–40 | `3AD0DC416B10` | 单篇 60 人研究摘要仅窄历史结果 `qualified`；泛化外骨骼疗效 `hold`。 | true | 指定产品/病种研究全文、监管适应证。 |
| B06 L5–9 | `0C58B0738FF9` | 法定保健食品窄定义 `qualified`；与泛“保健品”混成统一法定类目 `exclude`。 | true | 各产品注册资格、原研究市场口径。 |
| B07 L11–15 | `1E2CE583D6AC` | CBNData 原站证发布，关键图/平台分母未读，增长与“焦虑导致购买” `hold`。 | null | 合法取得原图、方法页与因果证据。 |
| B08 L17–21 | `C5EBCE44D24C` | TMO 原站窄证六国两平台 2023-06 估算，限 `partial/qualified`；不是东南亚全市场后台实销。 | true | 同版 PDF、SKU 去重/估算方法及许可。 |
| B09 L23–26 | `F1A60040E897` | “抖音为天猫 1.5 倍、增长超50%”的图像/分母/原发布身份未定，`hold`。 | null | 清晰原图、平台同口径/同比基期。 |
| B10 L28–32 | `FE2CF8303C01` | 艾瑞 N=1829 城市宠物主转写的样本边界不能外推全国；具体超八成及膏剂效果 `hold`。 | null | 艾瑞原问卷、分母、兽医效果证据。 |
| B11 L34–38 | `FB564BB8307A` | 原研究窄证15省18–35岁B2摄入不足风险；“87%全国成年人临床缺乏” `exclude`，2323亿市场数 `hold`。 | true | 学术全文/采样、博观市场原表。 |
| C12 L7–11 | `356F2C3279C5` | 康复千亿规模、医院净利10–15%为旧预测，原底表未读 `hold`。 | null | 券商原版、卫健统计和可比财务。 |
| C13 L13–17 | `F7E5A3826A99` | Blackmores FY2016 A$717.211m/中国消费者影响销售>A$250m 仅历史 `partial/qualified`，不等于境内营收。 | true | 华泰同版、公司估算方法及许可。 |
| C14 L19–23 | `A65F0618404B` | 工信部 2017–2020 技术提升效率是政策目标，不证152家企业实际成效，`hold`。 | null | 参照系原库/方法及成效/存续。 |
| C15 L25–29 | `C66862EA3405` | 28→85.1亿的 CAGR 算术近似相容，头豹一方原表未读，市场底数 `hold`。 | null | 品类、零售层级、头豹原表。 |
| C16 L31–35 | `F2632EC42B7D` | 华润三九公告窄证2017签约、3.794亿价款/目标利润 `qualified`；不证明交割/承诺兑现。 | true | 后续公告、年报与券商同版。 |

本批 9 项拆分子命题有直接外部证据，7 项审后仍缺足够直接主张证据；16 项权利风险均已逐项审阅但商业转载/图表再用许可未取得。原命题 `misleading/refuted` 不获沿用，`insufficient/disputed/not_factual` 不获实证置信度；所有主张判定/置信度/用途三元组经 Primary 首验，无需等价重派。初稿中未核内容按 `hold` 保留，不以本地 OCR、第三方镜像、搜索摘要或一方后发新版充原历史报告。

## 台账承接及正式边界

r11 只应把 16 完整 ID 纳入已审排重，`representative_claim_checked` 的本批 +9，`first_party_version_checked` +0，`rights_checked` +16（只表风险审阅，许可为零）；其余 543 条 record 深度相等。`current_applicability_checked`、`owner_accepted`、正式 status/access 均不变。Root 独占全库控制页，正式 KB/SOURCE/四索引、数据库/向量、Provider、Portable、Live、Current 均禁写。没有任何本批可自动转 `active` 的候选；下一动作逐 ID 依表补一方原表/具体时点/权利及 Owner 决定。

<!-- PAISHU_META created_at=2026-09-26T21:15:29+08:00 updated_at=2026-09-26T21:15:29+08:00 last_verified_at=2026-09-26T21:15:29+08:00 authority_scope=project source_hash=sha256:f02c9825da23ea47d1abd6f60dbf9b133c7c8e261b3b5e9dd816201098bada78 freshness_status=blocked-review supersedes=none superseded_by=none -->
