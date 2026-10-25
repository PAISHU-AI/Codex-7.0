# Batch 45｜AI 内容工坊课程 6 ID 的桌面课件指纹漂移审计

- 核查日期：2026-09-26（Asia/Shanghai）；知识库唯一负责人 PAISHU。只读范围是 `knowledge-retrieval/50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/` 中 6 个当前 `internal/review` ID，以及其登记来源清单指向的桌面 PPTX/PDF。基线 [r08](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.md) JSON 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。本批不修复清单、不改原件、正式知识、四索引、访问级别或向量。
- [Batch17 的 99-ID 分流](REVIEW_OTHER_99_SOURCE_TRIAGE_BATCH17.md)已核库内来源路径与 SHA，但未比对本次桌面 PPTX 现时字节。本次确认的是**外部参照文件相对登记清单发生漂移**，不是“登记 SOURCE 文件 SHA 不符”。

## 当前知识和登记 SOURCE

六份正式 Markdown 均位于上述资产的 `10_知识文档_KB/`；主 `source_ref` 均为登记 `SRC-20260917-001-0001` 对应的 `evidence-register.yml`，而不是 PPTX 原件。下表的正式 MD SHA 是本次真字节复算，与 r08 一致；ID 前缀均为 `KB-52-AI-CONTENT-ENGINEERING-COURSE-`。

| ID 后缀 | 当前正式 Markdown | 真 SHA-256 |
| --- | --- | --- |
| `COURSE-CASE-INDEX-84CC15CE8571` | `course-case-index-84cc15ce8571__20260917.md` | `a6cbfed424fb4e05b902c1dbffd0bcc13fc682f85b0d5c9fd4e8720c74bc6aa0` |
| `COURSE-GAP-REGISTER-68CF3872374B` | `course-gap-register-68cf3872374b__20260917.md` | `4692894fc64365179d33c7644037125f5ab4af9662cf7cbdb322fb86d62e4946` |
| `HEURISTIC-REGISTER-2C1B9F1FEBDD` | `heuristic-register-2c1b9f1febdd__20260917.md` | `8f30eb7348ba7a39614199eebf1f165547e571d1c55c7d931e7a24966d97a555` |
| `RAG-QA-SEEDS-052DCCB59EA7` | `rag-qa-seeds-052dccb59ea7__20260917.md` | `775b119169c5eebd0847786e675dc25060cf0920229a6187461a728f5724a02b` |
| `TOOL-PLATFORM-REGISTER-E2F788EAEFE0` | `tool-platform-register-e2f788eae0__20260917.md` | `594c481801e553942332879064b22c0eb1225811bef7353a2016240e24d5a3d1` |
| `TRAINING-DELIVERY-PLAYBOOK-BD95AFBDC3AA` | `training-delivery-playbook-bd95afbdc3aa__20260917.md` | `5b74e45c6101341b095bf0deb0c49ee90155b9b346d6233cdd9054ad3a6d93de` |

该资产 `SOURCE_INDEX.md` 登记的 6 个对象 `SRC-20260917-001-0001` 至 `0006` 全部现存，真 SHA 6/6 与本地 SOURCE_INDEX 一致。`0001` 是课程证据登记，`0002/0003` 是结构化课程 JSON，`0004` 是[当前来源清单](../../50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/current-source-manifest.yml)，`0005` 是 PAISHU 作者扩展稿，`0006` 是来源说明。`0004` 真 SHA-256 `2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0` 与 SOURCE_INDEX 一致。**桌面 PPTX/PDF 本体没有独立 SOURCE ID，也不在 `00_知识源文件_SOURCE`**；不能称它们是已经登记且受原件不可变保护的 SOURCE 文件。

## 来源清单与桌面文件的现时对账

[登记来源清单](../../50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/current-source-manifest.yml) 的捕获时间为 `2026-07-29T20:14:00+08:00`，指定桌面 PPTX 为“当前可编辑源”、同目录 PDF 为“同版交付派生”。下表旧值来自清单，现时值由本次对真实文件重算。

