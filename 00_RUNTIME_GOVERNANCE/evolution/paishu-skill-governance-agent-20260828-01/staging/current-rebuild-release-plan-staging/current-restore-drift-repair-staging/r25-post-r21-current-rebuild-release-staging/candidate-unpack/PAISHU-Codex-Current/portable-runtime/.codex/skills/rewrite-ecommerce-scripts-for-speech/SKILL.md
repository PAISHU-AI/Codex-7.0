---
name: rewrite-ecommerce-scripts-for-speech
description: 对 1–15 条已有电商钩子脚本做受控口语化精修，逐条保留三段结构、主题与卖点逻辑、核心词段落及句序、事实与数字值，并重新执行来源与发布风险检查。仅在用户明确提供 hook-script-batch 或等价带基线与 fact_id 的脚本，并要求去广告腔、校正已有数字的口播格式或做有证据的场景微调，或“电商六把刀”闭环进入第6阶段时使用；不要用于从零创作脚本、改变定位卖点、新增或删减事实数字、补造体验场景、发布投流或提供合规保证。
---

# 脚本口语化改写官

## 目标

把 1–15 条 `hook-script-batch` 精修为 `spoken-script-batch`。
只调整口语表达、已有数字的口播格式和有证据的场景表达。
保持输入顺序和一一对应关系。
保持主题、卖点逻辑、三段结构、核心词段落、句序与频次。
保持产品事实和数字引用集合不增不减。
重新检查数字来源与风险，不沿用上游自检结论代替复核。

## 先读契约

先读 `references/pipeline-contract.md`，确认上游状态门。
强制读 `references/compliance-reference.md`，遵守发布前当次复核边界。
再读 `references/output-contract.md`，锁定基线、改写、对照和校验字段。
独立调用完成 JSON 后运行 `scripts/validate_artifact.py <artifact.json>`。
完整闭环必须运行 `scripts/validate_artifact.py <artifact.json> --upstream <hook-script-batch.json>`。

## 输入门

只自动接收 `artifact_type=hook-script-batch` 且 `status=ready` 的上游。
检查输入条数是否为 1–15。
检查每条脚本是否有唯一 `script_id`、连续顺序和三段结构。
检查核心词 occurrence 基线、`fact_mentions`、`number_mentions` 和风险字段。
把上游 artifact 写入当前 `source_refs`。
组合调用必须按 `artifact:hook-script-batch:<artifact_id>` 引用上游，并把真实上游 JSON 传给 validator。
保留第四阶段原始事实来源，不要只引用第五阶段 artifact。
单刀调用时要求用户提供等价基线和可追溯 `fact_id`。

## 停止条件

缺原脚本、核心词基线或事实引用时返回 `needs-input`。
输入超过 15 条时要求拆批，不要静默截断。
上游不是 `ready` 时停止，不要继续加工占位结果。
来源冲突、结构无法保留或风险无法安全降低时返回 `needs-review`。
不要在缺口状态下输出一份看似完成的口播稿。

## 建立逐条基线

复制每条输入的 `source_script_id` 与 `ordinal`。
把原三段保存在 `source_segments`。
逐字统计核心词和必须保留的关键短语。
记录每次出现的段落、句序和估计秒位。
复制原始事实 mention 与数字 mention。
记录上游静态风险标记。
不要先改写再回忆基线。

## 口语化精修

把书面连接词、广告通稿腔和空洞排比换成可直接说出的短句。
保留原句信息密度，不要删掉事实、限定条件或 CTA 职责。
优先做词语替换和小幅语序调整，不要整段重写。
允许自然停顿，但不要新增第一人称经历。
不要把中性事实改成亲测、见证、治愈、保证或结果承诺。
把每项口语改动记录到 `modification_log.colloquial_changes`。

## 数字处理

保留每个已验证数字的数值、单位、`fact_id` 与 `source_ref`。
允许改变自然口播格式，但不得改变数值含义。
把数字表达变化记录到 `modification_log.number_changes`。
让每项数字变化同时指向已有 `verified-number` 事实。
原稿含模糊量词且没有真实数字时不要补猜测值。
第六阶段不得因为知识库里另有数字就向原稿新增数字；需要新增数字时返回
`needs-input`，把缺口写入 `unknowns` 并回到第五阶段重新锻造。
每项 `number_changes` 的前后规范化数字值必须完全相等。
不要用无法核实或数学不成立的价格类比。

## 场景处理

