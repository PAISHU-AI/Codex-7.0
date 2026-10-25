# OTHER99 Outer27：AI 内容工坊课程五项实质复审

- 审查日：2026-09-28（Asia/Shanghai）。范围仅限下列五个完整 knowledge ID；本报告是只读语义审查，`mutation_authority=false`。
- 冻结选择：`OTHER99_OUTER27_SUBSTANTIVE_SELECTION__20260928.json`，实算 SHA-256 `fd370decfc6174d4b59a825fc4f43e83cf7dfeb8d81d78eaf5d51ba55ea10792`。
- 现行导航：`FULL_CORPUS_DISPOSITION_LEDGER__r09__20260928.json`，实算 SHA-256 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`。五项在 r09 均为 `review/review_other`；旧 `REVIEW658_UNIFIED_CLOSURE_MATRIX__20260927.json` 的五项仍列代表主张、原件身份/版次、权利、隐私、适用性和 owner 接受缺口。本报告不改变正式状态。
- 检索边界：检查了本资产四索引对应行、五份正式 Markdown、六份登记 SOURCE、旧矩阵与 r09；未检索其他知识根、未作外部事实核验或发布检索测试。四索引当前实算 SHA-256 按知识/来源/版本/标签顺序为 `4af57fccd631ab3410292d7871158d4fd730c47ef0632174a48831e541bab64b` / `e331b0940bce7521d5af34cb017614d4f7a78c9663a16a45d72f34434e6ab0cf` / `21d19680cf6cc3dd5781d5d5e188caa5673f7d61485c1178ae7d10e3e4735d5c` / `3b8aa6a4cf2f48522182f21d03db947604a974383e438fc461b4204ac1ea4edf`。索引联通和字节一致只证明定位成立。

## 共同来源身份与版本边界

五项各自绑定下列同一组六个 SOURCE ID；表内均为本轮对实际文件实算的 SHA-256，与选择清单一致。相同的六个文件在五项中重复登记，不是 30 个独立来源。

| 简称 / SOURCE ID | 现存文件（均位于本资产 `00_知识源文件_SOURCE/SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/` 下） | 当前真 SHA-256 | 证据角色 |
| --- | --- | --- | --- |
| S1 / `SRC-20260917-001-0001` | `kb/evidence-register.yml` | `61c8c3866f61445056dea0883f50a146647a1e5ed0fae0ad1b0ff36a6efc0020` | 声明 source-backed、owner-asserted、needs-refresh、gap-declared 与 owner-authored-extension 边界；不是案例原始报表或第三方许可 |
| S2 / `SRC-20260917-001-0002` | `source/course-material-current-20260729.json` | `254b95bdbb84a0db4de6e898d5df717927f35c82148e4aa0ffee3a1806e8dc7b` | 2026-07-29 的 227 项结构化课件文本投影，有 ACE ID 和原页位；不是原 PPTX 字节 |
| S3 / `SRC-20260917-001-0003` | `source/course-material-text.json` | `536bc931c3cd53ab63488be9fc337e35dfe98349247db241738876c904b40cf2` | 2026-07-08 上一版 229 项结构化投影，仅作历史比对 |
| S4 / `SRC-20260917-001-0004` | `source/current-source-manifest.yml` | `2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0` | 2026-07-29 原件路径、指纹、227 页与版本差异声明 |
| S5 / `SRC-20260917-001-0005` | `source/module-c-owner-authored-20260729.md` | `55a0f25f20cf2ef35ebe3fef4a56bf25a5968cbd25af77615872b5fa1c112931` | PAISHU 批准的模块 C 扩展版来源说明；明确不是 PPTX/PDF 原文 |
| S6 / `SRC-20260917-001-0006` | `source/source-note.md` | `9a9742a670c438bc3ea8fa23ea186f87036603a332536c86494a0e8016d69f57` | 现行/上一版投影与优先级说明 |

登记的桌面原件与现存转写必须分别看：S4 把可编辑 PPTX 记为 `a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f`、177743321 字节；同路径现存 PPTX 本轮实算为 `785abff131861653fc937b7701173b28ea42f251878bb1b5f458f68d9f0ae9df`、177743259 字节。**登记原 PPTX 的确切字节本轮未找到，现存 PPTX 是不同字节，不能追认同版或用 S2 的相似文本消除漂移。**同路径 PDF 本轮实算 `a906f6f20a80654392dd4517bdc63f6a3f358412265c677832ed28a37fe36356`，与 S4 相符；本机 `pdfinfo` 显示 227 页。S2/S3/S4/S5/S6 六个登记文件并未缺失，缺的是登记原 PPTX 的可核字节及其与现存 PPTX 的审校回执。PDF 证明该 PDF 字节在本轮仍在，不证明修改后的 PPTX 与其同版。课程权威声明为“当前可编辑 PPTX > 同版 PDF > 2026-07-08 JSON”，但发生上述漂移后，这个优先级不能自动适用于现存 PPTX。

`S1` 记录 2026-07-15 owner 对外使用确认及 2026-07-29 复审，并将业绩、平台经验、工具版本分别列为 `owner-asserted` 或 `needs-refresh`。这能定位内部课程口径，不能代替客户、学员、人物、截图、课件素材和第三方材料的使用权证明。正式五份文档的 `source_date/effective_from/last_verified_at` 仍为 null，`review_due_at=2026-09-17` 已过；到期表示待复核，不表示自动失效。下述“可起草”仅指有边界的修订候选，不表示已准许改正式 KB 或激活。

## 逐 ID 结论

### 1. `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-CASE-INDEX-84CC15CE8571`

- 当前 Markdown：`50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/10_知识文档_KB/course-case-index-84cc15ce8571__20260917.md`；当前实算 SHA-256 `a6cbfed424fb4e05b902c1dbffd0bcc13fc682f85b0d5c9fd4e8720c74bc6aa0`。本 ID 六条 SOURCE 为 S1–S6，逐文件当前真 SHA 见上表；登记映射、r09 和四索引均指向同一正式文档。
- 代表主张定位：正式文档将海狸筑工归为 B 端为主、C 端为辅的案例，并列出“差评→恐惧→证明内容→城市/场景/服务搜索词”。S2 `ACE-076`（投影原页 74）有四类案例总览，`ACE-077`（原页 75）和 `ACE-080`（原页 78）给海狸业务模型和六步操作；这支持“课件有该案例及课程叙事”。`ACE-077` 的成交率倍数、`ACE-078` 的 GMV 等属于课件陈述，S1 `ACE-CLAIM-002/003` 仍列 owner-asserted，未见原始数据、日期/指标口径或客户授权。谢晶案在 `ACE-076` 只有概览，不可据此认定完整复盘。
- 来源/时间/范围：S2 是 2026-07-29 投影，S3 是 2026-07-08 上一版；仅支持该版内部教学案例索引的追溯。现存 PPTX 与 S4 登记版漂移；平台转化、案例成效和人物/品牌关系在 2026-09-28 的现时适用性未核。
- 隐私与权利：客户名称、用户原话、差评、健康/儿童案例和业务数据有客户与个人信息、肖像/素材及产品功效边界。S1 的 owner 确认不等于逐案例外用、转授权或学员材料许可；本轮无独立授权证据。
- 七类处置候选：对已有案例索引可在取得单案证据后 `supplement`（补充）；谢晶仅保留“案例方向存在”的 `coexist`（并存）边界，完整过程结论现阶段为 `unknown`（未知）。无明确替代关系，不能 `replace`；有独特案例结构，不宜整篇 `no_retain`。逐案例可能需拆分，而不能用一个全篇“通过”掩盖数字与权利缺口。
- 正式修订/激活：可起草仅含课件位置、案例状态、未知标记和内部使用边界的有界修订候选；**不可按现状激活或对外作为业绩证明**。下一证据是逐案原始复盘/指标定义/时间、客户和人物授权、敏感样本脱敏回执，以及原 PPTX 漂移的版次核对。

### 2. `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-GAP-REGISTER-68CF3872374B`

- 当前 Markdown：`50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/10_知识文档_KB/course-gap-register-68cf3872374b__20260917.md`；当前实算 SHA-256 `4692894fc64365179d33c7644037125f5ab4af9662cf7cbdb322fb86d62e4946`。本 ID 六条 SOURCE 为 S1–S6，逐文件当前真 SHA 见上表。
- 代表主张定位：文档称“模块 C 原课正文缺失，扩展版已补入”。S2 `ACE-093`（投影原页 91）是模块 C 的下一节预告；S2 `known_gaps` 与 S4 `ACE-GAP-C` 声明当前 227 页课件仅有预告；S5 明确 2026-07-29 负责人扩展版与 PPTX/PDF 原文不同源。S2 `ACE-076`（原页 74）仅有谢晶案例概览，与 S4 `ACE-GAP-CASE-02` 一致。这些证据证明登记版投影与扩展来源的区别，**不证明目前已漂移的 PPTX 仍缺相同页**。
- 来源/时间/范围：缺口清单是 2026-07-29 的课程快照；S5 是另行获准的内部教学扩展。Day 3/4 模板、原讲师手册、旧版课件和录音转写未见于登记六源；正式文档不能据标题补造原稿。缺口在 2026-09-28 的持续性须核现存 PPTX 与 PDF 的页位。
- 隐私与权利：如以课堂录音、学员样例或客户案例补缺，须先明确录音/个人信息处理和教学复用许可；现有 S5 只证明 owner 扩展说明，不授予上游学员素材权利。
- 七类处置候选：原课件缺口与负责人扩展版应 `coexist`（并存），并以来源字段区分；若逐页核查的新版本确实补足原页，才审 `supplement` 或明确版本 `replace`。当前 PPTX 漂移使“今天仍缺”这一跨版命题为 `unknown`，不能凭 S2 推断新字节；不宜 `no_retain`，因为缺口记录有治理价值。
- 正式修订/激活：可起草“截至登记版 2026-07-29 的缺口”和“扩展版另源”的范围修订；**不可将全篇现时缺口表激活**。先取得原登记 PPTX 或对新 PPTX 做逐页差异与人工认可，再补讲师原稿/Day 3–4 模板及谢晶案例材料。

### 3. `KB-52-AI-CONTENT-ENGINEERING-COURSE-HEURISTIC-REGISTER-2C1B9F1FEBDD`

- 当前 Markdown：`50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/10_知识文档_KB/heuristic-register-2c1b9f1febdd__20260917.md`；当前实算 SHA-256 `8f30eb7348ba7a39614199eebf1f165547e571d1c55c7d931e7a24966d97a555`。本 ID 六条 SOURCE 为 S1–S6，逐文件当前真 SHA 见上表。
- 代表主张定位：`ACE-H-001` 写 C 端差评目标 500 条、当晚先做 100 条。S2 `ACE-065`（投影原页 63）直接列这两个数；`ACE-075`（原页 73）将 C 端≥500、B 端≥100、Top10/Top3列为课程验收。正式文档把它们分为课程 `acceptance-rule`，而 S1 `ACE-CLAIM-005` 将这类阈值列 `needs-refresh` 且限制为课程经验，不能宣称统计保证或跨行业统一标准。`ACE-H-019/020` 的“养号”数值和设备网络条件可在 S2 `ACE-196`（原页 194）定位为课件表述，尚无平台当期政策证据。
- 来源/时间/范围：上述数字只反映 2026-07-29 课程版的教学安排，适用对象是该课练习，不是抽样设计、平台官方规则或转化预测。文档自身给平台相关项 30 天复审，但未见 2026-09-28 当期复审或真实样本校准；原 PPTX 版次也漂移。
- 隐私与权利：收集“500 条原话”、展会/访谈、客服与流失记录会处理可识别客户/用户信息；S2 `ACE-065` 甚至建议原话复制入飞书。教学示例、真实账号数据与截图的最小化、权限、授权和保留期限未由这些课件字节证明。平台规则与工具条款亦待核。
- 七类处置候选：保留“课程历史阈值”和“当前实测/当期平台规则”为范围明确的 `coexist`（并存）；若取得实测与规则，可逐阈值 `supplement` 并标适用条件。对现时平台有效性为 `unknown`；不能用“较新”直接 `replace` 旧课程历史，也不能整篇 `no_retain`。若同一平台同期来源给出相反强制要求，才进入逐项 `conflict`。
- 正式修订/激活：可起草把课程验收值、经验起点、平台依赖值拆开的修订候选；**不可将整份阈值表激活为当前执行规则**。需提供课程负责人对学员验收标准的现时确认、业务样本校准、当期平台规则/账号实测及原话处理授权。

### 4. `KB-52-AI-CONTENT-ENGINEERING-COURSE-RAG-QA-SEEDS-052DCCB59EA7`

- 当前 Markdown：`50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/10_知识文档_KB/rag-qa-seeds-052dccb59ea7__20260917.md`；当前实算 SHA-256 `775b119169c5eebd0847786e675dc25060cf0920229a6187461a728f5724a02b`。本 ID 六条 SOURCE 为 S1–S6，逐文件当前真 SHA 见上表。
- 代表主张定位：Q11 写四天课程安排，S2 `ACE-008`（投影原页 6）列 Day 1–4 目标及产物；Q12 写 227 页和 23 张含实际备注，S4/S6 有本次来源统计，PDF 原件当前哈希相符且 `pdfinfo` 见 227 页，但本轮未独立解析 PPTX 备注，因此“23”仍只由投影/manifest 支持。Q13–14 将模块 C 原课缺口与负责人扩展版分开，S2 `ACE-093`、S4 `ACE-GAP-C`、S5 可定位；Q15 的谢晶案仅由 `ACE-076` 概览支持。
- 来源/时间/范围：这些问答混合了课件原页、S5 扩展稿、课程作者建议和会变动的平台/工具判断；每问需要不同来源与复审日，不能用全篇六个 SOURCE ID 等量背书。Q9 的“owner 对外使用确认”只对应 S1 的一般口径，不等于 Q9 可以解除每个案例、数字或第三方素材的权利审查。Q10 的“至少每 30 天复审”是课程治理建议，非已执行的 2026-09-28 复审记录。
- 隐私与权利：Q3 原话、Q7 素材、Q9 客户案例、Q18 工具数据输入可能涉及个人、客户及第三方资产；问答若进入 RAG，权限过滤和来源状态须逐问保持，不能因答案简短而扩大访问。
- 七类处置候选：对可定位的历史问答可逐问 `supplement` 来源位置和范围；对原课程与 S5 扩展内容用 `coexist`；对 Q9 外用权、Q10 当前平台规则、Q12 备注数和问答整体适用性维持 `unknown`。有独特问答价值，不宜全篇 `no_retain`；未见可证实的整篇 `replace` 关系。
- 正式修订/激活：可起草逐问证据表和只限内部历史课程版本的修订候选；**不可整体激活或作对外自动答复**。需逐问主张核验、PPTX 版次/备注复核、权限/许可确认，并以真实问法及过期/跨版负例验收检索。

### 5. `KB-52-AI-CONTENT-ENGINEERING-COURSE-TRAINING-DELIVERY-PLAYBOOK-BD95AFBDC3AA`

- 当前 Markdown：`50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/10_知识文档_KB/training-delivery-playbook-bd95afbdc3aa__20260917.md`；当前实算 SHA-256 `5b74e45c6101341b095bf0deb0c49ee90155b9b346d6233cdd9054ad3a6d93de`。本 ID 六条 SOURCE 为 S1–S6，逐文件当前真 SHA 见上表。
- 代表主张定位：文档 Day 1–4 的阶段来自 S2 `ACE-008`（投影原页 6）；Day 1 模块 B 的 500/100 与 Top10/Top3 在 `ACE-065/075`（原页 63/73）可定位；Day 3“逐人辅导”和 Day 4“路演+压力测试”的方向也在 `ACE-008`，但文档所列讲师/助教/案例教练职责、收件清单、逐人只解决一个问题和六个路演问题，没有在上述原页形成完整操作手册。S4 已登记 Day 3/4 模板缺口。模块 C 教学部分应来自 S5 负责人扩展稿，不能称 PPTX 原文。
- 来源/时间/范围：这是一份 2026-07-29 编制的内部交付 SOP 候选，混合“课件有的课程结构”和“作者拟定的执行步骤”；缺课堂复盘、模板、评分标准和 owner 对 SOP 现时接受的回执。现存 PPTX 漂移后，其与该 SOP 的同版性未知。
- 隐私与权利：课前学员业务清单、账号、评论、成交案例、服务记录、截图、课堂录音与产出文档涉及学员/客户个人和商业资料；须确定收集目的、访问控制、留存与教学复用授权。课程课件素材和案例公开权不能由 Playbook 的“先确认”文字自证。
- 七类处置候选：原课件已明确的四天框架与作者 SOP 应 `coexist`（并存）并分来源；取得真实授课记录后可逐步骤 `supplement`。Day 3/4 细节和整份 SOP 的现行可执行性为 `unknown`，不能把未有原稿的细节当 `replace` 原课；独特教学操作价值使整篇 `no_retain` 暂无依据。
- 正式修订/激活：可起草明确“课件支持/负责人扩展/待验证 SOP”的分段修订候选；**不可据现有文本宣称培训交付流程已验收或激活**。需课程负责人接受的 SOP、真实课堂复盘、辅导表、路演评分表/阈值、学员资料处理与使用授权，以及原 PPTX 版次核查。

## 七类处置与后续交接

本轮逐命题使用 `add / supplement / replace / coexist / conflict / no_retain / unknown` 七类词汇；五项均已有正式文档，因此未提出 `add`，没有明确 supersession 或同范围双源矛盾证据，未提出确定的 `replace/conflict`。`no_retain` 只用于发现重复或低价值时的建议，本轮未发现足以整篇不保留的证据，也不意味着删除来源。主结论是可分段起草 `supplement/coexist` 修订候选，未决主张保持 `unknown`；**5/5 保持 review/internal，不具备正式激活、CURRENT 选入或向量发布条件**。

下一次有界执行应先固定现存 PPTX 是否为新版本以及旧版是否可取得，人工对照 S2 与 PDF/新 PPTX 的相关页位，再取得逐案例数据与授权、课程负责人对阈值/SOP/问答的现时适用确认。若修订范围被接受，应分别绑定精确目标及新 prehash，更新正式 Markdown 与四索引后运行 Markdown-first 验证和真实检索负例；本报告本身不发起这些写入。影响边目前只确认本资产五个知识 ID、四索引及其下游可能的课程/RAG 消费，未扫描外部引用，影响闭包为 `unknown`；检索表现、权限负例和发布验证均为 `not_run`。

<!-- PAISHU_META created_at=2026-09-28T13:12:00+08:00 updated_at=2026-09-28T13:12:00+08:00 last_verified_at=2026-09-28T13:12:00+08:00 authority_scope=project source_hash=sha256:fd370decfc6174d4b59a825fc4f43e83cf7dfeb8d81d78eaf5d51ba55ea10792 freshness_status=blocked-review supersedes=none superseded_by=none -->
