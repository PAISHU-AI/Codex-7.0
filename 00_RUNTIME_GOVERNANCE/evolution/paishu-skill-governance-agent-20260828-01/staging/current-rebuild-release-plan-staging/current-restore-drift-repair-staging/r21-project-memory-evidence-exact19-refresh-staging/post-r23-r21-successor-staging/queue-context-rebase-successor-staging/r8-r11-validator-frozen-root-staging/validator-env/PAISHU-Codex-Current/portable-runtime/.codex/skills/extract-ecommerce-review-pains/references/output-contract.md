# `review-pain-map` 输出契约

## Envelope

输出一个 JSON 对象，并包含流水线公共 envelope。

```json
{
  "schema_version": "commerce-content-pipeline/v1",
  "artifact_type": "review-pain-map",
  "artifact_id": "review-pain-map-001",
  "source_refs": ["来源引用"],
  "assumptions": [],
  "unknowns": [],
  "warnings": [],
  "status": "ready",
  "payload": {}
}
```

## Payload

`payload` 必须包含：

- `input_record_count`：原始可识别记录数量，非负整数。
- `unique_review_unit_count`：去重后的用户提交单元数量，非负整数。
- `theme_count`：实际主题数量，必须等于 `themes` 长度。
- `themes`：按 `frequency` 降序排列的主题数组，最多十项。

每个主题必须包含：

- `theme_id`：artifact 内唯一的稳定字符串。
- `pain`：贴近原话的具体痛点概括。
- `frequency`：覆盖的唯一 `review_unit_id` 数量。
- `evidence_quotes`：证据对象数组，至少一项。
- `source_refs`：主题使用的来源引用数组。
- `content_direction`：唯一且可执行的内容方向。
- `keywords`：三至六个评论原词或直接近义词。

每条 `evidence_quotes` 必须包含：

- `quote`：非空原话片段。
- `review_unit_id`：去标识化的单次提交 ID。
- `source_ref`：指向 envelope `source_refs` 的引用。

## 不变量

- 同一主题内 `review_unit_id` 不得重复。
- `frequency` 必须等于该主题中唯一 `review_unit_id` 的数量。
- 不同主题可引用同一提交的不同问题，但不得把同一问题拆成多个主题凑数。
- 主题级 `source_refs` 必须等于或覆盖证据引用的来源。
- envelope `source_refs` 必须覆盖所有主题级来源。
- `themes` 必须按 `frequency` 非递增排列。
- `theme_count` 必须等于 `themes` 长度。
- `unique_review_unit_count` 不得小于任何单一主题的 `frequency`。
- `input_record_count` 不得小于 `unique_review_unit_count`。

## 空结果

当没有输入时：

- 使用 `status: needs-input`；
- 把三个计数设为零；
- 把 `themes` 设为空数组；
- 在 `unknowns` 说明需要原始差评；
- `source_refs` 可使用用户提供但不可读的材料引用；完全没有材料时允许为空数组。

## 禁止内容

- 禁止虚构评论、体验、频次或用户身份。
- 禁止把模型生成示例放入 `evidence_quotes`。
- 禁止使用未提供的市场数据解释频次。
- 禁止输出情绪评分或推断画像。
