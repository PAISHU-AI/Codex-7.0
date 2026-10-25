# `content-whitespace-map` 输出契约

## Payload

`payload` 必须包含：

- `competitor_content_scope`：本次竞品材料的范围说明。
- `competitor_scene_matrix`：可追溯的内容方向覆盖矩阵。
- `candidate_validations`：候选逐项验证结果。
- `priority_count`：优先方向数量，等于 `priority_directions` 长度。
- `priority_directions`：零至三个可支持方向。

## 竞品场景矩阵

每个 `competitor_scene_matrix` 元素必须包含：

- `direction_id`：artifact 内唯一且稳定的方向 ID。
- `direction`：材料中的具体内容方向。
- `coverage_level`：`saturated`、`concentrated`、`limited`、`absent` 或 `unknown`。
- `competitor_refs`：材料中涉及的竞品或竞品组引用。
- `coverage_evidence`：覆盖证据对象数组。
- `source_refs`：该方向使用的来源数组。

每条 `coverage_evidence` 必须包含：

- `observation`：材料中可核对的覆盖观察。
- `source_ref`：观察来源。

## 候选验证

每个 `candidate_validations` 元素必须包含：

- `entry_id`：组合调用中保持第二阶段 ID；独立调用中使用本地候选 ID。
- `target_segment`：组合调用中必须与上游完全一致。
- `core_pain`：组合调用中必须与上游完全一致。
- `matrix_direction_ids`：本候选关联的矩阵方向 ID 数组。
- `coverage_level`：本候选的覆盖判断。
- `coverage_evidence`：覆盖证据对象数组。
- `pseudo_gap_checks`：伪空白检查数组。
- `demand_evidence_level`：`direct-evidence`、`indirect-signal` 或 `insufficient-evidence`。
- `demand_evidence`：需求证据对象数组。
- `verdict`：`validated`、`rejected` 或 `needs-review`。
- `rationale`：结论与排除理由。
- `source_refs`：候选验证使用的来源数组。

每个 `pseudo_gap_checks` 元素必须包含：

- `check`：`sample-coverage`、`audience-width`、`compliance`、`cost` 或其他明确检查名。
- `result`：`cleared`、`risk` 或 `unknown`。
- `evidence`：检查依据；未知时说明缺什么。
- `source_refs`：依据来源数组；没有来源时可为空，但必须进入 `unknowns`。

每条需求或覆盖证据对象必须包含 `observation` 和 `source_ref`。

## 优先方向

每个 `priority_directions` 元素必须包含：

- `rank`：从 1 开始连续排序的整数。
- `entry_id`：指向 `candidate_validations` 中通过的候选。
- `direction`：具体可执行方向。
- `demand_evidence_level`：与候选验证一致。
- `why_competitors_miss`：材料支持的覆盖原因或限制说明。
- `why_users_need`：需求证据支持的具体理由。
- `source_refs`：覆盖与需求来源。

## 组合调用不变量

- `source_refs` 必须包含 `artifact:niche-entry-map:<artifact_id>`。
- 只接受 `status: ready` 的第二阶段上游。
- `candidate_validations` 的 `entry_id` 集合必须与上游 `entries` 完全相等。
- 每个上游 `entry_id` 必须出现且只出现一次。
- `target_segment` 和 `core_pain` 必须与上游对应候选完全一致。
- 不得新增上游不存在的候选来替代验证。

## 通用不变量

- envelope 顶层字段必须与公共契约精确一致。
- `direction_id` 和 `entry_id` 在各自数组中必须唯一。
- 所有嵌套 `source_ref` 必须由其父级及 envelope `source_refs` 覆盖。
- 每个候选至少执行一项伪空白检查。
- `priority_count` 必须等于 `priority_directions` 长度且不超过三。
- 优先方向只能引用 `verdict: validated` 候选。
- 优先方向不得使用 `insufficient-evidence`。
- 优先方向的证据等级必须与候选验证一致。
- `ready` 或 `needs-review` 至少包含一个场景矩阵项和一个候选验证。
- `needs-input` 不得输出断言式矩阵、验证或优先方向。

## 禁止内容

- 禁止把“竞品没做”直接等同机会。
- 禁止虚构竞品数量、覆盖比例、市场份额或用户需求。
- 禁止把常识性推断标成直接需求证据。
- 禁止为凑够三个方向降低需求证据门槛。
