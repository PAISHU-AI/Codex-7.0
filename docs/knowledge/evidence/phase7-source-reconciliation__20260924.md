# PAISHU 知识库第七阶段来源对账与候选梳理

> 格式分类纠偏（2026-09-24）：原 `phase7-health-source-reconciliation/INVENTORY.json` / `SUMMARY.md` 为 v1 历史快照，把 551 份 Markdown 转写统称为“原 PDF 缺失”。现按转写中记录的真实原文件名扩展名重新分类：533 份 PDF、18 份非 PDF（7 DOCX、2 DOC、5 JPG、2 PNG、1 XLSX、1 TXT）原件路径缺失，另 8 份为已登记 PDF 版本不匹配。当前派生清单为 `INVENTORY_V2.json` / `SUMMARY_V2.md`，摘要 `e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57`。下文引用 v1 的“551 PDF”表述仅保留历史过程口径，不能作为现行格式事实。

> 文本指纹分流：533 份 PDF 转写中识别出 58 组、涉及 117 份的规范化文本完全相同候选，另有 416 份单例。551 份转写及对应正式知识的真实字节指纹重新核对一致。18 份非 PDF 并非内容为空，而是 PDF 页码解析器不适用。机器清单 `phase7-health-source-reconciliation/NORMALIZED_TEXT_CANDIDATES.json`；解释边界见同目录 `NORMALIZED_TEXT_CANDIDATES.md`。本结果不授权自动合并、弃用或激活。

> 非 PDF 分流与权限门槛：18/18 份现存转写及其正式知识字节指纹对账一致；9 份 Office、7 份图片、1 份 XLSX、1 份 TXT 各有不同原件复核门槛。唯一发现的来源/正式知识访问级别冲突是 `KB-71-HEALTH-REPORT-78828578DD37`：来源 `restricted` 且含敏感联系方式信号，正式知识及索引却为 `internal`；正式知识正文只读检出 32 处手机号形态片段，不记录原值，也不等同于 32 个不同联系人。对带访问级别 frontmatter 的 551 份来源做只读交叉检查，该类冲突 1/551；未修改权限或展示个人数据。见 `phase7-health-source-reconciliation/NON_PDF_TRIAGE.md`、`NON_PDF_TRIAGE.json` 与待授权的 `ACCESS_TIER_MISMATCH_PLAN.md`。

> 后续更新：2026-09-24 已完成队列第 4、8、12 份的本地知识新版及索引修订，详见 `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase7-governance/LOCAL_REVISION_RECEIPT.md`。下文“只读”“未改知识”等表述记录的是来源对账初始阶段，不代表本日最终状态。三份知识仍为 `review`，向量未写入。

> 本日进一步进展：排名 9、10 已完成原件/课件主张定位与重复关系检查，分别形成“继续 review、优先去重为术语检索层”和“待 PAISHU 有限适用性审定”的提案；其余 11 份已按来源缺口分流。见同目录 `phase7-governance/TWO_SOURCE_CANDIDATE_DECISION_PROPOSAL.md`、`ELEVEN_CANDIDATE_EXCEPTION_LEDGER.md`。原队列为历史快照，排名 4、8、12 的旧前置哈希不得复用。

> 官方来源找回试点：4 个知识 ID、3 个报告主题已找到官方同题发布版并实测 PDF 页数和 SHA-256，但 4 个历史原件指纹均未匹配；其中 FAO 2017 为旧转写 145 页/官网 132 页，FAO 2020 旧转写 45 页/官方概要 44 页，养老金调查旧转写与协会官网 A 版同为 29 页但指纹不同。详见 `phase7-health-source-reconciliation/OFFICIAL_SOURCE_RECOVERY_BATCH01.md`。4 份仍为 `review`，未刷新核验日期、未登记新来源、未写向量。

> 本次复验：Markdown-first 验证器当前报告 80 资产、852 来源文件、766 正式 MD 文件、320 索引，0 错误；全局 `KNOWLEDGE_INDEX` 当前仍列 763 个知识 ID（93 active、658 review、12 deprecated），因此“766 正式 MD 文件”不可误写为“766 个当前知识 ID”。G10 离线治理审计 0 Finding、80 条向量发布清单；`service-mode off` 未检查数据库实时 enabled 数。

