# Batch 44｜跨机构健康养老与康复研究 8 ID 来源路由核验

- 核查日期：2026-09-26（Asia/Shanghai）；知识库唯一负责人 PAISHU。本批是**8 个当前 `review/pending_review/internal` ID 的来源与版本分层核验**，不是 8 份报告的全文事实验收。基线为 [r08 全库处置台账](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.md)，其 JSON 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。
- 八项共用资产根 `R = knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/`；下列 SOURCE ID 必须在 `R/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` 的范围内解析，不能用跨资产裸 ID 猜来源。当前正式文件路径和 SHA 由 r08 精确记录。本批独立复算了 8/8 正式 MD 与 8/8 登记 SOURCE 字节，分别与 r08 和本资产 SOURCE_INDEX 一致；历史 PDF 的原路径逐一检查均不存在。
- 排重范围：本日 Batch40–43、阶段7健康来源成文报告、在线优先队列的单项/题名碰撞记录。八项只命中旧 KREV `pending_reviewer` 队列或通用修复建议，未见已完成的同 ID 第一方版本单项核验。协作 Owner 的只读筛选结果由主线程对 8/8 当前路径、SHA、索引与历史缺失状态独立验收；没有第二写者。

## 八项登记字节与历史 PDF 边界

表中知识 ID 后缀接 `KB-71-HEALTH-REPORT-`，SOURCE ID 后缀接 `SRC-20260917-001-`。“旧 PDF SHA / 字节”只来自已登记删除台账，**不是本轮对不存在的 PDF 重新计算**；“页 / OCR”是遗留转写的自报页数，不等于已独立核实的原 PDF 页数。SHA 均为十六进制 SHA-256，表内省略统一的 `sha256:` 前缀。

| 知识 ID 后缀 | SOURCE ID 后缀 | 当前正式 MD 真 SHA | 登记 SOURCE 真 SHA | 旧 PDF 声明 SHA / 字节 | 转写页 / 图片 OCR 页 |
| --- | --- | --- | --- | --- | --- |
| `276FAF88E340` | `0391` | `ab9f8c269faddf57f7a8ad175c84f648d50148b6ce02f75f66e72d1c6bc20de9` | `1da59abe0c5c6f127ffd084934cb95dd607cbbeaadcbdc0c249c694c337d3e53` | `276faf88e340115e8dcec26eb80223f8b400b24c892ff7d18b0a553af9bf360b` / 1,465,111 | 18 / 2 |
| `5EF4F7EBA94C` | `0390` | `4ee076db7d93f6399aa18e45d032f2c1de89f6ce14c37ca61fbc1881fff46cd2` | `5be96d71a77a03e5b58fe9968e3f93863d9cc5f71efc7e8229e0911b31a9c719` | `5ef4f7eba94cacfec4faff0d9a7e83300275799d2f156ffc2ac06cf2ef20f574` / 892,230 | 16 / 1 |
| `785E2BC61F42` | `0437` | `5f4cf31d8ceea3b66b91578022d46baf78b79685a0a06c96c096bd165085c40e` | `5e0051184f637d0abe3dfae603b037baaa15b91a41ef4d372d7a1bf1b352bc54` | `785e2bc61f42f090bb60f8298cb667680d00000e216a5ceeb5c6b5a092ce537c` / 4,597,388 | 63 / 10 |
| `8DBC00FE847D` | `0559` | `bd4cee34ff8b8cc8bf9a3d6a312e88e6160cc9610641a24028f939fef53c4452` | `c8a27c73480b56ee443916032da9330542f52a7a9295e9f3aee22774d8c6dc7c` | `8dbc00fe847d41d5fea965070d3ec70e47a9243a46b57650d198d371dde9c2ce` / 2,031,271 | 30 / 7 |
| `A9FAC9056689` | `0317` | `79bf5d053cca5c1842f5483cea571c5c85726626b5ad3f2d51d6b630fecbd7bc` | `25a417cc3f28d358adc08bc1a0153f9a199e75054c665ca856f5aa83cbb0b933` | `a9fac9056689e4470b1c4fbecad7fe1ceb8f68e6a489fbcabccd3c9d19f6997b` / 3,903,012 | 40 / 6 |
| `ADBBCB99A91B` | `0057` | `34f7ae36dfab8c3e289076143bd95ecf57b281aa1c194b1feaec42750d97adb6` | `72948a51988dd3af96077a3ba58e8e1fc2b4ccbb78234178f57ab7ac17815d14` | `adbbcb99a91ba96fc3607d378d785bbcf5f9806decc8437ddd8ced1af3be4649` / 2,542,314 | 63 / 9 |
| `C4FF31AB6D25` | `0378` | `5d8f7e20f0c1914e77c6aa536b5b1a73a06c4dfe26a936e98174f6ff2bef03b2` | `9ac2f533d98a52d273dc4b1673c248f6731ad158bd5d5e4a6f6d2b3904d719ef` | `c4ff31ab6d25dde65f69de5d06bbf8b0b2894885a0765daddb7eeb0b8b262421` / 1,039,752 | 29 / 6 |
| `CE2463E3F8CD` | `0396` | `8acdbeaeefea27a663afa0e121fcdee96a95e9681e97241d5fbbe7c93768e6f7` | `d883cfb4eb8c4c05d4f652511072b57333384d5401c508393a7cadda759dbbaf` | `ce2463e3f8cd8a21d7de43094e633f4294c47402c38021f977cabd004a4fcaef` / 4,165,862 | 49 / 1 |

