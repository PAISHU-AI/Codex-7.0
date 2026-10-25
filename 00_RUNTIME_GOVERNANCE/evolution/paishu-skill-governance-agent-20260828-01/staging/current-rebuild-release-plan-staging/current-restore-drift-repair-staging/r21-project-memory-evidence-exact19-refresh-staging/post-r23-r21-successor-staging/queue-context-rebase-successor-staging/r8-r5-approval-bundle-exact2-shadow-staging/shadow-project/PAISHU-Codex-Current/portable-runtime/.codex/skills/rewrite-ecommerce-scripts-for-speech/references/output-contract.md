# `spoken-script-batch` 输出契约

## 必需 payload

```json
{
  "source_hook_artifact_id": "hook-batch-001",
  "script_count": 1,
  "compliance_check": {
    "checked_at": "",
    "jurisdiction": "CN",
    "platform": "目标平台待当次确认",
    "reviewer": "",
    "account_type": "merchant-account",
    "content_type": "short-video",
    "product_category": "cosmetics",
    "commercial_attributes": ["organic-product-promotion"],
    "review_targets": ["fact-001", "spoken-script-001"],
    "rule_refs": [],
    "static_prescreen_only": true,
    "decision": "needs-current-review"
  },
  "fact_index": [
    {"fact_id": "fact-001", "source_ref": "source-001", "kind": "verified-number", "statement": "当前售价为 199 元"}
  ],
  "scripts": [
    {
      "script_id": "spoken-script-001",
      "source_script_id": "hook-script-001",
      "ordinal": 1,
      "hook_category": "pain",
      "core_term": "明确痛点词",
      "source_segments": {
        "hook": {"time_range": "0-5s", "text": "明确痛点词的人先停一下。"},
        "sell-point": {"time_range": "5-30s", "text": "资料写的是明确痛点词这款当前售价199元，先把明确痛点词对应的信息看清。"},
        "reason-cta": {"time_range": "30-60s", "text": "需要核对明确痛点词资料，再决定下一步。"}
      },
      "rewritten_segments": {
        "hook": {"time_range": "0-5s", "text": "明确痛点词的，先停一下。"},
        "sell-point": {"time_range": "5-30s", "text": "资料里写着明确痛点词这款现在价格是199元，先看清明确痛点词的信息。"},
        "reason-cta": {"time_range": "30-60s", "text": "先核对明确痛点词资料，再决定。"}
      },
      "protected_terms": [
        {
          "text": "明确痛点词",
          "before_count": 4,
          "after_count": 4,
          "before_positions": [
            {"segment": "hook", "sentence_index": 1, "second": 1},
            {"segment": "sell-point", "sentence_index": 1, "second": 8},
            {"segment": "sell-point", "sentence_index": 1, "second": 18},
            {"segment": "reason-cta", "sentence_index": 1, "second": 35}
          ],
          "after_positions": [
            {"segment": "hook", "sentence_index": 1, "second": 2},
            {"segment": "sell-point", "sentence_index": 1, "second": 9},
            {"segment": "sell-point", "sentence_index": 1, "second": 17},
            {"segment": "reason-cta", "sentence_index": 1, "second": 34}
          ]
        }
      ],
      "source_fact_mentions": [
        {"surface": "当前售价199元", "fact_id": "fact-001", "source_ref": "source-001", "kind": "product-fact"}
      ],
      "rewritten_fact_mentions": [
        {"surface": "价格是199元", "fact_id": "fact-001", "source_ref": "source-001", "kind": "product-fact"}
      ],
      "source_number_mentions": [
        {"surface": "199元", "fact_id": "fact-001", "source_ref": "source-001"}
      ],
      "rewritten_number_mentions": [
        {"surface": "199元", "fact_id": "fact-001", "source_ref": "source-001"}
      ],
      "modification_log": {
        "colloquial_changes": ["将书面连接词改为短句"],
        "number_changes": [],
        "scene_changes": []
      },
      "structure_unchanged": true,
      "new_experience_claims": [],
      "unsupported_scene_additions": [],
      "risk_review": {
        "input_flags": [],
        "output_flags": [],
        "risk_not_increased": true,
        "official_check_required": true,
        "platform_check_required": true,
        "note": "静态预筛不替代当次官方、平台、地区与品类规则复核"
      },
      "readiness": "needs-review"
    }
  ]
}
```

以上示例的 `decision=needs-current-review` 与单条 `readiness=needs-review` 必须
和顶层 `status=needs-review` 配对；若示例作为 `status=ready` 产物使用，则必须
先补齐当次复核字段并改为
`reviewed-with-sources`。

