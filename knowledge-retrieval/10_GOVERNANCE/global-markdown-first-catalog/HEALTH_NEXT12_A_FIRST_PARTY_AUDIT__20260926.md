# HEALTH_NEXT12 A 组四 ID 第一方主张审计

- 审计日：2026-09-26（Asia/Shanghai）；执行：`paishu-cio-agent`，`verifying-information-sources` 的 `audit/high` 口径；`mutation_authority=false`。
- 输入冻结：`HEALTH_NEXT18_COORDINATION_BRIEF__20260926.md` SHA-256 `2501d8fd492fe60a5286c7287dcd883cf575e568276f2591e589c44ad2c378d3`；r08 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；本资产 `SOURCE_INDEX.md` SHA-256 `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052`。
- 四 ID 均维持正式 `review/internal`、`last_verified_at=null`。本轮审计代表主张及必要上下文；未对各长篇 OCR 转写作全文逐句核查。`use_policy` 是审计建议，不改变当前检索/发布状态；医学与法律高风险主张均不授予 `usable`。

## 文件指纹与来源层级

本表路径前缀为 `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/`。每一 SHA 均对当前实际字节复算，并与冻结简报及资产 `SOURCE_INDEX.md` 对照；4/4 正式 MD、5/5 登记 SOURCE 相符。SOURCE ID 的用途为定位，不会把转写 Markdown 自动升为原件。

