# 知识库全库核验激活审计

## 结论

- 完成时间：`2026-09-21T04:53:11+08:00`
- 知识库负责人：`PAISHU`
- 主域 Owner：`paishu-cdo-agent`
- 执行能力：`knowledge-base-architect`
- 审计状态：`complete`
- 激活状态：`partial_safe_closed`
- 正式知识文档：`763`
- 已安全激活：`36`
- 继续待复核：`727`
- 剩余自动安全激活候选：`0`
- 本轮知识状态变更：`0`
- 本轮向量发布：`未执行`

“请进行知识库全库核验激活”授权执行全库核验，但不等同于 PAISHU 对每份知识中的事实、权利、量化数据、个人信息和当前适用性作逐项真实性背书。没有证据的文档不得通过批量改状态制造 `active/current`。

## 路由决定

- `CEO_SCOPE_V1`：miss；本任务不涉及 Runtime、G01–G15、Skill/Agent 演进、Live 或 Current。
- `CLEANER_SCOPE_V1`：miss；本任务不涉及清理、去重或删除。
- Governance Master：不保留；最终决策属于单一知识数据资产治理域。
- `EXECUTIVE_OWNER_DISPATCH_V1`：主 Owner 为 `paishu-cdo-agent`。

## 已完成的全库核验

| 核验项 | 结果 |
|---|---:|
| 知识资产 | 80 |
| 正式 Markdown 知识 | 763 |
| 登记来源 | 837 |
| 治理索引 | 320 |
| 缺失来源 | 0 |
| 来源 SHA-256 不匹配 | 0 |
| Markdown-first 结构错误 | 0 |
| 机械迁移正文保真 | 759/759 |
| 已单独接受试点 | 4 |
| 激活审查决策 | accept_active=36 / keep_review=727 |

机械保真只证明迁移后的核心正文与登记的旧知识内容一致，不证明旧知识最初正确、当前仍适用、允许传播或量化结果真实。

## 剩余 727 份的互斥诊断等级

| 等级 | 数量 | 主要处理方向 |
|---|---:|---|
| KQ1 | 560 | 隐私、联系方式、本地路径和敏感上下文复核 |
| KQ2 | 116 | 权利、分发、量化声明和高风险内容复核 |
| KQ3 | 51 | 来源日期、待补充标记、重复关系和元数据复核 |
| KQ4 | 0 | 无剩余普通低风险候选 |

## 阻断项

以下计数相互重叠，不能相加：

| 阻断项 | 文档数 |
|---|---:|
| 当前适用性未核验 | 727 |
| 缺少可接受的逐条 reviewer receipt | 727 |
| `last_verified_at` 无真实复核依据 | 727 |
| `source_date` 未确认 | 721 |
| 权利与分发范围未确认 | 647 |
| 待补充或待审核标记未闭合 | 622 |
| 量化声明和时间范围未核验 | 594 |
| 隐私、本地路径或联系方式待复核 | 560 |
| 同标题不同内容待比较 | 31 |

## 主要来源性质

按每份文档的主 `source_ref` 统计：

| 来源性质 | 文档数 |
|---|---:|
| `legacy_knowledge_artifact/derived_transcription` | 559 |
| `proposed_asset_level_mapping` | 126 |
| `evidence` | 27 |
| `provenance_register` | 13 |
| `legacy_knowledge_artifact; not original external source` | 2 |

这些来源全部真实存在且登记哈希匹配，但派生转录、资产级映射建议、来源登记表和旧知识副本不能自动替代原始权威证据。

## 动态平台知识抽查

对《电商平台矩阵总图》和《平台角色评分卡》登记的官方入口进行了当前可达性抽查。天猫规则入口和 1688 开放平台能够返回官方页面内容；部分其他入口依赖 JavaScript、返回空正文或在本次抓取中超时。该结果只能证明部分入口当前可达，不能证明所有平台能力、类目、账号、地区、价格和规则仍适用，因此不足以刷新两份文档的 `last_verified_at` 或解除正文中的待补充边界。

## 禁止的批量操作

- 不把“文件存在”写成“来源权威”。
- 不把“SHA-256 一致”写成“事实真实且当前有效”。
- 不把“机械正文保真”写成“适用性已核验”。
- 不为 721 份无明示资料日期的知识编造 `source_date`。
- 不把唯一的 `public` 待审知识视为已有公开授权。
- 不把 40 份 `confidential` 知识降级为 `internal`。
- 不批量刷新 `last_verified_at`。
- 不把 727 份待复核知识送入现有 active/current 向量投影。

## 下一激活条件

每份待复核知识只有同时完成以下条件，才能进入新的激活批次：

1. 真实来源存在且 SHA-256 与登记值一致；
2. 来源性质足以支持正文结论；
3. 当前适用性已核验；
4. 来源日期已确认，或明确记录为“来源未明示日期”；
5. 权利、隐私、量化、待补充和同标题冲突均已处理；
6. 负责人完成逐条 reviewer receipt；
7. 访问级别保持原值，不发生 `confidential -> internal` 或未授权公开；
8. 激活后重新生成四类索引并通过 Markdown-first 校验；
9. 向量发布必须另行绑定精确文档集合、访问层级、目标 collection 和发布前哈希。

## 证据指纹

- 全局目录：`sha256:4f0dd87052fe2853606605329d6026ba5e8e8dc3f7db842f08facb271024bcdc`
- 机械保真：`sha256:0ab929b9e085e1c19c0e753a09cccd74ee85f94559b315730dc4f9ca17d79e8e`
- 诊断结果：`sha256:8ad460212ac15a3e98c182cb0cab144d23cc7dad6dbac13884da15e51d493a1f`
- CURRENT/投影就绪性：`sha256:dedd01cc1e5e043162d351fe3bbed749269aeec294937b357550a617e533815d`
- 审查关闭清单：`sha256:86a75ccba6357d1424c30f794de503f8f238d326fca21a13b27a7602de6090d1`

<!-- PAISHU_META updated_at=2026-09-21T04:53:11+08:00 last_verified_at=2026-09-21T04:53:11+08:00 authority_scope=project source_hash=sha256:86a75ccba6357d1424c30f794de503f8f238d326fca21a13b27a7602de6090d1 freshness_status=current supersedes=none superseded_by=none -->