| 对象 | 清单记录 | 本次现时文件 | 结论 |
| --- | --- | --- | --- |
| `/Users/hinchamtsang/Desktop/AI电商内容工厂/AI内容工坊课程内容/AI内容工坊课程内容.pptx` | 177,743,321 字节；SHA-256 `a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f`；227 幻灯片、171 备注部件 | **177,743,259 字节**；真 SHA-256 **`785abff131861653fc937b7701173b28ea42f251878bb1b5f458f68d9f0ae9df`**；文件 `mtime=2026-07-31T13:36:24+08:00`，晚于清单捕获日；ZIP 完整性测试通过；当前仍为 227 幻灯片 XML、171 备注部件 | 字节少 **62** 且 SHA 不同，清单的“当前可编辑源”指纹已失配。结构数量一致只排除明显的页数/部件数变化，**不能证明幻灯片、备注、媒体或 ZIP 元数据内容等价**。旧 PPTX 字节未取得，无法定位差异或做逐页真对照。 |
| `/Users/hinchamtsang/Desktop/AI电商内容工厂/AI内容工坊课程内容/AI内容工坊课程内容.pdf` | 13,769,248 字节；SHA-256 `a906f6f20a80654392dd4517bdc63f6a3f358412265c677832ed28a37fe36356`；227 页 | **13,769,248 字节**；真 SHA-256 **`a906f6f20a80654392dd4517bdc63f6a3f358412265c677832ed28a37fe36356`**；`pdfinfo` 为 227 文件页 | PDF 与清单字节一致，可作清单所记交付派生的保真证据；**不能反证或修复 PPTX 漂移**，也不证明当前 PPTX 与该 PDF 仍同版。 |

## 内容及权限边界

登记的 `evidence-register.yml` 明示 `owner_confirmed_external_use_at=2026-07-15`，但也区分 `owner-asserted` 与第三方独立验证；案例效果、客户/儿童/食品健康相关内容不得扩写成普遍效果或医疗功效保证。平台规则、工具版本、经验阈值为 `needs-refresh`，其说明要求每 30 天复核；登记 `last_reviewed_at=2026-07-29`，至本次已超过 30 天。模块 C 与案例②的原课正文缺口为 `gap-declared`，PAISHU 作者扩展稿不能冒充旧 PPTX/PDF 原页。上述限制本来存在，PPTX 指纹漂移使本轮更不能仅凭 PDF 保真刷新任何正式知识的 `last_verified_at`。

## 处置与下一动作

六个 ID 维持 `review/pending_review/internal`，不改 `source_date`、`last_verified_at`、`review_due_at`、知识核心正文或检索投影。**既不把旧清单中的 PPTX SHA 改成现时 SHA，也不覆盖/复制桌面原件到已登记 SOURCE 批次**。当前未发生数据库、Provider、向量、Portable、Live 或 Current 写入，未执行清理。

要继续建立可激活的正式版本，先取得或确认 2026-07-29 捕获时的旧 PPTX 字节，或由 PAISHU 明确选择 2026-07-31 后现时 PPTX 作为新来源版本。后一情形仍需新来源编号/批次、保持原文件名、计算真实 SHA、核 227 页/171 备注部件和关键 ACE 位置、确认与 PDF 的版本关系、复核 `needs-refresh` 主张及客户/第三方权利，再生成同稳定 ID 的新 Markdown 版本并同步四索引。**目前无法判定 62 字节到底改了什么**，因此不能以“只是元数据变化”为由自动激活。

<!-- PAISHU_META created_at=2026-09-26T01:20:26+08:00 updated_at=2026-09-26T01:20:26+08:00 last_verified_at=2026-09-26T01:20:26+08:00 authority_scope=project-governance-evidence source_hash=sha256:2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0 freshness_status=current supersedes=none superseded_by=none -->
