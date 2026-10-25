# 发布方报告家族第四批：安永与友邦养老报告四个知识 ID

核查日期：2026-09-24（Asia/Shanghai）。负责人：PAISHU。只读证据范围：`INVENTORY_V2.json` 摘要 `e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57`。本文件不是 SOURCE 登记、原件恢复、正式知识修订或激活决定；4 个知识 ID 均继续 `review / pending_review`。

## 判定表

| 知识 ID | 历史转写与正式知识现状 | 发布方来源与本轮核验 | 处置 |
|---|---|---|---|
| `KB-71-HEALTH-REPORT-B463CA4875A9` | 历史 PDF 指纹 `b463ca4875a962114b237d0e269f460e09c09274abfd085e4c05c35259cf0bc4`；转写 21 页，未见社群广告。 | [安永发布页](https://www.ey.com/zh_cn/insights/strategy/a-new-era-of-chinas-pension-system)标注 2023-03-14，并提供[22 页官网 PDF](https://www.ey.com/content/dam/ey-unified-site/ey-com/zh-cn/insights/strategy/documents/ey-parthenon-china-pension-report-2023-zh.pdf)。旧转写第 1 页和第 2 页与官网 PDF 的封面及“背景与摘要”对应；旧转写止于报告第 20 页，未含官网 PDF 最后一页的出版/免责声明。官网 PDF 的命令行字节下载被 TLS 证书验证错误阻断，**没有可用 SHA-256 比对**。 | `publisher_candidate / hold`；正文已有强线索，但未完成全页图表、尾页与字节核验。 |
| `KB-71-HEALTH-REPORT-FBD789507EB0` | 历史指纹 `fbd789507eb002317afe8ba79db66c0127cee9e0bd1184a19aca3ce065291a08`；转写 22 页，第 2 页是第三方“资料社群”广告，第 3–22 页与上一份转写的第 2–21 页规范化原生文本逐页相同。正式 KB Markdown 也含该广告。 | 同一个安永官网来源。广告页不在官网 PDF 第 2 页；官网第 2 页是报告“背景与摘要”。本轮仅比对两个本地转写的完整逐页文本序列、官网首页/次页及尾页，不声称两份历史 PDF 的字节或画面等价。 | `third_party_page_contamination / hold`；不可将其按 22 页纯报告激活、向量化或与另一 ID 自动合并。 |
| `KB-71-HEALTH-REPORT-E8D7355F4C50` | 历史指纹 `e8d7355f4c50d37c00fb83ebf23c69f45a117c0fdec6cc830fde1c3541799013`；转写 52 页，无社群广告。 | [友邦发布页](https://www.aia.com.cn/zh-cn/aia/media/news/2023/20231109)确认友邦人寿、财联社、复旦大学共同发起，并链接[官网 52 页 PDF](https://www.aia.com.cn/content/dam/cn/zh-cn/docs/about-aia/%E5%B8%82%E5%9C%BA%E8%B0%83%E7%A0%94/%E5%8F%8B%E9%82%A6%E8%B4%A2%E8%81%94%E7%A4%BE%E5%A4%8D%E6%97%A6%E3%80%8A%E4%B8%AD%E5%9B%BD%E4%B8%AA%E4%BA%BA%E5%85%BB%E8%80%81%E4%BF%9D%E9%9A%9C%E7%99%BD%E7%9A%AE%E4%B9%A6%E3%80%8B.pdf.coredownload.inline.pdf)。本轮成功取得完整官方 PDF，实算 SHA-256 `b95741fc16aa0e3c1362cc0805e71e0a98126cf3eee2c8ba7849aa15d46e2e47`，与历史指纹不同；52 页规范化文本按页对齐，42 页完全相同、51 页相似度 ≥0.95、最低页 0.667。 | `strong_text_lineage / hold`；文本接近不等于原 PDF 找回，也不证明图像、表格或 2026 年金融适用性。 |
| `KB-71-HEALTH-REPORT-F815B8208B0D` | 历史指纹 `f815b8208b0d54ecb97c2cd958f2b3268be4cfc3494d24ad59193d4dd8405837`；转写 53 页，第 2 页是第三方“资料社群”广告，正文第 3–53 页与上一份转写第 2–52 页规范化原生文本逐页相同。正式 KB Markdown 也含该广告。 | 同一友邦官网 PDF，第 2 页为报告序言，并无社群广告。删除广告页后与官网对齐，仍是 42 页完全相同、51 页相似度 ≥0.95、最低页 0.667；官网 SHA-256 与历史指纹不同。 | `third_party_page_contamination / hold`；不可按文件名所称“52 页纯白皮书”激活、向量化或自动合并。 |

## 方法、限制与下一步

本地转写的逐页比较以“有原生文本则取原生文本，否则取 OCR”为准，做 NFKC 规范化、保留字母数字并转小写，再按页比对。安永两份本地转写：21 个报告页在插页前后完全对应，额外的广告页仅出现于 `FBD7`。友邦两份：52 个报告页完全对应，额外广告页仅出现于 `F815`。这只是**转写文本**关系，不能推出两个历史 PDF 的字节相同或广告之外无图像差异。友邦官网 PDF 经 `pypdf` 解析时出现若干交叉引用对象警告，但成功读取 52 页并完成整份 SHA-256；警告本身不证明页面有效性或无效性。

下一步若修订正式知识，应以精确目标、修订前指纹和新的 Markdown 版本形成独立计划：保留旧来源转写作为不可改的历史证据，把广告明确排除于整理后的知识正文；同时核对 `KNOWLEDGE_INDEX`、`SOURCE_INDEX`、`VERSION_INDEX`、`TAG_INDEX` 及全局目录，不覆盖旧知识版本，不改变 `knowledge_id`、来源指纹或访问级别。只有完成全部内容/权利/适用性复核后才能由 PAISHU 决定是否激活；本报告不给自动修改、合并、弃用或向量写入权限。

<!-- PAISHU_META updated_at=2026-09-24 last_verified_at=2026-09-24 authority_scope=project source_hash=sha256:e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57 freshness_status=current supersedes=none superseded_by=none -->
