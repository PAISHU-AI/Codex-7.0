# 单一访问级别冲突：现时绑定纠偏计划 R03（未执行）

- 核对时间：2026-09-30T01:30:46+08:00；知识库唯一负责人：PAISHU。
- 状态：`waiting_exact_authorization`；`mutation_authority=false`。本计划取代 [R02](ACCESS_TIER_MISMATCH_PLAN_R02.md) 的**待执行前态**，不改动 R02 历史字节，也不等于访问级别已纠偏。
- 环境：本机项目 `knowledge-retrieval/`；唯一知识 `KB-71-HEALTH-REPORT-78828578DD37`；唯一来源 `SRC-20260917-001-0118`。不得据此处理其他 762 个知识 ID、数据库、向量或外部服务。

## 事实与决策边界

登记 SOURCE 的真实 SHA-256 为 `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1`，frontmatter 为 `access_tier=restricted`、`vector_eligibility=blocked_sensitive_source`。当前正式知识及资产/全局派生来源记录仍为 `internal`；正式知识仍是 `review/pending_review`、`last_verified_at=null`，未列入 80 份活动向量清单。此处只复核 SOURCE 的元数据和真实指纹，不读取或外送其正文与联系信息。

拟定的唯一业务变化是**向更严格方向收紧**：使该知识与来源的本地权限表达一致为 `restricted`，从当前知识标签中移除 `internal`、加入 `restricted`，同步对应派生行。不得反向把 SOURCE 扩为 `internal`；不得改知识正文、SOURCE 字节、ID、版本、状态、时间、核心主张或索引中其他 ID。收紧不等于整文内容被 PAISHU 接受，不刷新 `last_verified_at`，不进入 internal 向量。

## 六个既有写目标的现时前态

路径相对 `knowledge-retrieval/`；`资产` 为 `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/`，`全局` 为 `10_GOVERNANCE/global-markdown-first-catalog/`。下列 SHA-256 已从本机真实字节计算；实施前必须再次全量复算，任一漂移即停止，不做局部写入。

| 目标 | 2026-09-30 前态 SHA-256 | 仅允许的字段差异 |
| --- | --- | --- |
| 资产 `10_知识文档_KB/中国社会养老创新发展论坛会议签到汇总-78828578dd37-e599bce29cc9__20260917.md` | `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df` | frontmatter `access_tier: internal -> restricted`，当前 `tags` 的 `internal -> restricted`；正文不变。 |
| 资产 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052` | 仅 `SRC-20260917-001-0118` 行 tier。 |
| 资产 `20_治理索引_GOVERNANCE/TAG_INDEX.md` | `6c05689314e9514fd2a8f9cbb52922aaf8afd5eeefe9249b7b3023905a509584` | 仅目标 ID 的 `internal`/`restricted` 标签成员。 |
| 全局 `SOURCE_INDEX.md` | `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e` | 仅该 namespaced SOURCE 行 tier。 |
| 全局 `TAG_INDEX.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | 仅目标 ID 的标签成员。 |
| 全局 `catalog.json` | `63f65fc6ca799f3a36712b10886d55906d4be0247f98385235c45c7fdfc2999e` | 仅该知识/来源的 tier、标签和必要的确定性摘要。 |

相对 2026-09-29 的 [LAST_MILE 只读审计](../KB_LAST_MILE_TIER_AND_SERVICE_READONLY__20260929.md)，资产 `TAG_INDEX.md` 从 `bf5031d3…`、全局 `catalog.json` 从 `21cedf50…` 再次漂移；其余四目标本次与该审计一致。R02 与 LAST_MILE 均不可直接充当本次写入授权或前态。

## 零变更哨兵与派生状态

