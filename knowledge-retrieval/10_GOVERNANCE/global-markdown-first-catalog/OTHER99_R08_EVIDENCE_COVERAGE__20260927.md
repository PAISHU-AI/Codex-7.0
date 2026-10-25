# `review_other` 99：全量证据覆盖与待复核边界（2026-09-27）

本文件是同名 [JSON 台账](OTHER99_R08_EVIDENCE_COVERAGE__20260927.json) 的人读摘要，JSON 当前真 SHA-256 `5f671b437c7c072c2f9c2d80841055255ac07937a7061192e5a95f09128bfaac`；知识库唯一负责人 PAISHU，`mutation_authority=false`。[r08 全库前态](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json)真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609` 不覆盖。[本批选择](OTHER99_R08_THREE_LINEAGE_SELECTION__20260927.md)真 SHA-256 `00dfd3103248f1ab3500a40402368d2b3d3b0adaae7230bd3d44de946d59304e`，三份[A](OTHER99_R08_A_BUSINESS_METHOD_SOURCE_CLAIM_AUDIT__20260927.md)／[B](OTHER99_R08_B_COURSE_TOOL_SOURCE_CLAIM_AUDIT__20260927.md)／[C](OTHER99_R08_C_LIJIGANG_SOURCE_RIGHTS_AUDIT__20260927.md)报告及[集成验收](OTHER99_R08_INTEGRATED_ACCEPTANCE__20260927.md)的真 SHA 已在 JSON 中逐项绑定。

## 全 99 项真实进度

| 互斥类别 | ID 数 | 本轮可信结论 | 后续边界 |
| --- | ---: | --- | --- |
| 已有专项、按原报告范围理解 | 43 internal | 逐 ID 关联 **14 份**既有专项的真实路径、SHA 与标题；不重复先前的来源、忠实度或有限主张审计。 | 专项不是整文现时有效、商用许可或正式激活。 |
| 本轮新定点审计 | 3 internal | 三条不同底层谱系各一代表卡；**2 条**仅有一方窄事实、**3 条**已审权利风险。 | 0 条旧原件同版/整文适用/外发许可/PAISHU 正式接受；全部 review/hold。 |
| 未逐项实质核验 | 27 internal | 仅当前文件、SOURCE 和索引字节/身份对上；每 ID 在 JSON 写明其所属底层与阻碍。 | 不继承三张代表卡或旧 WAIC 汇编的事实/权利结论。 |
| 敏感本机隔离 | 25 confidential | 本机仅核外层元数据、路径、真实字节与索引；未做正文语义审查，未发给子 Agent、网页或 Provider。 | 保持 local-only，需 PAISHU 另案本机核隐私/权利/适用。 |
| 标为 public 但未准出 | 1 public | 当前外层访问标记/字节/索引可追踪。 | `public` 不等于公开发布的隐私、肖像、版权和授权审查通过。 |

**43+3+27+25+1=99**，各层完整 ID 互斥。当前 99/99 正式 UTF-8 MD 的真实 SHA 对 r08；来自 51 个资产的 **469/469 SOURCE 关联、232/232 去重登记 SOURCE**，两级 SOURCE_INDEX 的来源 ID、相对路径、SHA 与 access tier 均一致；资产本地四索引及全局四索引共 **208 文件**实算并联查当前 KNOWLEDGE/VERSION/TAG/SOURCE 行。Batch17 旧分流的 460 关联/223 对象是其历史快照，不当作今日 r08 分母。**字节一致与格式可读不等于主张核真、权利确认或可用性。**

## 三项实质风险

- 商学总图 `KB-51-PAISHU-BUSINESS-METHODOLOGY-00-METHODOLOGY-MAP-FB6E8F948941`：主 SOURCE 指纹匹配，但 19,370 字节单行 YAML 由 CIO 与 Root 独立用 Ruby/Psych 验证**解析失败**；这与“SOURCE 已登记”是两件事。29 件历史 HTML/PDF 原始字节不在知识根，不能重算旧指纹；940 段清洗派生证据不能反推原版、完整三层框架因果或再用许可。旧内部 `active` 文本不覆盖正式 `review`。要修只能另建新来源批次/版本和精准计划，绝不覆盖 SOURCE。
- AI 内容工坊工具卡 `KB-52-AI-CONTENT-ENGINEERING-COURSE-TOOL-PLATFORM-REGISTER-E2F788EAEFE0`：知识根已登记证据卡与 JSON 指纹匹配；桌面 PPTX 当前 **177,743,259 字节／`785abff1…`**，与 2026-07-29 manifest **177,743,321／`a3003876…`** 不同。CIO 实算桌面 PDF **13,769,248 字节／`a906f6f2…`** 与 manifest 相同、实测 227 页，但不能以未变 PDF 证明已漂移 PPTX 的今日内容同版。官方网页只核部分工具的存在和限定能力；课件价格、效果、账号权限、客户评论/截图上传与对外教学权利仍 hold。
- 李继刚整理卡 `KB-72-LIJIGANG-PROMPT-SYSTEM-DOC-E8A85A941F9D`：正式卡核心与其 PAISHU 同题 SOURCE 文本一致，主来源指针正确；作者公开仓库只窄核两项同名示例。不同仓库的许可证不可扩展为 PAISHU 整理稿、引语、七武器来源或模型效果的统一授权；另四卡主引用错指的旧 26 日计划不由本轮执行。

这三项可作为**后续精确补证/修订计划的输入**，不是批准正式变更。三份正式知识均 `review/internal/hold`，`last_verified_at` 不刷新；需要对权利、敏感边界、真实原件/版本、当前适用性和当时前态逐项核准。99 项之外，健康 559 项的 r21 已审排重 319、尚未逐项审 240，但也未因此整体激活。全库正式状态仍为 **93 active、658 review、12 deprecated（共 763）**；其中 review = 健康 559 + 本 99。此阶段没有改变正式状态或活动向量 80 份。

独立读回验收：99 ID、469 SOURCE 关联/232 对象、208 索引、14 既有专项/3 新报告/选择/集成的现时真 SHA 全通过。Markdown-first 验证 **80 资产/782 正式 MD/853 SOURCE/320 索引、0 error**（既有 1 条来源访问不一致属别案）；知识 Skill 0 error；在线只读 G10 0 Finding/0 mutation、80 发布投影，missing/enabled-extra/changed 均 0。本轮仅新增治理证据，没有修改正式 KB、SOURCE、四索引、status/access、数据库、向量、集合、Provider、Portable、Live、Current，也没有删除或外发。

<!-- PAISHU_META created_at=2026-09-27T02:13:51+08:00 updated_at=2026-09-27T02:13:58+08:00 last_verified_at=2026-09-27T02:13:58+08:00 authority_scope=project source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=blocked-review supersedes=REVIEW_OTHER_99_SOURCE_TRIAGE_BATCH17.md superseded_by=none -->
