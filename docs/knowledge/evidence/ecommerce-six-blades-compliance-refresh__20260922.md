# 电商六把刀“发布前合规复核边界”官方来源刷新

## 核验范围

- 核验日期：`2026-09-22`
- 知识库负责人：`PAISHU`
- 目标知识：`KB-65-ECOMMERCE-SIX-BLADES-COMPLIANCE-REFERENCE-ED6C8CD904EE`
- 当前动作边界：证据刷新，不自动批准 active，不构成法律意见或平台发布批准。

## 实际读取的官方来源

| 来源 | 发布/施行信息 | 读取状态 | 与目标知识的关系 |
| --- | --- | --- | --- |
| 市场监管总局《互联网广告管理办法》 | 2023-03-20 发布；2023-05-01 施行 | full_read | 支持互联网广告适用范围、广告主真实性责任、未成年人媒介限制、一键关闭等法定边界。 |
| 《〈中华人民共和国广告法〉适用问题执法指南（一）》 | 2025-12-29 发布；文件成文日期 2025-06-19 | full_read | 支持商业广告认定需结合营销性、媒介性、受众不特定性、非强制性及具体情形判断。 |
| 《〈中华人民共和国广告法〉适用问题执法指南（二）》 | 2025-12-29 发布；文件成文日期 2025-07-08 | full_read | 支持互联网广告违法行为管辖需要结合广告主、经营者、发布者和实际场景判断。 |
| 《互联网广告可识别性执法指南》 | 2024-08-23 发布 | full_read | 支持广告可识别性、直播营销、购物链接、体验分享等场景需要按具体商业属性识别。 |
| 《广告引证内容执法指南》 | 2026-06-12 发布；文件成文日期 2026-06-03 | full_read | 支持广告中的数据、统计资料、调查结果、文摘和引语必须真实、准确、可验证并标明出处。 |

## 主张判定

| 目标知识主张 | 判定 | 使用策略 |
| --- | --- | --- |
| 静态 Skill 检查不能替代目标地区、品类、平台和发布场景的当次复核 | supported | qualified_professional_review_required |
| 无来源数字、虚构体验、未经证实比较和高风险品类表达需要在发布前核查 | supported | qualified_professional_review_required |
| 当次复核应记录地区、平台、账号类型、内容形态、商品品类、商业属性、复核对象和官方来源 | supported，属于 PAISHU 内部控制设计 | qualified |
| “100% 合规保证”可以作为发布结论 | refuted | exclude；目标正文将其作为禁止承诺示例是合理的。 |
| 当前列出的平台学习中心始终适用于所有账号、行业和内容形态 | refuted | exclude；必须在使用时重新打开平台官方规则中心。 |

## 当前结论

目标知识适合作为内部发布前检查边界，但属于高风险合规知识。只有 CCO Owner 完成逐项审查后，才可考虑使用以下限定状态：

```yaml
verification_scope: current_regulatory_checklist_only
use_policy: qualified_professional_review_required
platform_rules_recheck: required_at_point_of_use
rights_term_scope: compliance_checklist_topics
```

正文中的 `100%` 是禁止保证的例子，不是成功率或量化效果事实。若后续激活，诊断规则必须显式记录这一语义，不能简单删除该警示，也不能把它当作已验证的百分比主张。

## 未闭合事项

- CCO Owner 审查线程未在本轮时限内返回结论，当前状态保持 `review/pending_review`。
- 抖音、小红书等平台规则必须在每次实际发布前重新打开核验；本报告没有为任何具体账号、商品或发布物给出合规批准。
- 高风险品类仍须具备相应资格的专业人员复核。

<!-- PAISHU_META updated_at=2026-09-22 last_verified_at=2026-09-22 authority_scope=project source_hash=derived freshness_status=current supersedes=none superseded_by=none -->
