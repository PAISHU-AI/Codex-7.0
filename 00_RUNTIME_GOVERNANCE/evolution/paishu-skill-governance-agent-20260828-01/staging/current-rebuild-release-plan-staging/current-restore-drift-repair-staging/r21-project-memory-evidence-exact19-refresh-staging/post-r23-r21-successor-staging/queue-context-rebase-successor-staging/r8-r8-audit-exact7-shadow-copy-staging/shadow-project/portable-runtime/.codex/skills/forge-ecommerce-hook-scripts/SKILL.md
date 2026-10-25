---
name: forge-ecommerce-hook-scripts
description: 从可追溯的 commerce-master-kb 中提取人群词、痛点词和品类词，按指定数量锻造三段式电商钩子脚本，并逐条校验核心词句位与频次、数字及产品事实来源、静态风险提示。仅在用户明确要求基于现有知识库生成电商短视频钩子脚本，或“电商六把刀”闭环进入第5阶段时使用；不要用于缺少知识库事实的自由创作、平台合规背书、发布投流、口语精修或补造产品数据。
---

# 钩子脚本锻造官

## 目标

把 `commerce-master-kb` 编译为 `hook-script-batch`。
默认按人群词、痛点词、品类词各生成 5 条脚本。
允许用户把总量参数化为 1–15 条。
让每个数字和产品事实反查第四阶段的 `fact_id`。
把静态词表检查限制为风险预筛，不要冒充官方合规结论。

## 先读契约

先读 `references/pipeline-contract.md`，确认上游状态门。
强制读 `references/compliance-reference.md`，遵守发布前当次复核边界。
再读 `references/output-contract.md`，锁定批次、脚本与事实引用字段。
闭环调用完成 JSON 后运行：

```bash
python3 -B scripts/validate_artifact.py <artifact.json> --upstream <commerce-master-kb.json>
```

只有不声明 `artifact:commerce-master-kb:<id>` 引用的独立调用，才可不传
`--upstream`。产物一旦声明第四阶段 artifact 引用，缺少上游文件即验证失败，
不得把局部结构检查冒充闭环验证。

## 输入门

只接收 `artifact_type=commerce-master-kb` 的知识库产物。
只在上游 `status=ready` 时进入完整生成。
检查 `audience_terms`、`pain_terms`、`category_terms` 是否存在。
检查 `facts`、`verified_numbers` 和 `claims` 是否存在。
把上游 artifact 与原始材料引用写入当前 `source_refs`。
让 `source_kb_artifact_id` 与上游 `artifact_id` 完全一致。
闭环验证要求上游 `schema_version=commerce-content-pipeline/v1`、
`artifact_type=commerce-master-kb` 且 `status=ready`。
若用户单刀调用，先要求提供符合第四阶段契约的等价知识库。
单刀调用不伪称已有第四阶段 artifact，因此不得写入虚构的
`artifact:commerce-master-kb:<id>` 引用。

## 缺口处理

缺知识库时返回 `needs-input`，不要根据产品名脑补。此时允许
`source_refs=[]`、`source_kb_artifact_id=""`、`fact_index=[]`、`scripts=[]`，
并在 `unknowns` 明确列出知识库缺口；不得保留任何伪造事实或脚本。
缺钩子词类别时返回 `needs-input`，列出缺失类别。
缺真实数字时返回 `needs-input`，不要编写替代数字。
允许保留 `【待补充具体数字】` 占位，但不得把该脚本标成可直接拍摄。
来源冲突、事实时效或高风险品类措辞需要裁定时返回 `needs-review`。

## 数量规划

用户未指定数量时设置人群、痛点、品类各 5 条，共 15 条。
用户指定数量时把总量限制在 1–15 条。
记录三类 `category_targets`，让其总和等于 `requested_count`。
不要因为词条不足而重复同一脚本换标题凑数。
词条或证据不足时减少目标并在 `unknowns` 说明，或返回 `needs-input`。

## 词条选择

只从 `audience_terms` 选择人群钩子词。
只从 `pain_terms` 选择痛点钩子词。
只从 `category_terms` 选择品类钩子词。
保留词条的 `source_ref` 和可用 `fact_id`。
按证据强度、用户任务和类别目标选择，不要发明新标签。
闭环验证会按 `hook_category` 检查 `core_term`：`audience`、`pain`、
`category` 必须分别真实存在于上游 `audience_terms`、`pain_terms`、
`category_terms`。

## 脚本结构

