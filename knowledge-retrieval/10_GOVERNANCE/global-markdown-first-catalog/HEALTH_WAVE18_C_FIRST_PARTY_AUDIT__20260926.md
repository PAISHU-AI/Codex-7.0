# 健康行业 Wave18 · C 组六份一方来源与版本审计

- 核验日：2026-09-26（Asia/Shanghai）；知识库负责人：PAISHU；执行者：CIO 信息治理。
- 冻结简报：`HEALTH_WAVE18_COORDINATION_BRIEF__20260926.md`，执行前真实 SHA-256 `2d3f46906bd1bef9514bb9b6a7837a6aa3aea4993f0bff5fc4b20a63a90ebc1b`；r08 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。
- 精确范围：仅下列六个 `KB-71-HEALTH-REPORT-` ID。六份均为 `review/internal`、`last_verified_at: null`；本报告 `mutation_authority=false`，不替代正式知识、不刷新有效性、不授权向量发布。
- 核验方法：当前 MD 与每份唯一已登记 SOURCE 转写逐字节计算 SHA-256；对照 r08 当前 MD、资产及全局 `KNOWLEDGE_INDEX`、资产及全局 `SOURCE_INDEX`。检查登记历史 PDF 路径实际存在性，并读取首页/摘要/免责声明；一方网页仅支持其自身能证明的窄主张，不代替已缺失的旧 PDF。六份历史原 PDF 路径均实测不存在；SOURCE 区的六份是 Markdown 转写而非 PDF。

## 字节和身份对账

资产根：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/`。下表路径均相对于该根；`source_sha` 是登记转写的**当前实算值**，不是旧 PDF 的历史指纹。六个当前 MD SHA 与 r08 相同；六个 SOURCE SHA 与资产及全局 SOURCE_INDEX 都相同；两个 KNOWLEDGE_INDEX 的六个当前 ID 路径与 `review` 选择一致。

| 知识 ID | 当前 MD 文件名（`10_知识文档_KB/`） | 实算 MD SHA-256 | SOURCE ID；`00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/` 下转写文件名；实算 SHA-256 |
| --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-00AF1CA81040` | `医疗保健CRO行业-欣欣向荣-强者恒强-00af1ca81040-1471376ea893__20260917.md` | `0346eba00fc0fa66ea67287ff35a62f6cb568a2a25c12e3ffbc6229f1b46a052` | `SRC-20260917-001-0232`；`医疗保健CRO行业-欣欣向荣-强者恒强-00af1ca81040.md`；`0d6eecd5fbcdedcf490f4731297c4ebf1815f5ebbe4bcbe01f016a5f45d5557a` |
| `KB-71-HEALTH-REPORT-0245ECC43677` | `医疗保健行业-品牌OTC的复兴-1-0245ecc43677-2f754b8b9e2b__20260917.md` | `6572bae5fc1d080d0e88c15f2b898ca89aac3d4e161312b4c939d9cdd1918072` | `SRC-20260917-001-0247`；`医疗保健行业-品牌OTC的复兴-1-0245ecc43677.md`；`1cc0f480987daf76f2b0a483c0e9cd47b0a30467a15857da0ef5425e99c6b2a4` |
| `KB-71-HEALTH-REPORT-09B9C3E46366` | `医疗保健行业深度报告-风起于青萍之末-浪成于微澜之间-关注新版医保目录调整的投资机会-09b9c3e46366-768570de249d__20260917.md` | `a06651d33a449d6086121c366d98845c95d18bd91fd059248254bd7d239d9ac9` | `SRC-20260917-001-0278`；`医疗保健行业深度报告-风起于青萍之末-浪成于微澜之间-关注新版医保目录调整的投资机会-09b9c3e46366.md`；`67530e06285ef9aff17b39b517f6a124ff40abbd778a4748867adcbde86e0d82` |
| `KB-71-HEALTH-REPORT-09EB5E525EFB` | `社保系列专题之一-养老金会不会耗尽-09eb5e525efb-f560190ed1e6__20260917.md` | `b7d402e62bff9cd7e32c4e336741cfa79e24ce5da6486241ae9f1106079a4ba8` | `SRC-20260917-001-0424`；`社保系列专题之一-养老金会不会耗尽-09eb5e525efb.md`；`36af0da97e9b5342c6c10136a422646e838e36bcaa3255ef4890054211cadf11` |
| `KB-71-HEALTH-REPORT-1B2CDA94C4AA` | `医疗保健行业创新药系列研究十三-ASCO能否催化国内创新药市场-1b2cda94c4aa-12c8b00cc8c8__20260917.md` | `362f2c605bdd4407eb5a6b8b66e3b3b9c5756501c0fae40af65a7e444423a66a` | `SRC-20260917-001-0276`；`医疗保健行业创新药系列研究十三-ASCO能否催化国内创新药市场-1b2cda94c4aa.md`；`c7e52ab46d46edcfffd8d39a33b2e9f33ec9156a6d01d62a444d6e5b98f34677` |
| `KB-71-HEALTH-REPORT-15801DD886CE` | `东吴证券-国常会个人养老金个人所得税优惠政策点评-优限额-降税费-个人参与积极性有望提升-15801dd886ce-d36f250b3c94__20260917.md` | `6c30257d0a11e95ed6969e7794c440636a4213409ba2047099e5d49c3387b8d0` | `SRC-20260917-001-0093`；`东吴证券-国常会个人养老金个人所得税优惠政策点评-优限额-降税费-个人参与积极性有望提升-15801dd886ce.md`；`555b0fff1ce7f29efca0df5b2eb6897998f894c23ae001d3d3b0c5efebd3190c` |

