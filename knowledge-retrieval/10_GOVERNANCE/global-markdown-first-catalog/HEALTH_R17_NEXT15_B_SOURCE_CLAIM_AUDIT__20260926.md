# 健康 559 r17→r18 · B 组五项来源、代表主张及权利风险审计

- 实际写入业务日期：2026-09-26（Asia/Shanghai）；知识库唯一负责人 PAISHU；`mutation_authority=false`。冻结 [r17→r18 选择](HEALTH_R17_NEXT15_SELECTION__20260926.md) 真 SHA-256 `285e928d784b88992e450bb8a6fd70a01436631d17f90da8f11179bce293bd2b`，[r17 JSON 前态](HEALTH_559_EVIDENCE_COVERAGE__r17__20260926.json) 真 SHA-256 `842679791e6f37c7b6f52aa3b52e3668346938f1ac6ff9b4927f44ae855e0647`。
- 仅核下列五个完整 knowledge_id 的来源身份、代表主张、时点及权利，不作全文有效性或正式激活。五份当前均 `review/pending_review/internal`、`last_verified_at=null`；本次不改正式 MD、登记 SOURCE、四索引、状态、密级、数据库、向量、Provider、Portable、Live 或 Current。
- 从当前文件真实字节重算 5/5 正式 MD 及 5/5 登记 SOURCE 转写 SHA 均与 r17 record 相符；五个历史 `source_path` PDF 逐路径实查均缺失。转写页数和原 PDF SHA 只属旧转换记录，本轮未重新测旧原件页数/指纹；在线新版或同题网页不得冒充旧 PDF。B07 与尚未审的 `KB-71-HEALTH-REPORT-ADDCD8585EEF` 为同底层转写，后者**不算第二个发行方版次或本批新审**。

