# REVIEW658 metadata_only A：合生元报告有界书目核验

- 核验日：2026-09-27（Asia/Shanghai）。唯一目标：`KB-71-HEALTH-REPORT-1FB3FB25974D`；治理证据 create-only，非正式知识激活或商业再版许可。全程未向网页或 Provider 上传本地全文、联系方式或私有字段。
- 冻结选择：`REVIEW658_METADATA27_NEXT4_SELECTION__20260927.md`，实算 SHA-256 `c03c4a94c966d7c936781114f3f5aecb51d5ac10b8f02d42875cbfae88fc83e5`，A 组完整 ID、正式 MD 和 SOURCE 登记值均与选择一致。
- 前态：r23 `review/internal`；`representative_claim_checked`、`first_party_version_checked`、`original_byte_match`、`rights_checked`、`current_applicability_checked`、`owner_accepted` 均为 null。本报告单项风险核阅不反写 r23，也不将 null 偷换为通过。

## 本地字节、历史原件与同族排重

- 正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/合生元-奶粉保健品行业趋势向好-静待绩加速释放-1fb3fb25974d-270283dcc9f0__20260917.md`；现时实算 SHA-256 `136e7ed4142e3e42dca90dfe8926bd1ebc1ca68e1ea364779106119b532e87de`。
- 登记 SOURCE `SRC-20260917-001-0326`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/合生元-奶粉保健品行业趋势向好-静待绩加速释放-1fb3fb25974d.md`；现时实算 SHA-256 `19152b5fe625d7ef1d7cbae4b3dc4f3c8c8154991e89e274ae3e698175e31c15`。这是**转写 Markdown 的字节**，不是旧 PDF 的本轮重算。
- SOURCE 第 5–7、50–57 行登记的历史原 PDF SHA-256 是 `1fb3fb25974d555d7e5bd34c3c971ef0d539080bbdd166148b1c44336519a86b`，原路径本轮实查不存在；第 80 行/页标记显示转写 26 页。该历史哈希只可作为登记指纹，不能凭它宣布今天找到的 PDF 同字节。
- 未选同族 `KB-71-HEALTH-REPORT-3B0976BBD7D2`：现存正式 MD SHA-256 `1eddeaffbed6d66202842213d0be4f5837ecbd1d99ae019be037a8aa1265b74a`，登记 SOURCE `SRC-20260917-001-0320` 的实算 SHA-256 `2bbf52d44fcc5671da94f854a95a15a9264daf2f6ed8cf2ee6cbf66c3c219fad`；其登记历史 PDF 哈希不同，原路径亦不存在。两份 SOURCE 均有 26 个转写页标记，从 `## 第 1 页` 起的后续正文**逐字节相同**，共同正文 SHA-256 `58b7820882141b3bfc7b438df37a2dc9afd65881cfb75d72cd8ab70e8b948e26`。这确认现存转写正文同底层，不证明两份已删 PDF 字节一致，也不产生第二份独立一方版次。r04 `nearest.body_8gram_jaccard=0.065` 与本次按页标记截取的逐字节比较口径不同，不用相似度数字替代本次同底层范围说明。
- 旧专项排重：`HEALTH_R23_REMAINING115_B_IDENTITY_TRIAGE__20260927.md` 第 24、29 行已把本目标和同族列为 `metadata_only/hold`，其现时 SHA-256 为 `c494f7c625d1f559878610f8473717e3c62a2433f724e78aaa663c3fb779ea77`；r23 对本目标代表主张/一方版次仍为 null。该旧记录只是首屏身份线索，不重复计为本轮新独立版次或主张通过。

## 在线候选与发行方核验边界

- 只用非敏感公开书目词检索。发行方候选为中泰证券，但本地 SOURCE 的 `publisher` 仍是自动映射候选、`publication_date:null`。尝试检索中泰证券/中泰国际公开研究页与同题 PDF；[中泰国际研究页面](https://www.ztsc.com.hk/gwen/yjbg/gg/hyyj/index.shtml)以及相关报告的打开请求均超时，**未实际读到发行方发布本题同版的页面或 PDF**。同域其他报告的版权声明不能作为本题同版身份或许可。
- 实际打开一份[第三方托管候选 PDF](https://img3.gelonghui.com/pdf201707/pdf20170720110404154.pdf)：网页读取器报告 25 页，其可读封面位置 P0 第 65–67 行标注中泰证券、2017-07-18 及近题标题。这是**今天可读的第三方候选**，既非发行方原页，也不是原始 SOURCE；本轮没有下载为文件或实算其 SHA-256。其 25 页与本地转写记录 26 页不一致，须核页序/附页/版次，不能将候选日期写入正式 `source_date`。搜索摘要、第三方 URL 或文本相似均不足以证明其与旧 PDF 同字节。
- 权利信号：本地 SOURCE 转写尾页第 1032–1033 行载有中泰证券版权及未经书面授权不得发布/复制的限制。由于旧 PDF 不可回看、目标同版发行方原页未取得，这属于明确再用风险而非已获许可；第三方可访问性不授予商业转载、外发或向量发布权。
- 时效与范围：本地转写含 2017–2019 年预测与历史投资判断；即使第三方候选日期属实，也不能代表 2026 年公司、行业、监管或投资现况。底表、图表、分母、实际结果及适用地域均未做现时核验。证券投资和保健品内容属于高影响材料，不授 `usable`。

## machine_row

| knowledge_id | md_sha256 | source_id | source_md_sha256 | historical_pdf_present | third_party_candidate_read | issuer_same_version_read | publication_date_verified | current_pdf_page_count_verified | direct_external_subclaim | first_party_same_version | rights_risk_reviewed | reuse_rights_granted | use_policy | unresolved |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `KB-71-HEALTH-REPORT-1FB3FB25974D` | `136e7ed4142e3e42dca90dfe8926bd1ebc1ca68e1ea364779106119b532e87de` | `SRC-20260917-001-0326` | `19152b5fe625d7ef1d7cbae4b3dc4f3c8c8154991e89e274ae3e698175e31c15` | false | true (第三方 PDF 25 页，非源身份) | false | null | null | null | null | true | false | hold | 发行方同题原页、历史 PDF 字节、25/26 页差、正式刊期、再用授权、原始底表、现时适用、PAISHU 接受 |

非目标不变：只新增本治理报告；正式 MD、登记 SOURCE、四大索引、r23/r04、状态、访问级别、数据库、向量、集合、Provider、Portable、Live、Current 均未写入。后续仅在取得发行方同题版本且能确认权利时，另行按完整 ID、真实文件 SHA-256、页数和旧登记指纹做有界复核；本报告不自动执行。

<!-- PAISHU_META updated_at=2026-09-27T07:41:10+08:00 last_verified_at=2026-09-27T07:41:10+08:00 authority_scope=governance-evidence source_hash=c03c4a94c966d7c936781114f3f5aecb51d5ac10b8f02d42875cbfae88fc83e5 freshness_status=current supersedes=none superseded_by=none -->
