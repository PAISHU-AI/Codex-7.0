# 离线脚本说明

脚本需要 Python 3.10+，仅用标准库。不联网、不调用模型、不读取凭据、不自动执行 Prompt 内容。所有相对路径以本技能目录为基准；在其他工作目录中使用绝对路径或先进入技能目录。

## validate_prompt.py

```bash
python scripts/validate_prompt.py prompt.md --format markdown
python scripts/validate_prompt.py response.json --format json --profile ready
python scripts/validate_prompt.py fragment.txt --format xml-like
python scripts/validate_prompt.py system-prompt.txt --format system-prompt --profile ready
python scripts/validate_prompt.py custom-root.txt --format system-prompt --system-root-tag SYSTEM_PROMPT
python scripts/validate_prompt.py template.md --format markdown --profile template --allow-variable task --allow-variable materials
python scripts/validate_prompt.py prompt.txt --format text --profile ready --min-chars 7900 --max-chars 7990 --report json
```

`--format` 可选 auto、text、markdown、json、xml、xml-like、system-prompt。system-prompt 是系统提示词标签契约的专用检查模式：默认要求 `<系统提示词>` 单根、一级语义标签、同级唯一、内容非空、根节点无散文，并拒绝 Markdown 标题；用 `--system-root-tag` 可显式指定其他根标签。auto 优先使用 .json/.xml/.md/.markdown 后缀，再按内容启发式判定；以方括号开头的普通文本可能被视为 JSON，遇到歧义应显式选择格式。

JSON 默认严格：不接受围栏、重复键、注释、尾逗号、NaN/Infinity；标量 JSON 可以用显式 json 模式。确需检查 Markdown 包住的 JSON/XML/系统提示词，显式加 `--allow-fenced`。该选项只剥掉一个完整的外层围栏，不把夹带说明的响应变成合法 JSON。

xml 校验单根文档；xml-like 允许多个兄弟元素，但必须是良构 XML 片段。两者均禁止 DTD 与实体声明。XML 注释、CDATA、命名空间由 XML 解析器处理，不用正则二次判定标签。

markdown 仅校验独立行的反引号/波浪线代码围栏是否闭合，支持较长外层围栏；不是完整 CommonMark 解析器，不检查链接、代码可运行性或最终渲染。

`--profile template` 允许可复用变量，但会提示尚未绑定；有 `--allow-variable` 清单时，未声明变量报错。`--profile ready` 拒绝所有识别到的未绑定变量，即使提供了允许清单。`{{TODO}}`、`{{TBD}}`、`{{待补}}`、`{{待确认}}` 始终报错。

变量识别范围为双花括号内的字母/数字/下划线/点/连字符名称，含对应 Unicode 字符；其他模板语言和语义必填缺失不在自动检测范围。默认 template 模式通过不代表可以不绑定变量直接执行。

`--min-chars` / `--max-chars` 按解码后的 Unicode 码点计数，包含空格和原始换行字符，不包含 UTF-8 BOM。组合字符和 emoji 可能由多个码点组成，不等同于视觉字符。`file_bytes` 为原始文件字节数。Token 数固定为 null，不能用字节或字符冒充 Token。

`--max-bytes` 默认为 5,000,000，避免无界读入。输入须为 UTF-8 或 UTF-8 BOM。`--report json` 输出机器可读报告；默认输出摘要、错误、警告与验证边界。

退出码：0 表示检查范围内通过；1 表示内容违反所检查规则；2 表示参数/文件/编码等操作错误。所有成功报告固定 `verification_level=STATIC_ONLY`、`semantic_verified=false`、`model_tested=false`。

不验证：JSON Schema、事实真伪、指令优先级是否真的被模型遵守、注入防御成功率、真实模型表现。必要时另行运行独立检查。

## build_eval_variants.py

```bash
python scripts/build_eval_variants.py assets/evaluation-input.example.json --output-dir ./eval-plan
```

输入必须包含：schema_version="1.0"、整数 seed、1–100 的整数 repetitions、非空 tasks。可选 run_config 仅存运行配置元数据，不能放密钥或口令。每项任务必填 task_id、base_task、framework、materials、common_contract；可选 scoring_only 为评分对象。

任务编号唯一；未知字段报错，以免拼写错误导致重要条件被忽略。输入最大 5,000,000 字节，计划最大 50,000 条运行记录。上限是脚本资源保护，不是统计建议。

输出目录必须不存在。成功创建：

