# Batch 17｜其他 99 份待复核知识的本地来源分流

- 核查日期：2026-09-25（Asia/Shanghai）；负责人：PAISHU。
- 冻结集合：`FULL_CORPUS_DISPOSITION_LEDGER__20260925.json` 中 `disposition=review_other` 的 **99 个不同 `knowledge_id`**。本次读取的台账文件 SHA-256：`c38b0300cec1c00974707fe0934ec3be26635c95e4908ffd013de90bb8dfe902`；本报告前态为不存在。该台账是本批分组前态，不以本报告重分类正式知识状态。
- 目的与边界：仅判本地文件存在、登记指纹与下一批离线复核的可行性；不判知识已有效，不激活、不发布、不修改 SOURCE、正式 KB、四索引或向量。

## 逐 ID 检查方法与结果

每条记录以 `current_document_path` 中 `/10_知识文档_KB/` 之前的目录为资产根，再把 `source_ref` 相对于**该资产根**解析；用 `asset_path#source_id` 查全局 `SOURCE_INDEX.md`，并查资产内 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md`，不能只按同名文件或裸 `source_id` 匹配。对文件实际字节重算 SHA-256，与台账的当前知识指纹和两级来源索引对照。检查仅用路径、元数据、必要的文件签名及少量来源头部；未逐字阅读 99 份知识正文。

| 检查项 | 本次结果 | 边界 |
| --- | ---: | --- |
| 冻结集合与访问级别 | 99：`internal` 73、`confidential` 25、`public` 1；状态均为 `review` | 访问级别只是现状，尤其 `public` 不表示已完成隐私或外部发布审核。 |
| 当前正式 KB | 99/99 存在；实际 SHA-256 与台账 `current_document_sha256` 相同 | 字节一致不等于内容正确或当前适用。 |
| `source_ref` | 99/99 文件存在，均能按资产根与对应来源 ID 定位；实算 SHA 与两级 `SOURCE_INDEX` 相同 | `source_ref` 可能指 manifest、引用卡或配图，不等于原始正文。 |
| 所有关联 `source_ids` | 460 次 ID 关联，按资产路径和 ID 去重为 223 个来源对象；223/223 存在、实算 SHA 与资产及全局 SOURCE_INDEX 一致；两级索引同 ID 的相对路径、SHA、访问级别 223/223 一致 | 同一来源服务多个知识 ID，不可把 460 当 460 个独立原件。 |
| 缺失/指纹/密级错误 | 文件缺失 0、SHA 不符 0、`source_ref` 未登记 0、来源访问级别与知识不符 0 | 当前只证明已登记字节可追踪。 |

本地来源索引另有**追溯粒度缺口**：**仅在本批 `review_other=99` 交集内**，6 个资产的本地 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md` 涉及 25 个知识 ID、179 次来源关联，其 `linked_knowledge_ids` 格不是逐个 ID，而是字面值 `typed in document frontmatter`。这**不是全库占位总数**：独立只读 `rg` 显示全库 7 份本地 SOURCE_INDEX 共 701 行该字面值；第 7 份健康报告资产不属于本批 99。全局 SOURCE_INDEX 未含该占位。本批已通过正式 KB 的 `source_ids` 与该资产索引的 `source_id` 核实关系，故这不是文件或 SHA 错误；但从本地 SOURCE_INDEX 单表不能直接反查这 25 个 ID。全局 SOURCE_INDEX 有 `asset_path#source_id` 与真实 SHA，却不提供逐知识 ID 反向列表；需联查 KB frontmatter。此处只记录缺口，不擅自回填索引。

