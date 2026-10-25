# 单一访问级别冲突的本地纠偏准备单（未执行）

创建时间：2026-09-24T15:39:35+08:00。负责人：PAISHU。权威范围：project。状态：`permission_change_pending_exact_authorization`；`mutation_authority=false`。本单只描述待授权操作，不改变任何知识或权限。

## 事实与边界

- 唯一目标知识：`KB-71-HEALTH-REPORT-78828578DD37`；唯一来源：`SRC-20260917-001-0118`。来源转写实际字节 SHA-256 为 `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1`，其 frontmatter 为 `restricted`、`blocked_sensitive_source`，含联系方式模式。正式知识正文只读检出 32 处手机号形态片段，不展示原值，也不推断为 32 个不同联系人。此来源不在本计划写入集合。
- 正式知识当前为 `review / pending_review`、`last_verified_at=null`、`access_tier=internal`；资产 SOURCE_INDEX 与全局 SOURCE_INDEX 也误标 `internal`。全局目录中的该知识/来源与 `internal` 标签同样不一致。
- 带访问级别 frontmatter 的 551 份来源与其正式知识只读对账，发现此类不一致 1 处。检查范围之外不作“全库没有其他风险”的断言。
- 当前 80 条向量发布清单不含此知识；这只降低向量暴露风险，不能修正本地 `internal` 元数据。不得展示、复制或外发名单正文。

## 拟授权的最小目标集与前置 SHA-256

以下路径均相对 `knowledge-retrieval/`；执行前逐项重算，任一不符即停止重新规划。

| 目标 | 当前 SHA-256 | 仅允许的变化 |
|---|---|---|
| `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国社会养老创新发展论坛会议签到汇总-78828578dd37-e599bce29cc9__20260917.md` | `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df` | frontmatter `access_tier: internal -> restricted`、`tags` 同步；核心正文、ID、status、last_verified_at 不变。 |
| `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `7224f07d395a515397ad0c7b9854eedaed5be5715e66a1780258b503a152a2b5` | 仅该来源行的 access tier 收紧。 |
| `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `51c74b619d767f53406ecf8d521ca5c8af84c64ffad244443a1afb2b4e0e213b` | 仅该知识从 `internal` 标签移至 `restricted` 标签，保留其他关联。 |
| `10_GOVERNANCE/global-markdown-first-catalog/SOURCE_INDEX.md` | `bac3b67a9475c0cac2179f0eccf863dc4a4f0ed3ebd172a949d4784e63f1b3e3` | 仅该来源行派生访问级别同步。 |
| `10_GOVERNANCE/global-markdown-first-catalog/TAG_INDEX.md` | `8cb3eacad156bbe95923e45590f3f53e539a99c19ef7362d2274225388ed5dad` | 仅该知识的派生标签同步。 |
| `10_GOVERNANCE/global-markdown-first-catalog/catalog.json` | `16893b48b470b94f90bcb0fd38893413cb60f5ac5bc4fcf9041bdea72367d77e` | 仅该知识/来源访问级别、标签及重算的目录摘要变化；不得改其他记录。 |

执行后还需新增只读回执及新的派生来源对账快照，保留 v1/v2 清单作为历史证据；不能沿用其旧前置摘要进行下一批写入。该派生快照属于验收证据，不授权改写历史库存、正式来源或其他知识。

## 验收与排除

正式知识、来源 frontmatter、资产 SOURCE_INDEX、全局 SOURCE_INDEX 和目录访问级别须一致为 `restricted`；`internal` 标签不再指向该 ID，`restricted` 标签指向该 ID。正式知识保持 `review`，不得刷新 `last_verified_at`、推断生效日期或修改核心正文。Markdown-first 全库验证、索引对账、G10 离线审计均应通过；80 条向量发布清单及数据库、Provider、集合、Portable、Live、Current 均不得修改。权限改变须取得精确目标与本机 `knowledge-retrieval` 环境的独立用户授权；“继续推进”本身不替代该授权。

<!-- PAISHU_META updated_at=2026-09-24T15:42:35+08:00 last_verified_at=2026-09-24T15:42:35+08:00 authority_scope=project source_hash=sha256:d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1 freshness_status=blocked-review supersedes=none superseded_by=none -->
