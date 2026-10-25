# OTHER72 Remain36：RUNTIME_KNOWLEDGE 三项有界实审

- 审查日：2026-09-28（Asia/Shanghai）；仅覆盖下文三个完整 knowledge ID；`mutation_authority=false`。本报告唯一选择是 `OTHER72_REMAIN36_SELECTION__r02__20260928.json`，本轮真 SHA-256 `84d0feae8183dc30c331d405dad2f7da53e04d34030a9e20dd4a24e90f05e547`。旧版选择未接受，不参与本审查或授权。
- 现行 r09 机器台账真 SHA-256 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`；旧 `REVIEW658_UNIFIED_CLOSURE_MATRIX__20260927.json` 真 SHA-256 `2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c`。三项均在 r09 为 `review/review_other`，旧矩阵的来源身份、代表主张、权利/隐私与适用性门仍未闭合。正式 MD 均 `review/pending_review/internal`、`source_date=null`、`last_verified_at=null`、`review_due_at=2026-09-17`；到期仅表示待复核。
- 读取范围：只读三份正式 MD、两份去重登记 SOURCE、对应两资产本地四索引及全局四索引中与本批有关的行、r09 与旧矩阵。没有读取 `KB-93-PAISHU-MEMORY-PAISHU-MEMORY-CARD-C40F693FA50A` 正文，也没有读取任何 confidential 正文。全局 `SOURCE_INDEX.md` 按 `asset_path#source_id` 建键，不逐行重复 knowledge ID；本轮通过该键和本地 `SOURCE_INDEX.md` 的精确 ID 关联确认来源导航，不把全局源行缺少知识 ID 当缺档。
- 写前本机隐私预筛：在允许的五个文件上仅对邮箱形态、家目录绝对路径、账号/凭据词形做存在性检查；仅第一项正式 MD 命中词形信号，未输出匹配值。词形命中不等于真实秘密或隐私放行。没有外部查询、正文外送、Provider 调用或运行时操作。

## 共同证据与现行边界

| 资产 | 登记 SOURCE 真 SHA-256 | 本地四索引真 SHA-256（知识／来源／版本／标签） |
| --- | --- | --- |
| 历史 V5.8 intake | `SRC-20260917-001-01`，`00_知识源文件_SOURCE/SRC-20260917-001/README.md`：`cff74c79d215aa50a5d40a492eb04d2b8670d5b8137d85fa1975699b61e0aac4` | `e5aee50e627f76bbcda2309acae052cb96f6d1717c4ae0ea966c87b563d23cda` / `6d67f8e33d86334eeb8e075237caeb5d72c8d819bc55b66de570d2bf9d335781` / `0204db12ce079ef373760d84bc06ef0ef8604a3de1b5c70c099c66bddb2666f9` / `6aae8485674b39d28ae034f1d71219c123da8f419d45a24f1c1c21b72170f9a8` |
| 电商 hub | `SRC-20260917-001-01`，`00_知识源文件_SOURCE/SRC-20260917-001/source-map.md`：`a37b0aaaa6b2e66558beae44bf5cb1d013c940b97f7575350a2b0c59819f3706` | `3e6e4dfd75cb2fc110092b027aa1fde32d37190c9709bf371af06af3f534efc9` / `dac6036d71a012602f3b4edb962a2ec4feccc8a77c7ad73ce4da4d24890406d9` / `1dc75b1bbbc63e6a5a4ce3875233e25f106ca0164556bb95e5f8392abf84aee4` / `83fb16e03aae69f592b0d6bcd1796f78542963348f5a44c86aef8af1dc396977` |

本批使用的全局四索引真 SHA-256（知识／来源／版本／标签）为 `3e899dab62d36d7e38c4de6ca0f031fb4462d0357b6973d23cd930c91b2f433c` / `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e` / `fa39bcb90c2a43629a40c6e7fbb861ca68a3b78b21fd637e249ccaa7f11d17af` / `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`。本地与全局知识/版本/标签导航均指向对应当前 ID，来源指纹与 r02 选择一致。这只证明“现存版本在哪里”，不证明来源主张或当前流程有效。

现行项目规范与历史材料必须分开：当前运行时以 V7.0、Canonical Portable/Live/Current 的单向权威边界和 `CEO -> Owner -> Skill` 路径治理；新知识资产按 SOURCE/KB/GOV 三层、四索引与 `review` 门治理。历史 `PAI-zong-NB-v5.8` 和旧 hub 路径只能作为当时的研究/导航证据。它们本身不证明今天的 Skill 安装、Live 同步、Current 包、向量可检索、旧路径仍是现行入口或任何真实经营事实。

## 逐 ID 对照

### 1. `KB-93-PAI-ZONG-NB-V5-8-INTAKE-CLEAN-ROOM-INTAKE-LESSONS-EB1F5EE26EC4`