| 本地 SOURCE_INDEX 所属资产（路径后接 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md`） | 本批 ID / 关联数 | 涉及的完整 `knowledge_id` |
| --- | ---: | --- |
| `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | 2 / 24 | `KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-02-CASE-SCHEMA-AND-EVIDENCE-3BDD5D5FA29C`<br>`KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-03-HEALTHCARE-BOUNDARY-C63B6A02B6C9` |
| `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | 6 / 36 | `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-CASE-INDEX-84CC15CE8571`<br>`KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-GAP-REGISTER-68CF3872374B`<br>`KB-52-AI-CONTENT-ENGINEERING-COURSE-HEURISTIC-REGISTER-2C1B9F1FEBDD`<br>`KB-52-AI-CONTENT-ENGINEERING-COURSE-RAG-QA-SEEDS-052DCCB59EA7`<br>`KB-52-AI-CONTENT-ENGINEERING-COURSE-TOOL-PLATFORM-REGISTER-E2F788EAEFE0`<br>`KB-52-AI-CONTENT-ENGINEERING-COURSE-TRAINING-DELIVERY-PLAYBOOK-BD95AFBDC3AA` |
| `60-AI能力层/65-AI工作流与智能体协作/ai-self-media-workflow-corpus` | 8 / 85 | `KB-65-AIGC-XIAOHONGSHU-PREDICTION-AIGC-E83D3A3ABE7A`<br>`KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D`<br>`KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E`<br>`KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B`<br>`KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5`<br>`KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872`<br>`KB-65-RESEARCH-VIRAL-CONTENT-DOC-0F3358502B2F`<br>`KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45` |
| `60-AI能力层/65-AI工作流与智能体协作/ecommerce-six-blades` | 1 / 2 | `KB-65-ECOMMERCE-SIX-BLADES-COMPLIANCE-REFERENCE-ED6C8CD904EE` |
| `70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809` | 7 / 28 | `KB-72-ZK-SKILLS-METHODS-20260809-00-KNOWLEDGE-MAP-594E159320D7`<br>`KB-72-ZK-SKILLS-METHODS-20260809-01-VISUAL-UI-DESIGN-875D7EFA25ED`<br>`KB-72-ZK-SKILLS-METHODS-20260809-02-CONTENT-GROWTH-SEO-8CBD749F9BA5`<br>`KB-72-ZK-SKILLS-METHODS-20260809-03-PRODUCT-STRATEGY-ANALYSIS-5AC7E1D7BE47`<br>`KB-72-ZK-SKILLS-METHODS-20260809-04-COMMERCE-VISUAL-DELIVERY-CA0907BE8C8A`<br>`KB-72-ZK-SKILLS-METHODS-20260809-05-VIDEO-NARRATIVE-EDITING-0D699772249F`<br>`KB-72-ZK-SKILLS-METHODS-20260809-08-RETRIEVAL-GUIDE-0EBEB539FC84` |
| `80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809` | 1 / 4 | `KB-83-ZK-SKILLS-INTAKE-20260809-DEDUP-AND-RELATIONSHIPS-B8E674FEF264` |

## 来源性质：避免把登记卡当原件

以下为 99 个 `source_ref` 的**互斥分流**，依据文件类型、文件名和必要结构线索；只作初筛，不作为版权、作者或事实有效性鉴定。

| `source_ref` 性质 | ID 数 | 解释 |
| --- | ---: | --- |
| 可直接打开的二进制源载体 | 8 | PDF 2、DOCX 3、PNG 3。它们确有本地登记字节；PNG 仍可能仅是局部截图/附件，不能推定完整原件或授权。 |
| 实质内容 Markdown，原生性尚不能机械裁决 | 23 | 文件看似文章、方法、课程或用户定义正文；其中可能含原始用户材料、汇编稿、转写或经过排版的副本。保守记 `ambiguous`，需逐项看生成史、原件声明和适用范围。 |
| 引用、清单、登记或 manifest | 64 | 包括 `source-reference.md`、`source-note.md`、`source-map.md`、`SOURCE`/课程登记、`source-manifest.yml`、`evidence-register.yml`、`source-inventory.json`、README、LICENSE 等。25 份 `confidential` 的当前 `source_ref` 均是 `source-reference.md`。此类文件可证明登记路径，不可代替所引用的原始正文。 |
| 结构化数据或派生证据 | 4 | `public-cases.json` 两项、`paragraphs.jsonl` 一项、`claim-ledger.jsonl` 一项；需核数据上游及真实/合成边界，不能把 JSON 名称当独立原始研究。 |
| 合计 | **99** | 此表按主 `source_ref`，不覆盖所有 `source_ids`。 |

跨越主 `source_ref` 查看全部关联来源时，有 **17/99 个 ID** 至少关联一份 PDF、DOCX、XLSX、PNG、WEBP 或 ZIP；许多只是同一资产的配图或重复挂接。尤其“起心动念 AI 变现最小闭环”三份本批知识的 `source_ref` 指 `source-manifest.yml`，但其关联列表内确有另行登记的 ZIP/PDF；反之，某些主 `source_ref` 是 PNG，所需正文在另一关联 MD。故本批没有把“主引用为 manifest”直接判作“没有原件”，也没有把“有图片”直接判作“完整来源已满足”。

## 下一批离线复核候选（7 个 ID；均未激活）

选择标准：`internal/review`、已登记的本地可读实物、来源 SHA 通过、可在**不联网**情况下先做源文—知识条目对照；业务内容具有复用价值。多个 ID 可共用一套源文件，因此 7 个 ID 不等于 7 套独立证据。下表路径均相对 `knowledge-retrieval/`；`sha256:` 是本次对 SOURCE 真字节的复算值。

| 候选 ID | 关键原件位置与本次 SHA-256 | 下一步需人工核验 |
| --- | --- | --- |
| `KB-21-ACQUISITION-COPY-SCRIPT-FRAMEWORK-METHODOLOGY-D866ED24FCE1` | `20-资产层/21-内容表达资产/acquisition-copy-script-framework/00_知识源文件_SOURCE/SRC-20260917-001/01-source-top.png` — `sha256:8f0767f4d8067e594a976711efd0e0887502996cbe49571c176b12775ea29816`；同目录 `02-source-bottom.png` — `sha256:3b2db57af20a91e19994dbe1d79fb57dd47e95dac5d449f1a9d9b9371c451a40` | 两张截图是否覆盖完整框架；视觉逐项比对与截图版权/来源身份。 |
| `KB-25-CLIENT-MATERIALS-INTAKE-RAG-CARDS-21DF67F3F845` | `20-资产层/25-模板与组件/client-materials-intake/00_知识源文件_SOURCE/SRC-20260917-001/客户素材需求清单_原始版.docx` — `sha256:5fe77a3286302c86608caf7316bd41b3cc85b7594268000f3bece6df1ffb68d7`；同目录 `客户素材需求清单_修订完善版.docx` — `sha256:ee9ee7e6877bbfb9f2906035f3abe58924629c2ef6d462c9c2af0f8dcb7a4ebf` | 原始/修订两版差异、RAG 卡是否遗漏客户敏感字段、可复用范围。 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-RAG-CARDS-1645C2198F61` | `50-方法论与交付层/51-方法论与已验证规律/ai-monetization-minimum-loop/00_知识源文件_SOURCE/SRC-20260917-001/original-qixin-dongnian.zip` — `sha256:93e4582bd45dd7bea1beda3c1e4a8cc7ba91efad4dc69b076b7866efde982f28`；同目录 `original-qixin-dongnian-ai-monetization.pdf` — `sha256:a493d8867f66f6836732314f428f0044d54ed839cb069fb5e4b7e9fac74898bb` | manifest 将 ZIP 标为主源、PDF 标为对照源；源文、23 幅图片、35 页 PDF 与 RAG 卡映射及讲述者/权利范围仍待核。不能把 `source-manifest.yml` 或 `pdf-extracted-pages.md` 当原件。 |
| `KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73` | `60-AI能力层/61-提示词资产/aigc-video-prompt-templates/00_知识源文件_SOURCE/SRC-20260917-001/ai-short-drama-comic-premium-video-prompt-template.docx` — `sha256:8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda` | 模板字段、版本、实际模型/平台适用性与效果证据；不能因文件仍在就认定 2026 年有效。 |
| `KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A` | 同资产 `00_知识源文件_SOURCE/SRC-20260917-001/ecommerce-ai-video-prompt-template.docx` — `sha256:512e084f7827c7d610d67ca0fca795e862317400ee763d4410647f216814d1b0` | 此 ID 的 `source_ids` 已包含电商 DOCX，但当前 `source_ref` 仍指上一行短剧 DOCX；须核条目实际主源并精确修正引用计划，当前不动。 |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-00-INDEX-90DD1B44B31E` | `70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends/00_知识源文件_SOURCE/SRC-20260917-001/2026世界人工智能大会暨人工智能全球治理高级别会议全量演讲稿汇总.pdf` — `sha256:7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025`，本地 `pdfinfo` 230 页 | 先离线核目录与定位；来源说明明确这是用户提供的**第三方整理稿，不等于官方完整实录**。对外人名、原话及数据还须回到其所引官方来源核实，且权利未自动放行。 |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-02-INDUSTRY-CARDS-3268091D5A83` | 与上一行同一 PDF、同一 `source_id=SRC-20260917-001-01`、同一实算 SHA | 离线核各行业卡的 PDF 页码、引述强度及统计期；不可把汇编稿当大会官方观点或独立第二来源。 |

