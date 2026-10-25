# 业态战略工作台官方来源刷新

## 核验范围

- 核验日期：`2026-09-22`
- 知识库负责人：`PAISHU`
- 目标资产：`50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench`
- 目标知识：工作台方法、案例字段与证据等级、大健康专门边界，共 3 份 Markdown。
- 动作边界：形成可审查证据，不自动批准 active、医疗判断、法律判断或向量发布。

## 实际读取证据

| 来源 | 读取状态 | 明示日期 | 可支持范围 | 不能支持范围 |
| --- | --- | --- | --- | --- |
| 国家统计局“零售业态划分咨询公开” | full_read | 提交 2024-06-13；答复 2024-06-19 | 零售统计中存在专业店、品牌专卖店、购物中心、超市等 18 个选项，并按首选业态汇总 | 具体企业经营效果、盈利能力、最佳业态或因果关系 |
| 全国标准信息公共服务平台 GB/T 18106-2021 记录 | full_read | 标准记录日期按平台条目 | 核对标准名称、编号和分类依据 | 企业经营绩效或个案合规结论 |
| SEC EDGAR API 官方说明 | full_read | 页面日期 2024-06-06 | EDGAR 提供企业 filings 历史和 10-K、10-Q、20-F 等 XBRL 数据入口 | API 页面本身不能证明某企业业态、效果或因果 |
| 本地 `source-registry.json` | full_read | `observed_at: 2026-08-05` | 明确 E1/E2 来源登记、允许用途、禁止推断和企业披露清单 | 不能把 12 份来源的不同发布日期自动压缩为一个事实日期 |

## 主张判定

| 主张 | 判定 | 使用策略 |
| --- | --- | --- |
| 官方分类、登记或标准适合用于确认名称、分类和登记状态，不足以证明经营效果 | supported | qualified |
| 企业正式披露可用于特定公司、业务线、地区和期间的经营形态画像，但不是独立效果证明 | supported | qualified |
| 多源资料只有在对象、期间、地区和口径可比时才能用于条件比较 | supported，属于审慎方法规则 | qualified |
| 缺少获授权内部原始指标时，不应输出内部盈利判断或“最佳业态”结论 | supported，属于 PAISHU 风险控制规则 | qualified |
| 大健康资料不得处理可识别个人健康信息，也不得从公司披露推断治疗效果或个体适用性 | supported，属于保守安全边界 | qualified_professional_review_required |

## 来源日期判断

三份知识均引用同一份 `source-registry.json`，该来源明确写有：

```yaml
observed_at: 2026-08-05
```

因此 `2026-08-05` 可以作为“这套工作台证据登记快照”的候选来源日期，但目前仍不能自动写入正式知识：

- 现有文档 `source_ref` 指向 `public-cases.json`，不是 `source-registry.json`；
- 12 个登记来源包含多个不同的文件日期；
- 必须由知识 Owner 明确确认“工作台方法的主来源是 source-registry 快照，而不是某一份企业报告”。

在完成该主来源确认前，三份文档继续 `review/pending_review`，不得用最新文件日期、生成日期或最大日期替代。

## 建议的最小激活字段

若 Owner 确认 `source-registry.json` 为主来源，可采用：

```yaml
source_date: 2026-08-05
verification_scope: internal_evidence_governance_method
use_policy: qualified
known_gaps_preserved: true
```

“大健康专门边界”还应追加：

```yaml
high_stakes_use: hold_for_medical_privacy_compliance_review
```

以上字段只允许内部方法使用，不批准具体公司结论、医疗建议、法律意见、盈利保证或自动业态推荐。

<!-- PAISHU_META updated_at=2026-09-22 last_verified_at=2026-09-22 authority_scope=project source_hash=derived freshness_status=current supersedes=none superseded_by=none -->