| 完整 ID | 正式 MD（`10_知识文档_KB/` 下）及真 SHA-256 | SOURCE ID、对象及真 SHA-256 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-A49E639618BC` | `医疗保健-关于推进新冠肺炎疫情防控期间开展-互联网-医保服务的指导意见-点评-疫情防控下-政策助-5686d38a4200-5686d38a4200__20260917.md` — `fe7e869663a6dcde20cdb139e25cae2765b22fd0401620ddd843656073273425` | `SRC-20260917-001-0226`，`00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医疗保健-关于推进新冠肺炎疫情防控期间开展-互联网-医保服务的指导意见-点评-疫情防控下-政策助推互联网医疗与零售药店板块发展-a49e639618bc.md` — `53b956b3dacbc60a55eee6930500e54d286df42ea28f039b3849c27f41060b5c`。证券研报派生转写，历史 PDF 在本资产未留存。 |
| `KB-71-HEALTH-REPORT-8CBF9789DEBC` | `糖尿病营养治疗新进展-8cbf9789debc-441f49a5066f__20260917.md` — `e528da2fa27b938087cf0e12ce5cb0e681dad649c98c692ec726ddb1ecc137c5` | `SRC-20260917-001-0426`，`00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/糖尿病营养治疗新进展-8cbf9789debc.md` — `fe562542767e5fadd186bd0792a6b981e5fe9502910b7afc370ee61e342580a5`。讲义/报告派生 OCR，历史 PDF 未留存。 |
| `KB-71-HEALTH-REPORT-7CA415CC1CD4` | `膳食-营养-运动与癌症-全球观点摘要-英文版-7ca415cc1cd4-8d7b905f1ecb__20260917.md` — `8bf195a1305ad5681dc6dbf7e217a467ee92dec96672d2e55320b70560793bda` | `SRC-20260917-001-0434`，`00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/膳食-营养-运动与癌症-全球观点摘要-英文版-7ca415cc1cd4.md` — `908995000932e44affd32966afd5eddd1a720f1cb4fbca32986316d158b46adc`；旧用户 PDF 的派生转写。另有 `SRC-20260922-004`，`00_知识源文件_SOURCE/SRC-20260922-004/Summary-of-Third-Expert-Report-2018.pdf` — `7d063e71452ff99961cd7e8a169862e440b5c02ff88e93c5aab2135c158726aa`；WCRF/AICR 出版者 PDF。 |
| `KB-71-HEALTH-REPORT-83D024A7FA19` | `保健品行业解构-迈入科学消费新阶段的保健品行业投资框架-华福证券-2025-9-5-48页-83d024a7fa19-663a9aa6774e__20260917.md` — `1d0291cb04535349012e1e841ff1494b0a0e39f35dddb01f304eeff7413c84cb` | `SRC-20260917-001-0157`，`00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/保健品行业解构-迈入科学消费新阶段的保健品行业投资框架-华福证券-2025-9-5-48页-83d024a7fa19.md` — `28b9f481e8d73d6a2dd446bad029538f32040726b13405a5ed821336e2b7cd7e`。证券研报派生转写，历史 PDF 未留存。 |

`7CA415CC1CD4` 的旧转写内嵌源 PDF 指纹为 `7ca415cc1cd4a42d79306b240949a9a3a9c96199e5d7e8c17f681291ece77f29`（正式 MD L39–43），**不等于**新登记出版者 PDF 的 `7d063e...726aa`。新 PDF 本地 `pdfinfo` 为 116 页，访问出版者 [WCRF 英文 PDF](https://www.wcrf.org/wp-content/uploads/2021/02/Summary-of-Third-Expert-Report-2018.pdf) 时，对 HTTP 正文流独立 `shasum -a 256` 得同一完整值 `7d063e71452ff99961cd7e8a169862e440b5c02ff88e93c5aab2135c158726aa`。这是**同题同出版物的新恢复版本**，不是旧 PDF 同字节复原；旧页码、图表和逐段相等性仍不能由新文件自动证明。

## 实读第一方记录与范围

| E | 第一方/直接记录及实际读取范围 | 能证明、不能证明 |
| --- | --- | --- |
| E1 | 国家医保局与国家卫健委 [2020-03-02 疫情期指导意见原页](https://www.nhsa.gov.cn/art/2020/3/2/art_37_2750.html)，本轮读网页 L7–47，重点 L19–33。 | 2020 疫情期：获批互联网医院/诊疗资格的医保定点机构，自愿签补充协议后，符合条件的常见病、慢性病复诊**可**纳入支付；统筹地区协议确定具体范围。不能证明 2026 全地区、全项目无条件支付。 |
| E2 | 国家医保局 [医保发〔2020〕45 号](https://www.nhsa.gov.cn/art/2020/11/2/art_53_3802.html)，本轮读 L7–38。 | 同年后续一般化推进仍按地方政策、定点协议、复诊和项目条件；L33 明言药品配送费不纳入。不是对 E1 的无条件放大，也不证明今天某省规则。 |
| E3 | 美国国家医学图书馆 `PubMed/MEDLINE` [PMID 11999539 摘要记录](https://pubmed.ncbi.nlm.nih.gov/11999539/)，网页抓取本轮返回零行；改用其官方 [E-utilities 原始 MEDLINE 文本接口](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=11999539&rettype=medline&retmode=text) 的只读 `curl` 实际读完整约 100 行。题名为 Heilbronn 等 2002 年 `J Am Coll Nutr` 21(2):120–127，DOI `10.1080/07315724.2002.10719204`。 | 45 名超重 2 型糖尿病患者先 4 周导入，再随机 8 周高/低 GI。摘要明确 HbA1c 低 GI 组降幅虽较大但**组间差异无统计显著性**，结论称降 GI 对血糖控制作用很小；低葡萄糖耐量子组 LDL 有差异。NLM 是原研究摘要的直接书目记录，并非出版社全文；期刊全文本轮 403，未读图表、补充数据或方法细节。 |
| E4 | WCRF [2018 第三次专家报告摘要出版者页](https://www.wcrf.org/research-policy/library/diet-and-cancer-report-2018-summary/) 读 L145–169；[出版者 PDF](https://www.wcrf.org/wp-content/uploads/2021/02/Summary-of-Third-Expert-Report-2018.pdf) 读 PDF 页 6 的网页提取 L77–101 与页 45–48 的建议/证据定位；另读 WCRF [现行建议说明](https://www.wcrf.org/research-policy/evidence-for-our-recommendations/about-our-recommendations/) L146–189。 | PDF 页 6 确有 Alan Jackson 序言“遵循建议可降低许多人风险”的预测/倡议表达；出版者现行说明用风险降低与群体关联语言，不是个人癌症预防保证。新 PDF 与官网字节相同，但不证明旧 PDF 同版。 |
| E5 | 商务部等六部门 [商财发〔2018〕486 号原发页](https://www.mofcom.gov.cn/zfxxgk/gkml/art/2018/art_1e2248ade45e4652a12c25d6a45e4f28.html)，本轮读 L41–103、L134–144；市场监管总局 [2025 年保健食品注册备案答复](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/tssps/art/2025/art_d6deb8047bbe477b9d023c4bd27dfaea.html) L24–43。 | 486 号 L49–66 只对清单内、个人自用、符合交易及税收条件的跨境零售进口，不执行有关商品**首次进口**许可批件、注册或备案要求；L70–103 同时列质量安全、风险告知、追溯和平台监管，不存在“跨境渠道免监管”结论。2025 市监答复针对一般保健食品注册备案体系，不能不分渠道地直接覆盖 486 号有限豁免。 |

## 逐 ID、逐主张判定

| ID / C | 正式 MD 主张与登记转写定位 | E 与判断 | 判定 / `confidence` / `use_policy` |
| --- | --- | --- | --- |
| `A49E639618BC` C1 | MD L129–145：疫情期符合条件的互联网复诊服务可纳入医保，需获批、医保定点和统筹地区补充协议；SOURCE L95–111 为同段转写。 | E1 L19–33 原发逐项吻合。转写中的“政策助推板块发展”和医保支付事实是不同命题；本轮不验证投资效果。 | `supported / high / qualified`：仅可归因 2020-03 疫情期政策及其条件；不作个人报销决定。 |
| `A49E639618BC` C2 | 若从 MD L134–152 推导“2026 年任何互联网医院复诊均可医保支付”。 | E1 的“可/条件/疫情期间”和 E2 的地方医保政策、定点协议直接排除无条件外推；未查指定统筹地区的 2026 现行支付目录及服务协议。 | `misleading / high / exclude`：原外推不得沿用；具体支付须按地区、定点机构、项目与服务时点重核。 |
| `8CBF9789DEBC` C1 | MD L612–625、SOURCE L578–590：Heilbronn 45 人 12 周干预，“低 GI 相比高 GI 改善空腹血糖和 HbA1c”。 | E3 证实人数与 12 周总研究期，但随机 GI 比较仅后 8 周；原摘要指出 HbA1c 组间差异未显著，并在结论中说 GI 降低对血糖控制作用很小。转写将整体体重下降/能量限制的前后改善归给低 GI 相对高 GI，且 OCR `HbAlc`、期刊页码 `1202-1271` 等有损。 | `misleading / high / exclude`：该比较性临床效果原表述不得作为营养建议或疗效事实。 |
| `8CBF9789DEBC` C2 | MD L622–627 的“14 项试验 HbA1c 绝对值降低 0.43%”和引文。 | E3 不验证这项 Miller 元分析；MD 中作者、卷期、页码 OCR 受损。原讲义 PDF 不在本资产，无法核表、分母与受试者范围。 | `insufficient / not_assessed / hold`：须找到同版原件和元分析原文后才可重写。 |
| `7CA415CC1CD4` C1 | MD L280–302、SOURCE L259–265：2018 WCRF/AICR 第三次专家报告摘要序言称遵循建议可降低许多人癌症风险。 | E4 官方 PDF 页 6 L77–101 与转写内容相符；这是署名序言的群体性前瞻判断。WCRF 现行说明 L164–179 用“风险下降”而非个人必然不患癌。 | `supported / high / qualified`：可作“2018 年专家报告序言/出版者观点”，不得改写成个人确定性疗效或现时医学处方。 |
| `7CA415CC1CD4` C2 | 如果将 MD L298 的 `ensure less risk` 作为“个人遵循就保证降低癌症风险”。 | E4 页 45–48 的证据/建议是群体风险和综合行为；现行说明建议癌症幸存者同时咨询专业人员。旧 PDF 与新 PDF 指纹不同，未逐页对照。 | `misleading / high / exclude`：保证式表述不可下游使用；医学建议由相关专业人员复核。 |
| `83D024A7FA19` C1 | MD L165–169、SOURCE L131–135：“跨境电商渠道可以绕过线下保健食品监管要求”，并提未获批成分。SOURCE L219–220 更写“直接宣传保健功效”。 | E5 对特定清单/个人自用跨境零售进口设首次进口手续有限豁免，但同时规定质量、平台、交易、告知和追溯责任；市监 2025 答复显示一般保健食品注册备案仍受管。研报措辞省略适用条件且把手续豁免泛化为监管/宣传豁免。 | `misleading / high / exclude`：不得作为跨境销售、进口成分或广告合规指引；任何商品和宣传计划须逐品类、交易模式、现行规则专业核定。 |
| `83D024A7FA19` C2 | MD L165–183：“抖音渠道重要、线上增速很快、年轻女性为主”等 2025 投资判断。 | 登记的 SOURCE 是 OCR 转写，非数据原表；本轮第一方监管页无法验证市场份额、增速和用户结构，亦未获得华福研报原 PDF 或底层平台数据。 | `insufficient / not_assessed / hold`：只可记录为研报历史观点，不能当 2026 市场事实。 |

## 权利、敏感与时效边界

- 四项正式资产均 `internal/review`。A1、A4 是证券研究报告转写；A2 是来源身份未确认的糖尿病营养讲义 OCR；A3 的 PDF 为 WCRF/AICR 出版者材料。登记元数据所写 `local_knowledge_use_authorized` 只支持本地使用，**未见**对外转载、长段复制、商业再分发或把图表纳入公开产品的许可。A4 转写 L150–157 还有第三方社群广告/水印，不能把它当出版者原页。
- 四项均不含本次读取范围内的个人病历、身份号等个体敏感信息；但 A1 涉医保待遇，A2/A3 涉疾病和营养，A4 涉保健食品监管与潜在健康功效，均属高影响使用。A1/A4 还涉及政策适用，A4 同时有投资建议。报告保留 `hold/exclude` 的专业审查边界。
- A1 政策原页是 2020 疫情期文件，E2 是同年后续一般化文件；本轮未验证 2026 指定统筹地区、医院协议和是否有更晚修订。A2 核的是 2002 年原研究摘要，不能外推当前糖尿病临床指南。A3 2018 PDF 经官网字节核对，但旧 PDF 未恢复；WCRF 网站现行说明不是旧版逐页同文证明。A4 2018 跨境通知加 2025 市监答复用于指出泛化错误，不完成 2026 个案合规审查。

## 未核范围和下一动作

1. A1：按实际省市统筹地区、定点机构、服务项目和就诊日，查当地医保局现行支付条款与签约名单；证券研报原 PDF 及原发/再传播权利仍未核。
2. A2：恢复同版讲义原 PDF 页 32，核 OCR 图表；取得 Heilbronn 期刊全文和 Miller/Wolever 实际论文，复核研究设计与数值；交临床营养专业人员审读后方可形成新卡。
3. A3：把新恢复官网 PDF 当 2018 报告的独立原始证据；旧 PDF `7ca415...77f29` 的差异、页码和图表须另行对照。若需传播图表/长文，先查出版者许可；专业医学建议需按当次 WCRF 更新及适用人群复核。
4. A4：先锁具体商品、成分、清单税号、交易模式、广告内容和销售地，再由合规责任人查现行跨境、食品、广告及平台规则；不得按“绕过监管”执行。需原华福研报 PDF 与平台原始数据才能判断其市场数字。

本报告只新增治理证据。未修改四张正式卡、登记 SOURCE、索引、r08、状态、访问级别、数据库、向量或运行时；未自动激活知识。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-evidence source_hash=sha256:2501d8fd492fe60a5286c7287dcd883cf575e568276f2591e589c44ad2c378d3 freshness_status=current supersedes=none superseded_by=none -->
