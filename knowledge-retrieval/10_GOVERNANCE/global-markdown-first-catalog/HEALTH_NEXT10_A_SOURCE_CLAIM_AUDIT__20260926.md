# HEALTH_NEXT10 A 组四 ID 来源与主张审计

- 审计日期：2026-09-26（Asia/Shanghai）；`paishu-cio-agent`；`verifying-information-sources` `audit/high`；`mutation_authority=false`。
- 输入冻结：`HEALTH_NEXT_WAVE_SELECTION__20260926.md` SHA-256 `d87ef62d969423398e247ccac3c5273b8ba84f65dddc23ad2e7245c7e33b2151`；r08 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。仅处理该简报 01–04 的四个完整 ID。
- 四卡仍是 `review/internal`、`last_verified_at=null`。本审计只核代表主张及必要邻段；`use_policy` 是证据使用建议，不改变卡片状态、检索或发布资格。金融高影响主张不标 `usable`。

## 实算文件指纹与材料层级

下表正式 MD 路径均从 `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/` 起，SOURCE 路径均从同资产 `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/` 起。4/4 MD 与 4/4 SOURCE 真实字节 SHA 对照冻结简报和资产 `SOURCE_INDEX.md` 相符。SOURCE 只是历史 PDF 的派生转写，登记 hash 不等于原 PDF hash。