| 完整知识 ID / SOURCE ID | 正式 MD 当前真 SHA-256 | 登记 SOURCE 转写真 SHA-256 | 历史转写页数标签 / 原 PDF |
| --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-5833CAFAFB4A` / `SRC-20260917-001-0309` | `5bfa8ed7400e4a21dc2f42d103f62e2783a0129dab070d81e8446e53f1ad30da` | `9e9c5195ebb3f3139b682ed9c61a392a6e9d377a72330ec6a372cb7bfc40b1bd` | 17、全 OCR / 缺失 |
| `KB-71-HEALTH-REPORT-6754655AB52C` / `SRC-20260917-001-0440` | `997d8e38d4442fe6cd202729c716f717a9d2b270d20cacd1021e8add9384374d` | `6aaeddf6c036ec47a681767e4ccd6ace1a793a4bf84d94630d50a7886edde025` | 20、全 OCR / 缺失 |
| `KB-71-HEALTH-REPORT-9A14A1DCF62C` / `SRC-20260917-001-0013` | `f4547e8d0850d16e989e8a663170d5a9d90cb2a7eb203306f7b6058c63c9b80a` | `7e623841a14330559e658b5782ac7b5adb5f414fc0f787d095370b968246675b` | 42、40 页 OCR / 缺失 |
| `KB-71-HEALTH-REPORT-970B816F96E5` / `SRC-20260917-001-0175` | `7f66a0d078b1275ee7e76c4cb401792a67cc8ce6ad38e57c8a23797ca83c0b89` | `7e69b772d4459c2384f635f2f0ffd0a7f71c56488a5daa347fc4b4b9e7f41dc3` | 118、116 页 OCR / 缺失 |
| `KB-71-HEALTH-REPORT-A1B1CFE58191` / `SRC-20260917-001-0159` | `79e9622891abdb13ad253ef5b7c81742fbf8b5cdd8d17d59468a10b42404c0b2` | `b857459c5a8797c59b56e9989d6da3072de377a9bfb7f0710bccbdfe7ccfa88c` | 47、全 OCR / 缺失 |

路径严格依 r17 JSON 的 `path` / `source_links[].path`。下文行号指登记 SOURCE 转写的物理行，不是未经重取的 PDF 真实页码。

## B06 `KB-71-HEALTH-REPORT-5833CAFAFB4A` · 南京保健酒旧调查，核心文字严重损坏

- **身份/范围**：SOURCE 第 89–104 行的封面及目录几乎不可辨，仅第 93 行可读 `2006/04/06`；源卡第 15–31 行发行方未知、年份 2006 候选。17 页全 OCR 的调查对象、抽样时段、样本数和渠道口径无法从该封面证明。精确题名的有界联网检索未取得发行方一方正文；检索未得不等于报告不存在。
- **主张与裁定**：SOURCE 第 101–105 行仅能辨“主要研究对象／市场竞争分析”栏目，后续表格 OCR 破损，不应从杂字推南京市场份额、保健功效或今日消费者偏好。任何具体数值及推广建议 `insufficient/not_assessed/hold`；即使 2006 年某段可读，也仅可能是当时当地样本，不能覆盖 2026 南京/全国市场。
- **权利/下一门**：未知作者、调查委托和原 PDF，商业再版及外部模型处理权未获证。须取得可合法比对的原版图表/问卷及责任机构，才可做正式知识修订；保持 review。

## B07 `KB-71-HEALTH-REPORT-6754655AB52C` · CBNData/Taobao 2015 线上类目，非营养疗效

- **来源身份**：SOURCE 第 89–106 行虽为 OCR，可读“淘宝网 CBNData／第一财经商业数据中心”“膳食补充品、传统滋补品”类目。实际打开 [CBNData 发行方《营养保健行业研究报告》页面](https://www.cbndata.com/report/37)第 24–43 行：页面展示 **20 页**、日期 `2015-12-08`，并说明其淘宝线上统计在 2014 年平台行业标准后至 2015 年前三季度的变化。该 20 页是发行方网页阅读器页数，当前登记转写也标 20 页；未取得历史 PDF 实际字节或逐页同版比对，因此 `first_party_same_version=null`，不能把尚未审的 ADDCD 同底层转写再算一次一方版次。
- **代表主张**：发行方页面第 41 行写膳食补充品在淘宝的市场份额截至 2015 年前三季度超过传统滋补品。窄命题“CBNData 当年报告作此平台内结论” `supported/medium/qualified`，只证明报告自述及平台/时间，不证独立交易底表、全中国份额、产品功效或当前排名。SOURCE 第 98–101 行把营养保健泛称可“提高抗病能力/消除虚弱”，没有具体注册产品、适宜人群及效果研究，不可作为疾病预防/治疗事实，`insufficient/not_assessed/hold`。
- **权利/用途**：CBNData 页面第 36 行明确版权属上海应帆数字科技有限公司，供研究分析，未经许可不得转载或商业使用；公开阅读不授全文外送/向量化权。2015 类目变化不是 2026 市场或医学结论，保持 review。

## B08 `KB-71-HEALTH-REPORT-9A14A1DCF62C` · 兴业证券 2017 投资研究与老龄资料不可混同

- **身份/版次**：SOURCE 第 85–112 行封面/目录 OCR 损坏，原 PDF 42 页缺失；第 160、188、233、735–770 行反复署“兴业证券研究所整理”，可形成发行方候选。第三方页面检出同题兴业证券 2017-08-21 资料，但不是发行方一方 PDF，且网页自报“39 页”与本转写 42 页不符；不能凭题名或上载日期定旧件同版、页数或正式发布日期。
- **主张**：SOURCE 第 759、769–770 行提养老床位约 680 万、2015 年约 672 万及每千老人约 30.3 张；2016 年全国老龄委会议的 669.8 万/30.2 已被其他目标核过，不能重复作为本报告独立数据。不同年末、床位定义及 OCR 错字可能造成表面冲突，原统计表与券商演算底稿未得，具体行业供需与“富人变老”投资收益 `insufficient/not_assessed/hold`。报告的联合国 2015 预测为当时模型，不是 2026 老龄人口实绩。
- **权利/用途**：证券研报版权、第三方托管及潜在上市公司估值不可外推为 2026 投资意见；未获券商同版/再用许可，保持 review，不外送全文。

## B09 `KB-71-HEALTH-REPORT-970B816F96E5` · 养老/养生地产 118 页演示稿身份、项目实绩均未证

- **身份/适用**：SOURCE 第 89–106 行封面“健康养老／养生地产”，随即进入北京城市空间规划分析；源卡无机构、日期和发布平台。118 页旧转换中 116 页 OCR，项目、区位、政策图像不能靠文本碎片确认。目录和前段内容与同库其他养老地产证券报告不同，但有共同政策/床位背景，不得当独立市场观察。
- **代表主张与裁定**：对北京边缘集团、新城规划、人口外溢及地产养老可行性的推论，需规划正式版本、项目地址/许可与后验运营数据；当前没有能绑定此演示稿发行方、版本和项目清单的一方资料，`insufficient/not_assessed/hold`。过去某规划存在也不等于图中项目已投资、获批、运营或具医疗服务资质。
- **权利/敏感**：房地产项目清单、商业方案和图像版权不明，不能凭 internal 标签对外发布或 Provider 处理；保持 review。

## B10 `KB-71-HEALTH-REPORT-A1B1CFE58191` · 2010 保健酒门店可行性草案不是事实业绩

- **身份/日期**：SOURCE 第 89–93 行 OCR 封面可读《保健酒专卖店可行性调研报告》和 `2010.7.15`，报告人不清；源卡只有 2010 候选，无企业/委托人/发布平台。旧 47 页全 OCR PDF 缺失，精确题名网上只见合集清单，未读到一方原页，不能给同版或实测页数。
- **代表主张**：SOURCE 第 520–557、671–673 行涉及进货价格、个别门店利润与假设净利率 30%/50%；它们是旧商业计划情景/零散访谈，未见真实账簿、调查样本、有效营业许可和可复算成本表，`insufficient/not_assessed/hold`，不得转写为 PAISHU 实际门店业绩。SOURCE 第 615 行“每天喝保健酒”更不能推产品的安全性或治疗效果；无具体注册产品、标签和人群试验，不授医学 `usable`。
- **权利/敏感**：可能涉及被访门店、经营数据和项目方的商业秘密；作者与再用权未知。应先核去识别和授权，保健酒广告/健康宣称另走产品与监管复核。保持 review/internal，不外送全文。

## 机器可读有界汇总

`true` 只对已经实际读过的窄一方外部正文/权利审查成立，绝不等于整文权威、旧 PDF 字节相同或可发布。`null` 是本轮未建立，不是反证。

| knowledge_id | direct_external_subclaim | first_party_same_version | rights_risk_reviewed | identity / claim / rights 定位 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-5833CAFAFB4A` | null | null | true | B06；SOURCE 89–105；B06 权利段 |
| `KB-71-HEALTH-REPORT-6754655AB52C` | true | null | true | B07；SOURCE 89–106；CBNData 发行方 24–43；B07 权利段 |
| `KB-71-HEALTH-REPORT-9A14A1DCF62C` | null | null | true | B08；SOURCE 85–112、160、188、233、735–770；B08 权利段 |
| `KB-71-HEALTH-REPORT-970B816F96E5` | null | null | true | B09；SOURCE 89–106；B09 权利段 |
| `KB-71-HEALTH-REPORT-A1B1CFE58191` | null | null | true | B10；SOURCE 89–93、520–557、615、671–673；B10 权利段 |

五项继续待复核。B07 同底层 ADDCD 与本份不可重复计为独立一方证据；B06/B09/B10 要先补责任机构与原件/方法；B08 要先解决 39/42 页标签与统计口径。此审计没有任何正式状态、知识、索引、密级或向量变动。

<!-- PAISHU_META created_at=2026-09-26T23:57:09+08:00 updated_at=2026-09-26T23:57:09+08:00 last_verified_at=2026-09-26T23:57:09+08:00 authority_scope=project-governance-evidence source_hash=sha256:285e928d784b88992e450bb8a6fd70a01436631d17f90da8f11179bce293bd2b freshness_status=current supersedes=none superseded_by=none -->