固定保留 `hook`、`sell-point`、`reason-cta` 三段。
建议时段分别为 0–5 秒、5–30 秒、30–60 秒。
允许随口播节奏微调，但不要交换三段职责。
在前三秒放入该条 `core_term`。
在完整口播文本中让 `core_term` 至少出现 4 次。
不要用屏幕标签代替口播中的核心词。

## 文风控制

使用具体、自然、可说出口的短句。
删除空洞排比、万能开场和无信息营销黑话。
允许停顿感和场景细节，但场景必须有来源。
不要新增第一人称使用体验、客户见证或效果感受。
不要把知识库中的中性事实升级成效果承诺。

## 事实与数字引用

先把本批次实际使用的事实投影到 `fact_index`。
让 `fact_index` 中每项保留 `fact_id`、`source_ref` 和事实类型。
闭环模式下，`fact_id`、`source_ref`、`statement` 必须与上游 `facts`
中的同一条事实完全一致。普通事实的 `kind` 沿用上游 `facts.kind`；
只有同时出现在上游 `verified_numbers` 的事实才可标记为
`kind=verified-number`。
为脚本内每个产品事实建立 `fact_mentions`。
为脚本内每个数字建立 `number_mentions`。
让每条 mention 的 `fact_id` 与 `source_ref` 在 `fact_index` 中匹配。
数字必须来自第四阶段 `verified_numbers`。
每个 `number_mentions.surface` 的规范化数字值必须真实出现在所绑定
`fact_index.statement` 中；不能把台词和 mention 一起从 199 改成 999 来绕过追溯。
价格、参数、天数、次数、比例和效果数字都执行同一追溯规则。
不要用数学不成立或无法核实的价格类比。

## 核心词校验

逐字统计脚本中的 `core_term` 出现次数。
记录每次出现的段落、句序和估计秒位。
确认至少一次位于钩子段，并把预计发生时间控制在第 0–3 秒。
秒位只是按当前语速生成的估算值；真正可验证的定位锚点是段落与句序。
确认总次数不少于 4 次。
不满足时改写脚本，不要只修改计数标注。

## 风险预筛

逐条扫描绝对化、极限化、医疗功效、金融收益和误导性承诺风险。
把命中项写入 `static_flags`，说明只是静态风险提示。
不要声称静态清单覆盖最新规则或全部平台。
逐条设置 `official_check_required=true`。
逐条设置 `platform_check_required=true`。
要求发布前按当次平台、地区、品类和官方规则复核。
高风险或无法安全替换的措辞把产物设为 `needs-review`。
`static_flags` 非空时也把产物设为 `needs-review`，由发布责任人裁定。
把复核角色、账号、内容形态、品类、商业属性和具体复核对象写入
`compliance_check`，不要只写一句“已检查”。
没有打开并确认当次适用官方规则时设 `decision=needs-current-review`，同时把
顶层 `status` 设为 `needs-review`。
只有当次复核维度、复核角色、具体对象与官方规则来源全部记录后，才设
`decision=reviewed-with-sources`；它只是复核记录，不是静态合规背书。

## 拍摄状态边界

不要输出 `ready-to-shoot`、`可直接拍` 或等价保证。
事实与数字齐全时把单条 `readiness` 设为 `review-required`。
缺数字或关键事实时把单条 `readiness` 设为 `needs-input`。
顶层 `status=ready` 只允许用于当次复核记录齐全且没有未裁定静态风险的结果；
它仍只表示本阶段契约通过，不是发布批准。

## 质量门禁

检查脚本数是否等于 `requested_count`。
检查三类目标之和是否等于 `requested_count`。
检查每条脚本是否保持三段结构与顺序。
检查核心词真实计数是否与 occurrence 标注一致。
检查每个阿拉伯数字是否被 `number_mentions` 覆盖。
检查 mention 中的数字值是否与绑定事实陈述一致。
检查每个事实 mention 是否解析到 `fact_index`。
检查 `fact_index` 是否为上游 `facts` 的真实子集投影。
检查 `verified-number` 是否来自上游 `verified_numbers`。
检查每条脚本的 `core_term` 是否属于对应上游词表。
检查 `ready` 产物是否至少有一个已验证数字事实。
检查每条 `ready` 脚本是否引用数字且仍标为 `review-required`。
检查两项当次复核标记是否都为真。

## 输出

按输入目标顺序输出脚本，不要在同批次重复 `script_id`。
让 `ordinal` 从 1 连续递增。
把修改前的事实依据和风险提示留在结构化字段，不要混进台词。
验证失败时修复 artifact 并重跑。
把通过验证的 `hook-script-batch` 交给 `rewrite-ecommerce-scripts-for-speech`。