只把泛化人群改成来源中已经出现的具体场景。
让每项场景变化同时携带 `fact_id` 与 `source_ref`。
把变化记录到 `modification_log.scene_changes`。
没有场景证据时保留中性表达，不要制造时间、地点、身份或行为。
不要新增客户体验、个人使用感、用户见证或效果故事。
保持 `new_experience_claims=[]`。
保持 `unsupported_scene_additions=[]`。

## 结构保护

让 `source_segments` 与 `rewritten_segments` 使用相同三个键。
保持 `hook`、`sell-point`、`reason-cta` 顺序。
保持每段 `time_range` 不变。
设置 `structure_unchanged=true` 前实际比较结构。
不要把钩子移入卖点段，也不要把 CTA 移入钩子段。

## 核心词保护

把核心词加入 `protected_terms`。
按需要加入用户明确要求保留的关键短语。
记录 `before_count` 与 `after_count`。
记录完整 `before_positions` 与 `after_positions`。
要求前后计数完全相等。
要求段落与句序锚点完全相等，并与真实文本逐句计数一致。
秒位按改写后的语速重新估算，可以变化，不作为严格不变量。
确保核心词仍至少出现 4 次且仍在钩子段出现。
不通过时回炉修改，不要伪造一致性标记。

## 事实保护

把本批使用事实投影到 `fact_index`。
为原文建立 `source_fact_mentions` 与 `source_number_mentions`。
为改写稿建立 `rewritten_fact_mentions` 与 `rewritten_number_mentions`。
要求前后 `fact_id/source_ref/kind` 集合一致。
要求前后数字事实集合一致。
要求前后数字值集合一致，并与绑定 `fact_index.statement` 中的值一致。
检查改写稿中的每个阿拉伯数字是否被 number mention 覆盖。
不要增加、删除、升级或降级产品事实。

## 风险复核

重新扫描绝对化、功效、比较、收益、虚构体验和强监管品类风险。
分别记录 `input_flags` 与 `output_flags`。
组合调用时，`input_flags` 必须精确继承对应第五阶段脚本的 `static_flags`，
不得清空或改写输入风险基线。
没有新增风险时设置 `risk_not_increased=true`。
发现新增风险且无法安全消除时设置顶层 `status=needs-review`。
逐条设置 `official_check_required=true`。
逐条设置 `platform_check_required=true`。
说明静态预筛不替代当次官方、平台、地区和品类规则。
不要声称风险词表最新、完整或保证合规。

## 当次合规记录

把复核角色、账号、内容形态、品类、商业属性和具体复核对象写入批次
`compliance_check`。
没有打开并确认当次适用官方规则时设 `decision=needs-current-review`，同时把
顶层 `status` 与单条 `readiness` 设为 `needs-review`。
只有日期、地区、平台、复核角色、账号、内容、品类、商业属性、复核对象和
官方规则来源全部记录后才设 `reviewed-with-sources`；它不是合规保证。
强监管品类或适用边界不明时设 `needs-review`。
不要输出“可直接发布”或等价结论。

## 交付状态

事实、结构、核心词、风险门和当次复核记录均通过时设置脚本
`readiness=shooting-draft`。
把 `shooting-draft` 解释为可进入拍摄准备的口播稿，不是发布批准。
缺材料时设置 `readiness=needs-input`。
需人工裁定时设置 `readiness=needs-review`。
顶层 `status=ready` 时所有脚本必须为 `shooting-draft`。

## 质量门禁

检查正常产物的 `script_count` 是否为 1–15 且等于脚本数组长度。
允许 `needs-input` 使用 `script_count=0` 和空脚本数组表达无法开始。
检查 script 与 source script ID 是否唯一。
检查 ordinal 是否从 1 连续递增。
检查三段键与时段前后是否一致。
检查每个 protected term 的真实计数及段落/句序锚点是否一致；秒位只校验为
合法估算值，不要求前后相等。
检查前后事实、数字引用集合是否一致。
检查所有 mention 是否解析到 `fact_index`。
检查新增体验和无来源场景数组是否为空。
检查风险没有在 `ready` 结果中上升。
检查组合调用的 `input_flags` 是否精确继承上游 `static_flags`。
检查当次合规对象和两项复核标记是否完整。
检查组合调用的上游脚本数量、顺序、三段原文、核心词、事实索引与 mention 快照全部一致。

## 输出

逐条输出改写稿、修改对照和一致性检查。
不要输出另一套竞争版本或替换上游事实账本。
验证失败时修复 artifact 并重跑。
把 `spoken-script-batch` 作为六刀闭环唯一最终产物。
止于口播脚本交付，不执行发布、投流、转化采集或复盘。

闭环验证示例：

```bash
python3 scripts/validate_artifact.py /path/to/spoken-script-batch.json \
  --upstream /path/to/hook-script-batch.json
```
