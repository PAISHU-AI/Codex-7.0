# 健康 559 r15→r16 A 组：五项来源与代表主张有界核验

核验日：2026-09-26（Asia/Shanghai）。知识库唯一负责人 PAISHU；执行 CIO A 组；`mutation_authority=false`。唯一有效选择 `HEALTH_R15_NEXT15_SELECTION__20260926.md` 的当前实算 SHA-256 为 `feda116ddef543a5be738cc092b1e89f85663eb6314a04f4b44a4ba4176d7347`；前态 `HEALTH_559_EVIDENCE_COVERAGE__r15__20260926.json` 的当前实算 SHA-256 为 `353cc09703c8f8c7ff8394bfaa567ad91341fa68292cd210e27a255cdc65928b`。只覆盖表列五个完整 ID；不改正式知识、登记 SOURCE、四大索引、状态、访问级别或派生服务。

## 共同方法、排重与证据边界

- 对每项的正式 MD 和已登记 SOURCE 转写 MD 逐字节重新计算 SHA-256，五组均与 r15 record 的路径和指纹相符（下表）。五份历史原 PDF 在正式来源卡中均记为已删除；本轮 **SOURCE 真实字节是现存转写 MD，不是历史 PDF**。正式 MD 来源卡的旧 PDF 指纹、转换页数是历史记录，本轮不能重算原 PDF 指纹、重验旧页数/图表或确证现有在线 PDF 与其同版。实际在浏览器打开的在线 PDF 页数若出现于下文，标明只是在线阅读器所报，不是已下载文件 SHA。
- 选择表的去重机器预筛不代替事件层核验。本批 A01 虽是另一个完整 ID、另一个券商快评，但与已核 `KB-71-HEALTH-REPORT-7FE37C80742C` 共用珀莱雅 2019 年合资事件；详见旧 [r12 A 组专项](HEALTH_R12_NEXT15_A_SOURCE_CLAIM_AUDIT__20260926.md) 第 39 行，旧报告当前实算 SHA-256 `343c9e8ec8ea230df306a1207e232316e77ef52da9bc33e62011dd6db1025d68`。本轮不重复把同一珀莱雅公告计为新一方版次或新独立主张。
- 本轮只把实际打开的政府/统计局正文算作可读一方证据；搜索摘要和第三方托管同题 PDF 均仅作身份/风险线索。高影响医学、金融、法律命题不标 `usable`。`insufficient` → `confidence=not_assessed/use_policy=hold`；历史观点/预测若未到或缺可操作检验口径 → `not_factual/not_assessed/not_applicable`；经确定的原表述口径误导 → `misleading`、原表述 `exclude`。
- 五份均保持 `review/internal`、正式 `last_verified_at=null`。本报告不核全文现时适用性、旧 PDF 原字节、商业复用权或 PAISHU 的正式接受；“已审权利风险”不等于“已获得许可”。