> 官方来源找回第二批：继续核对 3 个知识 ID、2 个报告主题，取得富达官网 2021 年报告与中国证券投资基金业协会托管的农村养老报告 PDF，实测均与历史原件指纹不同。富达旧转写之一的第 2 页含第三方扫码广告，官网 PDF 第 2 页为正常机构介绍，已明确为非报告插页污染；另一份旧转写前两页与官网版抽样对应，但尚未完成逐页等价核对。农村养老报告官网版与旧转写同为 62 页、封面身份相符，仍非同一指纹。见 `phase7-health-source-reconciliation/OFFICIAL_SOURCE_RECOVERY_BATCH02.md`。三份均保持 `review`。

> 来源搜索暂缓第三批：3 份 2020 年“国民免疫力认知调查报告”旧转写的文件名页数与转换说明页数各差 1；本轮仅取得 57 页第三方转载 PDF，均与历史指纹及转换记录页数不符，未取得中国保健协会官网原 PDF。医学/健康现时适用性未核验，三份继续 `review`。见 `phase7-health-source-reconciliation/SOURCE_SEARCH_HOLD_BATCH03.md`。累计已有 10/559 个健康报告知识 ID 进入定向来源搜索：7 个找到官方同题候选，3 个仅有非官方候选；历史原件逐字节找回仍为 0。

> 富达报告逐页文本对位：本日继续对上述 2 个已搜索 ID 复核，较干净旧转写 52/54 页可用正文与官网同页高度一致，另外两页为低文字量的视觉页；带广告旧转写 51/54 页可用正文对应，发现“第 2 页第三方广告插入 + 官网第 4 页正式前言缺失”。其正式知识 Markdown 仍含广告文本。见 `phase7-health-source-reconciliation/FIDELITY_2021_PAGE_RECONCILIATION.md`。这是同一批 2 个 ID 的深入核验，不增加累计搜索 ID 数，也不支持激活或原件字节等价。

> 农村养老报告逐页文本对位：协会托管 62 页 PDF 与 `KB-71-HEALTH-REPORT-AEB0755C51D8` 的旧转写有 59 页规范化可抽取文本同页完全一致；封面、图表目录、装饰尾页 3 页已做画面核对。第 7 页图表目录在旧 OCR 及正式 Markdown 中含误识别，不能作为精确图号/页码来源。PDF 指纹仍与历史原件不同，权利、图表和现时适用性未核验。见 `phase7-health-source-reconciliation/RURAL_PENSION_2022_PAGE_RECONCILIATION.md`。这是现有 10 个已定向搜索 ID 中 1 个的深入核验，不增加搜索数、不激活、不向量化。

## 本阶段结果

- 负责人：PAISHU。阶段性质：只读来源对账和复核候选梳理，未激活、弃用、改写或删除正式知识。
- 健康行业报告资产覆盖 559 份待复核知识：551 份的登记来源是 Markdown 转写，转写中记载的历史原 PDF 路径均不可用；另外 8 份指向 5 个已登记 PDF，但知识文档中的历史原件 SHA-256 与当前登记 PDF 的真实指纹不符。8 份并不因此判为内容错误或重复，只是版本等价性未证实。
- 5 个当前登记 PDF 已做只读封面、页数、真实字节指纹和关联知识核查。封面足以识别报告，不足以证明与旧转写逐页等价。养老金报告关联的 3 份转写、IBM 报告关联的 2 份转写存在相同或高度相似文本，但不能据此自动合并、弃用或补造原件指纹。
- 非健康报告的下一批候选为 16 份（11 internal、5 confidential）。83 条来源关联涉及 68 个去重来源，当前字节与 SOURCE_INDEX 登记指纹一致。16 份仍处于 `review / pending_review`，未取得 PAISHU 的适用性核验结论。
- 16 份正文与来源层级已逐份初读：3 份有明确旧契约/状态口径冲突（队列第 4、8、12 份），2 份有本地原件、进入逐条深度核验优先队列（第 9、10 份），其余 11 份继续核对原始依据、时效、权利或长期保留价值。这是工作分流，不是知识状态变更。

