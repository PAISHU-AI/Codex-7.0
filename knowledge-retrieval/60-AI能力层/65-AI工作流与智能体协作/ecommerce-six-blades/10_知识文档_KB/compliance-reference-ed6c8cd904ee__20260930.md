---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-65-ECOMMERCE-SIX-BLADES-COMPLIANCE-REFERENCE-ED6C8CD904EE"
knowledge_id: "KB-65-ECOMMERCE-SIX-BLADES-COMPLIANCE-REFERENCE-ED6C8CD904EE"
title: "发布前合规复核边界"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/02_SOP/ecommerce-six-blades/kb/LICENSE"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: null
review_due_at: "2026-09-17"
effective_until: null
tags: ["电商内容", "差评洞察", "细分切入口", "内容空位", "电商知识库", "短视频脚本", "JD-65", "internal", "待复核"]
supersedes: "10_知识文档_KB/compliance-reference-ed6c8cd904ee__20260917.md"
superseded_by: null
---

# 发布前合规复核边界

## Applicable scope

- 登记主题：《发布前合规复核边界》。本条用于现有访问范围内的资料整理与逐项复核；对象、地区、条件和例外以原文限定为准，未明确的范围不外推。
- 时间口径：来源日期尚未登记；文内可见的年份、数据期间和目标时间保留原有含义，不能用采集、转换或知识文件生成日期补填来源发表日。 `generated_at`、`updated_at` 仅表示知识文件的生成、修改时间。
- 若原文含预测、规划或目标，应按当时表述理解，不能直接改写为已实现结果；历史事实、观点和方法的现时适用性须按具体命题判断。
- 复核期限为 `2026-09-17`；到期表示待复核，不直接判为失效。`last_verified_at=null` 仍表示未登记整文来源与现时适用性的核验。
- 登记 SOURCE、历史原始文件及后补的一方资料按各自证据识别；有库内材料可定位，不自动证明不同载体为同版。原文及既有收据中更窄的停读、限用或待核边界继续适用。

## Core knowledge

# 发布前合规复核边界

Read When: 第五刀或第六刀生成、改写、验收拟公开发布的电商脚本时。
Owner: 内容负责人 + 发布责任人。
Update Trigger: 目标地区、平台、账号类型、商品品类或官方规则版本变化。
Validation: 发布当次打开适用的法律法规与目标平台官方规则入口，记录复核日期和适用条款。

## 能力边界

Skill 内置检查只能发现一部分明显风险，例如无来源数字、绝对化效果、虚构体验、未经证实的比较与敏感品类表达。
它不是法律意见，也不能替代目标平台审核。
任何静态风险词表都不得被描述为“最新禁词大全”或“100%合规保证”。

## 当前官方入口

以下入口在 2026-07-17 复核；执行发布任务时仍须重新打开确认：

- 国家市场监督管理总局《中华人民共和国广告法》：<https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_5474cf75173c45d6a0379730fb4e8d97.html>
- 国家市场监督管理总局《互联网广告管理办法》官方 PDF：<https://www.samr.gov.cn/cms_files/filemanager/1647978232/attach/20234/W020230320579023662253.pdf?fileName=W020230320579023662253.pdf>
- 国家市场监督管理总局《〈中华人民共和国广告法〉适用问题执法指南（一）》：<https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/ggjgs/art/2026/art_75bdff5f79d047d287f795c205c78d3b.html>
- 抖音电商官方学习平台：<https://school.jinritemai.com/doudian/web/home>
- 小红书电商学习中心：<https://school.xiaohongshu.com/>
- 小红书商家规则官方入口说明：<https://school.xiaohongshu.com/helper/detail/1291?jumpFrom=www>
- 小红书蒲公英帮助中心：<https://pgy.xiaohongshu.com/faq>

这些链接只是复核入口，不代表适用于所有地区、行业、账号或投放形态。
目标平台不在清单中时，必须找到该平台当次官方规则中心，不得用搜索摘要、旧截图或第三方“禁词表”替代。

## 发布前最小复核

1. 确认发布地区、平台、账号类型、内容形态、商品品类和是否属于广告或商业合作。
2. 检查每个产品事实、数字、引证、案例和比较是否有可展示的来源与有效期。
3. 检查是否涉及医疗、药品、保健食品、金融、教育、招商加盟等强监管领域；涉及则转 `needs-review` 并交给具备相应资格的人复核。
4. 打开当次有效的官方法律法规和平台规则，并记录地区、平台、账号类型、内容形态、商品品类、商业属性、复核对象、复核角色与规则来源。
5. 无法确认适用规则、适用边界或存在冲突时，不输出“可直接发布”，将 artifact 顶层 `status` 设为 `needs-review`。

## Artifact 记录

第五、六刀的风险复核字段至少保留：

```yaml
compliance_check:
  checked_at: ""
  jurisdiction: ""
  platform: ""
  reviewer: ""
  account_type: ""
  content_type: ""
  product_category: ""
  commercial_attributes: []
  review_targets: []
  rule_refs: []
  static_prescreen_only: true
  decision: needs-current-review | reviewed-with-sources
```

字段语义：

- `reviewer`：完成当次复核的角色或稳定标识；不要求写入个人敏感信息。
- `account_type`：发布账号类型及必要资质边界。
- `content_type`：短视频、直播、图文、信息流广告等实际内容形态。
- `product_category`：实际商品或服务品类；不得用“普通商品”掩盖强监管属性。
- `commercial_attributes`：如自然内容、付费投放、商业合作、挂车、联盟分佣、促销等；用非空字符串数组记录。
- `review_targets`：本次需核对的具体事实、数字、功效表述、比较结论、资质或脚本 ID；允许记录多个对象。

没有完成当次官方复核时，`decision` 只能是 `needs-current-review`，且顶层
`status` 必须为 `needs-review`；已知的地区、平台、账号、内容、品类、商业属性
和复核对象可以先记录，但不得据此宣称已完成复核。

只有 `checked_at`、`jurisdiction`、`platform`、`reviewer`、`account_type`、
`content_type`、`product_category`、非空 `commercial_attributes`、非空
`review_targets` 与非空官方 `rule_refs` 全部记录后，才可使用
`reviewed-with-sources`。该值只表示“当次复核记录齐全”，不是合规保证、法律意见
或平台发布批准；Skill 的静态预筛不得作为把顶层状态改为 `ready` 的唯一依据。

## Evidence and source mapping

- Legacy asset: `02_SOP/ecommerce-six-blades`
- Legacy KB: `kb/compliance-reference.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002`

## Conflicts, uncertainty, and missing information

- Mechanically preserved content; applicability and factual currency remain pending review.

## Usage boundary

- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.

## Review record

- Generated `2026-09-17`; `last_verified_at` remains null.

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:5a3b9ec53543e3e2f7c3bb4606eb7b573e8dd0b4ce56bc46e785a532d2a0a06c freshness_status=pending_review supersedes=10_知识文档_KB/compliance-reference-ed6c8cd904ee__20260917.md superseded_by=none -->
