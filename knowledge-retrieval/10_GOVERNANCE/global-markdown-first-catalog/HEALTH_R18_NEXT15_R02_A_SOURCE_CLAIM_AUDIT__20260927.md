# 健康 559 r18→r19 r02 A 组：五份旧券商报告来源与代表主张审计

- 核验／落盘业务日：2026-09-27（Asia/Shanghai）；负责人 PAISHU；CIO A 组；`mutation_authority=false`。
- **唯一有效选择** `HEALTH_R18_NEXT15_SELECTION__r02__20260927.md` 实算 SHA-256 `6429d50ceee6e0e7041f896f49cac75b6c5f4b0afd9997d226c64db156b24af5`；前态 `HEALTH_559_EVIDENCE_COVERAGE__r18__20260927.json` 实算 SHA-256 `fe37a90cec996247f80e2e4be360623f16952aa9b904d8278cc12ea09a42118c`。旧未修订选择失效，本报告不绑定它。
- 仅 A01–A05 五完整 ID；五份正式 MD 与五份登记 SOURCE **转写 MD** 均已逐件读取，当前实算 SHA-256 与 r02 选择、r18 记录一致。完整精确路径以 r18 `records[].path`、`source_links[].path` 为准；正式 MD 在 `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/`，登记转写在同资产 `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/`。五份历史原 PDF 均已删，来源卡的旧页数／旧 PDF 指纹只是历史记录，**本轮无法实测**。当下一方资料与历史券商原报告分开；线上 PDF 页数仅指阅读器实读，未下载文件不报 SHA。

| 项／knowledge_id | 正式 MD SHA-256 | SOURCE 编号／转写 SHA-256 | 旧转写卡页数（非本轮 PDF 实测） |
| --- | --- | --- | --- |
| A01 `KB-71-HEALTH-REPORT-5AEA96EA691E` | `6066e0b0b7c8a7707b9aee88d08724667fea7c78690dd172aa389a59893b95de` | `SRC-20260917-001-0402` / `a7e6758e3ff23554e496c1d9a3038f70b39419371ea4d9cf0b254cf3d4e35070` | 4 |
| A02 `KB-71-HEALTH-REPORT-C5C53E403CF5` | `192c61a541f22a04fda141aa3659aa6f592eafc2595eea40720160dbd92ab330` | `SRC-20260917-001-0352` / `72c904869d0277461e2d75e9f19e2b0e4414f48389e7e9ad835a9457a801dfda` | 4 |
| A03 `KB-71-HEALTH-REPORT-CCC4053394D6` | `d89ae7b162ac7f37ef9e96947841232a7828da97cfaf8db3582108b4b2ba9778` | `SRC-20260917-001-0400` / `0c98124c22fc518a453296a7b346d4581ef7a90d6cc62bcdd6686fd794792cc0` | 5 |
| A04 `KB-71-HEALTH-REPORT-BE150E9332A3` | `65b7febce82a8e2bc8128917bc8dd0e598bacb181a285f39a9dbd135d679de58` | `SRC-20260917-001-0455` / `dd4ae693fac7c9408d0276ce8cd8218af070af000df2fdeca5da9e4fd11281c6` | 6 |
| A05 `KB-71-HEALTH-REPORT-B6FBAA6CF3D0` | `8f69f3ecbcb8d4883217f1cb2cc3d773ae0d5ad79816e8c82944c8dd60b94ad9` | `SRC-20260917-001-0487` / `69a72e7da504f98f52b0ba97b49fce966fb6c33c46c322857ad0c970af6c34f7` | 6 |

`true` 在末表只表示**一个拆分后的窄子主张**由已读发行人原文支持，不表示旧券商 PDF 同版、全文有效、版权许可或新独立数据源。证券投资和营养／医学均属高影响，不授 `usable`；缺分部底表、方法或现时适用证据则 `insufficient/not_assessed/hold`。

## A01：汤臣倍健 2019 期权草案，目标不等于业绩承诺

