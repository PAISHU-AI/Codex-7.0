# Batch49｜zk-skills-methods 七个 review ID 的来源、权利与适用性审计

- 核验日期：2026-09-26（Asia/Shanghai）；模式：`REVIEW`，只读核验后仅写本报告。
- 范围：`zk-skills-methods-20260809` 在 r08 中 `disposition=review_other` 的 7 个 `internal/review` ID（00–05、08）。同资产的 06、07、09 在 r08 为 `active_internal_published`，不属于本批结论。
- 结论：7 份正式 MD 与 r08 的 SHA-256 一致，四个登记 SOURCE 与局部、全局 `SOURCE_INDEX` 一致。来源登记只能证明 2026-08-09 的本地解析/登记链，不能证明外部 ZIP 的独立作者身份、再用权利或现在适用性。7 ID 均维持 `review/hold`，不得由本报告激活、发布或投影。
- 判定口径：`hold` 是下游使用限制；它不表示方法已被反证。`last_verified_at` 仍按正式文件的 `null` 记录，本报告不代替正式 owner review receipt。

## 可复核输入与边界

1. r08：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json`，实算 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。7 行均为 `access_tier=internal`、`status=review`、`freshness_status=pending_review`、`disposition=review_other`。
2. 资产根：`knowledge-retrieval/70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809/`。下表文档路径均相对于其 `10_知识文档_KB/`。7 份前置元数据均为 `version=1.0`、`source_date=null`、`last_verified_at=null`、`review_due_at=2026-09-17`。
3. 四个 `SRC-20260917-001-0001` 至 `0004` 分别是 ZIP 来源清单 JSON、PAISHU 派生来源索引 MD、解析质量报告 JSON、来源到方法卡映射 JSON。它们**均不是外部原始 ZIP、原始 Skill 正文或作者授权书**。局部 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md` 的实算 SHA-256 为 `d50f8393603bd066ad3e74f977c5add72b9f1e426fc28c2f24046ceef2439e71`；全局 `SOURCE_INDEX.md` 为 `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`。
4. 外部 ZIP 本轮只读定位于 `/Users/hinchamtsang/Downloads/Claude Skills/精选Skills/设计师skills包/`。这是当前机器发现的位置；资产 SOURCE 清单仅记逻辑集合 `user-supplied/zk-skills-package-20260809`，未给出可独立核验的逐包原作者页面、上游仓库、来源日期或授权链。

### 正式 MD 的逐 ID 字节核验与判断

下表的 SHA-256 为本轮对现存正式 MD 实算，7 项均与 r08 `current_document_sha256` 一致。全 ID 前缀为 `KB-72-ZK-SKILLS-METHODS-20260809-`。