## 证据与复验

| 证据 | 结果 |
|---|---|
| 健康报告逐份清单 | 559 个唯一知识 ID；551 `hold_original_pdf_missing`、8 `hold_pdf_version_unmatched`；清单摘要 `a1ea2d16aa848cf31dc934e0ea06f3eee1e90c981e51df75b056de3ad4d1bb9a` |
| 非健康候选队列 | 16 个唯一 ID；不含健康报告资产；队列摘要 `ed916aa0998cd16d2d9e28e10cd4dcb33f5ac81214da2f641e7ed6805cb084e3` |
| 机器复验 | 两份摘要重新计算一致；559 份知识/来源字节复算一致；16 份候选及其 68 个去重来源指纹一致 |
| Markdown-first 全库验证 | 80 资产、848 来源、763 正式 Markdown、320 索引，0 错误 |
| 本轮治理复验 | `audit_knowledge_governance.py --service-mode off` 为 0 Finding、0 Repair Plan；`validate_knowledge_skill_closed_loop.py` 通过。`service-mode off` 不检查数据库实时状态 |
| 现有状态 | 93 active、658 review、12 deprecated；本阶段未改变。阶段 6 向量发布闭环记录为 80 enabled internal，本阶段未向数据库或向量写入 |

第 9 份候选的 ZIP 原件中 `起心动念.md` 与登记转写文件逐字节相同（17,634 字节；SHA-256 `8202dc880329ec6062b443064056dac46c1afc909f7f0835bbb6ccd8e3c091b5`）。第 10 份的 12 个问答来源定位均对应课件中的章节/小节。两项是来源链路检查，不是对内容有效性或商业成效的批准。

## 下一步执行结果

- 三份旧契约冲突已形成逐项修订准备单：绑定当前正式 MD 的真实 SHA-256、现行权威文件指纹、具体冲突段落和版本/索引门禁。第 8 份所写的 940 条段落与登记 JSONL 行数相符；冲突是旧 v2 目标及正文 `active` 与正式 `review` 状态不一致。本次没有覆盖旧版，原因是实质更新必须先登记现行来源并形成可验证的新版本链。
- 两份原件型候选已形成逐条来源定位矩阵：术语表 13/13 项有原文段落或明确概括来源；课程问答 12/12 项的核心方法与课件段落对应。两者只通过来源定位初审，均保留 `review` 和 `last_verified_at: null`，不支持真实收益、客户成效或当前适用性结论。
- 新增证据：`phase7-governance/STALE_CONTRACT_REPAIR_PREPARATION.md` 与 `phase7-governance/DEEP_REVIEW_PILOT.md`（均位于全局目录下）。

证据文件：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase7-health-source-reconciliation/INVENTORY.json`、同目录 `SUMMARY.md` 与 `FIVE_PDF_PILOT.md`；`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase7-governance/queue.json`、同目录 `SUMMARY.md` 与 `REVIEW_WORKSET.md`。复算程序：`scripts/build_phase7_health_source_reconciliation.py`。

## 未完成边界

559 份健康报告不能因封面识别或转写相似而直接激活。先按使用价值找回上游原 PDF/公开发布版，核对版本、日期、页码、权利，再蒸馏成可逐条溯源的知识。16 份非健康候选按工作单逐项核对，形成负责人判定后才冻结本地治理变更计划。若以后需要向量写入，另行绑定精确 internal 目标、前置哈希、备份和授权；5 份 confidential 始终不得进入 internal 集合。

本报告没有变更原件、正式知识正文、四大索引、Portable、Live、Current、数据库、向量集合或 Provider。

<!-- PAISHU_META updated_at=2026-09-24T15:42:35+08:00 last_verified_at=2026-09-24T15:42:35+08:00 authority_scope=project source_hash=sha256:e028092bba9f970a27453e13782c3170f1303b24959027237ecb6e877c8f4f57 freshness_status=current supersedes=none superseded_by=none -->
