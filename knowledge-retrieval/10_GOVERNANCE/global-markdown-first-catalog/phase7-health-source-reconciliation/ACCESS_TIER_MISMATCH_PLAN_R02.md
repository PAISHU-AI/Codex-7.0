# 单一访问级别冲突：精确纠偏计划 R02（未执行）

- 创建与核对：2026-09-25T05:02:11+08:00（Asia/Shanghai）。知识库唯一负责人：PAISHU。
- 状态：`waiting_exact_authorization`；`mutation_authority=false`。本文件仅冻结下一次本地执行的目标、指纹与验收，不改变任何访问级别。
- 取代 2026-09-24 的 `ACCESS_TIER_MISMATCH_PLAN.md` 作为**待执行方案**；旧文件、phase7 库存和审计记录保留为历史证据。
- 环境与唯一对象：本机项目 `knowledge-retrieval/`；知识 `KB-71-HEALTH-REPORT-78828578DD37`；来源 `SRC-20260917-001-0118`。不是向量集合、数据库或外部 Provider 操作。

## 现状与最小必要变化

来源 SOURCE Markdown 的真实 SHA-256 为 `sha256:d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1`，其 frontmatter 明示 `access_tier=restricted`、`vector_eligibility=blocked_sensitive_source`；登记源文件**不写入、不复制、不重算为新来源**。对应正式知识当前为 `review/pending_review`、`access_tier=internal`、`last_verified_at=null`，并带 `internal` 标签。该知识正文含联系方式形态片段；本计划不读取或展示其原值。它不在当前 80 份活动向量发布清单。

拟只把该正式知识和两层索引/目录的权限表达**收紧到 `restricted`**。不改正文、知识 ID、来源 ID、版本、`status`、`freshness_status`、`last_verified_at`、`generated_at`、`updated_at`、来源日期或生效日期；不把 `review` 激活。`restricted` 是本地受限访问，不能进入 `internal` 默认向量。

## 六个既有写目标及本轮实算前置指纹

以下路径相对 `knowledge-retrieval/`。执行前必须逐项重算；任一不符即停止、重冻计划，不能沿用本表授权。

