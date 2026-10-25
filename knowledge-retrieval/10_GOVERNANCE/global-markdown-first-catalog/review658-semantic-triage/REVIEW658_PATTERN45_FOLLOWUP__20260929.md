# 45 项尚未逐线审查的来源：有限历史命题续审

- 负责人：PAISHU；仅治理证据，`mutation_authority=false`。
- 精确机器证据：[REVIEW658_PATTERN45_FOLLOWUP__20260929.json](REVIEW658_PATTERN45_FOLLOWUP__20260929.json)。完整 `knowledge_id`、现行 MD/SOURCE 路径及真实 SHA-256、候选 SOURCE 行位与 hold 原因均逐项列出。
- 前态：r20 台账 SHA-256 `bfe765597639e228c789b1c02f6867268c57a2eb021584afae6c1787df717f6e`；r05 队列 `fd43aa3de17492c9e1437acafaaaa5584ef845984d736e8625edb7411a4cc77f`；格式审计 r04 `de721b018564724121d85693a8039079df86a333daf9a6ccadbd72a314d54559`；上一轮 299 实质分流 `84bdfd4ec48233894d0b509050de50429f9b72acb5e964f7d2e8219786e29a2a`。

## 分流结果

唯一目标是上一轮 200 个 hold 中 `reason=not_yet_line_reviewed_in_bounded_pass` 的 45 个完整 ID；没有复审其他 155 个 hold，也没有把已生成 review 新版的 99 项重新计数。45/45 在 r05 仍为 direct-source 前缀、`review/internal`、现行路径与来源可读，且没有第三方插页标记。

| 分区 | 有限历史命题候选 | hold | 合计 |
|---|---:|---:|---:|
| Primary：完整 ID 升序偶数索引 | 13 | 10 | 23 |
| 只读子 Agent：奇数索引 | 15 | 7 | 22 |
| **全体** | **28** | **17** | **45** |

28 条候选均只转述登记 SOURCE 中一条可定位的历史作者陈述，附日期/时期范围和具体未核点。17 条 hold 涉及 OCR 双栏错行、主体或年份不明、只有目录/图表注释、联系邻域无法避开，或句子不足以成为可靠独立命题。hold 不等于知识明确失效，更不授权删除来源。

## 验收与边界

两个分区经 Primary 集成复算：45 个目标 ID 唯一，28 候选与 17 hold 零交叉且并集为 45；45/45 当前 MD 与登记 SOURCE 的真实 SHA-256 均匹配；28/28 SOURCE 行位有效且片段在当前 MD 逐字节出现，所选行及前后至少两行未命中邮箱、手机号、联系人或专有信息线索。Primary 对两分区各抽读至少两条；非路径/哈希字段未含邮箱或手机号样式字面值。Markdown-first 验证为 80 资产、853 SOURCE、1111 正式 MD、320 索引、0 error；知识 Skill 闭环通过，既有 1 项来源访问级别差异未碰。

这仍是 **review 新版候选的局部证据**，不是整文、完整隐私或当前有效性核验。原 PDF 同版、图表/OCR、第一方现行依据、外部及商业再版权利、PAISHU 对当前知识版本的验收均未建立。全部 `suggested_disposition=unknown`、`whole_document_reviewed=false`、`activation_ready=false`；正式状态、密级、原件、四索引、数据库、向量、Provider、Portable、Live、Current 均未由本轮改动。