下列路径只读，既有字节不得被纠偏事务修改：SOURCE `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1`；资产 `KNOWLEDGE_INDEX.md` `7950613149086751bc5cac77d4ab9deecff06e16d872b5239fc2c4f7b1b9b988`、`VERSION_INDEX.md` `71794ae9de64b5571f8e087334aee7993c184decc8b0491c6ac75254cc507d5e`；全局 `KNOWLEDGE_INDEX.md` `06010d63526548f0f8e77018e4ec21eec4d6fce62af7791762c6f912e4410f4a`、`VERSION_INDEX.md` `a978e6656d587cc483d4a060f6b239147257005c2115546c76fe28ab04a92eef`；根 marker `e58357ec3e66ead6d8f7e473887cafddbefa2d91d5f4e596d497ffe7ac104cea`；80 份活动向量清单 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。

当前衍生导航为全库 r28 `a98fad313f78fbb8189a191ab14ac9dd2ca9a407a629d381b6cca2b0274f3694`、review r13 `40dc0089221229547216c271631929eeb834eb5d2f48d1f6e51324a3da08a942`、格式 r12 `dbebb0ec696f76c0c820794fa539b487a54abe85663e780e6400eda39cf0011d`、控制页 `d3a4cbad0987cda453107289f08eae9425d45a0971d319e82f0b3b9dcb7467a9`。**这些既有快照保留原字节**；实施后须生成新版本派生导航，精确反映唯一 ID 的权限变化，更新控制入口，不以旧快照冒充当前。预定新名称为 `FULL_CORPUS_DISPOSITION_LEDGER__r29__20260930.{json,md}`、`REVIEW658_SINGLE_PASS_TASK_QUEUE__r14__20260930.{json,md}`、`REVIEW658_CORE_FORMAT_AUDIT__r13__20260930.{json,md}`；执行前核空位、生成器对 `restricted` 的支持、真实输出差异及所有相关引用。若这些派生依赖无法安全一次更新，则整个事务不执行；本计划不预先授权额外目标。

## 执行和验收门

1. 再冻结六目标、所有哨兵及派生导航现时 SHA；逐字段预演差异，证明只改一个 ID/来源的 tier 与标签，其他 762 个知识 ID 的当前记录逐字段不变。任何目标漂移、生成器能力不足或引用遗漏即停止并重绑。
2. 写入前在项目工作区**外**建立可恢复的六目标及派生文件备份，验证备份字节、权限、恢复路径与失败补偿；受限正文不得进入未经批准的第三方或临时共享位置。取得 PAISHU 对本计划**实算文件指纹及全部目标**的精确 A2 授权和独立平台文件权限；本计划本身、既往“继续推进”与旧 R02 均不构成该授权。
3. 受控单次事务只改六目标并生成受约束的派生新版本/控制入口；不得部分完成。成功后 SOURCE 原字节、知识正文、其他 762 个 ID、`review/pending_review`、日期与 `last_verified_at=null`、80 份活动向量清单保持不变；所有 SOURCE/TAG/catalog 权限表达一致为 `restricted`，目标不在 internal 向量。
4. 全库 Markdown-first 验证 `review_source_access_mismatches: 1 -> 0`、0 error；四索引/新目录逐 ID 对账；G10 在线只读 0 Finding/0 mutation、80/80 发布投影一致，并核查知识查询不会把该 review/restricted 项作为活动 internal 结果。任何验收失败按已验证备份恢复整批，不以半成品宣称纠偏。

明确排除：修改登记 SOURCE、联系人原值、其他知识、数据库/向量/集合、Provider、模型/维度/Schema、Portable、Live、Current、状态激活/弃用、删除与对外发布。本计划是唯一密级冲突的**准备件**；全库 658 项 review 的内容有效性和权利问题仍按原有逐 ID hold 处置，不因本计划解除。

<!-- PAISHU_META created_at=2026-09-30T01:30:46+08:00 updated_at=2026-09-30T01:30:46+08:00 last_verified_at=2026-09-30T01:30:46+08:00 authority_scope=project-knowledge-governance source_hash=sha256:d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1 freshness_status=blocked-review supersedes=ACCESS_TIER_MISMATCH_PLAN_R02.md superseded_by=none -->