| 目标 | 当前 SHA-256 | 仅允许的变化 |
|---|---|---|
| `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国社会养老创新发展论坛会议签到汇总-78828578dd37-e599bce29cc9__20260917.md` | `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df` | 仅 frontmatter `access_tier: internal -> restricted`，`tags` 中 `internal -> restricted`；正文和其他元数据逐字节保留。 |
| `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `fc01d5df37bdb2bac5c4dfc19caad81073902229f383d9fb9f54290e81cb221f` | 仅 `SRC-20260917-001-0118` 行 access tier 改为 `restricted`；友邦新增来源和其余行不变。 |
| `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `7c04679fc02f6fca456c4c5ad87571e9a7247f72054df23ef2a35607f64d771d` | 仅目标 ID 从 `internal` 标签移出并加入 `restricted` 标签；其他 ID、当前文件映射不变。 |
| `10_GOVERNANCE/global-markdown-first-catalog/SOURCE_INDEX.md` | `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067` | 仅该 namespaced SOURCE 行的派生访问级别同步。 |
| `10_GOVERNANCE/global-markdown-first-catalog/TAG_INDEX.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | 仅目标 ID 的 `internal -> restricted` 派生标签成员变化，其他标签成员集不变。 |
| `10_GOVERNANCE/global-markdown-first-catalog/catalog.json` | `aeabf65a03074e735413c8b23c8a16f351777bf8b1c9b0cdfc5b76fb8159288b` | 仅该知识 `access_tier/tags`、该来源 `access_tier` 与确定性目录摘要变化；文档数仍 763、来源数仍 853。 |

相较旧 R01 前置，**六项中五项已经漂移**：资产 SOURCE_INDEX `7224f07d… -> fc01d5df…`、资产 TAG_INDEX `51c74b61… -> 7c04679f…`、全局 SOURCE_INDEX `bac3b67a… -> 4bbb5cf9…`、全局 TAG_INDEX `8cb3eaca… -> 11a07681…`、全局 catalog `16893b48… -> aeabf65a…`；只有目标正式知识的 `bde85970…` 未漂移。原因是后续友邦 2021 第一方 PDF 登记、`047A` 摘要 v1.1 版本切换及全局派生索引刷新；旧 R01 不能直接执行。

## 新增衍生输出和零变更护栏

在六目标成功、全部验收通过后，新增而不覆盖：

1. `10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.json`；
2. `10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.md`；
3. `10_GOVERNANCE/global-markdown-first-catalog/phase7-health-source-reconciliation/ACCESS_TIER_CORRECTION_RECEIPT_R02.md`。

三条新路径在本次只读检查中均不存在，执行前须再确认空位。旧 `FULL_CORPUS_DISPOSITION_LEDGER__20260925.json`（SHA-256 `c38b0300cec1c00974707fe0934ec3be26635c95e4908ffd013de90bb8dfe902`）和 `.md`（SHA-256 `374aa12d17d9e2790fe393050fc2cf08da88c0d61e358db9c9187c64f167dbe2`）保留为纠偏前的时间点快照，不改写或删除；R02 台账明确 supersede 其**当前状态判断**，仍保留旧快照可追溯。新台账须重算并验证 763 唯一 ID 与七类互斥计数 `80/13/12/533/18/8/99`，只将这一个 ID 的 access 从 `internal` 改为 `restricted`、`source_access_mismatch` 交叉标志从 1 降为 0；广告 74 与其他状态保持不变。旧台账绑定的 catalog/索引 SHA 在纠偏后预期不再等于现态，不能再当作当前快照。

以下为**只读前置与零变更哨兵**，不是执行写目标：

| 哨兵 | 当前 SHA-256 / 预期 |
|---|---|
| 来源 SOURCE Markdown `SRC-20260917-001-0118` | `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1`，字节不变、frontmatter 仍 `restricted`。 |
| 资产 `KNOWLEDGE_INDEX.md` / `VERSION_INDEX.md` | `d7ce5eabe656b839052173288faad0ffda6ba67056a7ed281fd071df391e3b3d` / `a952229736ff76c054d2fccc4cbdf409448064b33d048d5c85f17d2a0ef38d2f`，字节不变。 |
| 全局 `KNOWLEDGE_INDEX.md` / `VERSION_INDEX.md` | `dc925f144f0d000e11fa4e1a7d92142cbeba70d954dec5d999d25e0d3bd4b242` / `c7e6b198cd8138c7d17809c2fdd90fe35cf9c943032bcd39c216f5a49f85bb2c`，字节不变。 |
| 知识根 `.paishu-knowledge-root.json` | `7ac02b516796f34fc501ef4595354370deee56b41535b990d8ce2716f8227787`，历史版本精确排除规则不变。 |
| 当前活动向量审计清单 `10_GOVERNANCE/vector-publish-current-manifest.json` | `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`，80 条不变。 |
| phase7 `INVENTORY_V2.json` | `d90b294434f1653b0a4dad474b29125cf1c0a1d5ae00124581b21c705a030917`，历史 559 分流不改写。 |

当前全库台账的唯一冲突 ID 在 `review_health_nonpdf_missing` 主类；纠偏不改变该类计数。已有友邦 `047A` 受控快照漂移仍为 1 项，不因这次权限修正被改写成“历史原件找回”。本计划不重建根 marker、CURRENT 或既有向量集合。

## 执行事务与验收门

1. 先核对本计划文件本身的实际 SHA-256、上述六写目标前置哈希、所有零变更哨兵和三条新路径空位；确认正式知识与来源的 frontmatter 仍为 `internal/restricted`，该 ID 仍为 `review` 且未在 80 条发布清单。任一漂移停止重新规划。
2. 在隔离预演中生成仅涉及目标字段的前后差异；不得读取、输出、复制或外发名单正文及手机号原值。预演差异和全库 Markdown validator 均通过后，才按精确计划提交六目标变更及三份新衍生输出；若无法保证整批一致性，不执行部分切换。
3. 验证正式知识、来源 frontmatter、资产 SOURCE_INDEX、全局 SOURCE_INDEX 与 catalog 均为 `restricted`；正式知识 `internal` 标签消失、`restricted` 标签出现，资产/全局 TAG_INDEX 一致。核心正文、SOURCE 指纹、knowledge/source ID、version/status/freshness/`last_verified_at`/日期不变。
4. 全库 Markdown-first 验证 0 错误且 `review_source_access_mismatches=0`，已知第三方插页计数仍 74；四索引重编译对账和在线 G10 0 Finding。80 条 internal 发布清单与数据库 enabled 仍 80/80，missing/enabled_extras/unknown_extras 均 0；`restricted` 目标不得出现在发布清单或检索活动结果中。
5. R02 台账自校验：763 ID 唯一、主类计数不变、13 条 active confidential 仍 local-only、访问冲突交叉标签 0、广告 74；回执列出每目标前后指纹及未改哨兵。旧 R01 计划、旧库存、旧台账留存历史。

## 明确排除与一条式授权语句

禁止改原始 SOURCE 字节、签到资料正文、其他 762 个知识、其他访问级别、四索引非目标记录、旧库存/旧台账、80 条向量清单、数据库、向量、集合、Provider、模型、维度、Schema、Portable、Live 或 Current；禁止激活、禁用、删除、清理、账户或权限系统变更。此项仅为本机知识库文件的**访问级别元数据收紧**，不创造平台权限；实施仍受沙箱许可独立约束。

PAISHU 可一次性确认如下完整边界；确认时应附本计划交付后实算的文件 SHA-256，避免计划文件漂移：

> 我以知识库负责人 PAISHU 身份，批准执行 `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/phase7-health-source-reconciliation/ACCESS_TIER_MISMATCH_PLAN_R02.md` 所冻结的单一访问级别纠偏：仅在六个既有写目标的前置 SHA-256、零变更哨兵和三条新路径空位全部吻合时，将 `KB-71-HEALTH-REPORT-78828578DD37` 与 `SRC-20260917-001-0118` 的本地治理访问级别一致收紧为 `restricted`，同步计划列明的 SOURCE/TAG 索引及全局 catalog，并新增 R02 全库台账和只读验收回执；保持正式知识正文、SOURCE 字节、knowledge/source ID、`review` 状态、`last_verified_at`、80 条活动向量及所有计划排除项不变。若任何目标或验收漂移，停止执行并报告，不做其他隐式修复。本授权不含向量、数据库、Provider、集合、Portable、Live、Current 或删除操作。

<!-- PAISHU_META updated_at=2026-09-25T05:02:11+08:00 last_verified_at=2026-09-25T05:02:11+08:00 authority_scope=project source_hash=sha256:d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1 freshness_status=blocked-review supersedes=ACCESS_TIER_MISMATCH_PLAN.md superseded_by=none -->