| ID 后缀 / 正式文件 | 实算 SHA-256 | 本轮适用性与缺口 | 判定 |
| --- | --- | --- | --- |
| `00-KNOWLEDGE-MAP-594E159320D7` / `00-knowledge-map-594e159320d7__20260917.md` | `9a4f8239732180466a24eb41d1a6842db0bae9181bbacf038105127a64a6f85e` | 88 ZIP、73/14/1 类型及七分面计数可由登记清单内部复算；其正文仍写“知识资产 active”及“本次任务完成后投影”，与正式 `review/pending_review` 不一致。该旧状态句不能授权当前使用。 | `insufficient`，`hold` |
| `01-VISUAL-UI-DESIGN-875D7EFA25ED` / `01-visual-ui-design-875d7efa25ed__20260917.md` | `8edb4780f016227891f64df00957c8afa7cb3efca033239a065c80512bf6bc5f` | 信息层级、可访问性、验收是可讨论的方法框架；26 个外包中 `ZK-017 clone-website` 只宜作边界提示，`ZK-068 send-to-figma` 的当前原 ZIP 指纹已漂移。Ant Design v6 官方迁移页支持 React ≥18 等版本边界，但不能为整张方法卡或其他包背书。 | `partial`（通用框架），整体 `hold` |
| `02-CONTENT-GROWTH-SEO-8CBD749F9BA5` / `02-content-growth-seo-8cbd749f9ba5__20260917.md` | `c79d3c5d7bebf183f0e47be1cb47ed376d8e83fa116d49cad6cbae5ed8d2fa7c` | 受众、证据、渠道分层可作内部提问框架；五个 `baoyu-*` ZIP 的登记名与现存物理文件名不同，但字节完全相同。`ZK-012` 微信发布、`ZK-023/024` 新闻/抖音等仍仅作风险提示。Google 一方资料支持“面向人、可靠、有帮助”的原则；不支持任何流量或排名保证。 | `partial`（通用框架），整体 `hold` |
| `03-PRODUCT-STRATEGY-ANALYSIS-5AC7E1D7BE47` / `03-product-strategy-analysis-5ac7e1d7be47__20260917.md` | `4e2f600f8926464f7544384fc26a67f1d9bd20ebf993703452455b515c12e830` | 目标用户、比较维度、证据/假设分离仍是可复核的分析结构；六个来源包的当前产品事实、价格、竞争格局及作者权利未获独立确认，不能直接复用包内结论。 | `partial`（分析结构），整体 `hold` |
| `04-COMMERCE-VISUAL-DELIVERY-CA0907BE8C8A` / `04-commerce-visual-delivery-ca0907be8c8a__20260917.md` | `4528fa985a801bb9b6e50767a2d1c6b108500b6eeda025a221bd21b292430506` | 商品事实、卖点证据、图组模块及渠道规格分层可作内部框架；七个来源涉及 Amazon、京东、淘宝天猫、小红书，当前平台规则、品类限制、图像权利与商品证据均需逐场景向一方核对。 | `partial`（参数框架），整体 `hold` |
| `05-VIDEO-NARRATIVE-EDITING-0D699772249F` / `05-video-narrative-editing-0d699772249f__20260917.md` | `ebdba2fd22b4fdc74f0ff12d95e06aec417e0fc05d50dcc048cfeebdf3f3fcba` | 分镜、素材、节奏、成片验收的链路可作规划框架；`ZK-046/082/085/088` 的编辑器、下载或外部服务内容只能作边界提示。FFmpeg 官方文档说明在线文档对应最新修订、旧安装须查本地版本，故旧 ZIP 命令不可视作当前可执行步骤。 | `partial`（规划框架），整体 `hold` |
| `08-RETRIEVAL-GUIDE-0EBEB539FC84` / `08-retrieval-guide-0ebeb539fc84__20260917.md` | `7bd4c4ee7ca7f8907f947743e1394ee04ae9733764360d4ce78360bd7c21027c` | “检索命中后回读方法卡与 SOURCE ID”是合适的内部审查提示；示例使用 Skill 名称作检索线索，不等于当前 Owner/Skill 路由。其向量命中流程未在本批验证，也不能反推这 7 ID 已进入当前选择或可用投影。 | `partial`（检索检查步骤），整体 `hold` |

`partial` 仅指上述狭窄的 PAISHU 重述方法核在概念上有可检查的用途；未完成逐个外部 Skill 的作者、许可证、版本和业务场景审核，整份正式知识不可升级为 `usable`。

### 四个登记 SOURCE 的实算校验

相对路径以资产根为基准。每个 SOURCE ID 均被上述 7 个正式 MD 的 `source_ids` 引用；下表实算值同时匹配局部和全局 `SOURCE_INDEX`。

| SOURCE ID | 登记实物后缀 | 实算 SHA-256 | 实物性质 |
| --- | --- | --- | --- |
| `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json` | `26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55` | 88 ZIP 的派生登记表 |
| `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/zk-skills-methods-20260809/source/source-index.md` | `83b5acdf86e2efe5d5f0d8b9ac926e77e48fd789f1c8ffbdb9d19a7c081583ef` | PAISHU 重述方向/结构索引 |
| `SRC-20260917-001-0003` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/parser-quality-report.json` | `a2e06ed2727ebcc3c6f98572fcd6fbf995a684b525c4d1e09e8e62636409fc55` | 解析质量报告 |
| `SRC-20260917-001-0004` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/source-to-method-map.json` | `59ac8bd776bed2bc88c95144f99dafd59448a1dcf97c3bbc02c40e1a6ed49ae1` | 派生映射 |

### 外部 ZIP、作者及权利复核

