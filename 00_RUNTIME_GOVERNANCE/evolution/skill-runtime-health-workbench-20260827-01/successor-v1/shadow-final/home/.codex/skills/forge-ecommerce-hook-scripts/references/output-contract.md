# `hook-script-batch` 输出契约

## 必需 payload

```json
{
  "source_kb_artifact_id": "commerce-kb-001",
  "requested_count": 1,
  "category_targets": {"audience": 1, "pain": 0, "category": 0},
  "compliance_check": {
    "checked_at": "",
    "jurisdiction": "CN",
    "platform": "目标平台待当次确认",
    "reviewer": "",
    "account_type": "merchant-account",
    "content_type": "short-video",
    "product_category": "cosmetics",
    "commercial_attributes": ["organic-product-promotion"],
    "review_targets": ["fact-001", "hook-script-001"],
    "rule_refs": [],
    "static_prescreen_only": true,
    "decision": "needs-current-review"
  },
  "fact_index": [
    {"fact_id": "fact-001", "source_ref": "source-001", "kind": "verified-number", "statement": "当前售价为 199 元"}
  ],
  "scripts": [
    {
      "script_id": "hook-script-001",
      "ordinal": 1,
      "hook_category": "audience",
      "core_term": "明确人群词",
      "segments": {
        "hook": {"time_range": "0-5s", "text": "明确人群词，先停一下。"},
        "sell-point": {"time_range": "5-30s", "text": "明确人群词资料显示当前售价为199元；明确人群词先看清产品信息。"},
        "reason-cta": {"time_range": "30-60s", "text": "明确人群词确认来源后再决定。"}
      },
      "core_term_occurrences": [
        {"segment": "hook", "sentence_index": 1, "second": 1},
        {"segment": "sell-point", "sentence_index": 1, "second": 8},
        {"segment": "sell-point", "sentence_index": 2, "second": 18},
        {"segment": "reason-cta", "sentence_index": 1, "second": 35}
      ],
      "fact_mentions": [
        {"surface": "当前售价为199元", "fact_id": "fact-001", "source_ref": "source-001", "kind": "product-fact"}
      ],
      "number_mentions": [
        {"surface": "199元", "fact_id": "fact-001", "source_ref": "source-001"}
      ],
      "risk_review": {
        "static_flags": [],
        "official_check_required": true,
        "platform_check_required": true,
        "note": "静态预筛不替代当次官方、平台、地区与品类规则复核"
      },
      "readiness": "review-required"
    }
  ]
}
```

以上示例的 `decision=needs-current-review` 必须与顶层
`status=needs-review` 配对；不能放进 `status=ready` 的 envelope。

## 数量规则

- `requested_count` 必须为 1–15。
- 默认 `category_targets` 为 `5/5/5`。
- 参数化时三个目标必须是 0–5 的整数，且总和等于 `requested_count`。
- `scripts[].hook_category` 的实际三类计数必须逐项等于 `category_targets`。
- `status=ready` 时 `scripts` 数量必须等于 `requested_count`。
- `needs-input` 在无法开始生成时允许 `scripts=[]`；不得用空数组冒充 `ready`。
- `ordinal` 必须从 1 连续递增；`script_id` 必须唯一。

## 事实规则

- 闭环调用的顶层 `source_refs` 必须包含 `artifact:commerce-master-kb:<source_kb_artifact_id>`，并把第四阶段 JSON 作为 `--upstream` 传给验证器。
- 上游必须满足同一 schema、`artifact_type=commerce-master-kb`、`artifact_id` 一致且 `status=ready`。
- 声明了 `artifact:commerce-master-kb:<id>` 却没有传 `--upstream` 时必须拒绝；独立调用可以不声明该 artifact 引用，但仍须自行提供可追溯的事实来源。
- 完全缺少知识库时，`needs-input` 允许 `source_refs=[]`、`source_kb_artifact_id=""`、`fact_index=[]`、`scripts=[]`，并必须在顶层 `unknowns` 列出知识库缺口；四个字段不得混入伪造占位事实或脚本。
- `fact_index` 只投影第四阶段已有事实，不得创建新事实。
- 闭环模式下每个 `fact_index` 的 `fact_id`、`source_ref`、`statement` 必须与上游 `facts` 完全一致；普通 `kind` 也必须沿用上游事实。
- 只有 `fact_id/source_ref` 同时存在于上游 `verified_numbers` 的事实，才可在 `fact_index` 标为 `kind=verified-number`。
- 每个 `fact_mentions` 和 `number_mentions` 必须解析到同一 `fact_id/source_ref`。
- 每个阿拉伯数字台词必须被一个 `number_mentions.surface` 覆盖。
- 每个 number mention 的规范化数字值必须存在于其绑定
  `fact_index.statement`；台词和 mention 同步篡改数字仍必须拒绝。
- `status=ready` 时 `fact_index` 至少含一个 `kind=verified-number`。
- `status=ready` 时每条脚本至少使用一个已验证数字。
- 缺数字时设 `status=needs-input`，可保留 `【待补充具体数字】`，不得替换成猜测值。

## 结构与核心词规则

- `segments` 只能包含并必须包含 `hook`、`sell-point`、`reason-cta`。
- `core_term` 在三段台词中的真实出现次数必须与 occurrence 数组一致且不少于 4。
- 每一段中的真实出现次数必须与该段 occurrence 标注数量一致，不得把句位标到错误段落。
- occurrence 的段落与句序必须和真实文本逐句计数一致。
- 至少一个 occurrence 位于 `hook`，且估计 `second<=3`。
- `second` 是按当前语速生成的估算值；occurrence 仍须提供合法段名、正整数
  句序和非负估计秒位。
- 闭环模式下，`hook_category=audience/pain/category` 的 `core_term` 必须分别存在于上游 `audience_terms/pain_terms/category_terms`，不得跨桶或自造词。

## 验证命令

闭环调用：

```bash
python3 -B scripts/validate_artifact.py hook-script-batch.json \
  --upstream commerce-master-kb.json
```

独立调用只有在产物不声明 `artifact:commerce-master-kb:<id>` 时才可省略
`--upstream`。这只表示完成当前产物的局部契约校验，不表示验证了第四阶段闭环。

## 风险与拍摄规则

- `static_flags` 只是风险提示。
- `compliance_check` 必须完整包含 `checked_at`、`jurisdiction`、`platform`、
  `reviewer`、`account_type`、`content_type`、`product_category`、
  `commercial_attributes`、`review_targets`、`rule_refs`、
  `static_prescreen_only` 和 `decision`。
- `static_prescreen_only` 必须为 `true`。
- 未完成发布当次官方复核时，`decision` 只能是 `needs-current-review`，
  `checked_at`、`reviewer` 与 `rule_refs` 必须为空；已知适用维度可以先记录，
  `review_targets` 必须明确，顶层必须为 `needs-review`。
- `decision=reviewed-with-sources` 时，日期、地区、平台、复核角色、账号、内容、
  品类、非空商业属性、非空复核对象和非空官方 `rule_refs` 必须齐全。
- `static_flags` 非空时顶层必须为 `needs-review`。
- `official_check_required` 与 `platform_check_required` 必须为 `true`。
- `note` 必须明确要求当次规则复核。
- `readiness` 只能是 `review-required` 或 `needs-input`。
- 禁止 `ready-to-shoot`、可直接拍摄或等价承诺。
- `status=ready` 只能搭配齐全的 `reviewed-with-sources` 记录和空
  `static_flags`，且仍只表示本阶段契约通过，不表示已获平台或官方批准。
