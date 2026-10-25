---
name: map-ecommerce-content-whitespace
description: Map traceable ecommerce competitor content saturation and whitespace, test pseudo-gaps and demand evidence, and validate or reject every upstream niche-entry-map candidate when used in the pipeline. Use for standalone competitor-content opportunity mapping or the third stage of the commerce content pipeline; do not use for generic competitor summaries, market-share estimation, inventing new audience segments in composed execution, knowledge-base compilation, or script writing.
---

# 空位测绘官：测绘电商内容空位

## 目标

把用户提供的竞品内容材料转成可追溯的 `content-whitespace-map`。
区分饱和方向、低覆盖方向、伪空白和有需求证据的真实机会。
在闭环调用中验证或否决第二阶段的全部候选，不要绕开上游重新分析。

## 强制读取

开始前读取 `references/pipeline-contract.md`。
输出前读取 `references/output-contract.md`。
需要交给第四阶段时运行 `scripts/validate_artifact.py`。

## 选择调用方式

根据输入选择且只选择一种调用方式：

- 独立调用时直接接收竞品内容分析原文和其中的需求线索。
- 闭环调用时同时接收竞品内容分析原文与 `niche-entry-map`。
- 闭环调用不得只拿展示版切入口文本。
- 闭环调用不得丢弃第二阶段候选后另起一套候选。

## 检查最小输入

确认竞品内容分析原文可定位到具体来源。
确认材料描述了至少一个竞品内容方向、场景或栏目。
确认覆盖判断能够回到原始材料，而不是只剩结论。
材料为空或无法定位时返回 `needs-input`。
把所有可一次补交的缺项写入 `unknowns`。
不要在没有材料时用行业常识生成竞品矩阵。

## 验证组合上游

确认上游 `schema_version` 等于 `commerce-content-pipeline/v1`。
确认上游 `artifact_type` 等于 `niche-entry-map`。
确认上游 `status` 等于 `ready`。
读取上游 `artifact_id` 并按公共格式写入当前 `source_refs`。
读取上游所有 `entries`，不要只取第一名。
确认每个 `entry_id` 唯一。
确认每个候选包含 `target_segment`、`core_pain` 和来源。
运行 validator 时通过 `--upstream` 传入上游 JSON。

## 构建竞品场景矩阵

从材料中提取实际出现的内容方向。
为每个方向生成稳定 `direction_id`。
记录覆盖该方向的竞品引用。
把覆盖程度分为 `saturated`、`concentrated`、`limited`、`absent` 或 `unknown`。
只在材料覆盖范围足够时使用 `absent`。
材料未提及不等于行业不存在；样本不足时使用 `unknown`。
为每个覆盖判断保留观察描述和 `source_ref`。
不要虚构内容占比、账号数量或市场份额。

## 标出空白候选

从 `limited`、`absent` 或有明确回避证据的方向开始检查。
不要把“竞品没做”直接写成机会。
先判断是否可能是样本不完整造成的表面空白。
再判断是否可能因受众过窄、成本、合规或执行难度被共同回避。
只记录材料能够支持的风险。
把无法裁定的风险写入 `unknowns`，不要替用户作事实判断。

## 验证第二阶段候选

闭环调用时为上游每个 `entry_id` 生成且只生成一条 `candidate_validations`。
保持上游 `target_segment` 和 `core_pain` 原文不变。
用 `matrix_direction_ids` 关联竞品场景矩阵。
检查候选对应场景是饱和、低覆盖、缺失还是未知。
逐项执行伪空白排查。
根据需求证据给出 `validated`、`rejected` 或 `needs-review`。
不要新增上游不存在的 `entry_id`。
不要遗漏证据较弱的上游候选；应明确否决或标记复核。

## 独立调用的候选处理

根据原始竞品材料建立本地候选 ID。
让本地候选同样通过覆盖、伪空白和需求证据三道检查。
只使用材料明确支持的人群与痛点描述。
没有人群证据时用内容方向描述，不要补造画像。
不要把独立调用伪装成已验证第二阶段 artifact。

## 分级需求证据

使用 `direct-evidence` 表示材料含明确用户请求、反馈或可定位行为证据。
使用 `indirect-signal` 表示存在相关线索但样本或因果仍有限。
使用 `insufficient-evidence` 表示目前无法支持需求真实性。
为每条需求证据保存 `observation` 和 `source_ref`。
不要用常识性推断冒充直接证据。
把有限推断写入 `assumptions`。

## 选择优先方向

只从 `verdict: validated` 的候选中选择。
排除 `insufficient-evidence` 候选。
最多输出三个优先方向。
按需求证据、差异清晰度和可执行性排序。
解释竞品为何未重点覆盖，以及用户为何可能需要。
证据只支持一至两个方向时输出实际数量。
没有方向通过时把 `priority_count` 设为零，不要凑数。

## 组装 artifact

固定使用 `schema_version: commerce-content-pipeline/v1`。
固定使用 `artifact_type: content-whitespace-map`。
生成当前交付范围内唯一且稳定的 `artifact_id`。
只填写公共 envelope 规定的顶层字段。
填写 `source_refs`、`assumptions`、`unknowns`、`warnings`、`status` 和 `payload`。
按 output contract 填写材料范围、场景矩阵、候选验证和优先方向。
只在完成全部必要检查时使用 `ready`。
缺少材料时使用 `needs-input`。
存在必须由用户裁定的伪空白或证据冲突时使用 `needs-review`。

## 组合模式交接

把本 artifact 连同第一、二阶段 artifact 交给第四阶段 Skill `compile-ecommerce-knowledge-base`；该 Skill 的输出是 `commerce-master-kb`。
不要只交 Top3 展示文本。
保持 `entry_id`、`direction_id` 和原始 `source_ref` 稳定。
让第四阶段能够区分已验证、已否决和待复核候选。
不要把已否决候选写成已确认客户需求。

## 验证

独立调用运行：

```bash
python3 scripts/validate_artifact.py /path/to/content-whitespace-map.json
```

闭环调用运行：

```bash
python3 scripts/validate_artifact.py /path/to/content-whitespace-map.json \
  --upstream /path/to/niche-entry-map.json
```

验证失败时修复 artifact，不要修改 validator 迁就错误产物。

## 输出给用户

先展示竞品场景矩阵的饱和与低覆盖结论。
再展示每个候选的验证结果和需求证据等级。
最后展示实际可支持的优先方向。
同时提供或落盘标准 JSON artifact。
明确区分材料事实、有限推断和待验证项。
不要展示隐藏推理过程；只提供压缩后的证据链和排除理由。

## 最终自检

确认所有覆盖判断都能回到竞品材料。
确认组合调用已逐一处理上游全部 `entry_id`。
确认没有篡改上游人群和核心痛点。
确认每个低覆盖方向都经过伪空白检查。
确认每个优先方向都有直接证据或间接线索。
确认没有把证据不足候选塞入 Top3。
确认没有虚构竞品动作、用户需求、体验或数字。
确认 artifact 通过 validator 后再交给第四阶段。