- 当前正式文件：`90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/pai-zong-nb-v5-8-intake/10_知识文档_KB/clean-room-intake-lessons-eb1f5ee26ec4__20260917.md`；本轮实算 SHA-256 `e765e7c6d5689891fcba46431659ce55ee48a585eceed5c3fd8f8505c59a760b`。唯一登记 SOURCE 的真 SHA 为上表 V5.8 行 `cff74c79d215aa50a5d40a492eb04d2b8670d5b8137d85fa1975699b61e0aac4`；本地/全局索引的精确行一致。
- 代表主张与定位：正文 `SF-KB-001` 要先判“用户偏好／项目事实／长知识／短期缓存／外部服务数据”的权威层，再评估最小集成；`SF-KB-002` 要用可复现任务证据过滤新手 UX 抱怨。登记 SOURCE `README.md` 的两行只列 `external-intake://PAI-zong-NB-v5.8/skills/agent-memory-system-evaluation/SKILL.md` 与 `.../adversarial-ux-test/SKILL.md` 的历史 SHA，以及“abstract method signal only”。SOURCE 明写**没有保留正文、代码、命令或模板**；因此它能确认两条方法线索的历史来源身份，**不能独立核实五步判断顺序、例子或 UX 定级规则确由原 Skill 得出**。正文内联元数据写 `status: active`，但规范前置字段与索引均为 `review`，前者不得覆盖正式状态。
- 来源/日期/权利：这是 2026-07-19 复审口径、2026-09-17 机械迁入的历史 V5.8 intake，不是 V7.0 运行时契约。SOURCE 对两条上游均写“adjacent license absent; pinned upstream evidence absent”；仅有方法摘要留存，不能据此安装、复制或授权派生原 Skill。正文讨论远端记忆、账号状态和原始会话，隐私处理必须沿当前项目与全局记忆边界单独审查；本轮词形预筛没有验证任何真实账号材料。
- 七类处置候选：保留历史 intake 来源与 PAISHU clean-room 重新表述为来源层 `coexist`；若能取得原来源/许可和当前责任边界，再逐卡 `supplement`。未保存源正文造成方法细节关系为 `unknown`；内联 active 与正式 review 是状态 `conflict`，可在正式修订中消除。无明确授权的 `replace`、全篇 `no_retain` 或 runtime 执行理由。
- 修订/激活：可起草去除内联 active、标明“PAISHU 抽象方法候选”的有界修订，**正式激活 hold**。最小下一证据是两条原 Skill 的可审上游指纹/许可证、clean-room 表述与原文差异、当前 CEO/Owner 职责接受和隐私权限/失败降级的可测回执。

### 2. `KB-95-ECOMMERCE-OPERATIONS-HUB-KNOWLEDGE-INDEX-5E0FDABD345C`

- 当前正式文件：`90-技术知识治理与派生系统/95-检索投影与上下文交付/ecommerce-operations-hub/10_知识文档_KB/knowledge-index-5e0fdabd345c__20260917.md`；本轮实算 SHA-256 `6a85e65b1a7bbe4f79a3f64c822a438d87c7ba15f9669c7cc425c3078b46f934`。唯一登记 SOURCE 是电商 hub `source-map.md`，真 SHA `a37b0aaaa6b2e66558beae44bf5cb1d013c940b97f7575350a2b0c59819f3706`；与本地和全局索引源键相符。
- 代表主张与定位：正文索引“微信小店是不是微商”行将问题路由到旧 `06_RESEARCH/ecommerce-platform-matrix/kb/01-weixin-shop-vs-microcommerce.md` 并要求具体能力当次官方核验。登记 SOURCE 的 `电商平台矩阵经营系统` 节点与 `06_RESEARCH/ecommerce-platform-matrix/` 源资产列表，能支持**历史 hub 把平台矩阵列为导航目标**；它未含“微信小店与微商不同”的原论证、目标文件现行版本或当前平台规则。正文 `覆盖状态` 声称方法、经验卡及多类主题“已覆盖”，SOURCE 仅是关系图，不是 26 张卡、各模块完整性或实际可检索测试的证据。正文内联 `status: active` 也与正式 `review` 相反。
- 来源/日期/范围：hub 整理口径 `last_reviewed=2026-07-29`，2026-09-17 机械入库；SOURCE 没有原始发布日期或逐资产 current_file/status。旧 `06_RESEARCH/`、`05_CASES/` 等路径是历史导航地址，现行资产要经其注册根和本地/全局四索引逐条定位。不能由本索引推定旧路径缺失，也不能推定它们仍是当前权威入口。当前项目知识门要求真实产品、账户、业绩、平台规则逐源复核。
- 权利/隐私：source-map 是本项目内部目录关系，不授予各下游案例、产品、客户反馈或平台素材的复用权。目录层本身无个人事实证明；若路由到客户数据或真实账号，必须用目标资产的 access/status 与原件权限，不能用 hub 的 internal 标签放行。
- 七类处置候选：保留旧目录地图作历史 `coexist`；为现行四索引的精确目标/状态/适用范围逐行 `supplement`。旧路径是否仍可读、`覆盖状态` 的内容完整性和目标当前性为 `unknown`；内联 active 与正式 review 是状态 `conflict`。没有明示 supersession 与逐目标审查，不选全篇 `replace`；唯一 source-map 有导航价值，不宜全篇 `no_retain`。
- 修订/激活：**可起草历史→现行 ID 路由表，激活 hold**。最小下一证据是每个高频问题命中的 current_file、SOURCE、状态/权限、微信小店当次官方规则、真实问法与旧路径负例；由知识负责人审阅覆盖声明和替代关系。