## 批量与上游规则

- `ready` 或含脚本的 `needs-review` 产物中，`script_count` 必须为 1–15，并等于 `scripts` 数量。
- 无法开始改写的 `needs-input` 产物允许 `script_count=0`、`scripts=[]`，并必须在顶层 `unknowns` 列出缺口。
- 组合调用的顶层 `source_refs` 必须包含 `artifact:hook-script-batch:<source_hook_artifact_id>`，且 validator 必须接收真实 `--upstream` 文件。
- 独立调用可引用用户提供的等价基线材料；`source_hook_artifact_id` 记录该输入批次的稳定 ID，但不得伪装成上游 artifact。
- 完全缺输入的 `needs-input` 允许 `source_hook_artifact_id=""` 与 `source_refs=[]`。
- `source_script_id` 与 `script_id` 在批次内必须分别唯一。
- `ordinal` 必须从 1 连续递增，保持第五阶段输入顺序。
- 只有验证为 `ready` 的第五阶段 artifact 可以自动进入本阶段。

## 结构与核心词规则

- source 与 rewritten segments 必须且只能包含 `hook`、`sell-point`、`reason-cta`。
- 对应段的 `time_range` 必须完全一致。
- `structure_unchanged` 必须为 `true`。
- `protected_terms` 必须包含 `core_term`。
- 每个 protected term 的真实前后计数必须等于标注计数。
- `before_count`、`after_count` 和位置数组长度必须相等。
- `before_positions` 与 `after_positions` 的段落和句序锚点必须逐项一致；
  `second` 是分别按改写前后语速估算的值，可以不同。
- positions 的段落/句序计数必须分别等于 source 与 rewritten 真实文本的
  逐句出现次数。
- 核心词必须继续满足不少于 4 次且在钩子段出现。

## 事实、数字与场景规则

- `fact_index` 只投影第四阶段已有事实。
- 组合调用的 `fact_index` 必须与第五阶段上游 `fact_index` 精确一致。
- 每条 `source_script_id`、顺序、`source_segments`、`core_term`、类别、原始事实 mention 与数字 mention 必须与真实上游脚本一致。
- source 与 rewritten fact mention 的 `fact_id/source_ref/kind` 集合必须相等。
- source 与 rewritten number mention 的 `fact_id/source_ref` 集合必须相等。
- source 与 rewritten number mention 的规范化数字值必须相等，并存在于绑定
  `fact_index.statement`；不得把 199 改成 999 后沿用原 fact ID。
- 每个阿拉伯数字必须被相应 number mention 的 `surface` 覆盖。
- `number_changes` 与 `scene_changes` 每项必须引用已有 `fact_id/source_ref`。
- `number_changes.before/after` 的规范化数字值必须完全一致；第六阶段不得新增
  或删除数字事实。
- 场景变化的 before/after 文本必须分别出现在 source/rewritten 台词中。
- `new_experience_claims` 与 `unsupported_scene_additions` 必须为空数组。

## 风险与合规规则

- `output_flags` 出现输入没有的新风险时，顶层必须为 `needs-review`。
- 组合调用的 `input_flags` 必须与对应上游脚本 `static_flags` 完全相等。
- `output_flags` 非空时顶层必须为 `needs-review`，不能把静态预筛当作合规背书。
- `risk_not_increased=false` 时，顶层必须为 `needs-review`。
- 两项当次复核标记必须为 `true`。
- `compliance_check.static_prescreen_only` 必须为 `true`。
- `compliance_check` 必须明确记录复核角色、账号类型、内容形态、商品品类、
  商业属性与具体 `review_targets`。
- 未完成当次官方复核时，`decision` 只能为 `needs-current-review`，顶层与单条
  `readiness` 都必须为 `needs-review`，且不得声称可发布。
- `decision=reviewed-with-sources` 时，日期、地区、平台、复核角色、账号、内容、
  品类、非空商业属性、非空复核对象和非空官方 `rule_refs` 必须齐全。
- `ready` 只允许搭配齐全的当次复核记录，且仍只表示口播精修契约通过，不代表
  发布批准。

## readiness

- `shooting-draft`：结构、事实与口语精修通过，且当次规则复核记录齐全，可进入
  拍摄准备；它仍不是发布批准。
- `needs-input`：缺少事实、数字、基线或其他必需材料。
- `needs-review`：存在新增风险、来源冲突或人工裁定项。
- 顶层 `status=ready` 时，每条脚本必须为 `shooting-draft`。
