---
name: extract-ecommerce-review-pains
description: Extract traceable ecommerce review pain themes from user-supplied review records and emit a review-pain-map artifact for standalone analysis or the first stage of the commerce content pipeline. Use only for review cleaning, submission-level deduplication, theme frequency counting, evidence quotation, and pain-to-content direction mapping; do not use for niche positioning, competitor whitespace analysis, knowledge-base compilation, script writing, sentiment scoring, or unsupported audience inference.
---

# 差评官：提炼电商差评痛点

## 目标

把用户提供的真实差评整理成可追溯的 `review-pain-map`。
保留每个主题的频次、代表原话、来源和内容方向。
作为“电商六把刀”的第一阶段运行，或单独处理差评材料。

## 强制读取

开始前读取 `references/pipeline-contract.md`。
输出前读取 `references/output-contract.md`。
需要落盘或交给下游时运行 `scripts/validate_artifact.py`。

## 选择调用方式

根据输入选择且只选择一种模式：

- 独立调用时处理用户直接提交的评论文本、表格、截图转录或文件。
- 闭环调用时作为第一阶段运行；仍从原始差评开始，并为下游生成标准 artifact。
- 不把普通总结文本伪装成 pipeline artifact。

## 检查输入

确认至少存在一条可识别的差评原文。
为每条原始提交分配稳定的 `review_unit_id`。
把 `review_unit_id` 定义为“一位用户的一次评论提交”，而不是一条句子。
为每个输入文件、表格行、截图区域或评论记录分配 `source_ref`。
仅使用去标识化作者引用；不要复制账号、电话或其他敏感标识。
材料为空时停止分析，把 `status` 设为 `needs-input`，并在 `unknowns` 写明缺口。
材料无法可靠区分提交边界时标记为 `needs-review`，不要伪造边界。

## 执行去重

先在同一个 `review_unit_id` 内去除重复句、复制片段和同义反复。
把同一次提交中的同类抱怨只计一次主题频次。
不要因为一条评论重复三遍同一句话就把频次计为三。
不要跨不同 `review_unit_id` 去掉相同抱怨。
把不同用户或不同提交中的同类抱怨分别计数。
保留主题合并前的证据映射，不要只保留改写后的摘要。
无法确定两段是否来自同一次提交时保持分开，并在 `assumptions` 说明口径。

## 归纳主题

按评论中实际出现的问题自然聚类。
把语义相同且触发条件相近的抱怨合并为一个主题。
把触发场景或失败机制明显不同的抱怨保持分开。
不要预设固定品类分类表。
不要补写评论中没有出现的故障、感受或购买动机。
不要推断年龄、职业、收入或身份。
不要进行情绪强度评分。
用证据中信息最完整的一种表述概括 `pain`。

## 计算频次

把每个主题的 `frequency` 设为其证据覆盖的唯一 `review_unit_id` 数量。
确保同一主题内每个 `review_unit_id` 只出现一次。
把 `theme_count` 设为 `themes` 数组实际长度。
按 `frequency` 降序排列主题。
频次相同时优先保留证据更完整、场景更明确的主题。
最多输出十个高频主题；不足十个时输出实际数量。
不得拆分主题凑满十个。

## 保存证据

为每个主题保存至少一条 `evidence_quotes`。
逐字保留评论关键片段，不把营销化改写当成原话。
为每条证据保存 `quote`、`review_unit_id` 和 `source_ref`。
确保主题级 `source_refs` 覆盖全部证据的 `source_ref`。
确保 envelope 的 `source_refs` 覆盖全部主题级来源。
不要把示范句、模型自拟句或常识写入证据。

## 映射内容方向

为每个痛点给出一个直接响应问题的 `content_direction`。
让方向说明具体要解释、演示、对比或预警什么。
禁止使用“加强沟通”“多发优质内容”等空泛模板。
提取三至六个 `keywords`。
优先使用评论原词或直接近义词。
不要发明评论中不存在的行业黑话。

## 组装 artifact

固定使用 `schema_version: commerce-content-pipeline/v1`。
固定使用 `artifact_type: review-pain-map`。
生成在当前交付范围内唯一且稳定的 `artifact_id`。
只填写公共 envelope 规定的字段。
填写 `source_refs`、`assumptions`、`unknowns`、`warnings`、`status` 和 `payload`。
按 output contract 填写 `input_record_count`、`unique_review_unit_count`、`theme_count` 和 `themes`。
只在证据充分且结构完整时使用 `status: ready`。
材料可分析但存在必须裁定的边界或冲突时使用 `status: needs-review`。
缺少必要材料或发现阻止继续的来源问题时使用 `status: needs-input`。

## 组合模式交接

把本 artifact 交给第二阶段 `identify-ecommerce-niche-angles`。
不要把展示版摘要替代 artifact。
保持 `artifact_id` 不变，供下游按公共格式写入 `source_refs`。
确保每个下游引用的主题都有稳定 `theme_id`。
若下游要求原始材料，连同 artifact 一起提供来源文件，不要复制或改写证据。

## 验证

将 artifact 保存为 JSON。
运行：

```bash
python3 scripts/validate_artifact.py /path/to/review-pain-map.json
```

验证失败时修复 artifact，不要修改 validator 迁就错误产物。
重新运行验证直到退出码为零。

## 输出给用户

先报告有效评论数和主题数。
按频次展示痛点、内容方向和关键词。
同时提供或落盘标准 JSON artifact。
当主题少于十个时明确说明已输出全部可支持主题。
区分“原话证据”和“分析概括”。
不要展示隐藏推理过程；只提供压缩后的分类和计数口径。

## 最终自检

确认没有跨用户去重。
确认同一提交的同类抱怨没有重复计数。
确认 `frequency` 等于唯一 `review_unit_id` 数量。
确认 `theme_count` 等于实际主题数量。
确认所有证据都能回到 `source_ref`。
确认所有内容方向都直接对应痛点。
确认没有虚构体验、数据、人物或行业结论。
确认 artifact 通过 validator 后再交给下游。