### 3. `KB-95-ECOMMERCE-OPERATIONS-HUB-RAG-QA-SEEDS-5A48D2344189`

- 当前正式文件：`90-技术知识治理与派生系统/95-检索投影与上下文交付/ecommerce-operations-hub/10_知识文档_KB/rag-qa-seeds-5a48d2344189__20260917.md`；本轮实算 SHA-256 `d60775f2e1b646e92e201d1c2e07732b996c6199fa1b6882a5c2a1eefb67cdd4`。同样绑定电商 hub 的 `SRC-20260917-001-01/source-map.md`，当前真 SHA `a37b0aaaa6b2e66558beae44bf5cb1d013c940b97f7575350a2b0c59819f3706`；它是两份 hub 文档共用的一份关系图，不是两份独立来源。
- 代表主张与定位：正文 `平台矩阵` 的“微信小店是不是微商”问法指向旧 `06_RESEARCH/ecommerce-platform-matrix/kb/01-weixin-shop-vs-microcommerce.md`；SOURCE `电商平台矩阵经营系统` 节点和旧平台矩阵路径，只能证明**曾计划把这一类问法导航到平台矩阵**，不能证明问答的事实答案、目标当前文件或平台今日规则。正文 `事实缺口标准回答` 断言“当前没有 PAISHU 真实店铺复盘或可核验业绩”；source-map 只列 12 个来源类别，没有完整资产/经营证据的排除式盘点，故**不能从它证明当下的全库缺失**。该限制与上一索引的“覆盖状态”是两项不同命题，不能一源一概通过。
- 来源/日期/范围：问答是 2026-07-29 hub 路由设计在 2026-09-17 的机械版本。历史路径可供旧布局回溯；当前回答须先用四索引定位各目标当前 ID，再核正式 MD、状态、权限、SOURCE 和适用日期。真实产品、平台账户、指标、法律与平台规则都不能从问法种子直接填空。源关系图没有 source_date 和最后有效性审核。
- 权利/隐私：具体问法涉及跨平台用户导流、订单、客户反馈、价格、经营指标，可能触及平台规则和个人/商业数据。source-map 不含这些数据的授权，也不保证下游资产可外发；只在 internal 受限导航使用。
- 七类处置候选：保留历史问法集合供迁移 `coexist`，逐问补当前 target ID 与拒绝条件为 `supplement`；“当下全库无业绩”和目标 current/active 未经全库审计为 `unknown`。不把相似问法视作事实 `replace`，也没有整份 `no_retain` 依据；若后续出现已核实真实经营资产，应逐问检查是否与缺口答复构成同范围 `conflict`。
- 修订/激活：**可起草逐问路由与缺口话术的条件化修订，激活/向量检索 hold**。最小下一证据是当前四索引命中、真实问法回源/权限/过期负例，以及由 owner 审核的真实经营证据覆盖范围；不能用 source-map 的目录数量代替该审查。

## 验收与后续边界

本轮三个完整 ID 的现行 MD 与登记 SOURCE 已逐路径实算真实 SHA；两资产本地四索引、全局四索引、r09 和旧矩阵已作有界导航核对。全局 SOURCE_INDEX 的资产源键与本地 linked_knowledge_ids 是不同层的索引结构，均已按各自契约检查。没有完成外部 Skill 原文比对、下游电商资产现行内容盘点、平台当期规则核验或真实问法检索，这些均为 `not_run`。现存文件字节一致不授予历史 V5.8 接入、旧 hub 路由、当前事实、权利或激活资格；**3/3 保持 review/internal/hold**。

<!-- PAISHU_META created_at=2026-09-28T14:12:00+08:00 updated_at=2026-09-28T14:12:00+08:00 last_verified_at=2026-09-28T14:12:00+08:00 authority_scope=project source_hash=sha256:84d0feae8183dc30c331d405dad2f7da53e04d34030a9e20dd4a24e90f05e547 freshness_status=blocked-review supersedes=none superseded_by=none -->
