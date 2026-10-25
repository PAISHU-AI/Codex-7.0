# 两份转换文本的替换字符核验与处置（2026-09-26）

- 负责人：PAISHU；范围：下表两个当前 `review/internal` 知识 ID。
- 审查目的：解释全库格式扫描的 `ocr_uncertainty_marker`，判断是否能够仅凭已登记转写来源安全修复。这个机器标记只识别 Unicode 替换字符 U+FFFD，不证明损失机制一定是 OCR。
- 处置：两份正式 Markdown 的外层格式均通过；文字损失已存在于各自登记的 SOURCE Markdown 转写稿。现存相同损失的转写稿不能作为丢失字形的校正答案。保留 `review/pending_review`，受损段落不用于事实引证；不猜字、不修改 SOURCE、正式知识正文、索引或向量。

| 知识 ID | 当前正式 MD SHA-256 | 登记 SOURCE 转写真 SHA-256 | 来源与损失范围 |
| --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-3FE40F44D1CC` | `ece4af1bf771711137831fba68bf23655f1f34f04b86820ab2812c8a007c9c1b` | `40b370299ff1de09c17374250201c4f8e673487474b0292255a730aca0c702f6` | `SRC-20260917-001-0196`；登记源为 Markdown 转写，内层记录原件名 `养老文章汇总.txt`，不能称为 PDF。SOURCE 73 行中的 13 行有 308 个 U+FFFD；正式知识保留相同 308 个。 |
| `KB-71-HEALTH-REPORT-410F13B7A1E0` | `8e4fa4b53039c69b010d9b4c50d0eea6cf73f956f730cafde1cc8b33057552fb` | `488946a13874f8dc3369b07357c43c811ddf3251f3c3f901a830d8023cf46828` | `SRC-20260917-001-0114`；登记源为报告 Markdown 转写。SOURCE 3,471 行中的 791 行有 3,368 个 U+FFFD；正式知识保留相同 3,368 个。转写有 103 个 `## 第 N 页` 段，其中 93 段出现替换字符；它们位于 `### 原生文本`，不是 `### 图片 OCR 文本`。标题里的“102页”不应被当作实测原件页数。 |

## 证据位置与限定

1. 第一份正式文件：[养老文章汇总](../../70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/养老文章汇总-3fe40f44d1cc-1a609374fab3__20260917.md)；其[登记 SOURCE 转写](../../70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/养老文章汇总-3fe40f44d1cc.md)。本资产 `SOURCE_INDEX.md` 第 206 行登记的转写指纹与现时字节一致。
2. 第二份正式文件：[中国居民养老财富管理发展报告转写知识](../../70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国居民养老财富管理发展报告-2024-中信银行-2024-102页-410f13b7a1e0-ef1430176112__20260917.md)；其[登记 SOURCE 转写](../../70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/中国居民养老财富管理发展报告-2024-中信银行-2024-102页-410f13b7a1e0.md)。本资产 `SOURCE_INDEX.md` 第 124 行登记的转写指纹与现时字节一致。
3. 指纹是对本地真实字节重算，不借用文件名中的散列片段。替换字符数量按 Unicode 字符计数；受损行数按各 SOURCE 文本逐行计数。第二份的页段数是转写标题结构计数，并非 PDF 实测页数。

## 结论与后续边界

这不是外层 Markdown/UTF-8 失败，而是转写内容已经不可逆地丢失了部分字符。第一份属于 TXT 转写，第二份的替换字符集中在“原生文本”层，不能笼统归咎于图片 OCR。未受损的独立段落也不能因此自动取得当前适用性、版权或全篇可信结论。当前两份均不适合激活或向 `internal` 活动向量发布。

本轮不以寻找旧 PDF/TXT 作为全库**格式复核**的完成门。只有将来确需恢复这两份受损正文，且取得可核权利、版次及真实字节的更好来源时，才登记新的 SOURCE 批次、逐段对读并产生新知识版本；不得覆盖既有 SOURCE 或在旧版本中猜补字符。其余 656 份的格式结论不受这两项内容损失影响。

<!-- PAISHU_META created_at=2026-09-26T02:50:00+08:00 updated_at=2026-09-26T02:50:00+08:00 last_verified_at=2026-09-26T02:50:00+08:00 authority_scope=project-knowledge-governance-evidence source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