这些旧 PDF 的 SHA 仅在转写元数据中有历史记录（各自以 ID 后缀小写开头），不能当成本轮重算结果。六份原 PDF 均未重新取得发行方同版，故其**实际 PDF 页数、当前可取同版 PDF SHA 均未核**；转写分别宣称 42/35/27/17/13/4 页，其中前三篇主要或全部 OCR，不足以复核原页表格。可见发行身份来自转写的报告封面，尚非发行方发布页同版认证。所有报告的 `commercial_republication_rights` 与 `external_distribution_rights` 均标 `unverified`；可读免责声明对海通、长江、东吴报告均有限制复制/传播条款，不因联网找到政府资料而取得券商全文再发布权。

## 每份代表主张、第一方证据和下游限制

### `KB-71-HEALTH-REPORT-00AF1CA81040` · CRO 行业

- 旧文身份/时间：当前 OCR 封面带 `CHANGJIANG SECURITIES`、分析师字段；2016-04-20 [药促会转载的生物探索摘选](https://www.phirda.com/about_14853.html)实际可读，称摘选长江证券同题研究，足以作为同题/时代线索，**非长江原版 PDF 或发行日期认证**。封面相邻研究日期及摘选表明 2016 前后，但正式 `source_date` 仍应为 `null`，不能从转载日期硬填。
- 关键主张：OCR 首页预估“2018 年国内 CRO 市场规模突破 600 亿元”。[2017 年两办审评审批改革意见原文](https://app.www.gov.cn/govdata/gov/201710/08/413100/article.html)实际可读，支持当时鼓励创新、允许委托/第三方评估等政策方向，**不提供**2018 CRO 市场实绩或报告测算口径。判定 `insufficient / confidence=not_assessed / use_policy=hold`，原数只能作为长江旧预测、不能说成 2018 已实现。2016 转载页面还给出不同年份市场预测，不能并作独立实测。
- 版权/缺口：转写元数据外部分发权未验证；发行方同版 PDF、2018 行业统一统计口径、OCR 表格与测算未核。禁作现行市场规模/投资建议。

### `KB-71-HEALTH-REPORT-0245ECC43677` · 品牌 OTC

- 旧文身份/时间：OCR 首页标长江证券、研究员及“品牌 OTC 的复兴”；当前元数据只有 `publication_date: 2014`，首页所见相邻研究为 2014 年 9 月，不能据此推定本篇精确日；文件名 `(1)` 是否另一版本/复制件未核。
- 关键主张拆分：报告对 OTC“可不经医师处方购买”的定义，与国家市场监管总局实际可读的[《处方药与非处方药分类管理办法（试行）》](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_12152ec09ea843629031a1850c688a2c.html)第 2 条一致，窄判定 `supported / high / qualified`。但“电商会消除终端拦截、品牌药将复兴/更易提价”是当时商业预测，该规章不支持后验实绩；该复合商业结论 `insufficient / not_assessed / hold`。药品使用仍须遵照标签说明，不可把 OTC 当无风险产品。
- 版权/缺口：35 页均为 OCR 转写，旧 PDF 缺失，原版精确日期与版次、品牌份额/价格后验数据、商业传播许可未核；不能把荐股或医药销售判断当现行事实。

### `KB-71-HEALTH-REPORT-09B9C3E46366` · 2017 医保目录

- 旧文身份/时间：OCR 封面可见长江证券、`2017-2-27`、新版医保目录专题；原 PDF 缺失，27 页 OCR 及封面日期待同版认证。
- 关键主张：报告写 2017 目录共 2535 个，西药 1297、中成药 1238。[人社部 2017 年政策解读在北京市政府门户原文转载](https://www.beijing.gov.cn/gate/big5/www.beijing.gov.cn/zhengce/zcjd/201905/t20190523_77899.html)实际可读，支持上述**2017 版本**数量，窄判定 `supported / high / qualified`。同一一方原文称 45 种仅为拟谈判，不等于已纳入。国家医保局[2025 版发布记录](https://www.nhsa.gov.cn/art/2025/12/7/art_14_18972.html)实际可读，明示新版 2026-01-01 实施且目录总数 3253；因此把 2017 数量当 2026 当前清单是 `misleading / high / exclude`。报告预测的个股受益没有被目录数字证明。
- 版权/缺口：转写末尾长江声明未经书面许可不得翻版/复制/发布；个别药品是否进当前目录、支付条件、投资结果及原 PDF 版次未核。

### `KB-71-HEALTH-REPORT-09EB5E525EFB` · 养老金会不会耗尽

- 旧文身份/时间：转写首页是海通证券宏观专题、`2019-10-14`；正式 MD 的 `source_date: null` 不是旧报告未标日期，而是尚未做同版身份认证。旧 PDF 缺失。
- 关键主张：报告用 2018 财政补贴分析“社保收支缺口”并讨论未来养老金持续性。[财政部 2018 年全国社保基金收入决算表](https://yss.mof.gov.cn/2018czjs/201907/t20190718_3303339.htm)实际可读，列全国收入决算 `79002.58` 亿元、财政补贴 `17654.83` 亿元；两者之比约 `22.35%`，只支持“2018 决算收入中补贴超过五分之一”的窄历史事实（`supported / high / qualified`）。它单独**不能**证明报告的“剔除补贴后收支缺口超 6000 亿元”、财政总体可控或未来“会/不会耗尽”；不同预算/决算口径需联同支出表复算，整体政策判断 `insufficient / not_assessed / hold`。对“养老金会耗尽”问题不能从标题推断结论。
- 版权/缺口：海通转写末尾称仅向特定客户传送、未经书面授权不得复制/转发；当前基金分项/结余与地区口径、旧图表和报告测算未核，不能作财务决策依据。

### `KB-71-HEALTH-REPORT-1B2CDA94C4AA` · ASCO 2020

- 旧文身份/时间：转写首页呈长江证券行业专题、`2020-05-05`，13 页转写中有原生文本及 OCR；元数据 `source_url=www.hibor.com.cn` 是第三方线索，**不是**发行方网址。旧 PDF 缺失。
- 关键主张：报告首页写 ASCO 年会“固定在每年 6 月初于芝加哥举行”，作为 2020 投资催化叙述的背景。[2020-05-25 对 ASCO 首席执行官的当时采访](https://ascopost.com/issues/may-25-2020/overcoming-the-challenges-of-presenting-the-asco-annual-meeting-during-the-covid-19-pandemic/)实际可读，记载 ASCO 已于 2020-03-24 取消芝加哥线下 2020 年会，改为 2020-05-29 至 31 日线上科学会议。故该“每年固定芝加哥”如用于 2020 实际会议，判定 `misleading / medium / exclude`；可安全表述为“原计划在芝加哥，2020 年改线上”。该采访为当事机构负责人一手陈述、由 The ASCO Post 发布，**不是**长江报告同版原件；股价催化预测与临床疗效仍未核。
- 版权/缺口：长江转写中的版权声明限制未经许可复制/发布；未核 2020 ASCO 报告每个药物摘要/试验终点，也无临床或投资建议授权。

### `KB-71-HEALTH-REPORT-15801DD886CE` · 个人养老金税优

- 旧文身份/时间：转写首页可见东吴证券研究所、`2022-09-28`，4 页；旧 PDF 缺失，原版日期仍待发行方同版核对。
- 关键主张：东吴旧文记录国常会决定每年 12000 元缴费税前扣除、投资收益暂不征税、领取税负降至 3%。[财政部 2022-09-28 国常会记录](https://jsz.mof.gov.cn/caizhengjiancha/202209/t20220928_3843353.htm)与[财政部、税务总局 2022 年第 34 号公告](https://www.mof.gov.cn/jrttts/202211/t20221104_3849997.htm)实际可读，支持这一**决议与随后制度文本**的窄事实（`supported / high / qualified`），不能证明东吴“参与积极性有望提升”预测已实现。[证监会 2024 全国推广说明](https://www.csrc.gov.cn/csrc/c100028/c7524088/content.shtml)及[财政部 2024 年第 21 号公告](https://app.www.gov.cn/govdata/gov/202412/13/522679/articleNew.html)可读，显示实施范围已从先行地区扩至全国；不能沿用 2022 年地域状态。实际个人扣税仍依适用时点、账户凭证与规则，不能仅凭研报办税。
- 版权/缺口：东吴转写末尾声明仅供客户使用，版权归本公司，未获书面许可不能复制/传播；旧研报预测效果、旧 PDF 同版、个人适用情形及外部分发权未核。

## 收口边界

六 ID 均已完成**代表主张与来源边界**审计，不等于六篇全文有效或发布就绪。旧 PDF 缺失与当前第一方网页可读分别记录；网页可以成为未来新来源，但不得覆盖历史 SOURCE 或将新政策伪装为旧券商 PDF。六份仍为 `review/internal`、`last_verified_at=null`；任何正式版次、source_date、索引或向量动作须另行冻结前态、权利和适用性审核，并通过精确计划与平台权限门。未发现可直接用来替代上述六份旧 PDF 的发行方同版公开 PDF，因此本轮没有新的实际 PDF 页数/字节 SHA 声称。

<!-- PAISHU_META created_at=2026-09-26T11:22:58+08:00 updated_at=2026-09-26T11:22:58+08:00 last_verified_at=2026-09-26T11:22:58+08:00 authority_scope=project-governance-evidence source_hash=sha256:2d3f46906bd1bef9514bb9b6a7837a6aa3aea4993f0bff5fc4b20a63a90ebc1b freshness_status=current supersedes=none superseded_by=none -->
