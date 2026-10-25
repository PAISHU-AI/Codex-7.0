# 第七阶段非健康候选复核工作单

> 进展更新：排名 4、8、12 的旧契约问题已产出 2026-09-24 正式 Markdown 新版本并同步四索引，详见同目录 `LOCAL_REVISION_RECEIPT.md`。下方初读表保留当时发现；三份仍为 `review`，不代表负责人有效性核验已完成。

> 2026-09-24 后续分流：排名 9、10 的来源与重复关系见 `TWO_SOURCE_CANDIDATE_DECISION_PROPOSAL.md`；余下 11 份的来源缺口见 `ELEVEN_CANDIDATE_EXCEPTION_LEDGER.md`。16/16 已有逐项出口，但没有新增 active；原 `queue.json` 中排名 4、8、12 的旧 MD 哈希已被新版本替代，不得复用为执行前置条件。

负责人：PAISHU。绑定队列摘要：`ed916aa0998cd16d2d9e28e10cd4dcb33f5ac81214da2f641e7ed6805cb084e3`。本单只记录核验问题，不构成激活、弃用、来源日期认定或向量发布决定。

16 份均仍为 `review / pending_review`，`last_verified_at` 未有负责人核验值，`review_due_at` 为 2026-09-17。到期仅表示待复核。队列中的 83 条来源关联（68 个去重来源）的当前文件字节与 SOURCE_INDEX 登记 SHA-256 一致；来源存在与指纹一致不等于适用性、权利或知识正文已核实。

| 排名 | 知识主题 | access | 首要核验点 |
|---:|---|---|---|
| 1 | AI内容工坊工具与平台引用登记表 | internal | 工具和平台是否仍可用；逐条区分稳定方法与会变化的供应商事实。 |
| 2 | 认知与案例诊断层 | internal | 各判断能否回到段落证据；案例是否有可公开/内部复用授权。 |
| 3 | AI内容工程化 RAG 问答种子 | internal | 问答是否与当前课程正文一致；不把检索种子当作独立权威。 |
| 4 | 知识库架构 RAG 卡片 | internal | 与当前 Markdown-first、四索引和 Johnny.Decimal 规则是否冲突。 |
| 5 | Video Generation Prompt Platform Review | confidential | 平台能力事实逐项复核；保持 local-only，禁止内部向量投影。 |
| 6 | Skill 架构模式 RAG 卡片 | confidential | 与现行 Portable/Live/Current 和 Agent/Skill 路由契约核对；保持 local-only。 |
| 7 | 线上课程招生与助教运营 RAG 卡片 | confidential | 是否有真实课程运营来源与适用范围；保持 local-only。 |
| 8 | 逐段证据索引 | internal | 检查段落定位是否仍能指向完整原始证据；区分索引与知识结论。 |
| 9 | 术语表 | internal | 术语定义与当前方法论是否一致；图片附件不能代替文本核验。 |
| 10 | 《从能力到增长系统》RAG 问答卡 | internal | 与整合课件源版逐条对照；检查重复表达和课件版本。 |
| 11 | 知识库索引 | internal | 核对大会演讲稿 PDF 的出处、页码与索引条目；仅有主题索引不等于外部事实核验。 |
| 12 | 渐进式总结与 RAG 化规则 | internal | 与当前知识治理标准及上游公开材料核对；区分方法建议和生效规则。 |
| 13 | 李继刚提示词风格分析 | internal | 分析所依据文本、日期和归属逐条核对；避免把推断写成作者事实。 |
| 14 | Writing Methodology Public Domain Review | confidential | 公共领域/版权结论需要权利依据；保持 local-only。 |
| 15 | 视觉 / UI / 设计系统方法卡 | internal | 来源为多级派生索引；追溯原方法与许可证，核对当前设计规范。 |
| 16 | AI Agent Security Public Article Review | confidential | 对外安全表述、资料权利和当前适用性逐项核对；保持 local-only。 |

复核出口须逐份给出来源定位、适用范围、权利/时效、重复关系和负责人结论，随后才可冻结精确目标与前置哈希。`confidential` 不进入 `internal` 向量集合；任何新向量写入均另需精确计划与授权。

## 正文与来源初读结论（非 PAISHU 负责人核验）

以下为候选分流，不改变任何知识的 `status`、`last_verified_at`、四索引或向量。`原件存在`仅指该资产 SOURCE 内有相应登记文件，不等于正文每条主张都已证实。