- 逐条使用登记 `archive_sha256`、`selected_source_sha256`、`LICENSE` SHA 对当前外部文件重新计算：82 项按登记文件名三者完全匹配；`ZK-008` 至 `ZK-012` 的现存文件名分别为 `article-illustrator.zip`、`cover-image.zip`、`image-cards.zip`、`infographic.zip`、`post-to-wechat.zip`，对应 ZIP、选定正文和 LICENSE 均逐字节匹配登记；`ZK-068` 是唯一实质 SHA 异常。计数 82+5+1=88。
- `ZK-068` 登记 ZIP 为 3,817 字节、SHA `b7a98f88e8564d57cc9495e0b34846b36af8099e76127bfd13661ae166b1cbd5`，选定 `Send to figma SKILL.md` SHA `89c919457a77010617d636bfc7e3fa6c5f52651a2a3cd8c95fc7f945cc4a29aa`；现存 ZIP 为 1,131 字节、SHA `46a8a87a0251f1f72f797f7e093366d5cc5f0f7d618cd1b8a1cc52d345acf38a`，同名成员 SHA `0ebc7840e9830d1dfac1604d42c318e57c23cda76840bb5217ff9bb7869616bc`。旧登记字节未取得，不能计算逐段差异或断言哪个版次正确；该项须保持版本冲突。
- 88 个当前 ZIP 内所登记 LICENSE 成员均实算为 `4498ce6f91126283bb677ae443e964fda358a73baeb475fbdc55814d0b1dbf09`。实际读取的文本标题为 `PAISHU Proprietary License v1.0`，写有 `Copyright (c) 2026 PAISHU` 和未经 PAISHU 事先书面许可不得复制、修改、分发、再授权或发布。这里确认的是**ZIP 内含这一文本**，不是证明 PAISHU 拥有其中全部第三方内容或取得上游授权。原治理权利矩阵也只给内部学习/安全重述边界。
- 在 88 个当前选定正文的前部元数据中，79 个写 `author: paishu`（其中 2 个为 CRLF 行尾），9 个未检出该字段。这是归档内自述；登记表没有逐包上游作者 URL、签署授权或版本出处，不能把 `author` 字段、文件名“站酷”或统一 LICENSE 当作独立权利证明。7 份正式 MD 的 `owner: PAISHU` 只表示知识库负责人。
- 本批只对四个登记 SOURCE、88 个登记外部 ZIP 的指纹链和少量当前一方技术/平台资料做核验；未运行 ZIP 内脚本、登录服务、访问账户、复制外部 Skill 到运行时，也未做 88 包完整表达相似性或第三方权属鉴定。

### 实际读取的一方现时资料及其证明范围

- [Ant Design 官方 v5→v6 迁移页](https://ant.design/docs/react/migration-v6/)：可确认 v6 的 React ≥18 与迁移边界；不能确认本地 `ant-design.zip` 的作者或许可。
- [Google Search Central 的 people-first 内容文档](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)：可支持用户价值、可靠性及来源透明的审查原则；不能证明旧 SEO 技巧、渠道效果或流量承诺。
- [FFmpeg 官方文档入口](https://ffmpeg.org/documentation.html)：明确在线文档随最新修订更新、旧安装应查本地文档；不能证明 ZIP 内命令适用于某台机器或素材。

## 保留问题与下一安全动作

1. 找到 88 个 ZIP 的逐包原作者/上游仓库或发布页、来源日期、真实许可与 PAISHU 再用授权链；按七个 ID 所引用分面逐包审，尤其先定位 `ZK-068` 登记旧版与现存新版的来源。
2. 由对应业务 Owner 对每张方法卡按当前目标平台、产品版本、素材/数据权利及实际交付样本复核；消解 00 文内旧 `active` 状态句、08 的投影假设和 01 的 `ZK-068` 版本冲突。
3. 只有完成上述证据与逐 ID 正式审查收据后，才能另行讨论状态、索引、向量或运行时动作。本报告没有授予这些动作的权限。

<!-- PAISHU_META updated_at=2026-09-26T01:52+08:00 last_verified_at=2026-09-26T01:52+08:00 authority_scope=project source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
