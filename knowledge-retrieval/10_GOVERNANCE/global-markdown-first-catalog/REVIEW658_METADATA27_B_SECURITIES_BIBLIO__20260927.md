# REVIEW658 metadata_only：B 组两份证券报告书目核对

- 核验日：2026-09-27（Asia/Shanghai）；Owner：PAISHU；仅本地正式 MD/SOURCE 和非敏感公开书目只读核查，`mutation_authority=false`。
- 冻结选择 `REVIEW658_METADATA27_NEXT4_SELECTION__20260927.md` 当前实算 SHA-256 `c03c4a94c966d7c936781114f3f5aecb51d5ac10b8f02d42875cbfae88fc83e5`，本报告只覆盖其中 B 组两完整 ID。两份正式 MD 与各自 SOURCE Markdown 的真实字节 SHA 均与选择逐项相符；两份原始 PDF 均登记为已删除，不能再实算 PDF、复核原图或用转写页数冒充 PDF 实测页数。只新增本治理报告，不刷新知识有效性。
- 旧专项排重：在现有单项审计报告路径中未找到这两完整 ID 的本题同版一方验收。`3A7768B6C1DE` 是**国海证券 2018 中报点评**，不能并入国泰君安 `98DE39C13885` 的 H1 同事件报告，更不能与 `099F...` 三季报或 `4804...` 三季预告混期。`DD396731A7FD` 与 `95F6090F5A45` 同题、同东北证券/2019-01-16 候选且各有 36 转写页；不同 OCR/夹页使现存 Markdown 并非同字节，也不能数作第二个独立发行版次。

## B01 — KB-71-HEALTH-REPORT-3A7768B6C1DE

- 正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西王食品-000639-收入增速环比回升-保健品受益成本下降-中报点评-3a7768b6c1de-153f8a949a18__20260917.md`；实算 SHA-256 `d4c2ca904fb67875eba02601950b3f319a347cca94785150d294649ccffcb95c`。
- 登记 SOURCE `SRC-20260917-001-0456`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/西王食品-000639-收入增速环比回升-保健品受益成本下降-中报点评-3a7768b6c1de.md`；实算 SHA-256 `a29a8a2323c524adea10f573bddf37cc5838e16270c5c5f2b230064cb752a829`。转写第 90 行封面载 `2018-08-24`、西王食品中报点评；转换登记 6 页/1 OCR。第 177 行有第三方引流插页信号；第 337–339 行写国海证券版权及书面授权限制，均需与原 PDF/许可链分开复核。
- 对国海证券官方域名作题名/机构/日期窄检，并实际打开 [国海证券官网入口](https://www.ghzq.com.cn/)：可访问 HTML，但该读取界面返回 **0 行可读正文**，没有取得此 2018 报告的一方原页、原版页数或转载许可。其他站点的同题搜索命中只作线索，不当发行人正文。此处 `issuer_original_read=null`，`same_version_pdf=null`，`rights_license=null`；本地封面日期也未通过发行人同版验证，结论 `hold`。先前实读的西王食品 2018 半年度公司披露属于**公司报表**，不是国海 6 页点评，不在本轮重计券商一方版本。

## B02 — KB-71-HEALTH-REPORT-DD396731A7FD

- 正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/保健品行业深度-千亿市场-潜力无限-食品饮料行业-20190116-东北证券-35页-dd396731a7fd-31cad903d7b6__20260917.md`；实算 SHA-256 `b1142c0b865226cfdf613f80b79813d592d9e72c77a40823712542cc1eeb9898`。
- 登记 SOURCE `SRC-20260917-001-0150`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/保健品行业深度-千亿市场-潜力无限-食品饮料行业-20190116-东北证券-35页-dd396731a7fd.md`；实算 SHA-256 `583d8a8c1b510c87b6d5a41e2b0b851ab8f2394e83e5bc25e022dcccf44fc066`。转写第 182 行记发行 `2019-01-16`、第 183–187 行有东北证券标识；登记转换 **36 页全 OCR**，与文件名“35页”有分发/插页差异。第 242 行见第三方资料社群插页；第 2544/2594 行有报告版权与未经书面许可不得复制/引用的限制。旧 PDF 缺失，不能判定印刷原页数或广告是否发行者版本一部分。
- 对东北证券官方域名作题名/日期窄检，并实际打开 [东北证券官网入口](https://www.nesc.cn/)：可访问 HTML，但当前读取界面返回 **0 行可读正文**，未取得 2019 同版一方研报。搜索到的第三方报告目录/引用不能代替发行人原页，也不得将同底层 `95F6090F5A45` 转写再计成另一一方版次。此处 `issuer_original_read=null`、`same_version_pdf=null`、`rights_license=null`；市场规模、保健功效或投资预测均 `hold`，不得用于现时决策。

## machine_rows（恰 2 行）

“URL/访问”仅为实际打开的发行人官网**入口状态**，不是历史报告原页。`null` 明确表示证据未到门槛，而非报告不存在。

| knowledge_id | formal_md_path / sha256 | source_id / path / sha256 | 历史原件与转换页数 | 本地发行候选/日期 | 第一方 URL/访问结果 | same_version_pdf | rights_license | 未决/处置 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| KB-71-HEALTH-REPORT-3A7768B6C1DE | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西王食品-000639-收入增速环比回升-保健品受益成本下降-中报点评-3a7768b6c1de-153f8a949a18__20260917.md` / `d4c2ca904fb67875eba02601950b3f319a347cca94785150d294649ccffcb95c` | `SRC-20260917-001-0456` / `00_知识源文件_SOURCE/.../西王食品-000639-收入增速环比回升-保健品受益成本下降-中报点评-3a7768b6c1de.md` / `a29a8a2323c524adea10f573bddf37cc5838e16270c5c5f2b230064cb752a829` | PDF已删；转写6页/1 OCR | 国海证券候选；封面2018-08-24，2018H1 | https://www.ghzq.com.cn/；HTML可达、可读正文0行，无同版原页 | null | null | 原版页数/版权/公司数据与预测分母未核，hold；不混三季 |
| KB-71-HEALTH-REPORT-DD396731A7FD | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/保健品行业深度-千亿市场-潜力无限-食品饮料行业-20190116-东北证券-35页-dd396731a7fd-31cad903d7b6__20260917.md` / `b1142c0b865226cfdf613f80b79813d592d9e72c77a40823712542cc1eeb9898` | `SRC-20260917-001-0150` / `00_知识源文件_SOURCE/.../保健品行业深度-千亿市场-潜力无限-食品饮料行业-20190116-东北证券-35页-dd396731a7fd.md` / `583d8a8c1b510c87b6d5a41e2b0b851ab8f2394e83e5bc25e022dcccf44fc066` | PDF已删；转写36页全OCR，文件名35页 | 东北证券候选；转写2019-01-16 | https://www.nesc.cn/；HTML可达、可读正文0行，无同版原页 | null | null | 与95F同底层不另计；预测底表/权利/现时适用hold |

本轮只读书目审计完成 2/2，发行人官网同版原页 **0/2**，外发/复制许可 **0/2**；没有任何 `usable` 或发布资格。正式知识、SOURCE、四索引、状态、访问、数据库、向量、Provider、Portable、Live、Current 均零写。

<!-- PAISHU_META updated_at=2026-09-27T07:42:00+08:00 last_verified_at=2026-09-27T07:42:00+08:00 authority_scope=project source_hash=sha256:c03c4a94c966d7c936781114f3f5aecb51d5ac10b8f02d42875cbfae88fc83e5 freshness_status=current supersedes=none superseded_by=none -->
