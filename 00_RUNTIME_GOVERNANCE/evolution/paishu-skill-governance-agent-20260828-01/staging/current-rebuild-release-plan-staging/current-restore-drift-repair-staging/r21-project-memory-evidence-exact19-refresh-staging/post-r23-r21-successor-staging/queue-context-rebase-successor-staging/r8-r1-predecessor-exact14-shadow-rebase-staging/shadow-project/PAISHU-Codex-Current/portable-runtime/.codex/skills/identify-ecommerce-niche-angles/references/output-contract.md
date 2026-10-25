# `niche-entry-map` 输出契约

## Payload

`payload` 必须包含：

- `product_name`：产品名称或品类。
- `audience_scope`：用户提供的初始受众范围。
- `pain_concentration`：候选相关痛点的真实频次与集中表现数组。
- `emotion_evidence`：原话中可直接引用的情绪信号数组；没有明确信号时为空。
- `competitor_scenes`：竞品场景对象数组。
- `candidate_count`：候选数量，必须等于 `entries` 长度。
- `entries`：一至三个切入口候选；无输入状态可为空。

每个 `pain_concentration` 元素必须包含：

- `theme_id`：上游主题 ID 或独立调用的本地证据簇 ID。
- `frequency`：组合模式必须是从上游主题原样继承的正整数；独立模式在原始材料能按唯一提交单元可靠计数时使用正整数，只有定性材料且无法可靠计数时必须使用 JSON `null`，不得自动填 `1`。
- `observation`：不超出频次和场景证据的集中度说明。
- `source_refs`：频次与观察来源。

每个 `emotion_evidence` 元素必须包含：

- `theme_id`：对应主题或本地证据簇 ID。
- `quote`：保留明确情绪措辞的原话片段。
- `signal`：对原话中强烈措辞的简短说明，不得写分数。
- `source_ref`：原话来源。

每个 `competitor_scenes` 元素必须包含：

- `competitor_ref`：竞品或竞品组的用户提供引用。
- `scene`：材料明确说明的主打场景。
- `source_refs`：支持该描述的来源数组。

每个 `entries` 元素必须包含：

- `entry_id`：artifact 内唯一且稳定的候选 ID。
- `target_segment`：具体细分人群描述。
- `segment_dimensions`：二至四个材料支持的具体维度。
- `core_pain`：贴近原话的核心痛点。
- `evidence_theme_ids`：组合调用时引用上游主题 ID；独立调用时使用本阶段建立的本地证据簇 ID。
- `evidence_quotes`：证据对象数组。
- `competitor_reference`：竞品场景与覆盖差异对象。
- `differentiation`：本切口相对竞品场景更具体的原因。
- `source_refs`：候选使用的来源引用。
- `confidence`：`supported`、`mixed` 或 `insufficient`。

每条 `evidence_quotes` 必须包含：

- `quote`：原话或明确标记的原始痛点表述。
- `theme_id`：组合调用中的上游主题 ID；独立调用中使用本地证据簇 ID。
- `source_ref`：来源引用。

`competitor_reference` 必须包含：

- `scene`：用户材料中的竞品主打场景。
- `coverage_gap`：仅基于材料的未覆盖、弱覆盖或重叠判断。
- `source_refs`：竞品判断来源。

## Envelope 不变量

- `schema_version` 固定为 `commerce-content-pipeline/v1`。
- `artifact_type` 固定为 `niche-entry-map`。
- 独立调用时 `source_refs` 定位全部原始材料。
- 组合调用时 `source_refs` 必须包含第一阶段 `artifact_id` 或对该 artifact 的明确引用。
- envelope `source_refs` 必须覆盖候选与竞品场景全部来源。

## 候选不变量

- `candidate_count` 必须等于 `entries` 长度且不超过三。
- 每个 `entry_id` 必须唯一。
- `pain_concentration` 至少包含一个真实主题，组合调用中的 ID 必须存在于上游。
- 组合调用中，每个 `pain_concentration` 的 `frequency` 必须等于上游同主题正整数频次，`source_refs` 必须与上游同主题来源集合完全一致。
- 独立调用允许 `frequency: null` 表示频次未知；此时 envelope `unknowns` 或 `warnings` 必须披露无法可靠计数。已有可核验提交单元计数时仍可使用正整数。
- `emotion_evidence` 可为空；不得为了完整性虚构强烈措辞或情绪分值。
- 每个 `segment_dimensions` 必须包含二至四项。
- 每个候选必须包含至少一条证据。
- 每个候选必须引用至少一个证据 ID；组合调用时必须是真实上游 `theme_id`。
- 候选证据中的 `theme_id` 必须出现在该候选 `evidence_theme_ids`。
- 组合调用中，`emotion_evidence` 与候选 `evidence_quotes` 的 `quote`、`theme_id`、`source_ref` 组合必须在上游对应主题证据中精确存在；不得改写上游引语或替换来源。
- 候选 `source_refs` 必须覆盖其痛点证据和竞品判断来源。
- `ready` 或 `needs-review` 状态必须至少有一个候选。
- `needs-input` 状态不得输出断言式候选。

## 禁止内容

- 禁止虚构人口属性、竞品覆盖、市场份额或内部策略。
- 禁止把主题频次当成未经材料支持的情绪分值。
- 禁止使用“精准触达”“赋能”等空话代替差异说明。
- 禁止为了凑够三条拆分同一个人群和场景。
