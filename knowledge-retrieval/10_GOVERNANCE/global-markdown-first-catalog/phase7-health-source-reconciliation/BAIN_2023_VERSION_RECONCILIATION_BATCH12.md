# 贝恩《中国养老金市场白皮书》双 PDF 版次核查（Batch 12）

核查日：2026-09-25（Asia/Shanghai）。知识库负责人：PAISHU。范围仅 `KB-71-HEALTH-REPORT-202593FDB7B8`、`KB-71-HEALTH-REPORT-A4898BF39511`；`mutation_authority=false`。本报告是治理证据，不是正式知识、来源登记或向量发布许可。两份 PDF 只临时下载核验，没有登记或替换任何 SOURCE。

## 第一方身份与真实字节

[贝恩 2023-02-15 发布页](https://www.bain.cn/news_info.php?id=1591)明示贝恩发布《中国养老金市场白皮书》，并把约 26 万亿元（2025 年前）、约 48 万亿元（2030 年）写作**当时的预测**。它没有在可读页面明示以下 A/B 两个 PDF 的版本号、勘误关系、替代关系或现行唯一版本。官网托管证明来源域名，不证明旧已删原件的字节身份；URL 数字、PDF 创建/修改时间和题名不能裁决哪份为最终版。

| 候选 | 第一方 URL / 保留原文件名 | 实算 SHA-256 | 实际页数 / 字节 | PDF 文件时间（仅元数据） |
|---|---|---|---:|---|
| A | [202302151248597540.pdf](https://www.bain.cn/pdfs/202302151248597540.pdf) | `sha256:fb5edc22409defc4d51e2ea1a259a9eafd4f6554c0a6c40deaa34a0c9ab6ded4` | 27 / 1,487,278 | 创建 2023-02-04；修改 2023-02-15 |
| B | [202302160633191577.pdf](https://www.bain.cn/pdfs/202302160633191577.pdf) | `sha256:92bb9cf38457729a04ef24455be10de495085308790b4f625b36d422b66d9897` | 27 / 1,488,081 | 创建 2023-02-04；修改 2023-02-16 |

下载完成后用 `file`、`pdfinfo` 和 `shasum -a 256` 对实际 PDF 字节核验；首次网络尝试得到不完整文件，**未采用**该临时文件的指纹，重新完整下载并由 27 页解析、字节数核实。A/B 两个指纹各不相同，也均不等于下面两个历史 PDF **声明**指纹。

## A/B 27 页差异覆盖

使用同一批完整下载文件，以 `pypdf` 对 27/27 文件页逐页提取文本、内容流和嵌入图像摘要，并用 Poppler 将 27/27 页分别渲染为 72 dpi PNG 做像素比较；文件第 6 页另以 150 dpi 双图直接视觉核对。26 页的提取文本、内容流、嵌入图像摘要和 72 dpi 页面像素均一致；**仅 PDF 文件第 6 页／印刷页 4 的图 1 不同**。第 6 页提取文本长度 A 912、B 918 字符；内容流摘要虽相同，但渲染图和抽取文本不同，故不能用内容流相同来证明图表相同。此比较是 A/B 机械差异定位加关键页视觉核，不是 27/27 页所有数字、图表含义与历史转写的人工语义验收；低分辨率像素相同也不能证明隐藏层完全一致。

| 第 6 页图 1 人群顺序 | A 可投资资产总规模 / 图中占比 | B 可投资资产总规模 / 图中占比 |
|---|---|---|
| 高净值人群 | 约 57 万亿元 / 约 30% | 约 84 万亿元 / 约 35% |
| 富裕人群 | 约 34 万亿元 / 约 18% | 约 41 万亿元 / 约 17% |
| 大众富裕人群 | 约 25 万亿元 / 约 13% | 约 30 万亿元 / 约 12% |
| 大众人群 | 约 74 万亿元 / 约 39% | 约 86 万亿元 / 约 36% |

这是一项**实质图表数值冲突**，不是单纯排版差异。图 1 的统计口径、数据时期及 A/B 更正原因未由贝恩发布页解释；不得混用 A、B 数值，也不得以 B 的文件修改时间较晚就称 B 是官方现行修订版。上述均仅可表述为 2023 年报告图示，不能用作 2026 年市场规模事实或投资建议。

## 历史原件与转写：两个知识 ID 分别处理

| ID / 登记来源 | 当前实算指纹与原件状态 | 页级对应、判定与下游使用 |
|---|---|---|
| `KB-71-HEALTH-REPORT-202593FDB7B8` / `SRC-20260917-001-0104` | 登记 SOURCE 是 `.md` 转写，实算 `sha256:653c669fdb35a33eba4424a4619d5ab13bcefdf240fac0434ee72f42269f4bb1`；正式 KB 实算 `sha256:58a9ec63b89b1ea92406bd2f014083cecb1848383190ed90ac0504524820eaeb`。旧 PDF 声明 `sha256:202593fdb7b8f5d040b57840a5dc1e67b43687f6fc9ff727002aef0ba1e91e96`，原字节已缺失。 | 历史转写第 2 页是“每日分享 50+ 行业报告”等第三方插页；第 1 页对应官网第 1 页，第 3–27 页依次对应官网第 2–26 页，官网第 27 页在旧转写中无对应页。旧转写图 1 位于第 7 页，OCR 可识别 A 的 57/34/25/74 和 30/18/13/39，但 OCR 不能证明旧 PDF 等于 A。整份旧知识 `insufficient / hold`；第三方插页不进入新正式正文或向量。 |
| `KB-71-HEALTH-REPORT-A4898BF39511` / `SRC-20260917-001-0105` | 登记 SOURCE `.md` 实算 `sha256:b12a35384c4b4ae9fb2dfc181dd38fac883439fd622219b1314cf1d5915b0e8d`；正式 KB 实算 `sha256:b8cdc3910ccb14a40f5e282096ba889bcb5a5ba84c9e6e49d420d953d039ed8b`。旧 PDF 声明 `sha256:a4898bf395117e402963510b4859b87b303d4c0832385950c6f2899e67fc05e6`，原字节已缺失。 | 旧转写第 1–27 页与官网 A/B 具有同序目录、正文和尾页结构，未见上述第三方插页；旧第 6 页图 1 的 OCR 数字也是 A 的 57/34/25/74 和 30/18/13/39。相似文本及图值不足以证明旧 PDF 与 A 字节相同，也不足以裁决 A/B 哪个为现行。整份旧知识 `insufficient / hold`。 |

两份 ID 的旧 PDF 声明指纹彼此不同；A/B 的实算指纹与二者均不同。历史原件缺失、当前第一方候选可得是两个独立事实。旧转写图表文本有乱码，无法据此宣称全部图注、脚注、版式或数字已重验。两份当前索引状态均为 `review / pending_review / internal`、`last_verified_at=null`；正式版本各为 v1.0，无显式替代关系。贝恩发布页明示的窄命题“2023 年发布及当时预测”可 `supported / qualified` 归因引用；**两份完整旧知识的现时适用性仍为 `insufficient / hold`**，不激活、不向量发布。

## 下一批 local-only 候选与精确前态门（本批不执行）

1. 候选 A、B 如需保全，应各给一个**新** `SRC-YYYYMMDD-...` 编号，分别保留官网文件名及上表实算 SHA，登记发布方 URL、下载日、27 页、`source_date=2023`（年精度）及当前 `rights=unverified`；不得重写、改名或删除已登记的两个历史转写 SOURCE。若官网或贝恩正式说明能明确 A/B 版次和图 1 更正口径，附证据后再决定选用；目前 A/B 均只能 local-only 候选。
2. 若决定生成新正式 MD，先确认一个知识主题/适用范围与两个旧 `knowledge_id` 的保留、重复或替代关系；不凭同题自动合并。新版本须标明历史 2023 研究、图 1 数值采用哪一 PDF、旧插页排除及未核页/权利边界，先 `review / pending_review`、`last_verified_at=null`。SOURCE、KNOWLEDGE、VERSION、TAG 四索引及全局目录同事务更新；另做图表逐页语义验收、使用权与敏感级别复核，不能从此次 27 页机械比较跳到 active。
3. 后续任何落盘/切换前须重算并匹配目标前态：两份正式 KB 的 SHA 分别为 `58a9ec63…`、`b8cdc391…`；两份登记 SOURCE 分别为 `653c669f…`、`b12a3538…`。本地四索引 `KNOWLEDGE_INDEX/SOURCE_INDEX/VERSION_INDEX/TAG_INDEX` 的 SHA 依次为 `d7ce5eabe656b839052173288faad0ffda6ba67056a7ed281fd071df391e3b3d`、`fc01d5df37bdb2bac5c4dfc19caad81073902229f383d9fb9f54290e81cb221f`、`a952229736ff76c054d2fccc4cbdf409448064b33d048d5c85f17d2a0ef38d2f`、`7c04679fc02f6fca456c4c5ad87571e9a7247f72054df23ef2a35607f64d771d`。全局四索引同序 SHA 为 `dc925f144f0d000e11fa4e1a7d92142cbeba70d954dec5d999d25e0d3bd4b242`、`4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067`、`c7e6b198cd8138c7d17809c2fdd90fe35cf9c943032bcd39c216f5a49f85bb2c`、`11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`。以上是 2026-09-25 本批读取时的前态，不是永久授权；任一漂移须重新冻结。
4. 排除：历史 SOURCE 改写/删除；两个旧 KB 的静默激活/合并；访问级别更改；`confidential/restricted` 内容、第三方插页、完整贝恩 PDF 及未经权利核定文本进入外部 Provider；数据库/向量/集合/模型/Schema/Portable/Live/Current 的任何改动。后续外部处理、正式版本切换或投影还须各自精确目标、权利、敏感级别、备份、用户 A2 与平台权限门。

结构性核验：`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` 退出码 0、`errors=[]`，80 资产、853 登记来源、767 正式 MD、320 索引；已知第三方插页审查数仍 74，来源/知识访问级别冲突仍 1（不是本批新增）。`env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required` 退出码 0、0 Finding、`mutations=0`，活动发布清单 80，线上 `missing_documents=0`、`enabled_extras=0`、`unknown_extras=0`。这些仅证明库与活动投影未因本批受损，不证明上述内容已可激活。临时 PDF 和渲染图核验后精确清理，不纳入知识根。

<!-- PAISHU_META created_at=2026-09-25T13:54:32+08:00 updated_at=2026-09-25T13:54:32+08:00 last_verified_at=2026-09-25T13:54:32+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
