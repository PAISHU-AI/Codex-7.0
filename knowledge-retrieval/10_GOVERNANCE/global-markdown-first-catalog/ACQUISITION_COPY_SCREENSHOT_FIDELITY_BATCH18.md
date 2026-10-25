# Batch 18｜获客文案脚本框架：截图—正式知识保真核查

- 核查日期：2026-09-25（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 唯一目标：`KB-21-ACQUISITION-COPY-SCRIPT-FRAMEWORK-METHODOLOGY-D866ED24FCE1`。本报告是有界证据，不是正式知识的新版本、来源登记或激活凭证。
- 结论：**两张已登记截图支持四层画布、Lane 2 五步说服链和 Lane 3 A/B/C 三组内容策略的结构对应；正式 Markdown 还含多个未能从截图直接证出的执行扩展。原始画布完整性、截图作者与再使用权利不明，当前适用性也未核，故维持 `review/hold`。**

## 前态与来源指纹

报告路径本批开始时不存在。以下 SHA-256 均由本地当前字节实算，来源编号按资产根下的本地及全局 `SOURCE_INDEX` 双向核对。

| 对象 | 路径（均相对 `knowledge-retrieval/`） | 实算 SHA-256 / 状态 |
| --- | --- | --- |
| 冻结集合台账 | `10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__20260925.json` | `c38b0300cec1c00974707fe0934ec3be26635c95e4908ffd013de90bb8dfe902`；目标归 `review_other`。 |
| 当前正式知识 | `20-资产层/21-内容表达资产/acquisition-copy-script-framework/10_知识文档_KB/methodology-d866ed24fce1__20260917.md` | `58c8f51bcd69eb0e67a360ca1be0edb131efaa19ffd661b1cb7e367034e305cb`；`review` / `pending_review` / `internal`，`source_date: null`、`last_verified_at: null`。 |
| 截图上部 | `20-资产层/21-内容表达资产/acquisition-copy-script-framework/00_知识源文件_SOURCE/SRC-20260917-001/01-source-top.png` | `SRC-20260917-001-01`；`8f0767f4d8067e594a976711efd0e0887502996cbe49571c176b12775ea29816`；PNG RGB，3352 × 1980 像素。 |
| 截图下部 | `20-资产层/21-内容表达资产/acquisition-copy-script-framework/00_知识源文件_SOURCE/SRC-20260917-001/02-source-bottom.png` | `SRC-20260917-001-02`；`3b2db57af20a91e19994dbe1d79fb57dd47e95dac5d449f1a9d9b9371c451a40`；PNG RGB，3278 × 1834 像素。 |
| 资产 SOURCE_INDEX | `20-资产层/21-内容表达资产/acquisition-copy-script-framework/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `2b7080ad38c1260c5c0254d6a052121d374934f618d54e1cfb4d183eebc2ff9a`；两行来源 ID、路径、SHA、`internal` 与实际文件一致。 |
| 全局 SOURCE_INDEX | `10_GOVERNANCE/global-markdown-first-catalog/SOURCE_INDEX.md` | `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067`；以 `asset_path#source_id` 定位的两行与资产索引一致。 |

旧布局 `06_RESEARCH/acquisition-copy-script-framework/metadata.yml` 将来源类型记为 `user-provided-screenshots`、小字号文本置信度 `medium`；旧 `governance.md` 明确原图只确认四层结构、节点连接及部分示例，工作台/评分等属于方法扩展。旧布局两张 PNG 与本资产登记副本的 SHA-256 分别完全一致。当前正式 MD 的 `## Core knowledge` 到 `## Evidence and source mapping` 之间正文，与旧 `kb/methodology.md` **2034 字符逐字相同**；这说明迁移正文保真，不证明原图对其中每条扩展的支持。

## 可见图层与正式 MD 的逐点对照

两张 PNG 以原分辨率目视；上图有画布/工具栏 UI 遮挡且下缘裁切，下图从中段接续到 Step 5。小字号节点不逐字强读，未运行 OCR，也未据画布上偶然出现的“2026”等文本推定截图制作日。