## 发布方与现存版本：逐项结论

| ID / 题名 | 本次已读证据、实际限度 | 判定与使用限制 |
| --- | --- | --- |
| `276FAF88E340` 普华永道《国内康复医疗机构的现状与挑战》 | 有历史转写和原路径/旧指纹；本次有界检索未取得可读取的普华永道一方同版页面或 PDF。第三方副本只能定位题名线索。 | `insufficient/hold`：作者、版本与真实 PDF 页数仍待一方原件；不能用文件名“18页”当实测。 |
| `5EF4F7EBA94C` 普华永道《中国保健食品市场大势解析》 | 未取得可读取的普华永道一方同版页面或 PDF；[Foodaily 同题网页](https://www.foodaily.com/articles/13639)的已读页面显示“食品工业科技”，未见对普华永道的明确归因，只能作为**题名碰撞线索**，不能称其转述了这份 PDF。 | `insufficient/hold`：报告身份与内容不能由同题网页背书；旧数据和对外权利均待核。 |
| `785E2BC61F42` 与 `ADBBCB99A91B` 艾瑞《2022 年中国商业养老服务市场发展研究报告》 | [艾瑞官网目录](https://report.iresearch.cn/report/202210/4083.shtml)明示来源艾瑞咨询、页面时间 2022-10-21、**标称 62 页**，并提供[在线浏览](https://report.iresearch.cn/report_pdf.aspx?id=4083)。官网预览封面与第三方可得 PDF 的封面目视相符；后者仅在仓库外临时检查，实算 **62 个文件页、4,502,159 字节、SHA-256 `c356a11593666d2b18b20f545e216e2a370b8c42ee0a12b3de868897a3113201`**。该候选目视了封面、摘要、封底 3/62 页，并抽读其法律声明页；旧两份转写均 63 页，第 2 页是第三方资料社群推广，第 3 页才是原版摘要；旧两份 PDF 自身 SHA 与大小也不同。 | 官网报告身份/页面日期 `supported/qualified`；第三方候选与官网预览只作**封面级对应**，未验 62 页全量同版。候选与两个历史 PDF 指纹均不等，不能称找回任一旧原件；两知识 ID 不能仅凭同题合并或互相替代。旧转写与候选的法律声明均提示未经书面许可不得复制传播，故再用/Provider 权利继续 `hold`。官网对 2026 年市场规模的表述是当时预测，不是 2026 实绩。 |
| `8DBC00FE847D` 麦肯锡《拥抱老龄化时代：保险机构参与中国养老保障的整合式探索》 | [麦肯锡域名页面](https://www.mckinsey.com.cn/%E6%8B%A5%E6%8A%B1%E8%80%81%E9%BE%84%E5%8C%96%E6%97%B6%E4%BB%A3%EF%BC%9A-%E4%BF%9D%E9%99%A9%E6%9C%BA%E6%9E%84%E5%8F%82%E4%B8%8E%E4%B8%AD%E5%9B%BD%E5%85%BB%E8%80%81%E4%BF%9D%E9%9A%9C%E7%9A%84%E6%95%B4/)仅见搜索索引线索，本次直接读取返回 567。 | `insufficient/hold`：不能冒充已读麦肯锡正文、PDF 页数、署名或版权。 |
| `A9FAC9056689` 麦肯锡《各就其位，蓄势待发——制胜中国养老金融市场》 | [麦肯锡域名 PDF 地址](https://www.mckinsey.com.cn/wp-content/uploads/2019/05/2019_%E9%BA%A6%E8%82%AF%E9%94%A1_%E5%88%B6%E8%83%9C%E4%B8%AD%E5%9B%BD%E5%85%BB%E8%80%81%E9%87%91%E8%9E%8D%E5%B8%82%E5%9C%BA.pdf)被索引收录，但本次直接读取返回 567，未获取文件字节。 | `insufficient/hold`：旧转写 40 页不是该线上文件的实测页数；不能填写线上 PDF 真 SHA。 |
| `C4FF31AB6D25` 德勤《探索健康养老的“最后一公里”》 | 本次有界检索未读到德勤同版原 PDF；旧文件名含“30页”，旧转写自报 29 页。 | `insufficient/hold`：页数矛盾不能通过猜测修复，也不能仅凭题名认定发布版。 |
| `CE2463E3F8CD` 毕马威《康复医疗 趋势引领新蓝海》 | 已读取[毕马威官方 PDF](https://assets.kpmg.com/content/dam/kpmg/cn/pdf/zh/2020/05/rehabilitation-medicine.pdf)并在仓库外临时取得真实字节：**48 个 PDF 文件页、7,051,512 字节、SHA-256 `d08cddccc412905f9f89062106f8f7f59c9068bbd65a0dd597c2f0dad1e001bb`**。目视封面、目录、末页 3/48 页；旧转写 49 页，其中第 2 页为第三方推广，第 3 页与官网 PDF 第 2 页同为目录，旧末页与官方末页均为权利声明。 | 报告身份、发布方托管、官网文件页数/真 SHA `supported/qualified`；旧 PDF 与官网 PDF 指纹/大小/页数不同，不能称同字节恢复。逐页正文、图表与现时适用性未验；官方版权页明确限制转载，不能从公开可读推出入库复制、商业再用或外部向量处理许可。继续 `review/hold`。 |

## 本批处置与继续执行门

八个 ID 全部保持 `review/pending_review/internal`；不刷新其正式 `source_date`、`last_verified_at`、`review_due_at`，也不修改知识核心正文或访问级别。第三方艾瑞 PDF、毕马威官网 PDF 都只在仓库外 `/private/tmp/paishu-kb-batch44-vlDegz/` 作本轮只读检查；**未登记为新 SOURCE，未复制到正式知识层，未调用 Provider 或向量写入**。普华永道、麦肯锡、德勤的“未取得可读第一方同版”是本次有界检索结果，不等于原件不存在。

后续若拟切换到任何新版或一方版：先逐项取得适当下载/加工/外部处理权利，建立新 SOURCE 编号和批次、保留来源原名并实算真 SHA，核页数、插页、关键图表、署名/版次/适用范围，再按稳定 ID 或新范围 ID 生成正式 Markdown，并同批更新四索引。艾瑞两个历史 ID 的对应、差异及替代关系必须逐页审定，不可用标题相同自动合并。只有负责人核过来源和当前适用性，才可更新 `last_verified_at`；向量写入仍另过精确目标、密级、版权、备份及平台权限门。此批成果是来源身份/版本/权利的**局部核验**，不是 8 份行业报告的全文事实激活。

<!-- PAISHU_META created_at=2026-09-26T01:06:18+08:00 updated_at=2026-09-26T01:12:00+08:00 last_verified_at=2026-09-26T01:12:00+08:00 authority_scope=project-governance-evidence source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