| 排名 | 初读分流 | 实际发现与下一项证据 |
|---:|---|---|
| 1 | 待版本核对 | 当前 SOURCE 批次保存课程结构化 JSON 和登记表，文中列出的模型、平台及产品能力会变化；须对照现行课件原件及逐工具当前能力，不把历史课堂观察当实时事实。 |
| 2 | 待原始证据 | SOURCE 批次是脱敏后的段落 JSONL 和来源清单，清单标明 `raw_source_copied: false`；须核对原始案例和段落定位，不能以示例化诊断代替已验证企业案例。 |
| 3 | 待版本与权利核对 | 问答种子涉及 227 页课件、讲师备注、模块 C 和案例缺口；须按当前课件版本逐问复核，尤其 Q9 的对外使用口径，不把 `owner-asserted` 扩写为独立证明。 |
| 4 | 需改写旧契约 | Card 2 仍称 `source/ + kb/ + metadata.yml` 为正式结构，Card 4 仍称 `paishu-global-v2` 为当前投影；均与现行 Markdown-first 和 v4 集合契约冲突。旧文不能直接激活。 |
| 5 | 待保留价值判断 | SOURCE 是旧 AI 对话导出的摘要化引用，仅提炼视频 prompt 审查框架；平台能力明示须使用前核验。先判断是否与现行视频工作台重复，保持 confidential。 |
| 6 | 待现行路由核对 | SOURCE 为旧 AI 对话的脱敏引用；卡片的 Skill 架构方法可供比较，但 Portable、Live、Current 与 Agent/Skill 边界须按现行规则核对，保持 confidential。 |
| 7 | 待项目适用性 | SOURCE 为课程活动旧对话的脱敏引用，不含原附件正文；需要 PAISHU 确认这套招生/助教流程是通用方法还是仅属当时项目，保持 confidential。 |
| 8 | 需改写旧契约 | 段落索引仍把 `paishu-global-v2` 写作刷新目标，正文称 `active`，但正式文档是 `review`；段落总数与原始证据可用性须重新计算核对。 |
| 9 | 可进入深度核验 | SOURCE 中有原始 ZIP、PDF、提取文本和附件；可逐术语对照原件。现有来源清单明确收益与会员案例仍需证据，不能把术语表升级为业绩保证。 |
| 10 | 可进入深度核验 | SOURCE 有《从能力到增长系统》整合课件全文；12 张问答卡可按章节逐项核对。案例、产品阶梯及成交效果须保留原文的缺口与边界。 |
| 11 | 待页级核验 | SOURCE 有 WAIC 演讲稿汇总 PDF，但这张“知识库索引”没有给出其术语和总体判断的页级来源；已有趋势图核验记录不能自动替代本文件的逐条核验。 |
| 12 | 需改写旧契约 | 文中仍以 `source/`、`kb/`、`metadata.yml` 描述当前治理步骤；2026-09-21 的 Forte Labs 核验仅支持外部概念，PAISHU 的 RAG 四层适配须单独归属。 |
| 13 | 待出处与权利核验 | SOURCE 中是五份已整理的提示词分析 Markdown；文中含人物经历、年份、引语和示例代码，尚需原始发表出处、逐段归因与复制边界。 |
| 14 | 待权利依据 | SOURCE 是旧对话的摘要化引用；标题中的 `Public Domain` 不能推出具体作品已进入公有领域。仅保留高层写作方法待审，保持 confidential。 |
| 15 | 待原包与去重核验 | SOURCE 为来源清单与方法映射等派生记录；正文对多个外部 Skill 重复同一方法核，且只列截断指纹。须核对原包许可证、真实差异和保留价值，不以截断值作原件指纹。 |
| 16 | 待保留价值判断 | SOURCE 为旧对话的摘要化引用，正文明确不含具体事件事实；适合作审查清单候选，不是安全事件证据，保持 confidential。 |

分流汇总：3 份存在明确旧契约或状态口径冲突（4、8、12）；2 份有较完整本地原件、适合优先做逐条深度核验（9、10）；其余 11 份需要来源、适用性、权利或保留价值判断。这里的“需改写”不是失效或弃用结论；全部 16 份继续保持 `review`。本轮未请求外部 Provider，也未把旧对话摘要当作原始事实。

两份深度核验件的当前证据：第 9 份原始 ZIP 中的 `起心动念.md` 为 17,634 字节，与 SOURCE 内 `sharing-script-from-zip.md` 逐字节相同（双方 SHA-256 均为 `8202dc880329ec6062b443064056dac46c1afc909f7f0835bbb6ccd8e3c091b5`）；第 10 份 12 张问答卡的章节/小节定位可在登记课件目录找到。前者证明转写链路，后者证明定位存在；两者都不等于每条知识主张、商业结果或当前适用性已经核验。

另须注意：机械迁移正文中嵌入的旧 `status: active`、旧 `last_verified_at` 与正式 Markdown frontmatter 的 `status: review`、`last_verified_at: null` 不是同一治理层。当前检索与激活判断以四索引和正式 frontmatter 为准，不因旧正文片段提高权威级别。

<!-- PAISHU_META updated_at=2026-09-24T13:07:20+08:00 last_verified_at=2026-09-24T13:07:20+08:00 authority_scope=project source_hash=ed916aa0998cd16d2d9e28e10cd4dcb33f5ac81214da2f641e7ed6805cb084e3 freshness_status=current supersedes=none superseded_by=none -->
