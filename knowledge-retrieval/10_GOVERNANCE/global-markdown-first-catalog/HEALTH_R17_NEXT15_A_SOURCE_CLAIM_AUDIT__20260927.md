# 健康 559 r17→r18 A 组：五份旧证券研究报告的有界来源与主张核验

核验及落盘业务日：2026-09-27（Asia/Shanghai）；负责人 PAISHU；CIO A 组执行；`mutation_authority=false`。唯一选择 `HEALTH_R17_NEXT15_SELECTION__20260926.md` 真 SHA-256 `285e928d784b88992e450bb8a6fd70a01436631d17f90da8f11179bce293bd2b`；前态 `HEALTH_559_EVIDENCE_COVERAGE__r17__20260926.json` 真 SHA-256 `842679791e6f37c7b6f52aa3b52e3668346938f1ac6ff9b4927f44ae855e0647`。仅处理所列五个完整 ID；不修改正式知识或发布状态。

## 字节、身份与证据边界

五份正式 MD 和五份登记 SOURCE **转写 MD** 均已逐份实读并计算当前字节 SHA-256，与选择表及 r17 JSON 相符。正式文件在 `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/`，转写在同资产 `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/`；精确文件名以 r17 `records[].path` / `source_links[].path` 为准。历史原 PDF 已缺失，来源卡记录的旧页数不是本轮实测，不能拿当前公司公告充作券商旧报告同版。下列线上 PDF 仅由阅读器实际打开并读取，页数指在线阅读器显示页数，未下载、未实算文件 SHA。只复核拆分的局部子主张，不推断全文正确、现时有效或取得转载许可。

| 项／knowledge_id | 正式 MD 真 SHA-256 | SOURCE 编号／转写真 SHA-256 | 旧 PDF 状态 |
| --- | --- | --- | --- |
| A01 `KB-71-HEALTH-REPORT-3DE1CA153433` | `476401bb45553b401d72bbc95e950f5aeb963595578842ee001cac1e1c991f1e` | `SRC-20260917-001-0486` / `8fa79cdc885c68c2b266d8e9b92325221bdd90fcbfb3aa91fa645faf9c32903d` | 缺失；来源卡转写称 13 页，未实测 |
| A02 `KB-71-HEALTH-REPORT-45546FAA8D0B` | `2357ffcb0f915e71151ac280d1a8c9b91aff20aeadeb6f9780e24b566bf56cab` | `SRC-20260917-001-0452` / `505d1ae3f029f8abac3456e92b7fc61af6c30cb1edf45653976a509de11727ab` | 缺失；来源卡转写称 6 页，未实测 |
| A03 `KB-71-HEALTH-REPORT-5DF57703E174` | `9256d832e289cf4baaca3ad010b1bc1f955e385722f9441549e82501f36db02f` | `SRC-20260917-001-0441` / `03a369640e3272350d8a991ab4c54ae120af60902e6629b0a1d5b981347ec5d6` | 缺失；来源卡转写称 16 页，未实测 |
| A04 `KB-71-HEALTH-REPORT-13A5967C3CAE` | `6522b8c97fb8a172562744549ec815ec36faea5235ab2ae22c98cb881e5cc8ce` | `SRC-20260917-001-0461` / `614a4bed028be81628cd1bc15d5b2019fbcad6b766a960b62dd0d11edb7aacde` | 缺失；来源卡转写称 5 页，未实测 |
| A05 `KB-71-HEALTH-REPORT-6200B8DDE4A4` | `bf3ff99cf6f0b54d613a2b837a89564524ba86c4f42bd559d0064d9883e70882` | `SRC-20260917-001-0322` / `cd9db2c583f8d7a8df27e82da407c7d0ade890db1404954543c1c09ecc57eccf` | 缺失；来源卡转写称 28 页，未实测 |

## A01 金达威：发行机构元数据冲突；预测不是实绩

