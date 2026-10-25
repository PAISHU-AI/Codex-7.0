# Batch 41｜《健康养老数智化白皮书》历史原件缺失与现存候选分离核验

- 核查日期：2026-09-26（Asia/Shanghai）；知识库负责人 PAISHU；唯一目标 `KB-71-HEALTH-REPORT-0B7AE5DE49C3`，现为 `review_health_pdf_missing`、`review/pending_review/internal`。当前派生导航 [r08](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.md) JSON 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。本批仅做只读联网寻源与临时 PDF 检查，**不登记新 SOURCE、不切换正式知识、不改访问级别、不写向量或 Provider**。

## 三种不同身份的证据

| 对象 | 当前可核事实 | 不能据此推断 |
| --- | --- | --- |
| 历史用户原 PDF | 旧转换记录声明原路径 `/Users/hinchamtsang/Downloads/行业文件/养老/健康养老数智化白皮书-57页.pdf`，原始 PDF SHA-256 `0b7ae5de49c3bac3e441f59e1f796026ecf2af317be39ea8d313e46f9d53525f`、14,360,344 字节；该路径本次只读检查不存在。删除生命周期台账仍保存其旧指纹与路径。 | 不能重算已删除 PDF 的现时字节，也不能从另一个同题 57 页 PDF 反推两者同版同字节。 |
| 已登记 SOURCE 转写 | `SRC-20260917-001-0177` 位于本资产 `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/健康养老数智化白皮书-57页-0b7ae5de49c3.md`，本次真 SHA-256 `c6d3d08056e292fb8677ee5aee93397de9a438a43fa415d5c3c9bfdffff8ea13`，与 SOURCE_INDEX 一致；转写标 57 页、其中 8 页有图片 OCR。 | 它是历史 PDF 的派生转写，不是 PDF 本身；OCR/图表/页貌不能凭转写全量确认。 |
| 当下可得 PDF 候选 | 从可公开读取的 [`faiusr.com` 文件地址](https://13115299.s21i.faiusr.com/61/1/ABUIABA9GAAgmZeupQYo2IfyBw.pdf)临时取得 PDF，仅存于仓库外 `/private/tmp/paishu-kb-batch41-XpL0ad/` 用于本次检查；实算 7,718,051 字节、SHA-256 `2a8ad791613da4f1c8c34697b8fae5cdc0fe80311a68004792f6bbe8b3e61ca1`、PDF 1.6、**57 个文件页**。PDF 元数据 CreationDate 为 2023-07-08，不能当作 2022 首发日期。 | 文件宿主并未通过发布方链接链证实为第一方托管；与历史声明 SHA 和大小均不同，不能自动顶替旧 PDF 或取得复制/外部处理权。 |

## 发布方与有限内容对照

- [21经济网 2022-05-23 发布方文章](https://www.21jingji.com/article/20220523/herald/ab12308f2d9f2c88a672505b98944b6f.html)明确称《健康养老数智化白皮书》由“21世纪经济报道联合惟客数据”编写，并公告拟于 5 月 24 日峰会发布。这可支持**报告身份、联合编写方和当时发布安排**，但不能自动证明现存 `faiusr.com` PDF 的托管权、具体版次或书中全部统计结论。该网页未提供本次已读到的可直接绑定的官方 PDF 下载链接。
- 候选 PDF 的封面目视出现“21世纪经济报道、惟客数据、21世纪产业研究院”标识；目录页列出四章及 55 页“参考资料”；最后文件页标印刷页 55，含参考资料及统筹/研究/设计署名。文件页 **1、2、57 共 3/57 页**与历史转写相应页的题名、目录和末页内容作了人工对照，定位层面相符。未对其余 **54/57 页**逐页视觉或语义验收，亦未比较图表、全部正文或版权声明。
- 用 `pypdf` 对候选 **57/57 页**试作原生文字抽取，非空页数 **0**；这仅说明此工具从候选文件未抽到文字，不能把旧转写的文本当作候选 PDF 的全量页级 OCR 校验。候选可能需要逐页 OCR 与人工复核；本批未执行，不伪称全文一致。

## 处置

报告身份和联合编写方的窄主张标 `supported/qualified`（依据发布方文章）；现存 PDF 与历史转写仅 `partial/hold`（3 页抽查定位，字节不等）；“现存 PDF 就是已删除历史原件”标 `refuted/exclude`（两者真 SHA 和大小冲突）；其余统计、图表、现时政策适用性、作者署名细节与再利用权利均 `insufficient/hold`。PDF 候选未登记为 SOURCE，不能填正式 `source_date`、`last_verified_at` 或激活知识。当前 ID 继续 `review/pending_review/internal`；保留历史原件缺失与现存候选可得这两个独立事实。

若后续取得发布方官方托管 PDF 或书面授权：另建新来源编号/批次并实算真 SHA，逐页核版本与关键图表，按新来源生成同 ID 或新适用范围的正式 Markdown，再同步四索引；写 Provider/向量前另做外部处理权、密级与精确目标门。不得修改或删除已登记转写及历史删除证据。

<!-- PAISHU_META created_at=2026-09-26T00:15:00+08:00 updated_at=2026-09-26T00:15:00+08:00 last_verified_at=2026-09-26T00:15:00+08:00 authority_scope=project-governance-evidence source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