- plan.json：五组提示、复用块 SHA-256、字符/字节数、随机化配对运行顺序，所有状态 NOT_RUN。
- scoring-only.json：仅供评分的标准答案/判准。不得加入被测模型的上下文或检索权限。

repetitions=3 只是随附合成示例的演示值，不证明统计效力。更改 seed 只改变计划顺序；没有真实调用时不产生得分、Token 或耗时。

脚本只把 scoring_only 分离，不自动识别其他字段里的答案泄漏，也不验证材料真实性。计划中的 run_config 必须在真实运行时落实；每个运行只发送对应 variant 的 prompt，不把整份计划送给被测模型。

输出目录不会覆盖；构造成功也不意味着目标模型已经跑过测试。写文件发生中断时可能保留部分输出，脚本返回错误；换新目录重新构造并检查两个文件。

## 兼容边界

保留 `python scripts/validate_prompt.py 文件 --format auto|json|xml|text` 的命令入口。严格 JSON/XML 的外层围栏改为显式 opt-in；不再把“能剥壳解析”当成“纯 JSON 响应合规”。

## build_ablation_plan.py

```bash
python scripts/build_ablation_plan.py assets/ablation-input.example.json --family components --output-dir ./component-plan
python scripts/build_ablation_plan.py assets/ablation-input.example.json --family format --output-dir ./format-plan
python scripts/build_ablation_plan.py assets/ablation-input.example.json --family reanchor --output-dir ./reanchor-plan
```

新增独立 CLI，不改变 build_eval_variants.py 的 schema 或 T0–T4 结果字段。输入同样使用 schema_version="1.0"，这是新构造器自己的格式版本，不表示两个构造器的输入可混用。

必填顶层字段：schema_version、seed（0 至 2^32−1 的整数）、repetitions（1–100 的整数）、非空 tasks。可选 run_config 仅含 model_id、model_version、tools、sampling、output_limit、note、temperature、top_p、max_output_tokens、reasoning、host 等元数据；不存凭据、评分内容或材料。实际参数支持性由目标环境另行确认。

每个任务必填 task_id、base_task、common_contract；可选 concepts、plain_concepts、role_audience、method、materials 为文本，examples 为文本数组，scoring_only 为独立评分对象。空的可选信息块不渲染。components 必须给非空且不同的 concepts/plain_concepts 以及至少一个范例，构建完整/去范例/白话概念三组；不能根据不同字符串自动认定同义。

reanchor 还要求 turns 为 1–100 个后续回合，至少有一个事件；每项包含唯一 turn_id、user_message、event。event 取 none、user_update、context_compacted、handoff、material_change、violation_confirmed。有事件必须有非空 reanchor_card；none 时不能附卡。卡片是人工准备的当前状态，不是脚本从真实对话提取的结果。

plan.json 包含 variants、schedule、comparisons、preflight 和长度/哈希。variant.prompt 为初始用户请求；turns 的 source_user_message 是两臂共有原消息，user_message 是该组实际要发送的文本。只在 R1 的预设事件后追加卡片，消息仍为 user 角色；R0 仍完整接收相同原始用户消息。不要向模型发送全部计划、原始配置文件或 scoring-only.json。

source_fidelity_applicable 仅依据是否有非空 materials 块设置，不能代替人工核对当前回合真正收到的来源。preflight、semantic_equivalence_verified 和 cards_source_verified 均不会自动变成已验证；正确构造不证明科学设计成立。

资源上限：输入 5,000,000 字节；最多 50,000 次计划调用（R 包括初始请求与后续回合）；序列化输出合计 64,000,000 字节。这些是资源保护，不是统计建议。planned_model_calls 不含重试和评委调用；actual_model_calls 永远为 0，真实 Token/时间/得分为 null。R 的字符统计只是静态输入文本，不含未知的生成历史，因此不是实际上下文成本。

退出码：0 表示计划文件构造成功；2 表示输入、参数、编码或文件操作错误。未知字段、重复 JSON 键、NaN/Infinity、数值溢出、任务/回合 ID 重复和已存在输出目录会报错。写入中断可留下部分文件，不能视为成功；使用新目录重跑。两个 builder 都可能需要自己的评分文件隔离目录，不能把整个评测文件夹暴露给模型工具。

构造器依赖同目录 build_eval_variants.py 的标准库辅助函数；需保留完整 scripts 目录。它不执行任何 Prompt 指令，不联网、不检测语义泄漏，不读取真实会话，也不负责在线部署、统计汇总或宿主导入。

© 2026 PAISHU. All rights reserved.