正式 MD 49–52 行将 `publisher/source_institution` 自动映射为“罗兰贝格”，但转写封面／页眉 123 行及正文 131–159 行显示“中国中投证券财富研究部”的金达威调研，罗兰贝格只作为市场增长数据的被引来源出现在约 141–142、391–400 行。此为**来源身份冲突**，不得按罗兰贝格报告检索、归因或申请版权。报告正文约 136–155 行写 2017 年 Q10 贡献 5.04 亿元、全年收入预测 19.19 亿元；前者缺原始分业务底表、后者属于 2017-07-12 时点的分析师预测。实际读取金达威[2017 年报摘要](https://static.cninfo.com.cn/finalpage/2018-04-10/1204594804.PDF)，在线 PDF **5 页**，p0–p1／网页 34–50 行载**2017 年实现**总营收 2,084,623,655.02 元（约 20.846 亿元），与旧预测不是同一主张或同一信息时点。`C-A01-1（公司 2017 总营收）verdict=supported; confidence=high; use_policy=qualified`，只限后来披露的历史公司数；`C-A01-2（Q10 贡献／研报身份／预测现时适用）verdict=insufficient; confidence=not_assessed; use_policy=hold`。同底层转写 `KB-71-HEALTH-REPORT-F31094760700` 未在本组另计。商业转载／外发权未证，持券商研报权利风险；保持 `review/internal`。

## A02 西王：6 月债权人表决不等于 7 月法院批准

国海证券旧报告封面约 123–130 行日期 2018-06-27；160–169 行把 2018-06-26 齐星重整债权人表决描述成“集团债务担保问题得到解决”，又推断上市公司无责任、信用评级将恢复；后两者并非债权人表决可直接推出。实际读取**西王食品董事会署名**[2018-050 公告](https://epaper.stcn.com/paper/zqsb/page/1/2018-07/18/B047/20180718B047_pdf.pdf)，在线 PDF **1 页**，p0／网页 0–24 行明确 6 月 26 日表决通过的计划**经法院裁定批准后生效**，法院在**7 月 16 日**才批准，公告日期 7 月 17 日。因此 `C-A02-1（6 月 26 日表决及 7 月 16 日法院批准的事件时间）verdict=supported; confidence=high; use_policy=qualified`，限官方公告所载历史事件；`C-A02-2（6 月 27 日即已最终解决）verdict=refuted; confidence=high; use_policy=exclude`，不能拿后来裁定倒灌到前日、也不证明债务清偿完毕。集团担保额度、上市公司责任、评级/债券与 2018 保健品利润预测仍 `insufficient/not_assessed/hold`，需原始债务合同、重整方案、财务披露。另一完整 ID `KB-71-HEALTH-REPORT-8D2015D613DB` 是 7 月后续券商文本，不把同一公司公告重复计为第二个独立一方证据。正式 MD 366–368 行国海版权要求明确书面授权；本轮没有外发或商业再用许可，保持 `review/internal`。

## A03 蒙发利：三季报真实分母与全球规模预测分离

华泰旧报告约 123–155 行日期 2015-10-26；143–145 行称 2015 年前三季营收约 21.12 亿元、归母净利润约 1.19 亿元、同比 +2.33%/+7.33%，并夹杂海外收入占比、品牌贡献与全球按摩市场的券商推估。实际读取蒙发利[2015 年第三季度报告](https://static.cninfo.com.cn/finalpage/2015-10-27/1201725628.PDF)，在线 PDF **27 页**，p2／网页 19–31 行载**年初至报告期末**营业收入 2,112,443,871.34 元、归母净利润 118,965,849.84 元及上述同比，明确不是单三季度数。`C-A03-1（2015 年前三季合并营收/归母净利）verdict=supported; confidence=high; use_policy=qualified`，只作历史 issuer 财报事实。全球市场规模、77.23% 海外收入、2014 自有品牌约 34% 等没有本轮可复算的一方底表，`C-A03-2 verdict=insufficient; confidence=not_assessed; use_policy=hold`。华泰研报权利、现时品牌与健康/按摩效果都未获授权或医学核对；保持 `review/internal`。

## A04 西王：公司合并季报不证明玉米油分部利润

华创旧报告约 123–153 行，正文 197 行日期 **2017-10-26**，133–137 行称 2017 前三季营业收入约 42.8 亿元、归母净利润 2.0 亿元、单三季度约 14 亿元/6174 万元，并评“玉米油利润大超预期、保健品未来可期”。实际读取**西王食品署名**[2017 年三季度报告全文](https://vip.stock.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?id=3811989&stockid=000639)，网页 54–83 行披露年初至报告期末收入 4,281,617,863.24 元（+117.23%）、归母净利润 202,385,314.92 元（+73.96%）及单季合并收入 1,400,683,016.45 元；这与旧研报的合并数四舍五入相符。`C-A04-1（2017 Q1–Q3 公司合并财务数）verdict=supported; confidence=high; use_policy=qualified`。公司合并季报不证明玉米油单独利润超预期、Kerr 成本下降或未来保健品收益，`C-A04-2 verdict=insufficient; confidence=not_assessed; use_policy=hold`；这些是券商判断／预测。未审完整 ID `KB-71-HEALTH-REPORT-B366195B4661` 与本项同底层转写，不能作为另一版独立证据。正式 MD 123、353 行禁未经许可转载／要求事先书面许可；保持 `review/internal`。

## A05 H&H：后披露年报可核分部实绩，不能替代 2017 投研预测

广发旧报告约 123–153 行，正文约 172 行日期 **2017-12-17**；把婴幼儿营养（BNC）、成人营养（ANC／Swisse）与 2018 年奶粉配方监管、2017–19 EPS 预测并列。实际读取 H&H 公司[2017 年报](https://www.hkexnews.hk/listedco/listconews/sehk/2018/0409/ltn201804091183.pdf)，在线 PDF **190 页**，p5／网页 109–118 行载 2017 营收 **RMB 8,095,345 千元**、基本 EPS **RMB1.48**；p14／网页 403–414 行列 BNC/ANC 分部，p127／网页 4468–4484 行载婴配粉收入 RMB 3,717,214 千元、成人营养护理 RMB 3,413,878 千元。2018 年披露的全年实绩不是 2017 年末券商预测同版或同时间可知事实。`C-A05-1（2017 H&H 历史集团及分部营收）verdict=supported; confidence=high; use_policy=qualified`；`C-A05-2（未来 EPS、配方政策效果、产品功效与今天适用性）verdict=insufficient; confidence=not_assessed; use_policy=hold`，需要各年度财报、当时监管正式文本及医学证据，不能从后验财报泛化。旧券商文本及年报可阅读不等于获取转载／商业分发权；保持 `review/internal`。

## 机器汇总与门禁

| knowledge_id | direct_external_subclaim | first_party_same_version | rights_risk_reviewed | 身份／主张／权利定位 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-3DE1CA153433` | `true`（仅后披露 2017 总营收） | `null` | `true` | A01；正式 MD 49–52、123–159、391–400 行；金达威年报 p0–1 |
| `KB-71-HEALTH-REPORT-45546FAA8D0B` | `true`（仅法院／债权人时间线） | `null` | `true` | A02；正式 MD 160–169、366–368 行；西王 2018-050 p0 |
| `KB-71-HEALTH-REPORT-5DF57703E174` | `true`（仅 2015 前三季财报） | `null` | `true` | A03；正式 MD 123–155 行；蒙发利季报 p2 |
| `KB-71-HEALTH-REPORT-13A5967C3CAE` | `true`（仅 2017 合并季报） | `null` | `true` | A04；正式 MD 123、133–153、353 行；西王季报网页 54–83 行 |
| `KB-71-HEALTH-REPORT-6200B8DDE4A4` | `true`（仅 2017 后验财报实绩） | `null` | `true` | A05；正式 MD 123–172 行；H&H 年报 p5、p14、p127 |

直接一方可定位**窄子主张** 5/5，旧券商 PDF 同版 0/5，已审权利风险 5/5，取得外部再用许可 0/5。尤其 A01 来源机构元数据错配、A02 过早把“表决”写成“解决”；不能凭实绩、文本相似或旧预测激活整篇。五份仍为 `review/internal`；下一门是修正发行机构身份的独立计划、取得同版／分部底表和再用权、逐项现时适用与 PAISHU 验收。本报告不授正式发布、向量或状态修改。

<!-- PAISHU_META created_at=2026-09-27T00:00:42+08:00 updated_at=2026-09-27T00:00:42+08:00 last_verified_at=2026-09-27T00:00:42+08:00 authority_scope=project source_hash=sha256:842679791e6f37c7b6f52aa3b52e3668346938f1ac6ff9b4927f44ae855e0647 freshness_status=blocked-review supersedes=none superseded_by=none -->