这 7 项只是**下一批人工审查优先队列**，不是已核验事实或出版许可。其余本批 ID 继续 `review`：优先找真实原始载体、区分转写/引用卡与内容源，对 23 个 `ambiguous` Markdown 单项定性；`confidential` 25 项保持本地隔离，不进入 `internal` 投影；`public` 1 项在任何公开使用前复核隐私和权限。

## 本批处置边界

未改任何正式知识、SOURCE、索引、访问级别或 `last_verified_at`。`review_due_at` 逾期只说明待复核，不等于知识已失效。后续如要修正上述引用、版本或状态，须先按具体 ID 冻结当前知识与索引指纹，核真实原件、适用期、权利与敏感级别，再另立准确目标的执行计划；数据库、向量、Provider、Portable、Live、Current 均不在本批。

## 工程验收

本批落盘后，`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` 退出码 0、`errors=[]`，既有资料社群标记 74、独立下载站水印 8、来源访问级别冲突 1；`env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required` 退出码 0、0 Finding，80 份活动发布清单与线上 enabled 对账一致。两项均为结构与投影验收，不证明这 99 份知识的内容有效或权利已获准。

<!-- PAISHU_META created_at=2026-09-25T15:30:48+08:00 updated_at=2026-09-25T15:30:48+08:00 last_verified_at=2026-09-25T15:30:48+08:00 authority_scope=project source_hash=sha256:c38b0300cec1c00974707fe0934ec3be26635c95e4908ffd013de90bb8dfe902 freshness_status=current supersedes=none superseded_by=none -->
