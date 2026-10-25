---
name: identify-ecommerce-niche-angles
description: Identify up to three traceable ecommerce niche entry candidates from a product brief, audience scope, competitor scenes, and either raw pain evidence or a validated review-pain-map artifact. Use for narrow segment-and-scenario positioning as a standalone analysis or the second stage of the commerce content pipeline; do not use for review deduplication, broad market sizing, invented customer personas, content whitespace ranking, knowledge-base compilation, or script writing.
---

# 锐角切入官：识别电商细分切口

## 目标

把产品、人群、痛点证据和竞品场景收敛成最多三个 `niche-entry-map` 候选。
让每个候选同时包含具体人群维度、可追溯痛点和明确竞品差异。
作为“电商六把刀”的第二阶段运行，或单独完成细分定位分析。

## 强制读取

开始前读取 `references/pipeline-contract.md`。
输出前读取 `references/output-contract.md`。
需要交给第三阶段时运行 `scripts/validate_artifact.py`。

## 选择调用方式

根据输入选择且只选择一种模式：

- 独立调用时处理产品资料、受众范围、原始痛点材料和竞品场景。
- 闭环调用时接收第一阶段的 `review-pain-map`。
- 组合模式不得只读取展示摘要；必须接收标准上游 artifact。

## 检查最小输入

确认产品名称或品类存在。
确认用户提供了受众范围，即使范围仍较宽。
确认至少存在一项真实痛点证据。
确认至少存在一项用户提供的竞品主打场景或覆盖描述。
缺少任一项时停止候选生成。
生成结构合法的 `needs-input` artifact，并在 `unknowns` 列出缺项。
不要用行业常识代替缺失的竞品或受众材料。

## 验证组合上游

确认 `schema_version` 等于 `commerce-content-pipeline/v1`。
确认 `artifact_type` 等于 `review-pain-map`。
确认上游 `status` 为 `ready`。
拒绝 `needs-input` 或 `needs-review` 上游自动续跑。
读取上游 `artifact_id`，并写入当前 `source_refs`。
检查上游 `theme_id` 唯一。
检查引用主题的 `frequency`、`evidence_quotes` 和 `source_refs` 存在。
组合模式必须逐项原样继承上游主题的正整数 `frequency` 与完整 `source_refs`。
组合模式中的证据 `quote`、`theme_id`、`source_ref` 三元关系必须能在上游主题原始证据中精确命中，不得改写引语或替换来源。
运行 validator 时通过 `--upstream` 传入上游 JSON。

## 标注痛点证据

从上游主题或原始材料中选择与候选直接相关的痛点。
保留 `evidence_theme_ids`，组合模式不得为空。
保留最具场景信息的 `evidence_quotes`。
为每条证据同时保存 `theme_id` 和 `source_ref`。
不要把概括句标成用户原话。
不要把主题频次自动解释为情绪强度。
不要因为主题排位靠前就默认它适合某个人群。

## 记录集中度与情绪证据

用 `pain_concentration` 记录候选相关主题的真实频次和集中表现。
只把上游 `frequency` 或原始材料可计算的提交数写入频次。
独立调用若只有定性材料、无法可靠计算提交数，把 `frequency` 写为 JSON `null`，并在 `unknowns` 或 `warnings` 说明频次未知；这不妨碍有真实定性证据的 artifact 使用 `ready`。
不得为了满足正整数格式把一条引语自动写成频次 `1`。
用 `emotion_evidence` 保存原话中明确出现的强烈措辞及其信号说明。
不要生成情绪分数。
没有明确情绪措辞时保留空数组，并在 `warnings` 说明未发现可引用信号。

## 构造具体细分人群

只使用材料能够支持的人群维度。
让 `segment_dimensions` 至少包含两个具体维度。
优先组合使用场景、触发条件、行为限制、任务目标或已提供身份特征。
禁止只写“年轻人”“女性”“上班族”等单一宽泛标签。
禁止根据痛点推断材料未提供的年龄、收入、家庭结构或职业。
当身份未知时用场景和触发条件构造可行动细分，不补身份。

## 对照竞品场景

逐项对照用户提供的 `competitor_scenes`。
指出竞品当前明确主打什么。
只在材料支持时判断未覆盖、弱覆盖或重叠。
把材料未说明的覆盖状况标入 `unknowns`。
不要推断竞品内部策略、市场份额或经营数据。
不要用“竞品没做”直接证明机会成立。

## 形成切入口候选

交叉痛点集中度、场景具体性和竞品覆盖差异。
生成一至三个有证据的候选。
让候选之间在人群或使用场景至少有一个明显区隔。
为每个候选生成稳定的 `entry_id`。
用贴近原话的方式填写 `core_pain`。
用 `competitor_reference.scene` 点名对照场景。
用 `competitor_reference.coverage_gap` 写明材料支持的差异。
用 `differentiation` 说明本切口为何更窄、更可执行。
不得为了凑够三个候选降低证据门槛。

## 标记证据强度

使用 `confidence: supported` 表示痛点、细分维度和竞品对照均有直接材料。
使用 `confidence: mixed` 表示结论含已披露的有限推断。
使用 `confidence: insufficient` 表示只能保留为待验证候选。
不要把 `insufficient` 候选当成最终明确定位。
把每个有限推断同时写入 envelope `assumptions` 或 `unknowns`。

## 组装 artifact

固定使用 `schema_version: commerce-content-pipeline/v1`。
固定使用 `artifact_type: niche-entry-map`。
生成当前交付范围内唯一且稳定的 `artifact_id`。
只填写公共 envelope 规定的字段。
填写 `source_refs`、`assumptions`、`unknowns`、`warnings`、`status` 和 `payload`。
按 output contract 填写产品、受众、痛点集中度、情绪证据、竞品场景、候选数量和候选数组。
确保 `candidate_count` 等于 `entries` 实际长度。
只在输入完整且至少一个候选可支持时使用 `ready`。
存在需要裁定的证据冲突时使用 `needs-review`。
缺少输入时使用 `needs-input`。

## 组合模式交接

把本 artifact 交给第三阶段 `map-ecommerce-content-whitespace`。
不要把三条展示文本替代 artifact。
保持 `entry_id` 稳定，第三阶段会逐一验证并评估这些候选。
传递原始竞品内容材料或其可靠 `source_ref`。
不要要求第三阶段重新发明新的细分切口来绕过本阶段。

## 验证

独立模式运行：

```bash
python3 scripts/validate_artifact.py /path/to/niche-entry-map.json
```

组合模式运行：

```bash
python3 scripts/validate_artifact.py /path/to/niche-entry-map.json \
  --upstream /path/to/review-pain-map.json
```

验证失败时修复 artifact，不要修改 validator 迁就错误产物。

## 输出给用户

先用一句话说明最有证据的细分判断。
随后展示每个候选的目标人群、核心痛点和竞品差异。
明确区分直接证据和有限推断。
同时提供或落盘标准 JSON artifact。
不要展示隐藏推理过程；只输出压缩后的筛选依据和排除理由。

## 最终自检

确认每个候选包含至少两个可支持的人群维度。
确认每个核心痛点都能回到原始材料或上游主题。
确认组合模式的每个 `evidence_theme_ids` 都存在于上游。
确认组合模式的主题频次、主题来源、引语和引语来源均与上游精确一致。
确认独立定性材料无法计算频次时使用 `null` 并披露未知，而不是造数。
确认竞品差异只使用用户提供的场景材料。
确认候选互不重复且没有为了凑数拆分。
确认没有虚构画像、市场数据、竞品动作或用户体验。
确认 artifact 通过 validator 后再交给第三阶段。