| 组 / 完整 knowledge_id | 正式 MD：`knowledge-retrieval/` 内相对路径；实算 SHA-256 | 登记 SOURCE：仓库根相对路径；实算 SHA-256 |
| --- | --- | --- |
| A01 `KB-71-HEALTH-REPORT-22627E30914D` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/珀莱雅事件点评-设立合资公司-探索中高端抗衰护肤市场-22627e30914d-32fc99ac3517__20260917.md`；`c2dac40ff2f1fcd2e414da200ba3e840bfe425d4ca901c1ca77230ef49ba3013` | `SRC-20260917-001-0413`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/珀莱雅事件点评-设立合资公司-探索中高端抗衰护肤市场-22627e30914d.md`；`ee33b8369f3f85333854cd81be807f3df335243e792158fe954354185eab9a04` |
| A02 `KB-71-HEALTH-REPORT-74B77D7B546B` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/贵州德富林医康养旅示范基地-总投约160亿元-74b77d7b546b-c38440102bee__20260917.md`；`136883cd2ac73f7ae8c1e952b37718e494a8599faef98149136c31813cb583b9` | `SRC-20260917-001-0478`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/贵州德富林医康养旅示范基地-总投约160亿元-74b77d7b546b.md`；`d03a3ea61b21c1e8910d4694b59526748698548897100aa37e1c3ea9b07aa020` |
| A03 `KB-71-HEALTH-REPORT-99A69816808F` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西部证券-养老产业踏草夕阳间-老龄化加速时代的产业新机遇-99a69816808f-de476cbd2ea1__20260917.md`；`b2b1146c1eaf1e0dfb1129ee3810eba88ed8ba7c573dcec97f810df3e8ece64d` | `SRC-20260917-001-0476`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/西部证券-养老产业踏草夕阳间-老龄化加速时代的产业新机遇-99a69816808f.md`；`9f6395293c7fd4a7a69c6e9874a770ef2f66675ecabb995a9cd6c35b9af558df` |
| A04 `KB-71-HEALTH-REPORT-8BD9A20D52C1` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/信达证券保健品行业洞察及重点公司推荐-8bd9a20d52c1-402f1f72dab8__20260917.md`；`009b853e3572dc3c1c235a2287913d0a49b5d0f5359271e32ac4fcd519c2d972` | `SRC-20260917-001-0172`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/信达证券保健品行业洞察及重点公司推荐-8bd9a20d52c1.md`；`5d355048fd5f8f10f419789e8b52c37a8de1af09ad6cffb869fd09b3b25078bc` |
| A05 `KB-71-HEALTH-REPORT-70410138B90B` | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/食品饮料行业-奶粉提价显现-保健品持续高增-2018年4月阿里系线上数据解析专题报告-70410138b90b-7c710c558063__20260917.md`；`602564dfe66027f4c1bbdf923c8e6ce6de30d3923b5f5575e269325da82898c9` | `SRC-20260917-001-0523`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/食品饮料行业-奶粉提价显现-保健品持续高增-2018年4月阿里系线上数据解析专题报告-70410138b90b.md`；`6d574c2678a7de6b1b23866704a1a097b4e100dd3d24a1fb2765c5d5faa9574d` |

## A01｜珀莱雅合资事件：独立报告身份，不重复事件证据

- 来源身份：本 ID 的正式 MD 123–134 行保留国元证券署名快评《设立合资公司，探索中高端抗衰护肤市场》，报告日 **2019-11-06**；转写自述历史 PDF 为 3 页，但原 PDF 缺失，本轮未下载可校验同版文件。它不是旧 r12 核过的国信证券快评，两个完整 ID 的文件/来源指纹不同，却指向同一珀莱雅与 PRIMA-DERM/Singuladerm 合资事件。
- **C-A01-1（事件，重复层）**：本转写 129–134 行称“拟共同投资设立”“珀莱雅拟出资 106 万、占 53%”；旧 r12 专项第 39 行已实读珀莱雅 2019-059 发行人公告，区分协议签署与公司成立。此处只引用旧证据作**事件碰撞/口径约束**，不再次计为新独立外核。对“截至公告日已成立/已运营”的误读，旧一方正式公告明确不支持。`verdict=partial; confidence=medium; use_policy=qualified` 限历史拟投资与签约；实际设立、交割、并表不在本轮新增证据范围。
- **C-A01-2（不同代表主张）**：本国元报告 136–147 行另称胜肽抗衰功效、抗衰功效市场近 6 成及未来“潜力”。这不是旧公司公告能证明的内容；本轮未取得 GfK 调研分母、具体产品注册/功效试验或该券商的同版原件。市场份额与产品效果 `verdict=insufficient; confidence=not_assessed; use_policy=hold`；未来潜力属历史分析师判断，不能冒现时业绩。
- 权利：国元券商研报的商业重发/外部转发权未见许可；旧珀莱雅公司公告也不授他方报告版权。仅内部局部证据，正式 `review` 保持。

## A02｜贵州德富林医康养旅：标题金额不能冒实际投资

- 来源身份/可读性：正式 MD 5、27 行的“总投约 160 亿元”只在标题，正文第 3 页转写 147–162 行似含“项目备案证明”，但主体名称、项目编号、备案金额/日期、主管机关均 OCR 严重失真；第 2 页 135–139 行又是资料社群推广插页。全部 33 页为历史 OCR 转写，原 PDF 已缺，无法目视核验盖章、表格和真实页数。当前未定位到同项目的项目业主或贵州政府可读一方备案/投资完成正文；近似“医康养”项目与本项目不可混用。
- **C-A02-1（项目身份/规模）**：“贵州德富林示范基地约 160 亿元”的名称、主体、金额只由文件名给出，无法区分**拟投资、项目备案计划总投资、合同额、实际到位资金和完成投资**。`verdict=insufficient; confidence=not_assessed; use_policy=hold`。搜索未定位不等于项目不存在；也不能用标题金额核算区域经济影响。
- 权利：发行机构和文件日期均未核，备案证明/项目材料可能有第三方或未公开内容；外发、商业再用权未见授权。需要原备案机关记录/清晰签章页与实际投资披露，才可再做身份和金额核验。正式 `review/internal` 保持。

