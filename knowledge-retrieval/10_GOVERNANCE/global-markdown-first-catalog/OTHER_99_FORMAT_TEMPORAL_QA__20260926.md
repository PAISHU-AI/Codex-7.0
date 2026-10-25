# `review_other` 99 份正式 Markdown 的格式与时效 QA

- 检查日：2026-09-26（Asia/Shanghai）；模式：`REVIEW`；`mutation_authority=false`。
- 冻结输入：`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json`，实算文件 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`，内部 `ledger_digest=sha256:f9f06dd30c4d335bc42df522e416c2fdcc7dcb0a6369d428bac7b1f92131d22a`。筛选谓词为 `status == review && disposition == review_other`，得到 99 个互异 `knowledge_id`，跨 51 个资产：`internal` 73、`confidential` 25、`public` 1；99 个均为 `freshness_status=pending_review`。
- 执行边界：只读这 99 份当前 `10_知识文档_KB/*.md`、冻结 ledger、知识格式规则与既有审计说明；未打开 SOURCE、PDF、历史原件、数据库或向量。25 份 `confidential` 仅解析外层元数据及结构/机器标记，不作正文语义扫描；本文不摘录任何私密正文、联系方式或个人信息。
- 既有 `pre-review-diagnostics/` 是历史线索：本次没有把其中的逐 ID 路径与 SHA 逐项绑定到 r08 当前字节，所以其计数和分级**不作为本报告的当前发现**。Batch17 的来源指纹结论也不替代本次格式或时效判定。

## 结果与分母

| 检查 | 当前结果 | 判定边界 |
| --- | ---: | --- |
| 文件、实算 SHA 对 r08 | 99/99 匹配；缺失 0、漂移 0 | 仅证明本轮所读的正式 MD 与 r08 字节一致。 |
| 外层 UTF-8、YAML frontmatter 可解析 | 99/99；BOM 0、分隔符错误 0、YAML 解析错误 0 | 用 Ruby 标准 `Psych.safe_load` 复核了 99 份外层 YAML；未把正文中的第二份 YAML 当外层权威。 |
| 外层必需字段与六个 `##` 治理章节 | 99/99 齐；`id/knowledge_id/status/access_tier/freshness_status` 与 r08 相符 99/99；H1、文件名日期与 `generated_at` 相符 99/99 | 这是**格式通过**，不是来源、内容、权利或当前适用性通过。`version` 81 份 `1.0`、18 份 `1.1`，本轮不据显示形式推定版本错误。 |
| `review_due_at` 早于检查日 | 99/99，均为 `2026-09-17` | 标为待复核；超期本身不等于失效。 |
| `last_verified_at=null` | 99/99 | 外层没有本轮来源与适用性复核记录。 |
| `source_date=null` | 97/99；另 2 份明确填写日期 | 不从标题、文件名或大会年份推断来源日期。 |
| `last_reviewed=null` | 28/99 | 缺历史复审记录，不自动填充。 |
| `review_due_at < updated_at` | 19/99，均为 `internal` | 属于日期安排需复核的**表面冲突**；可能是格式/引用修订保留旧复审期，不能自动延长或判内容失效。 |

下面的正文标记只扫描 **74 份 `internal/public`**。同一文件可命中多个标记，数字不能相加；25 份 `confidential` 不在分母内。按下述五种包装信号取并集，72/74 命中，2/74 未命中；并集只代表有可审查包装，不代表可直接删除。

| `internal/public` 机器标记 | 文件数 / 74 | 含义 |
| --- | ---: | --- |
| `## Core knowledge` 后紧接第二个 H1 | 65 | 转换壳包入原文标题；检索切块可能产生重复标题。 |
| 正文含 `PAISHU_META` 旧尾章 | 33 | 内嵌旧文件治理戳；不能使外层 `last_verified_at` 自动更新。 |
| 正文含 `元数据：{...}` 旧行 | 26 | 旧 `id/status/source_ref` 等可能与外层代表不同对象或时间。 |
| 正文出现第二段 `---` YAML 元数据头 | 3 | 内嵌旧 frontmatter，需明确只是被保留的源文本。 |
| 明示机械迁移/旧 KB 或资产引用的包装语句 | 67 | 检索时可能把迁移说明当业务知识；需先确认其证据作用。 |
| 正文中匹配到旧 `status: active` | 28 | 可能是被引用的旧元数据或示例；外层 `review` 仍是当前状态。 |
| 正文中匹配到 `freshness_status: current` / 非空 `last_verified_at` | 各 1 | 同一课程问答种子 ID；旧内嵌声明不能覆盖外层空验证日期。 |
| 平台/模型/工具/价格/算法等宽词信号 | 40 | 提醒按当次官方资料及适用范围核验，不是 40 个错误主张。 |
| 方法、成效、案例、样本等宽词信号 | 64 | 提醒区分方法定义、经验推断与可核案例。 |
| 权利、客户、隐私等宽词信号 | 59 | 包括否定性边界声明；命中不表示发生泄露或侵权。 |

## 分层抽样（13 个 ID，13 个资产）

样本覆盖内容框架、客户素材、商业方法、课程、提示词、平台工作流、外部研究、第三方方法、FAQ、公开级治理卡与 `confidential`。以下仅列 ID 尾段或资产名和机器/结构结论；`confidential` 一项未做正文语义阅读。

| 层 / 示例 | 观察 | 待审理由 |
| --- | --- | --- |
| 内容方法 `...D866ED24FCE1` | 外层完整；`Core knowledge` 后第二 H1，迁移包装。 | 图片来源与方法适用范围另审；包装清理不刷新事实。 |
| 客户素材 `...21DF67F3F845` | `updated_at=2026-09-25` 晚于 `review_due_at=2026-09-17`；旧尾章与内嵌元数据。 | 日期应由负责人解释；客户信息使用范围另审。 |
| 商业判断 `...AA38AB8352F4` | 两个 H1；`source_date=2025-10-30` 是本批少数明确来源日期之一；`updated_at` 晚于 `review_due_at`。 | 案例与市场判断仍需逐主张核验。 |
| 方法 RAG 卡 `...1645C2198F61` | 旧尾章、第二 H1、迁移包装；`updated_at` 晚于 `review_due_at`。 | 引用旧治理文字时避免当成当前批准。 |
| 课程工具表 `...E2F788EAEFE0` | 旧尾章、`元数据：{...}`、第二 H1；外层 `last_reviewed=null`。 | 工具/平台能力、价格及权限随时间变化；逐项复核。 |
| 视频提示词 `...3D71EB879A73` | 正文出现第二段旧 YAML frontmatter；模型版本/能力表属时效信号。 | 平台能力及“官方”归因需在后续内容审查中核官方来源。 |
| 自媒体工作流 `...E83D3A3ABE7A` | `updated_at` 晚于复审期；外层 `source_date=null`。 | 平台数据、预测结论与授权口径需另审。 |
| WAIC 行业卡 `...3268091D5A83` | 外层格式通过，`source_date=null`。 | 标题含年份不构成来源日期；会议观点与统计期另审。 |
| ZK 方法 `...875D7EFA25ED` | 旧尾章、第二 H1、迁移包装。 | 第三方作者与许可链独立于格式通过。 |
| 李继刚提示词整理 `...5EF663C21DC9` | 第二 H1，外层 `review`。 | 整理稿的归因与原作边界不可由标题确认。 |
| 电商 FAQ `KB-53-ECOMMERCE-OPERATIONS-FAQ` | `source_date=2026-07-29`；`updated_at=2026-09-20` 晚于复审期；内嵌元数据。 | 平台规则、经营指标、案例须按时点复核。 |
| 唯一 `public`：记忆卡 `...C40F693FA50A` | 外层 `review/pending_review/public`；第二 H1。 | `public` 是现有访问标记，不等于对外发布、隐私或权利批准。 |
| `confidential`：叙事卡 `...D0746D736FBB` | 仅确认外层字段、六章及结构标记；SHA 对 r08。 | 不从本次结构检查推出正文安全或可外送。 |

## 可机器实现的下一步规则

1. **冻结集合**：读取 r08 后仅选 `status=review && disposition=review_other`；强制 99 个互异 ID，记录 ledger SHA。每个路径必须在 `knowledge-retrieval/` 内、包含 `/10_知识文档_KB/`、扩展名 `.md`，实算 SHA 等于 `current_document_sha256`；任一漂移则停止该 ID 的旧审查结果复用。
2. **外层格式**：严格 UTF-8；只解析文件起始 `---` 至首次结束分隔符的 YAML；核必需字段、类型、六个准确的 `##` 治理章节、H1、文件名日期与 `generated_at`，核外层 ID/status/access/freshness 对 r08。正文内的旧元数据不得改写外层字段。
3. **时效**：ISO 日期解析；`review_due_at < check_date` 只发 `pending_review` 提醒；`review_due_at < updated_at` 发 `date_schedule_review`；`last_verified_at` 仅在负责人实际核来源与当前适用性后填写。`source_date=null` 保持未知，不从标题推导；过期/废弃只凭明确 `effective_until` 或权威撤销证据。
4. **包装**：在 `internal/public` 正文识别 `Core knowledge` 后第二 H1、内嵌 YAML、`PAISHU_META`、`元数据：{` 与机械迁移句；输出 ID、规则码、外层 SHA、行号供人工复核。清理候选须先区分源文原貌、引用证据与转换噪声；任何修订生成新版本并重新核 SHA/索引，不能直接在本报告执行。
5. **内容线索**：平台/产品/方法/案例/权利词仅生成复核队列。对外断言要逐主张连接来源日期、适用场景、原作者/许可及敏感边界；正则命中不得自动判真伪、权利或发布资格。
6. **密级分支**：`confidential` 只输出外层元数据与结构规则码/计数；禁止命中句、正文片段、PII 或私密路径进入报告与外送载体。降级访问级别必须另有权限审查和准确授权。

误报界限：第二 H1 可能是源文结构，`PAISHU_META` 可能是必要历史证据，`status: active` 可能只是旧材料或示例，宽词信号也可能只是风险提示或否定句。本轮没有逐源逐段核对、官方现时验证、权利鉴定或敏感数据审查，所以这些信号都不构成自动更改资格。

## 处置与验收边界

本批结论为：**外层格式 99/99 通过；包装可审查 72/74（仅非 confidential）；时效 99/99 待复核；内容事实、来源契约、许可与敏感边界未核**。99 个 ID 继续 `review/hold`。本报告只给下一批可执行规则，不改 SOURCE、正式知识、四索引、根标记、r08、状态、访问级别或任何投影。后续若要改知识正文，先冻结具体 ID 的当前 SHA 与索引，逐项核原件、适用期、作者/授权和敏感范围，再由相应负责人决定版本与审查状态。

<!-- PAISHU_META created_at=2026-09-26T02:15:10+08:00 updated_at=2026-09-26T02:15:10+08:00 last_verified_at=2026-09-26T02:15:10+08:00 authority_scope=project-governance-report source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
