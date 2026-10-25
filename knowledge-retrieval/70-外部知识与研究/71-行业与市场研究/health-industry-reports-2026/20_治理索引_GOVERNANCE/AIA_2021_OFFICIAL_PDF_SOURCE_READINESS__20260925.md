# 友邦 2021 养老风险蓝皮书：第一方 PDF 来源登记与提取缺口

- 记录日期：2026-09-25（Asia/Shanghai）
- 知识库负责人：PAISHU
- 状态：`source_ready / knowledge_review_pending`；本记录不是正式知识版本、激活回执或向量发布凭证。
- 登记来源：`SRC-20260925-001-01`
- 来源位置：`00_知识源文件_SOURCE/SRC-20260925-001/bluebook2021.pdf`
- 实际字节 SHA-256：`sha256:8e122d7b2fa08736609e6f58f3c4f0c4aa5b35549c7e85272e1e870c94d71b18`

## 来源取得与身份

2026-09-25 通过 HTTPS 从友邦保险域名取得 [`bluebook2021.pdf`](https://www.aia.com.cn/content/dam/cn/zh-cn/docs/support/bluebook2021.pdf)。请求返回 HTTP 200、`application/pdf`；文件识别为 PDF 1.5、42 页、1,078,702 字节，未加密。登记副本与下载副本逐字节一致。友邦保险[发布页](https://www.aia.com.cn/zh-cn/aia/media/news/2021/20211010)明示 2021-10-10 发布《2021 大中城市中产人群养老风险蓝皮书》，并列出中国社会科学院世界社保研究中心与腾讯新闻为联合发布方；PDF 封面可视见三方标识与报告题名。该发布日期来自网页，不据此把 PDF 的 `source_date` 猜成精确日期：封面仅明示报告年份 2021，故 SOURCE_INDEX 的 `source_date` 保持 `null`。

## 与历史证据的关系

| 当前知识 | 历史登记原 PDF 指纹（仅旧转写所记，原 PDF 已缺失） | 现存已登记 SOURCE 转写 | 处置 |
|---|---|---|---|
| `KB-71-HEALTH-REPORT-047A28960710` | `sha256:047a2896071073c849d0adb618b5ed2663df27c97faf89ede921f937fddb5a64` | `SRC-20260917-001-0050` | 仍为 `review/pending_review`；当前知识文件和版本链不变。 |
| `KB-71-HEALTH-REPORT-C9B2498AFB14` | `sha256:c9b2498afb147180757d237e3efb63ba1815ccc0913efd8a2b1b1276e539fa32` | `SRC-20260917-001-0051` | 含已知第三方插页，仍为 `review/pending_review`；当前知识文件和版本链不变。 |

新 PDF 的实算指纹与两个历史指纹均不相同，不能宣称历史原件已找回、两份 PDF 字节相同或旧转写已获完整验证。新来源编号单独登记，`linked_knowledge_ids=null` 表示它尚未被任一正式知识当前版本引用。历史 SOURCE 原件与四索引中的既有行未改写。

## 页面检查与未完成提取

- PDFium 可视检查第 1、2、3、40、41、42 页：封面、目录、摘要、术语附件及封底可阅读，未在这些已看页面发现第三方资料社群插页。此检查不是 42 页全检。
- PDF 内嵌中文文本映射大面积乱码；现有 `SRC-20260917-001-0050` 转写的原生文本也大面积沿用乱码。Poppler 当前环境渲染部分中文字形缺失；PDFium 渲染正常。第 3 页经 Tesseract `chi_sim+eng` 抽取可读，但存在词语和数字 OCR 误识，不能作为免复核的整页事实源。
- 第 4–39 页未完成逐页视觉、图表、样本口径和 OCR 对照；未核对旧两份报告的 PDF 页面图像（历史字节已缺失）。未完成著作权与商业再分发许可确认。故不创建或切换 `KB-71-HEALTH-REPORT-047A28960710` 的新版 current，不刷新 `last_verified_at`，不把第 3 页摘要当作全报告知识，也不投影至 internal 向量。

## 后续准入门

1. 对 42 页建立逐页清晰可读提取记录；每个用于知识文档的关键数字、图表和注释需与 PDFium 页面人工核对，并记录页码、OCR 错误和省略范围。
2. 判断官网 PDF 与两份历史转写的版本关系。现有两个 `knowledge_id` 不能仅凭标题或去插页后文本相同自动合并；拟以无广告版 `047A28960710` 保持同一主题的主身份，仍须核对适用范围与重复关系。
3. 如形成新知识，另建标准 UTF-8 Markdown 版本，明确是 2021 年报告的历史调查结论而非 2026 年当前状况，更新该资产 KNOWLEDGE/SOURCE/VERSION/TAG 四索引和全局目录。未核完前保持 `review`，不发布向量；权利许可、敏感性与访问级别仍须逐项审核。
4. 不删除、改名、覆盖历史来源或旧知识；无原 PDF 时不得声称恢复历史字节。新 PDF 仅作内部来源证据，未经权利核对不对外分发全文。

<!-- PAISHU_META updated_at=2026-09-25T04:26:06+08:00 last_verified_at=2026-09-25T04:26:06+08:00 authority_scope=project source_hash=sha256:8e122d7b2fa08736609e6f58f3c4f0c4aa5b35549c7e85272e1e870c94d71b18 freshness_status=blocked-review supersedes=none superseded_by=none -->