## A03｜西部证券 2023 老龄化专题：历史人口数与未来市场拆开

- 来源身份：本转写 123–180 行为《踏草夕阳间》“养老产业系列研究之一”，分析师边泉水/宋进朝，报告日 **2023-02-11**（179–180 行）；旧 PDF 来源卡转写页数 17，仅作历史转换记录。网上第三方目录虽也列同题 17 页，不等于发行者受控原件或 SHA 同版，故 `first_party_same_version=null`。
- **C-A03-1（窄历史人口事实）**：转写 145–148、275–280 行称 2021 年中国 65+ 占比首次超过 14%，2022 年进一步到 14.9%。实际读取国家统计局 [2021 年国民经济和社会发展统计公报](https://www.stats.gov.cn/english/PressRelease/202202/t20220227_1827963.html) 第 66–77 行，2021 年末 65+ 为 20056 万、14.2%；再读[2022 人口解读](https://www.stats.gov.cn/sj/sjjd/202302/t20230202_1896742.html)第 60–64 行，2022 年末 65+ 为 20978 万、14.9%。`verdict=supported; confidence=high; use_policy=qualified`，仅作各自年末全国人口统计，不当 2026 现值或“养老消费市场规模”。
- **C-A03-2（预测/商业机会）**：转写 153–174 行把 2030 失能老人或超 7700 万、2030/2040 护理需求 3.1/6.6 万亿、2035 65+ 比重超 25%、2030 健康服务业 16 万亿元目标等分散预测/政策目标并列。原始模型、样本/价格、币值、政策目标效力和现时修订未逐项核；它们均**不是已实现事实**。`verdict=insufficient; confidence=not_assessed; use_policy=hold` 对具体可检验数字；“增长机遇”属于分析师观点，不授投资用途。
- 权利：第三方流传本不能代替西部证券再用许可；正式源卡外部传播权未核。保持 `review/internal`。

## A04｜信达证券 2020 保健品研报：政策事件可核，市场货币单位冲突

- 来源身份与权利：正式 MD 123–125、168–172 行是信达证券署名、2020-01-13 报告。实际打开[信达证券制作、第三方托管的 PDF](https://stock.tianyancha.com/qmp/report/2/5959907deaabcf74ab7b68e236e97e99.pdf)，在线阅读器报 **46 页**，与登记转写历史记载的 47 页不一致；未下载 PDF，无现时 PDF SHA，也不能用同题视作原 PDF 同版。可读 PDF 第 45 页末免责声明（网页 1811–1824 行）明确限签约客户，未经书面同意不得翻版、复制、发布、转发或引用；当前第三方可访问不等于获得商业再用权。保留本地内部审阅，不外发全文。
- **C-A04-1（历史监管事件）**：转写 185–187 行称 2019 年发生整治“保健”市场百日行动。实际读取市场监管总局[2019-04-28 发布会正文](https://www.samr.gov.cn/xw/xwfbt/art/2023/art_bd9bfd42e85b471aafbfa8c307d38b51.html)第 2–4 行，行动于 2019-01-08 开始并由 13 部门推进；商务部[2019 年第 26 号公告](https://www.samr.gov.cn/jjj/gfzxydjcx/art/2023/art_773ef8c7de3e4ba68b75695c5eac8e60.html)第 16–18 行亦记相应直销复核。`verdict=supported; confidence=high; use_policy=qualified`，仅限**2019 年监管行动确有其事**；不证明行动造成行业增速“下滑至 2.1%”的因果量化。
- **C-A04-2（市场预测与单位）**：转写 170–172 行（可读 PDF 第 2 页/网页 16–18 行）称 2019 中国保健品规模 1785 **亿元**，接着说 2023 年 2285 **亿美元**；同一 PDF 第 6 页图 1 的题注（网页 180–198 行）却写“中国保健品市场规模（亿元）”。在没有欧睿同口径原表/更正说明时，原句货币单位相互冲突。若把 2285 亿美元当已核 2023 中国规模，`verdict=misleading; confidence=medium; use_policy=exclude` **仅针对原句的可传播数字单位**；不擅自把“美元”改成“元”，亦不声称已核真实 2023 数。2019 的 1785 亿元、2.1% 以及监管因果 `verdict=insufficient; confidence=not_assessed; use_policy=hold`。
- **C-A04-3（投资评级）**：“看好”与“较好投资时点”为 2020 分析师观点，不是当前收益/买入建议；PDF 第 45 页免责明确为出具日观点、非面向公众。`verdict=not_factual; confidence=not_assessed; use_policy=not_applicable`。正式 `review/internal` 保持。

## A05｜中信 2018 阿里系数据：同数异报告不等于独立底表

- 来源身份：本转写 140–143、201–210 行为中信证券研究部戴佳娴/方振署名的 **2018-05-08**“2018 年 4 月阿里系线上数据”专题；第 2 页 248–260 行有“知识服务社群”插页，说明转写混有第三方分发痕迹。历史 PDF 卡称 16 页但本轮原 PDF 已缺，未取得中信发行者受控同版原件或当前实测 SHA。
- **C-A05-1（历史线上销售数字）**：转写 169–173 行称 2018 年 4 月“保健品行业阿里系线上销售额 14.11 亿、同比 +42.5%”。实际打开另一个[国信证券署名的 2018 年 4 月阿里系研究 PDF](https://pdf.dfcfw.com/pdf/H3_AP201805111141680316_1.pdf)，在线阅读器报 **44 页**，其正文也出现 14.11 亿、+42.5%，但两券商均使用**阿里线上数据这一可能相同底层来源**，既不等于阿里平台原始交易表，也不是互相独立的样本观测；两份 PDF 均由第三方托管。未找到可实读阿里/数据供应商 2018-04 的字段定义、退款/刷单处理、全网/淘宝/天猫纳入范围及原数表。`verdict=insufficient; confidence=not_assessed; use_policy=hold`，不可将此数当全国保健品销售额或 2026 趋势。这里不把同数异报告计为 `direct_external_subclaim=true`。
- **C-A05-2（“持续高增”与奶粉提价）**：从一个月同比外推长期增长、从部分品牌/均价推断婴儿奶粉普遍提价（转写 163–173 行），需要同口径连续月份、品牌权重、促销与价格数据；本轮均未取得一方底表。`verdict=insufficient; confidence=not_assessed; use_policy=hold`；报告的 2018 投资评级亦不能当现时建议。
- 权利：中信报告版权及数据供应商再用条件未核；现可读的国信研究 PDF也不授中信 PDF 的外发许可，正式 `review/internal` 保持。

## 机器汇总（`true` 仅表示局部审过；不代表全文有效、同版或获许可）

| knowledge_id | direct_external_subclaim | first_party_same_version | rights_risk_reviewed | identity / claim / rights 定位 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-22627E30914D` | `null`（旧 r12 已审同一珀莱雅事件；本 ID 新抗衰份额/功效未证） | `null` | `true`（券商权利未核） | A01 段；旧 r12 A 组第 39 行 |
| `KB-71-HEALTH-REPORT-74B77D7B546B` | `null`（无可读项目/备案一方正文） | `null` | `true`（发行身份和再用权未知） | A02 段及正式 MD 147–162 行 |
| `KB-71-HEALTH-REPORT-99A69816808F` | `true`（仅 2021/2022 年人口历史统计） | `null` | `true`（券商再用权未知） | A03 段，国家统计局正文指定行 |
| `KB-71-HEALTH-REPORT-8BD9A20D52C1` | `true`（仅 2019 百日行动历史事实） | `null` | `true`（PDF 第 45 页禁止未授权转载） | A04 段，可读 PDF 网页 1811–1824 行 |
| `KB-71-HEALTH-REPORT-70410138B90B` | `null`（同数异券商报告但底层阿里数据未读） | `null` | `true`（券商及数据供应商再用权未知） | A05 段，正式 MD 169–173 行 |

本轮 direct 仅 A03/A04 两个 ID；同版原 PDF 0/5；权利风险已审 5/5，权利许可 0/5。全部五项 `review/internal` 不变。下一门是取得项目备案、统计/电商底表和发行方同版/授权文件，并完成全文适用性、敏感级别及 PAISHU Owner 接受；本报告本身不触发正式激活、向量/数据库写入或外部发布。

<!-- PAISHU_META created_at=2026-09-26T23:14:03+08:00 updated_at=2026-09-26T23:14:03+08:00 last_verified_at=2026-09-26T23:14:03+08:00 authority_scope=project source_hash=sha256:353cc09703c8f8c7ff8394bfaa567ad91341fa68292cd210e27a255cdc65928b freshness_status=blocked-review supersedes=none superseded_by=none -->
