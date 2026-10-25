# 贝恩 2023 白皮书与中信银行 2024 报告：第一方来源核验（Batch 10）

核查日：2026-09-25（Asia/Shanghai）。知识库负责人：PAISHU。本批仅核三个指定知识 ID；`mutation_authority=false`。PDF 仅在 `/private/tmp` 临时下载核验，**未登记 SOURCE、未替换历史原件、未改正式知识/四索引/向量**。养老金规模预测和财富管理调研是历史资料，不作现时投资或个人养老财务建议。

## 逐 ID 判定

| 正式知识 ID | 旧来源 / 当前前态 | 第一方发现、版本判断与使用边界 |
|---|---|---|
| `KB-71-HEALTH-REPORT-202593FDB7B8` | `SRC-20260917-001-0104`；登记 SOURCE 是历史 `.md` 转写，实算 `sha256:653c669fdb35a33eba4424a4619d5ab13bcefdf240fac0434ee72f42269f4bb1`；旧 PDF **声明**指纹 `sha256:202593fdb7b8f5d040b57840a5dc1e67b43687f6fc9ff727002aef0ba1e91e96`；当前 KB 实算 `sha256:58a9ec63b89b1ea92406bd2f014083cecb1848383190ed90ac0504524820eaeb`。 | [贝恩 2023-02-15 发布页](https://www.bain.cn/news_info.php?id=1591)第一方支持报告题名、当时预测口径与发布日；其域名下两个同题 PDF 均为 27 页，但均不等于旧指纹。**整份现存 KB：`insufficient / hold`**；官网发布页所明示的 2023 年历史预测可 `supported / qualified` 地引用为“贝恩当时预测”，不能陈述为 2025/2030 已实现。 |
| `KB-71-HEALTH-REPORT-A4898BF39511` | `SRC-20260917-001-0105`；登记 SOURCE `.md` 实算 `sha256:b12a35384c4b4ae9fb2dfc181dd38fac883439fd622219b1314cf1d5915b0e8d`；旧 PDF **声明**指纹 `sha256:a4898bf395117e402963510b4859b87b303d4c0832385950c6f2899e67fc05e6`；当前 KB 实算 `sha256:b8cdc3910ccb14a40f5e282096ba889bcb5a5ba84c9e6e49d420d953d039ed8b`。 | 同题另一个历史版本候选，旧指纹与上一份不同；贝恩官网两个 PDF 的 SHA 也各不相同。题名/27 页相同不构成一对一原件身份或替代关系。**整份现存 KB：`insufficient / hold`**；仅贝恩发布页已明示的狭义历史事实可带年份归因使用。不得自动合并两个 knowledge_id，也不得按文件名推断哪个对应哪个官网 PDF。 |
| `KB-71-HEALTH-REPORT-410F13B7A1E0` | `SRC-20260917-001-0114`；登记 SOURCE `.md` 实算 `sha256:488946a13874f8dc3369b07357c43c811ddf3251f3c3f901a830d8023cf46828`；旧 PDF **声明**指纹 `sha256:410f13b7a1e0713a17be45b81e85833746f54415a1da609d7bde3baff427701e`；当前 KB 实算 `sha256:8e4fa4b53039c69b010d9b4c50d0eea6cf73f956f730cafde1cc8b33057552fb`。 | 中信银行 2024 同版发布资料由联合发布方[富达基金的第一方页面](https://www.fidelity.com.cn/pension-zone/pension-survey/pension-wealth-management-development-report-2024/)提供完整报告下载；该 PDF 为 102 页，但不同于历史指纹。中信银行第一方 2024 发布页检索到相应报告/6506 样本线索，直接页面访问本轮返回 404，故不把搜索摘要当作已读全文。富达官网明确联合发布方、6506 有效样本及报告年份，可作 `supported / qualified` 的窄范围来源事实；**整份现存 KB：`insufficient / hold`**，不能自动替换或激活。 |

三份当前均 `review / pending_review / internal`、`last_verified_at=null`，旧原始 PDF 不在当前登记 SOURCE 中；`INVENTORY_V2.json` 为 `hold_original_pdf_missing`。旧转写 frontmatter 的 `source_url:null`，资料年份仅取自文件名。官网发布日不能无条件填为历史 PDF 的 `source_date`，PDF 元数据创建/修改时间也不是权威出版日期。

## 临时第一方 PDF 字节实证

| 第一方 PDF URL | 下载核验 | 实际页数 / 字节数 | 本次实算 SHA-256 | 对照结论 |
|---|---|---|---|---|
| [贝恩官网 PDF A](https://www.bain.cn/pdfs/202302151248597540.pdf) | HTTPS 下载成功；`file`: PDF 1.7 | 27 页；1,487,278 字节 | `sha256:fb5edc22409defc4d51e2ea1a259a9eafd4f6554c0a6c40deaa34a0c9ab6ded4` | 不等于 `202593…` 或 `a4898…` 任何一个历史指纹。 |
| [贝恩官网 PDF B](https://www.bain.cn/pdfs/202302160633191577.pdf) | HTTPS 下载成功；`file`: PDF 1.7 | 27 页；1,488,081 字节 | `sha256:92bb9cf38457729a04ef24455be10de495085308790b4f625b36d422b66d9897` | 与 A 本身也不同，且不等于任何一个历史指纹。PDF 文本抽取显示两份主要正文接近但第 6 页不完全一致；此为版本差异线索，不构成哪个“更新/权威”的自动裁决。 |
| [富达基金官网联合发布方 PDF](https://www.fidelity.com.cn/media/PDF/retirement-survey-report-cn-2024.pdf) | HTTPS 下载成功；`file`: PDF 1.4；封面为《中国居民养老财富管理发展报告》暨《养老社区白皮书》 | 102 页；16,928,325 字节 | `sha256:fef73b4671a2604ae541b89c5f7b7f0a494be178b4e30ec5c8325b3c898c5bfa` | 与历史 `410f13…` 不同；是同题新来源候选，不是历史原件复得。 |

上述 PDF 均只在临时目录核页数/字节/封面与必要页面，未抄写、外发或纳入向量。贝恩两份 PDF 的 `pdfinfo` 创建日期同为 2023-02-04，修改日期分别是 2023-02-15、2023-02-16；它们仅是文件元数据，不证明发布时间先后和适用性优先级。[贝恩官网发布页](https://www.bain.cn/news_info.php?id=1591)明示 `2023-02-15`，但其页面没有显式把 A/B 两份 PDF 建成可验证的单一版本链。

新来源候选若以后登记，需保持官网 URL 末段原文件名：贝恩 A 为 `202302151248597540.pdf`、贝恩 B 为 `202302160633191577.pdf`，联合发布方 PDF 为 `retirement-survey-report-cn-2024.pdf`，不能换成历史中文文件名。贝恩第一方发布页日期为 `2023-02-15`；两个 PDF 封面本身未见精确日，候选资料日期最多先记 `2023`（年精度），待版次核查后再裁定。中信/富达报告第一方标题明示 `2024`，候选资料日期先记 `2024`（年精度）；联合发布方的发布宣传时间与 PDF 元数据时间不能直接等同 PDF 正式出版日。三个候选的商业再版、外部分发、Provider 处理权利均**未核定**。

## 旧转写与页面风险

- 两份贝恩登记转写都标到第 27 页，符合第一方候选的页数，但旧 PDF 指纹不符，不能推断图表、封面、页内文字完全一致。旧文件名分别为 `中国养老金市场白皮书-贝恩-2023-27页.pdf` 和 `中国养老金市场白皮书-贝恩-2023.pdf`；二者是不同历史字节身份，不能因同题自动去重。
- 中信登记转写标到**第 103 页**，旧文件名却写 102 页；第 2 页是“每日分享50+行业报告”“全网唯一终身制知识社群”等资料社群插页。第一方 PDF 的第 2 页为发起/指导单位页，对应旧转写的第 3 页，显示至少前部有一页偏移。第一方 PDF 第 102 页抽取为空，旧第 103 页仅模糊 OCR；这支持“第三方插页+页码错位”线索，仍需页面视觉对照才能确定完整差异。该正式 KB 命中现行已知广告 marker，**不在本批新加第 75 条计数**。
- 中信报告由中信银行、信银理财、华夏基金、富达基金共同参与。富达页面记载 2024 调研有效样本 6,506；其网页同时明确书面同意前不得外发/复制富达材料，并提示投资风险。因此本批只用于内部来源核验，不能把官网下载等同于转发、商业再版、Provider 处理或向量上传权利。三份旧转写的本地知识使用已获用户确认，但 `commercial_republication_rights` 与 `external_distribution_rights` 均为 `unverified`。

## 下一独立批次的精确候选计划（不在本批执行）

1. 贝恩：先基于 PDF A/B 第 6 页的实际差异及官网链接关系冻结二者版次，再各做 27 页文本/图表/脚注抽查。若挑选其中一份作为新报告来源，必须分配新的 SOURCE 编号、保留官网下载文件名和真实 SHA，不重写 `SRC-20260917-001-0104/0105`，不声称复得历史原件；两个旧 KB 身份及替代关系需另由 PAISHU 决策。2023 对 2025/2030 的预测只以历史预测保存，现时结论另需最新官方数据。
2. 中信：以联合发布方 102 页 PDF 为**新来源候选**，逐页对照旧转写的第 2 页插入与后续页码、图表/样本/日期。若完整 QA 成立，再拟一份历史范围明确的新 Markdown 版本与索引事务；旧版本及原 SOURCE 完整保留，状态先 `review`、`last_verified_at=null`。资料和对外处理权利单独核定。
3. 上述任一方案执行前，重算三个正式 KB、三份登记 SOURCE、本地/全局四索引及目录的真实前态 SHA，形成绑定目标、排除项、验收和权限的另一个计划。禁止把本报告、题名相似、页数相同或外部可下载视为激活/向量授权；三 ID 本轮全部排除活动向量新增和改写。

证据基线：三份本地正式知识与 SOURCE 转写、本地 `SOURCE_INDEX`/`KNOWLEDGE_INDEX`、全局 `KNOWLEDGE_INDEX`、`INVENTORY_V2.json`；本批临时 PDF 只读实算与第一方网页。没有修改这些资产。

只读验收：`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` 退出码 0、`errors=[]`、来源 853、正式知识 767、`review_third_party_inserts=74`；`env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required` 退出码 0、Finding 0、`mutations=0`、活动发布清单 80 份，线上对账 `missing_documents=0`、`enabled_extras=0`、`unknown_extras=0`。这些结构性验收不代表三份内容已获激活或权利批准。

<!-- PAISHU_META created_at=2026-09-25T13:12:17+08:00 updated_at=2026-09-25T13:18:38+08:00 last_verified_at=2026-09-25T13:18:38+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