| 完整 ID | 正式 MD 文件及实算 SHA-256 | 已登记 SOURCE ID、文件及实算 SHA-256 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-A6154BDDC0B6` | `三真康复-2017年年度报告-a6154bddc0b6-c07a36153414__20260917.md` — `3ced4e66d1cdeed6743fd7e7ea85dfc09dd7a4d3df335b3a14ee5ffbe6da5ab2` | `SRC-20260917-001-0091` `三真康复-2017年年度报告-a6154bddc0b6.md` — `6adad96bc06c523e7a6dd909d98ed05f75ef36b066d56602f92ff036cbeb40ef` |
| `KB-71-HEALTH-REPORT-4725EB855D62` | `健来福-833593-营养保健品零售领先企业-4725eb855d62-11cc1e35c152__20260917.md` — `edc5d8e1b6165f2fa30365ccedd49d4cd7ea0bed55ba727d4a60569ae61f79c7` | `SRC-20260917-001-0178` `健来福-833593-营养保健品零售领先企业-4725eb855d62.md` — `fd5c1383985644320ae3ca04f931aa3333bfb1bbcb15193fd24d4b3ef75fc87c` |
| `KB-71-HEALTH-REPORT-70EA714B9AA2` | `2024Q1机构投资者的资产管理-北欧四国养老基金资产配置与投资运营情况研究-NIFD-2024-28页-70ea714b9aa2-0d02178e989b__20260917.md` — `ec690f7ce1bae4f469c7328569a20beefd8a3cad47d6330b4a5f0f75ab659fed` | `SRC-20260917-001-0063` `2024Q1机构投资者的资产管理-北欧四国养老基金资产配置与投资运营情况研究-NIFD-2024-28页-70ea714b9aa2.md` — `bd0e6e235377f346e95af46ce80c84506f8bf644f4debd1e0c3d95f2f28a9212` |
| `KB-71-HEALTH-REPORT-CB6F45307E9B` | `2024中国个人养老金发展报告-南方基金-2024-34页-1-cb6f45307e9b-985ab56140d3__20260917.md` — `9bd2c0ded7e6f5ea527f3c912649e1a7a1e7203b71b0490a3af7cb367367fa47` | `SRC-20260917-001-0065` `2024中国个人养老金发展报告-南方基金-2024-34页-1-cb6f45307e9b.md` — `d3d6cbb8f32ac6189fcbe844c5d08d3367e88a8d199f7e656d3f2ce66a87e763` |

已登记 SOURCE 的共同限制：四份转写 L50–57 左右均标识原本地 PDF 已删除、只保留 Markdown 与历史 PDF 指纹。A1/2/3/4 旧 PDF 内嵌 SHA 分别为 `a6154bddc0b6983da128a518c2fc5557f8e97e5f9a03d0769dc2859524bcd554`、`4725eb855d62553d94142a727c48a144a124a52e3033ec85abf5c1cc56e0241a`、`70ea714b9aa26acf9d837f513c885ae44aa415a9bb8dd5b6f84dfae7880647d6`、`cb6f45307e9b741f488ed8c550e067ed9ae6776ef4f8d89ae1ac456acad341e3`。本轮找到的同题在线 PDF 均不自动等于这些旧字节；A1 第三方托管 PDF HTTP 流 SHA 为 `6b7b0af31d63ddfd85f2ef3893bd6716944cb7d098c9583988c7a1324812fabd`，A2 为 `62ae95c4e4c72c27a7bd0807eca7d297fa293704054409cb9b409f961d28d2a2`，均与旧指纹不同。版次差异或重制原因未核，不能声称旧 PDF 原页已恢复。

## 实读外部证据及边界

| E | 来源、URL、实际读取范围 | 可证范围 |
| --- | --- | --- |
| E1 | 湖南三真康复医院股份有限公司撰写的 [2017 年年报 PDF，天眼查镜像](https://stock.tianyancha.com/an/81654b166ae1e0789b36f806b64d29bd.PDF)，网页 PDF 提取页 3–4、行 66–100，特别页 4 L72–80。正式 MD 读 L1–65、L194–265；登记转写读 L165–180 及来源卡。 | 年报原文确写未来计划不构成投资者实质承诺；镜像是公司披露文本的第三方托管，不是已核全国股转系统原发 URL。不能证明 2026 公司经营、医院资质、具体未来计划已实现，也不证明镜像与旧 PDF 同版。 |
| E2 | 广东健来福 2016 年年报（公告编号 `2017-014`）[企查查 PDF 镜像](https://qccdata.qichacha.com/ReportData/PDF/5875787d7081f44d2bc056c1e3f6a45b.pdf)，网页 PDF 提取页 11–13、L257–299、L338–354。正式 MD 读 L1–65、L258–290；登记转写读 L229–237。 | 公司年报在页 11 L262、L282 列 2016 营收 `206,498,649.93` 元、2015 营收 `84,534,443.20` 元、同比 `144.28%`；直接作为**公司历史披露**，非独立审计意见的全部核验。镜像不是股转系统原发，不能由文件标题“领先企业”推知行业排名。 |
| E3 | NIFD 杜邢晔、文潇署名研究稿的 [Runwise 第三方 PDF 镜像](https://runwise.co/wp-content/uploads/2024/07/%E5%88%9B%E6%96%B0%E7%A0%94%E6%8A%A5%EF%BD%9C2024Q1%E6%9C%BA%E6%9E%84%E6%8A%95%E8%B5%84%E8%80%85%E7%9A%84%E8%B5%84%E4%BA%A7%E7%AE%A1%E7%90%86%E6%8A%A5%E5%91%8A_%E5%8C%97%E6%AC%A7%E5%9B%9B%E5%9B%BD%E5%85%BB%E8%80%81%E5%9F%BA%E9%87%91%E8%B5%84%E4%BA%A7%E4%B8%8E%E6%8A%95%E8%B5%84%E8%BF%90%E8%90%A5%E6%83%85%E5%86%B5%E7%A0%94%E7%A9%B6-NIFD.pdf) 读 PDF 页 0–3、网页 L0–71；正式 MD L1–65、L233–260，登记转写 L199–209。另读基金第一方 [挪威 GPFG 2023 年报](https://www.nbim.no/en/news-and-insights/reports/2023/annual-report-2023/web-report-annual-report-2023/) L100–114、[基金基准说明](https://www.nbim.no/en/investments/benchmark-index/) L160–169，及 [丹麦 ATP 2023 年报](https://www.atp.dk/en/dokument/atp-group-annual-report-2023) PDF 页 20 的 L1204–1257。 | 镜像报告确有“参考组合收益随全球资本市场、较可预期”的作者判断；NBIM 确有指定基准及年回报波动/相对基准表现，ATP 确述对冲与风险安排。这些一方基金资料只支持其各自机制/某年表现，**不证明**跨基金比较的预测力、风险优势或适用于中国养老金。NIFD 官方原发 PDF 未取得。 |
| E4 | 南方基金 [2024 可持续发展报告 PDF 原发](https://www.southernfund.com/main/files/esg/%E5%8D%97%E6%96%B9%E5%9F%BA%E9%87%912024%E5%B9%B4%E5%8F%AF%E6%8C%81%E7%BB%AD%E5%8F%91%E5%B1%95%E6%8A%A5%E5%91%8A.pdf)，网页读取超时；随后只读 `curl` 流送入捆绑 `pypdf`，实际提取其 PDF 第 30 页相关段落。另读联合发布方 [21 世纪经济报道原站发布报道](https://www.21jingji.com/article/20241212/herald/3d690305269310a80f7c22280c11a9d0.html) L10–23。正式 MD L1–65、L545–595；登记转写 L516–540。 | 南方基金自述报告基于其客户数据及 3 万余名线上受访投资者，于 2024 年 12 月在基金业年会发布；21 财经报道印证发布事件。两者均**没有**给出目标“理财经理认为未缴费原因”那一表的题项、数值、分母或抽样方法。第三方转载页面是线索，不作为表格证据。 |

## C 主张、判定和使用限制

| 完整 ID / C | 规范化主张与定位 | E 对照与判定理由 | `verdict / confidence / use_policy` |
| --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-A6154BDDC0B6` C1 | 2017 三真康复年报声明未来计划非投资承诺（正式 MD L200–208；SOURCE L166–174）。 | E1 同一声明在公司署名的年报页 4 可读；限定为 2017 披露文本，非计划兑现。 | `supported / high / qualified`：只能带年报/年份/镜像来源归因。 |
| 同 ID C2 | 从该 2017 年报推断三真康复 2026 年仍按其中计划经营或拥有现时医院/医保资质。 | E1 不覆盖后续报告或医疗许可。报告自身明确区分预测与承诺；本轮未取得 2026 公司/主管部门原发状态。 | `insufficient / not_assessed / hold`：不生成当前资质、运营或服务承诺。 |
| `KB-71-HEALTH-REPORT-4725EB855D62` C1 | 健来福 2016 营收约 2.06 亿元，同比 144.28%（MD L268–273；SOURCE L231–237）。 | E2 公司年报原表为 206,498,649.93 与 84,534,443.20 元；计算 `(206498649.93/84534443.20−1)×100≈144.28%`。两位小数与披露一致。 | `supported / high / qualified`：仅作“公司 2016 年年报披露”，不作 2026 业绩或投资推荐。 |
| 同 ID C2 | 标题“营养保健品零售领先企业”可证明行业领先及当前持续高增长。 | E2 只提供单公司历史财务与券商评价，没有行业可比样本或 2026 年数据；标题是研报定位。 | `insufficient / not_assessed / hold`：不得作为排名、竞争优势或未来收益事实。 |
| `KB-71-HEALTH-REPORT-70EA714B9AA2` C1 | NIFD 2024 研究认为参考组合收益随全球市场、较可预期（MD L237–242；SOURCE L203–208）。 | E3 第三方镜像 PDF 页 3 原稿文字同义；可证明**作者表达过**该判断。NIFD 原发 URL 未取得，镜像旧版 SHA 未配；基金一方材料未给“可预期性”可量化定义。 | `partial / medium / qualified`：仅可写“2024 NIFD 署名报告镜像中的研究观点，原发版次待核”；不能写成投资规律。 |
| 同 ID C2 | 参考组合能稳定预测或保证北欧及中国养老金收益。 | E3 的 NBIM 2023 结果与基准、ATP 风险/对冲安排不能支持跨基金、跨期保证；未完成 Keva/AP 同口径与反事实对照。 | `insufficient / not_assessed / hold`：不得生成配置或投资建议。 |
| `KB-71-HEALTH-REPORT-CB6F45307E9B` C1 | 南方基金于 2024 年发布《中国个人养老金发展报告》（MD L1–65）。 | E4 南方基金本身 PDF 第 30 页与联合发布方报道 L10–20 一致；仅证明发布与概括方法，不验证受访表。 | `supported / high / qualified`：可作 2024 出版事实，明确是发行方自述与合作媒体报道。 |
| 同 ID C2 | “理财经理认为客户开户未缴费原因”表可给出各选项总数和比例（MD L550–573、特别 L563；SOURCE L516–540）。 | 正式 MD 与 SOURCE 表体均为 `/gid...` 字形编码，题项和数字不可读；E4 两个第一方来源未给目标表、样本和分母。 | `insufficient / not_assessed / hold`：所有比例、原因排序、代表性及行为推断均不得采信。 |