转写约 159–186、198 行由中泰证券署名，日期 **2019-02-24**，称汤臣倍健前一日公告 2019 年股票期权计划，拟授 2600 万份、约 1.77%、行权价 19.80 元、首次 45 人；另将 2020–22 营收相对 2018 基数增长 45/60/75% 解读为增长动力。实际读取公司在巨潮发布的[《2019 年股票期权激励计划（草案）》](https://static.cninfo.com.cn/finalpage/2019-02-23/1205847390.PDF)，在线 PDF **29 页**，p1／网页 25–41 行支持“**拟**授予”及价、人数，p15／网页 372–389 行支持 2020–22 **行权业绩考核条件**，且明确**不是对投资者的业绩承诺**。`C-A01-1（2019-02 草案条款）verdict=supported; confidence=high; use_policy=qualified`，只限草案当时条件，不能写成实际授予／实际达标；`C-A01-2（40% 以上营收增速、渠道增长与买入建议）verdict=insufficient; confidence=not_assessed; use_policy=hold`，属券商估计，需后续实施公告／财报另核。同底层未审 `KB-71-HEALTH-REPORT-CF3F047890E8` 不另计。A03 同是汤臣倍健，但不是同一研报／事件；本项仅使用期权草案，**不将 A03 的 2018 渠道披露重复算作本项独立证据**。正式 MD 319 行中泰证券书面授权门，外发及商业重发未获许可；保持 `review/internal`。

## A02：安琪酵母 2017 集团实绩可核，保健品子业务数待补表

转写 123–178 行自署**财富证券**、2018-03-21；正式 MD 转写内层 `publisher/source_institution` 仍为“待核验”（约 49–52 行），发行身份有可核线索但历史 PDF 缺失，不能静默改知识卡。旧报告称 2017 合并营业收入 57.76 亿元、归母净利润 8.47 亿元及保健品收入 3.4 亿元、净利 0.63 亿元；2018 俄国工厂毛利率及新厂增长属预测。实际读取安琪酵母署名[2017 年年度报告原披露版](https://vip.stock.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?id=4122830&stockid=600298)，第三方镜像的发行人正文，网页约 175–205 行：收入 **5,775,728,160.88 元**、归母净利润 **847,187,749.20 元**，对应旧报告的四舍五入；随后另有[2018-05-12 修订版](https://vip.stock.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?CompanyCode=10000242&gather=1&id=4433227)，不能把修订版倒称 3 月券商已用版。`C-A02-1（2017 合并财务实绩）verdict=supported; confidence=high; use_policy=qualified`；本轮未在公司年报中定点找到 3.4 亿／0.63 亿的保健品独立利润表、YE 子业务原表或 2018 工厂预测实现证据，`C-A02-2 verdict=insufficient; confidence=not_assessed; use_policy=hold`。发行机构核验与来源卡修改需单独计划。正式 MD 276–278 行明确财富证券版权、书面许可与非公开渠道限制；保持 `review/internal`。

## A03：汤臣倍健 2018 渠道数字是公司披露，不等于行业份额

中泰证券转写约 151–199、321 行日期 **2018-11-06**；称 2018 前三季药店渠道收入占比 74%、主品牌药店收入同比 +30%，并列欧睿 2017 保健品行业规模 2375.9 亿元、CR5 19.8%、未来增长与品牌壁垒判断。实际读取汤臣倍健署名[投资者关系活动记录表 2018-009](https://static.cninfo.com.cn/finalpage/2018-10-30/1205563620.PDF)，在线 PDF **4 页**，p0–p1／网页 0–43 行，活动日 **2018-10-29**；公司答复**前三季本公司渠道**药店 74%、电商 18%、主品牌药店同比 +30%，并列主品牌占合并收入 73%及健力多 19%。`C-A03-1（公司 2018 前三季渠道自述）verdict=supported; confidence=high; use_policy=qualified`，明确这是发行人对自身渠道的当时披露，并非药店全行业份额或第三方审计。欧睿市场规模／CR5、144 批件与 61 备案、百强药店合作 97 家、未来行业 CAGR 和壁垒判断缺原始数据／现时复核，`C-A03-2 verdict=insufficient; confidence=not_assessed; use_policy=hold`。A01 所用 2019 期权草案不算本项的第二份独立经营来源；两项互不宣称独立公司观测。正式 MD 321 行中泰证券版权要求事先书面授权；保持 `review/internal`。

## A04：西王融资“已获核准”与“已完成发行”、乳清蛋白预期分开

国海证券旧转写 123–195 行日期 **2018-01-01**，称非公开发行已获批、募资上限 16.7 亿元并预测还债后节息；又以 2017 年乳制品拍卖交易指数 1034→935 美元／公吨推演乳清蛋白成本和毛利率回升，国内运动营养 2017 销售 2.5–3 亿元亦为当时预测。实际读取西王食品署名的[2018-030 补充公告](https://static.cninfo.com.cn/finalpage/2018-02-22/1204427932.PDF)，在线 PDF **5 页**，p4／网页 145–151 行追述 2017-09-21 证监许可 `[2017]1679` 核准；p1／网页 50–56 行披露**2018 年后完成发行**及募资总额 1,669,999,918.72 元。因此 `C-A04-1（2017 年已获核准）verdict=supported; confidence=high; use_policy=qualified`，但 2 月后公告不证明 1 月 1 日**已经完成**募资或还债。实际另读发行人[2017 年报](https://vip.stock.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?id=4386873&stockid=000639)网页 853–876 行，其称 2017 乳清蛋白成本较 2016 高；这与研报的 2018 未来下降预期分属不同期，不能偷换为相互反证。乳制品拍卖价不能无底表等同公司乳清蛋白采购价；2017 国内销售、净节息、2018 毛利及 EPS 均 `C-A04-2 verdict=insufficient; confidence=not_assessed; use_policy=hold`。r17 A02 的西王 2018 六七月**齐星担保重整**与本项 2017–18 融资／原料成本不是同事件；其旧公司公告不重复计入本项。正式 MD 349–351 行国海书面特别授权门；保持 `review/internal`。

## A05：金达威 2018 半年“保健品 2.78 亿”存在分类与分母陷阱

东方证券转写 151–209 行报告日期 **2018-08-26**，称 2018 上半年合并营收 13.30 亿元、归母净利 4.90 亿元，且“保健品业务收入 2.78 亿元、约占总收入 22%”；未来保健品利润增长和维生素价格正常化属预测。实际读取金达威署名、第三方镜像的[2018 年半年度报告（更新后）](https://money.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?id=4898272&stockid=002626)：网页 108–112 行载集团收入 **1,330,366,534.66 元**和归母净利 **490,022,239.29 元**；161–172 行按“行业／产品”两套**不可互换的分类**披露，`营养和保健品` 行业收入 **1,314,406,347.37 元（98.80%）**，`保健品-胶囊系列` 产品收入 **278,189,793.71 元（20.91%）**，另有片剂和粉剂。由此 `C-A05-1（集团半年实绩及胶囊产品行）verdict=supported; confidence=high; use_policy=qualified`；把胶囊单一产品行笼统写成**全部保健品业务**并写约 22%易误导，`C-A05-2 verdict=misleading; confidence=high; use_policy=exclude`，除非改写为“胶囊系列 2.7819 亿，占集团收入 20.91%”再单独复核。该线上文本标“更新后”，不能证明券商 8 月 26 日当时取得同一版；维生素产品提价的利润因果、后半年价格和保健品未来利润仍 `insufficient/not_assessed/hold`。本项属于 2018 **半年**，r17 A01 金达威 2017 **全年 Q10**报告／年报不构成同一分部或同一观察期，不能重复当第二个证据。正式 MD 425–427 行东方证券版权、禁止未经授权用途；保持 `review/internal`。

## 机器可读汇总与下一门

| knowledge_id | direct_external_subclaim | first_party_same_version | rights_risk_reviewed | 身份／主张／权利定位 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-5AEA96EA691E` | `true`（仅草案拟授／考核条件） | `null` | `true` | A01；正式 MD 159–198、319 行；汤臣草案 PDF p1、p15 |
| `KB-71-HEALTH-REPORT-C5C53E403CF5` | `true`（仅安琪 2017 合并实绩） | `null` | `true` | A02；正式 MD 49–52、123–178、276–278 行；安琪 2017 年报原披露版网页 175–205 行 |
| `KB-71-HEALTH-REPORT-CCC4053394D6` | `true`（仅汤臣 2018 前三季本公司渠道） | `null` | `true` | A03；正式 MD 151–199、321 行；汤臣活动记录 PDF p0–p1 |
| `KB-71-HEALTH-REPORT-BE150E9332A3` | `true`（仅西王 2017 融资获核准） | `null` | `true` | A04；正式 MD 123–195、349–351 行；西王 2018-030 PDF p1、p4 |
| `KB-71-HEALTH-REPORT-B6FBAA6CF3D0` | `true`（仅金达威半年集团及胶囊产品行） | `null` | `true` | A05；正式 MD 151–209、425–427 行；金达威半年报网页 108–112、161–172 行 |

本组可被实际读取的一方原文支持的**拆分窄子主张** 5/5；历史券商 PDF 同版 0/5；权利风险已审 5/5，但外部／商业再用许可 0/5。A02 元数据发行机构待独立修正；A05 分类／分母原句应排除。上述五份均保持 `review/internal`，不从搜索摘要或同公司共享披露推定整篇可用；下一门为旧报告同版／许可、分部底表、后续披露及现时适用性核对和 PAISHU 接受。本报告不授权修改正式知识、索引、访问层或向量。

<!-- PAISHU_META created_at=2026-09-27T00:22:28+08:00 updated_at=2026-09-27T00:22:28+08:00 last_verified_at=2026-09-27T00:22:28+08:00 authority_scope=project source_hash=sha256:fe37a90cec996247f80e2e4be360623f16952aa9b904d8278cc12ea09a42118c freshness_status=blocked-review supersedes=none superseded_by=none -->
