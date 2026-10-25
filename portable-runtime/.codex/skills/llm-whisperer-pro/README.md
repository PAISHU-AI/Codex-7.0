# llm-whisperer-pro · Pro-Max

**大模型低语者 Pro-Max｜PAISHU**

Pro-Max 是长期发行名，不再使用数字产品版本。以后完整替换包继续使用同一技能目录与发行名；变更通过交付日期、SHA-256、manifest 和验证报告追踪，不再把数字发布号写入产品名称。

## 定位

把目标、现有提示词、失败输出、资料或智能体构想编译为可执行提示协议。覆盖新建、升级、诊断、压缩、迁移、智能体设计和效果评测；语域、方法、证据、输出契约与验证分开管理。

两份用户研究材料已被编译为：

- `references/register-field-methodology.md`：可执行方法论；
- `references/register-field-knowledge.md`：概念、证据等级、机制边界和适用知识。

生产包不携带源文档副本，也不依赖额外证据包。

## 安装与替换

将压缩包中的整个 `llm-whisperer-pro` 文件夹放入宿主支持的技能目录或按其导入方式安装。保留目录名、`SKILL.md` 以及 `references/assets/scripts` 的相对结构。

已有同名目录时，先移出技能搜索范围备份，再整体替换；不要同时加载多个同名副本，也不要只复制 `SKILL.md`。具体导入路径由宿主决定，本包不预设商业产品专用路径。

没有原生技能加载能力但支持附件或知识库时，可以把本包作为工作文档参考；这不等同于自动触发或宿主导入认证。没有 Python 工具时，主体规则仍可使用，脚本检查标记为 NOT_RUN。

## 自然触发示例

```text
优化这段提示词。
这个 Prompt 为什么总跑偏？
保留功能，把它压到指定长度。
让这份提示词更专业，但不要用术语装饰。
把它迁移到我指定的模型。
给这个 Agent 加上工具失败恢复和停止条件。
对比这两版提示词，别只靠自我打分。
```

已有提示词上下文中，“改一下、再专业点、压一压”即可表达需求。没有提示词上下文时，普通内容修改不会被强行改成提示词设计。触发召回取决于宿主的技能发现能力，示例不是跨平台召回率保证。

## 核心能力

- 七种模式：NEW、UPGRADE、DIAGNOSE、COMPRESS、MIGRATE、AGENT、EVALUATE。
- 四种路由：FRAMEWORK_FIRST、MATERIAL_FIRST_INDUCT、MATERIAL_FIRST_EXECUTE、HYBRID。
- 六类输入诊断：概念、角色/受众、方法、材料、规格、范例。
- 三类结果：语域符合度、方法与论证质量、执行结果。
- 多轮状态：最新有效状态卡、合法需求替代、事件回锚、预算与去重。
- 对照评测：T0–T4、去范例、概念白话、格式变体、有/无回锚。
- 系统提示词标签契约：System Prompt 默认以 `<系统提示词>` 为根，内部使用成对语义标签，不用 Markdown 标题。

## 文件结构

```text
llm-whisperer-pro/
├── SKILL.md
├── README.md
├── references/
│   ├── register-field-methodology.md
│   ├── register-field-knowledge.md
│   └── 其他任务路由、契约、安全、评测与来源文件
├── assets/           提示契约、状态卡与合成实验输入
└── scripts/          格式校验、T0–T4 与 C/F/R 实验构造
```

主文件保留高频路由和关键边界；详细方法与知识按需加载。来源标题、SHA-256、编译映射和未采纳断言记录在 [来源与使用范围](references/sources-and-scope.md)。

## 系统提示词固定格式

当目标产物是 System Prompt、系统提示词或系统级 Agent 指令时，Pro-Max 强制输出标签化正文：

```text
<系统提示词>
<身份定位>...</身份定位>
<核心目标>...</核心目标>
<执行规则>...</执行规则>
<输出规范>...</输出规范>
</系统提示词>
```

标签按任务增删，但必须成对闭合、同级唯一、内容非空；不得用 `#`、`##` 作为内部章节。用户指定其他根标签或要求 JSON/API 传输时，仍保留标签化正文。

## 可选脚本

需要 Python 3.10+，仅使用标准库，不联网、不调用模型、不读取凭据：

```bash
python scripts/validate_prompt.py prompt.md --format markdown
python scripts/validate_prompt.py response.json --format json --profile ready --report json
python scripts/validate_prompt.py system-prompt.txt --format system-prompt --profile ready
python scripts/build_eval_variants.py assets/evaluation-input.example.json --output-dir ./eval-plan
python scripts/build_ablation_plan.py assets/ablation-input.example.json --family components --output-dir ./component-plan
```

详细参数见 [脚本说明](references/scripts.md)。脚本不会执行待分析提示词中的命令。

## 验证边界

DESIGN_REVIEW 是规则审查；STATIC_ONLY 是程序检查；MODEL_TESTED 才是具体模型运行证据。格式通过不证明事实正确、执行稳定、回锚有效或跨平台兼容。实验计划生成不等于实验完成。

生产包不包含测试日志、运行产物、缓存、截图或旧副本。验证材料单独提供，不应放入技能自动加载目录。

## 直接使用示例

```text
优化这个多轮提示词：原来给专家看，现在给新手看；只用附件的限制不变。
把术语、方法和事实问题分开诊断；需要时生成去范例和有/无回锚的配对评测。
没有真实模型运行就保持 NOT_RUN。
```

© 2026 PAISHU. All rights reserved.
