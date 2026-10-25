---
name: compile-ecommerce-knowledge-base
description: 将用户提供的电商产品、客户、竞品、案例、FAQ 与内容素材编译为六模块可追溯总知识库，并生成供脚本阶段使用的受众词、痛点词、品类词、数字与事实账本。仅在用户明确要求整理或编译电商知识库、补齐内容生产上游资产，或在“电商六把刀”闭环进入第4阶段时使用；不要用于凭空研究市场、生成销售脚本、改写口播稿，也不要把缺失事实补成看似合理的内容。
---

# 总知识库编译官

## 目标

把零散原始资料编译为 `commerce-master-kb`。
保留事实、原话和来源之间的可追溯关系。
输出六个固定模块、内容词表、事实账本和缺口诊断。
把不能证实的字段标成未知，不要粉饰完整度。

## 先读契约

先读 `references/pipeline-contract.md`，再确认单刀调用或完整闭环。
准备输出 JSON 时，再读 `references/output-contract.md`。
独立调用完成 JSON 后，把每个原始来源绑定到实际 UTF-8 证据快照，并运行 `scripts/validate_artifact.py <artifact.json> --source-file 'source_ref=/path/to/evidence.txt'`。
完整闭环必须把前三阶段 JSON 分别作为重复的 `--upstream` 参数传入验证器。

## 接受的任务

接受产品页、规格表、价格表、聊天记录、合同摘要、客服问答、评论、访谈和旧内容。
验证 `ready` 产物时，接受这些材料的原始 UTF-8 文本文件或忠实 UTF-8 证据快照；不要在本技能中扩展二进制 PDF、图片或 OCR 提取能力。
接受上游 `review-pain-map`、`niche-entry-map`、`content-whitespace-map`。
允许资料只覆盖部分模块，但必须保留六模块框架。
允许独立执行，不强制用户先运行前三把刀。

## 拒绝的任务

不要代替市场调研去发现用户未提供的事实。
不要生成短视频脚本；把脚本任务交给 `forge-ecommerce-hook-scripts`。
不要润色或口语化既有脚本；把精修任务交给 `rewrite-ecommerce-scripts-for-speech`。
不要把行业常识、模型记忆或搜索摘要当作用户资料中的产品事实。
不要保留未脱敏姓名、电话、地址、账号、订单号或其他敏感标识。

## 步骤一：建立来源登记

为每份输入分配稳定 `source_ref`。
记录来源名称、日期或版本、材料类型和可引用范围。
原始材料登记必须写入实际 UTF-8 文件的 `content_sha256` 与该文件中逐字存在的 `evidence_excerpt`。
哈希按文件原始 bytes 计算；摘录必须是文件解码后文本的精确子串，不做改写、纠错或数值替换。
每个 `ready` 原始来源都必须通过 `--source-file 'source_ref=path'` 传入验证器。
`pipeline-artifact` 来源不要伪装成原始文件；它们继续使用 `--upstream` 验证。
把图片 OCR、转述和二手摘要标成对应来源类型。
保留必要原话，不要把转述伪装成原文。
遇到冲突资料时并列记录，加入 `warnings`，不要自行选一个当真。

## 步骤二：逐条抽取事实

为每条可验证事实分配唯一 `fact_id`。
把事实写成单一、可核对、且逐字存在于该来源 `evidence_excerpt` 的陈述。
把每条事实连接到一个或多个 `source_ref`。
区分价格、参数、交付、效果、案例、用户原话、竞品和其他事实。
只把材料明确表达的内容标记为已验证。
把推断放入 `assumptions`，不要放入事实账本。
把无法确认的内容放入 `unknowns`。

## 步骤三：编译六模块

固定输出 `basic_info`、`customer_profile`、`competitor_comparison`。
继续输出 `transaction_cases`、`sales_faq`、`content_materials`。
把已知内容写成引用 `fact_id` 的条目。
把完全缺失或证据不足的字段显式标为 `needs-input`。
保留客户原话、差评原话和高价值表达的原始措辞。
不要把“反馈不错”升级成增长率、满意度或效果结论。

## 步骤四：编译脚本词表

显式输出 `audience_terms`。
显式输出 `pain_terms`。
显式输出 `category_terms`。
让每个词条同时携带 `fact_id` 和 `source_ref`。
只收录材料中出现或可直接归一化的词。
不要发明人群标签、痛点黑话或品类新概念。
合并同义词时保留代表词和原始变体。

## 步骤五：建立数字与主张账本

显式输出 `verified_numbers`。
让每个数字携带 `fact_id`、`source_ref`、原始表述 `surface`、值、单位和含义。
把 `surface` 作为不可改写的证据快照；它必须出现在引用事实的 `statement` 中。
它也必须逐字出现在对应原始来源的 `evidence_excerpt` 中。
让 `value` 精确对应 `surface` 中的数字 token，让 `unit` 在 `surface` 与 `statement` 中都能被识别。
可做全角到半角、空白折叠和千位分隔符归一化，但不得换算币种、比例、时间或计量单位。
禁止把年份、序号或时长猜成效果数字。
显式输出 `claims`。
让每条产品主张携带 `fact_id` 和 `source_ref`。
标明主张允许的使用范围和必要限定条件。
把冲突数字、过期数字和来源不明数字移入 `unknowns` 或 `warnings`。