## 权利、敏感与时效

- 登记 SOURCE 均为 `internal` 的第三方作品转写；历史本地 PDF 已在既有记录中标注删除。对外转载长段、图表、研究报告或商业复用的授权未见，不能把本地持有、公开镜像或机构署名解释为再发布许可。A1 年报、A2 公司年报、A3 NIFD 与基金年报、A4 南方基金报告的版权分别归各发行者/权利人，具体许可未核。
- A1 涉医疗机构经营与潜在诊疗风险，但本代表句不含患者资料。A2 历史财务为公开公司级数据；A3/A4 涉养老金金融决策。A4 的原调查可能含受访者数据，当前只读到聚合标题和不可解码 `/gid`，未读取或输出个人级调查记录。
- 2017/2016 经营数据只能锁原报告期；2024 NIFD 模式评价与南方基金受访表不能充当 2026 市场或个人投资事实。旧 PDF 字节与找到的第三方镜像不同，不能用“同题”消除版次风险；`review_due_at` 到期意味着待复核而非自动失效。

## 未核范围与下一步

1. A1/A2：通过全国股转系统或公司披露入口定位精确公告编号与原发文件，核旧 SHA/版次差异及后续年报。需要当前公司、医疗或医保状态时另核对应主管部门/公司原发。
2. A3：取得 NIFD 官方原发 2024Q1 PDF，按正文、图表、参考文献和旧 SHA 对齐；按相同期间、币种、基准和风险指标读取 GPFG、ATP、Keva、AP 的各自原始年度材料，再判“可预期性”。
3. A4：取得南方基金/21 世纪经济报道正式发布的原调查 PDF 或原始可视表格，核理财经理样本、题项、分母、缺失值和多选百分比。现有 `/gid` 文本不能逆猜；任何新同题 PDF 先核版本/旧 SHA，再决定是否可作独立新证据。

本文件为唯一新增治理证据；正式 KB、SOURCE、四索引、r08、状态、访问级别、数据库与向量均未改动，四卡未自动 `active`。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-evidence source_hash=sha256:d87ef62d969423398e247ccac3c5273b8ba84f65dddc23ad2e7245c7e33b2151 freshness_status=current supersedes=none superseded_by=none -->