| 正式 MD 条目 | 截图可见证据 | 判定与缺口 |
| --- | --- | --- |
| 四层总模型：Lane 0 账号底座、Lane 1 原文层、Lane 2 文案结构、Lane 3 内容策略 | 上图直接显示四个 Lane 的名称和连接；下图延续 Lane 2/3。 | **结构支持**。正式 MD 所写“谁—原文—说服—策略—线索承接”的抽象模型是整理表述，非原图逐字句。 |
| Lane 0 六项底座检查与判断式 | 上图可辨账号、产品、目标客户三个上层分组及若干下级节点。 | **部分支持**。正式 MD 的六项清单和“谁在什么场景下……”判断式未在图上完整、清晰地逐项证实，属于可用性扩写待 PAISHU 确认。 |
| Lane 1 原文语义单元分类 | 上/下图左侧可见一段用于拆解的原文材料。 | **只支持有原文层**。正式 MD 的“用户原话、现象、事实/案例、判断、机制、动作、待核主张”等七类标注规则不是图中清晰可核的逐项原文。 |
| Lane 2 的 Step 1–5：Paradox、Diagnosis、Formula、Psychology、CTA | 两图可见五个步骤标题及相应节点关系；图上可辨 Step 1 的现象/心理支撑—结果—对比—设问，Step 2 诊断因果，Step 3 定义 A/B—举例—效果，Step 4 动机—纠正—警告，Step 5 出口—行动。 | **骨架与主要关系支持**。正式 MD 对每步任务、规范语句及禁止事项有额外解释；小字号具体文案、节点顺序和所有例子未逐字验收。 |
| Lane 3：A 内容目标、B 用户障碍与感知价值、C 说服推进链 | 两图右侧可见 A/B/C 三组、部分任务和五段推进结构。 | **分组支持、细节部分支持**。正式 MD 列出的每个目标动作、转化判断和表述边界不能全部由截图独立核出。 |
| 七级心理迁移、完整脚本十二拍、最小承接链、质量原则 | 两图显示说服路径和策略节点，但没有一张可清晰确认这些完整列表与所有限定句。 | **截图证据不足**。这是旧知识正文的结构化方法扩展/推导，不能标成截图逐字事实、实测规律或跨行业必然结论。缺证不等于内容已反证。 |

## 来源、权利与适用性判定

- `supported`（仅窄范围）：本地确有两张完整登记的 PNG 文件，其字节和索引一致；截图可见四层、五步、三组策略的**结构轮廓**。这只支持内部把它作为“待审核的框架线索”。
- `insufficient / hold`：没有原始可编辑画布或比这两张更完整的源图，无法判断截图是否覆盖全部节点、被 UI 遮挡的小字、图中案例的完整上下文及后续修改。旧 README 所说“两张完整截图”只证明两份截图文件，不证明底层画布或知识体系完整。
- `insufficient / hold`：旧元数据表明用户提供截图，但未见可验证的底层画布作者、原创/转授权证据或对外再发布许可。截图中可见工作界面与画布元素，不能据此推断 PAISHU 拥有全部作者权利；也不能因本地 `internal` 登记而自动放行商业传播、公开课件或外部 Provider。
- `insufficient / hold`：示例针对专家型个人 IP/咨询服务获客；正式 MD 的普适化规则没有实测转化数据、跨场景复核或当前平台规则验证。`last_reviewed: 2026-07-15` 是历史字段，`last_verified_at: null` 仍准确；`review_due_at` 已过只表示待复核，不等于失效。

## 精确下一步（本批不执行）

1. 以本报告列出的正式 MD SHA、两张 PNG SHA、两级 SOURCE_INDEX SHA 为计划前态，执行前重新实算并检查漂移。若取得原始可编辑画布、完整导出或作者/授权证明，作为**新 SOURCE 编号/批次**保留原名和新指纹，不覆盖、改名或删除现有两张 PNG。
2. 由 PAISHU 核截图作者、完整性、使用权与当前获客场景；把“截图直接支持的结构”和“PAISHU 方法论扩展/待验证假设”逐条标明。小字号不可辨或缺页处维持 `待审核`，不臆造节点原文。
3. 只有来源/权利及适用性均通过，才提出绑定精确目标的正式 MD 新版本与四索引更新计划；是否激活另作负责人审核。`access_tier` 维持 `internal`，向量/Provider/数据库写入另过授权与备份门；本次不执行任何一项。

## 工程验收边界

本报告收尾后已运行 `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：`ok=true`、80 资产、853 来源、767 正式 MD、320 索引、`errors=[]`，既有四 marker 待复核 74、下载站水印待复核 8、来源密级不符待复核 1，均未因本批变化。另运行 `env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required`：只读、`ok=true`、0 Finding、80/80 发布投影一致、0 缺失/启用额外文档、0 mutation。结构和 G10 通过不替代图文语义、版权与当前适用性核验。

<!-- PAISHU_META created_at=2026-09-25T15:34:06+08:00 updated_at=2026-09-25T15:37:17+08:00 last_verified_at=2026-09-25T15:37:17+08:00 authority_scope=project-governance-evidence source_hash=sha256:8f0767f4d8067e594a976711efd0e0887502996cbe49571c176b12775ea29816 freshness_status=current supersedes=none superseded_by=none -->