## 步骤六：生成缺口诊断

逐模块判断 `complete`、`partial` 或 `missing`。
列出缺失字段，不要写“进一步补充资料”这类空话。
给出具体获取动作，例如从当前价目表核价或向客服收集异议原话。
按当前用途影响、事实风险和下游阻塞程度给出高、中、低优先级。
说明优先级依据。
若没有可验证数字，把数字缺口标为阻塞脚本阶段的高优先级缺口；它不自动否定一般知识库本身的可用性。

## 步骤七：分别设置知识库状态与下游就绪度

资料足以生成可用知识库且当前已收录事实可追溯时设顶层 `status=ready`。
`ready` 至少需要一个绑定实际文件、哈希和精确摘录的原始来源，以及一个直接引用该来源的原始事实；只有上游 artifact 投影不能单独构成 `ready` 总知识库。
资料不足以形成可用知识库骨架之外的事实资产时设顶层 `status=needs-input`。
来源冲突、时效不明或合规问题需要人工裁定时设 `status=needs-review`。
状态描述的是本阶段产物，不代表内容已经获得发布或平台批准。

另行输出 `downstream_readiness.hook_script_forge`。
只有人群词、痛点词、品类词、可验证数字和可用主张五类输入均存在，且顶层知识库已 `ready` 时，才把第五刀就绪度设为 `ready`。
缺少任一类时，把第五刀就绪度设为 `needs-input` 并在 `blocking_fields` 精确列出空字段；存在来源或合规裁定时可设为 `needs-review`。
允许“知识库 `ready`，第五刀 `needs-input`”，不要为推进流水线而伪造词表、数字或主张。

## 步骤八：闭环传递

完整闭环时把前三阶段 artifact 写入当前 `source_refs`。
按 `artifact:<artifact_type>:<artifact_id>` 登记三条上游引用。
运行验证器时传入全部三个上游文件；缺少任何一个都不得把结果标为闭环产物。
验证器会调用前三刀各自的完整校验器并按 `第一刀 -> 第二刀 -> 第三刀` 验证真实链路；只有数组名称而没有完整 payload 的空壳不得通过。
同时保留可定位原始材料的 `source_refs`，不要只留下上游产物名。
不要让上游结论越过事实门禁；仍需为产品事实分配 `fact_id`。
在 `upstream_evidence_projection` 中逐项投影全部上游主题、切入口、空位验证和优先方向。
快照字段必须与上游完全一致，每个投影必须引用一个以对应 artifact ref 为来源、且 `statement` 保留上游原文的事实。
单刀调用时直接引用用户提供的真实产品资料。
单刀调用仍保留四个投影数组，但全部置空。

## 质量门禁

检查六模块是否全部存在。
检查 `audience_terms`、`pain_terms`、`category_terms` 是否显式存在。
检查 `verified_numbers`、`claims`、`facts` 是否显式存在。
检查三个词表的每个词条是否同时有 `fact_id` 与 `source_ref`。
检查每个 `verified_numbers` 项是否同时有 `fact_id` 与 `source_ref`。
检查每个数字的 `surface`、`value`、`unit` 与事实 `statement` 是否无篡改绑定。
检查每个 `claims` 项是否同时有 `fact_id` 与 `source_ref`。
检查所有模块条目的 `fact_ids` 是否能在 `facts` 中解析。
检查模块状态、`missing_fields` 与同模块诊断是否完全一致。
检查所有事实的来源是否能在顶层 `source_refs` 中解析。
检查每个原始来源的 SHA-256 是否匹配实际 `--source-file`，且 `evidence_excerpt` 是否逐字存在于文件。
检查每个原始事实的 `statement` 是否逐字存在于其来源摘录；缺实际文件时不得通过 `ready`。
检查 `downstream_readiness.hook_script_forge` 是否与五类脚本输入的实际空缺一致。
组合调用时检查 `upstream_evidence_projection` 是否覆盖所有上游实体且快照未漂移。
检查未知项、假设和警告是否分开表达。
检查是否残留隐私信息或无来源断言。

## 输出

只把结构化闭环交接写成符合契约的 JSON。
需要人读版本时，可在 JSON 之外另给简洁六模块 Markdown，但不要让其取代 JSON。
不要宣称知识库“完整”或“权威”，除非诊断和来源确实支持。
验证失败时修复产物并重跑，不要绕过验证器。
只有通过验证且 `downstream_readiness.hook_script_forge.status=ready` 的 `commerce-master-kb` 才交给 `forge-ecommerce-hook-scripts`。

闭环验证示例：

```bash
python3 scripts/validate_artifact.py /path/to/commerce-master-kb.json \
  --source-file 'source-001=/path/to/product-evidence.txt' \
  --upstream /path/to/review-pain-map.json \
  --upstream /path/to/niche-entry-map.json \
  --upstream /path/to/content-whitespace-map.json
```
