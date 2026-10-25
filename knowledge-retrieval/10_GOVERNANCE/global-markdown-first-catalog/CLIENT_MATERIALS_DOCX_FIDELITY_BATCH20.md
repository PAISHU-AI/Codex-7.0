# Batch 20｜客户素材需求清单 DOCX—检索卡片保真核查

- 核查日期：2026-09-25（Asia/Shanghai）；知识库负责人：PAISHU。
- 有界目标：`20-资产层/25-模板与组件/client-materials-intake`，重点 `KB-25-CLIENT-MATERIALS-INTAKE-RAG-CARDS-21DF67F3F845`。本报告仅为本地只读证据；不构成卡片激活、客户授权、外部处理或向量发布。
- 结论：**四卡的主要问答可在修订版 DOCX 定位；原始版不是四卡的完整直接来源。当前正式卡片外层为 `review/pending_review`，内部旧卡元数据却写 `status: active`，且外层 `source_ref` 指原始版、卡内指修订版，存在检索误读和来源血缘混淆。维持 `review/hold`，可提出有界本地修订，不能自动激活。**

## 冻结前态与来源身份

本报告路径在执行前不存在。以下为当前本机真实字节实算的 SHA-256；来源编号、路径和指纹与本资产 `SOURCE_INDEX.md` 三行一致。路径均相对 `knowledge-retrieval/`。

| 对象 | 来源编号/路径 | SHA-256 / 状态 |
| --- | --- | --- |
| 原始版 DOCX | `SRC-20260917-001-03`；`20-资产层/25-模板与组件/client-materials-intake/00_知识源文件_SOURCE/SRC-20260917-001/客户素材需求清单_原始版.docx` | `5fe77a3286302c86608caf7316bd41b3cc85b7594268000f3bece6df1ffb68d7` |
| 修订版 DOCX | `SRC-20260917-001-01`；同一 SOURCE 批次下 `客户素材需求清单_修订完善版.docx` | `ee9ee7e6877bbfb9f2906035f3abe58924629c2ef6d462c9c2af0f8dcb7a4ebf` |
| 修订版 MD 转写 | `SRC-20260917-001-02`；同一 SOURCE 批次下 `客户素材需求清单_修订完善版.md` | `43261cdcc350f365c3250b984f910701594e978bba8e4c5795a67c04f73f1192`；派生转写，不是独立授权来源。 |
| 当前正式 RAG 卡片 | `20-资产层/25-模板与组件/client-materials-intake/10_知识文档_KB/rag-cards-21df67f3f845__20260917.md` | `0444446d3a3b82049f4f8440773853c0bc86d77737fadd426e1ba7b0e6d06817`；`review/pending_review/internal`，`last_verified_at: null`。 |
| 同资产结构化清单知识 | 同级 `10_知识文档_KB/checklist-schema-de9060083fbf__20260917.md` | `aa1c5f2e4fb011e7af0233cfb33d70425001fef976f8f40d9e797bb0b789b7b9`；单独 `active/current`，不传递给 RAG 卡片。 |

本地四索引前态：`KNOWLEDGE_INDEX.md` `7640e12ab723f1f11dfd9d6fcffed257f5969e3e474b9020f92527d781ceb038`；`SOURCE_INDEX.md` `9f003c0ff2cbae19c86f0fb4bd522e871625caa611bfac22dd7d4094d53a07af`；`VERSION_INDEX.md` `a28ef1c44d7fa95889b065be9bd490aeadeb44e89b669d43e61dc2f686fa1dc1`；`TAG_INDEX.md` `f005a231d979e3e0a821ec5a647e03bc0d0cdb0b6639f4126a01b06092b0bda5`。`KNOWLEDGE_INDEX` 对本 ID 明列 `review/pending_review`；`VERSION_INDEX` 的 `is_current=true` 仅表示版本链中的当前文件，**不等于知识已激活**。

## DOCX 版本与检查覆盖

使用 bundled documents `read_review` 路线，仅在 `/private/tmp` 渲染副本并对原件做只读 OOXML/表格解析。原始版为 17 段、7 表/63 表格行、渲染 3 页；修订版为 33 段、11 表/96 表格行、渲染 5 页。两份 DOCX 均未检出内嵌 `word/media/` 图片。8 张页图已逐页检查表格结构和跨页布局；bundled LibreOffice 的中文字体缺失令渲染中文字呈方框，**不能据此宣称 8/8 页中文视觉逐字保真**。中文内容判断采用 `python-docx` 的段落/表格文本及 OOXML。修订版 DOCX 的非空且不少于 5 字符的段落/单元格文本，经空白归一后在登记修订版 MD 中检得 240/240；这只证明文本覆盖，不证明版式、图表视觉或授权等价。

原始版有图片需求、短视频需求、品牌/权益资料三部分，视频输入位于表 6，未见独立项目基本信息表、版权/AI 处理授权及交付验收部分。修订版增加项目基本信息表 2、版权/授权/信息安全表 10、交付验收表 11 和提交自检段落；原有图片/视频/品牌条目扩写了字段与条件。DOCX 正文未给可确定的报告/模板来源日期，故不能把登记日或文件修改时间充作 `source_date`。

## 四卡逐项对照

下表的 `TnRm` 指修订版 DOCX 第 n 个表格第 m 行；`P` 指段落。表格位置是可复核的结构地址，不是原文件的印刷页码。

| 卡片 | 修订版直接位置与原始版关系 | 结论和限制 |
| --- | --- | --- |
| `RAG-CLIENT-MATERIALS-001` 基本信息 | 修订版 `T2R2–R9` 分别列品牌/公司、项目/产品、对接人及联系方式、目标、平台、受众场景、日期、预算/边界。原始版没有该基本信息表。 | 答案字段**由修订版支持**；不能以当前外层所指原始版单独证成。表格只给空白填写项，未包含某客户真实联系方式或预算。 |
| `RAG-CLIENT-MATERIALS-002` 视频素材 | 修订版 `T8R2–R9` 列八类输入；人物/第三方资产授权另见 `T5R10`、`T10R3–R6`。原始版 `T6R2–R8` 有较早视频输入，但缺修订版的多项细化授权和 AI 条件。 | 主体为**修订版支持的整理摘要**，不是原始版逐字句；不能把列有 AI 白底图输入解读为客户已同意上传模型。 |
| `RAG-CLIENT-MATERIALS-003` 合规与授权 | 修订版 `T1R1`、`T5R8–R10`、`T8R3–R9`、`T9R3/R5/R10`、`T10R2–R8` 及提交自检 `P29–P30` 共同支撑“须补证/核授权/最终确认”的综合判断。 | 是**跨多处综合的治理性答案**，并非单句转写。源 DOCX 有 `待补充`、`待确认`，未检出字面 `待审核`；后者应标成 PAISHU 整理标签，不可伪装为 DOCX 原话。各产品价格、功效、认证、对比及案例本身均未在空白模板里核实。 |
| `RAG-CLIENT-MATERIALS-004` 交付验收 | 修订版 `T11R2–R8` 列批次、文件、验收标准、修改轮次、反馈、最终确认人、归档命名；`T10R8` 要求客户/品牌方发布前审核，`P31–P32` 有提交自检。原始版无独立交付验收部分。 | 答案主体**由修订版支持**；`T11R7` 的姓名/职务/联系方式是空白字段，不能当真实客户数据。 |

## 状态、血缘、敏感性及权利门

1. 当前正式文件外层 `status: review`、`freshness_status: pending_review`、`last_verified_at: null`、`review_due_at: 2026-09-17`；四张内嵌旧卡均标 `status: active`、`confidence: 高`。优先以正式 wrapper 和四索引作检索状态判定，卡内旧状态不得放行当前事实或向量发布。逾期仅表示待复核，不证明失效。
2. 外层 `source_ids` 已包含三份登记来源，但单值 `source_ref` 指 `SRC-20260917-001-03` 原始版；四卡内嵌 `source_ref` 均指修订版 DOCX。对 001/004 尤其不能用原始版作为直接证据；应在拟议新版本中保留两版历史关系，并把主要卡片证据定向到 `SRC-20260917-001-01` 和表格行。派生 MD `SRC-20260917-001-02` 可作文本检索辅助，不能取代 DOCX 原件。
3. 修订版 `T2R4`、`T11R7` 要求联系人/最终确认人联系方式，`T10R7` 涉及订单、手机号、地址、身份证和客户资料脱敏；本次检查的是**未填空白模板**，没有把客户实值写入报告。今后若收到已填表，应单独核实际敏感级别、最小访问、保留期和使用目的，不能默认沿用本空白模板的 `internal` 级别。
4. 修订版 `T10R6` 同时列“允许 AI 生成/编辑”“仅允许人工剪辑”“不允许上传第三方平台/模型”“待确认”。未勾选的选项不是同意；不能将模板或卡片送外部 Provider 当作客户授权。`T10R2–R5` 的版权、肖像、第三方素材/商标也是待填确认项，`T10R8` 要求客户发布前最终审核。未发现客户签署的具体授权、实际使用范围/期限、来源作者权利或当前项目适用性证据，因此外发、商用再用和活化均 `hold`。

## 精确下一动作（本批均未执行）

1. 以本报告的 RAG 正式文件、三份 SOURCE 和四索引前态 SHA 为绑定基线，执行前逐一重算；任何漂移重做计划。PAISHU 先确认此四卡是否作为**空白采集模板的内部问答**继续使用，及 `待审核` 作为本地治理术语而非原 DOCX 原话的标注方式。
2. 若通过，提出同一稳定 `knowledge_id` 的新 MD 版本（本批不抢占版本号或文件名）：让 wrapper、正文四卡状态和四索引一致；卡片证据逐条列 `SRC-20260917-001-01` 的表格位置，保留 `SRC-20260917-001-03` 原始版本关系与 `SRC-20260917-001-02` 派生辅助关系；补写仅空白模板适用、个人信息与 AI 权限门。不得覆盖或改写已登记三份 SOURCE，也不默认改访问级别。
3. 新版即使完成本地修订，仍先维持 `review`，待负责人核原件、权利和适用性后才能刷新 `last_verified_at` 并审定激活；所有四索引和全局目录的交易目标、前态及回退另行冻结。数据库、向量、集合、Provider、Portable、Live、Current 均不在本批权限内。

## 工程验收边界

已运行 `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：`ok=true`、80 资产、853 来源、767 正式 MD、320 索引、0 错误；既有四 marker 待复核 74、下载站水印待复核 8、来源密级不符待复核 1。另运行 `env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required`：在线只读、`ok=true`、0 Finding、80/80 发布投影一致、0 缺失/启用额外文档、0 mutation。通过仅证明结构/投影一致，不能代替卡片语义、客户权利或个人信息检查。本批未修改原件、正式知识、索引或运行态。

<!-- PAISHU_META created_at=2026-09-25T16:18:54+08:00 updated_at=2026-09-25T16:20:59+08:00 last_verified_at=2026-09-25T16:20:59+08:00 authority_scope=project-governance-evidence source_hash=sha256:ee9ee7e6877bbfb9f2906035f3abe58924629c2ef6d462c9c2af0f8dcb7a4ebf freshness_status=current supersedes=none superseded_by=none -->
