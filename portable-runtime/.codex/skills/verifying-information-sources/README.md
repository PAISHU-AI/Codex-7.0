# 信息／信源／证据验证 Skill

版本：1.0.0 · 编写日期：2026-09-12 · 语言：中文执行说明，英文机器字段。

## 定位

把“看到一条信息”与“允许把它作为事实使用”分开。默认处理关键主张、原始来源、证据对应、独立性、时效、反证与引用准确性，并给下游 Agent 明确的使用限制。

它不是搜索引擎、付费内容解锁器、图像取证软件、事实数据库或专业执照。可用能力取决于宿主实际提供的工具和权限。

## 文件

```text
verifying-information-sources/
├── SKILL.md
├── README.md
├── references/
│   ├── evidence-rules.md
│   ├── output-contract.md
│   └── methodology-sources.md
├── assets/
│   ├── report.schema.json
│   ├── example-report.json
│   └── example-input.txt
└── tests/
    ├── acceptance-cases.md
    ├── validate_package.py
    └── validation-results.json
```

`SKILL.md` 是主入口；详细规则按需加载。JSON Schema 是输出契约，不是事实核验程序。示例数字全部为合成输入。

## 使用

把整个 `verifying-information-sources` 文件夹放入目标宿主支持的 skills 目录，按宿主方式启用。目录名与 YAML 的 `name` 保持一致。不要把参考文件拆散，或仅导入标题而遗漏主正文。本次仅生成文件，没有修改任何 Agent 的安装状态。

支持通用文件读取的 Agent 可以直接读取 `SKILL.md`，在需要时读取相对路径文件。没有网络访问时，仅能核查给定材料的可验证部分，不应宣称获得最新外部事实。

示例调用：

```text
使用 verifying-information-sources 核验下面这段内容。
mode: standard
output: human
请把“来源声称了什么”和“证据实际证明了什么”分开，
保留主张—证据—来源的对应关系，并列出未核查内容。

待核内容：粘贴文本或提供材料。
```

机器使用场景可指定 `output: json`，按 `assets/report.schema.json` 消费结果。下游必须尊重 `use_policy`，尤其不能把 `hold` 写成已证实事实，也不能删除 `qualified` 的适用条件。

## 验证状态

静态验证覆盖：文件与 YAML 结构、内部资源引用、JSON Schema、自带合成示例、ID 引用一致性，以及若干应拒绝的结构性错误。

行为验收另见 `tests/acceptance-cases.md`。本包没有已执行的跨模型行为实验，没有基线／实验组运行数据，也没有真实性准确率或提示注入防护成功率。24 个场景处于待执行状态；静态验证通过不得被描述为这些场景已通过。

## 重跑静态验证

仅重跑测试脚本需要 Python，以及当前环境中可导入的 `PyYAML` 和 `jsonschema` 包。使用 Skill 的文字流程不要求这些依赖。测试脚本不访问网络，不执行待核材料中的内容。

在本目录运行：

```bash
python tests/validate_package.py
```

检查通过后脚本更新 `tests/validation-results.json`。若依赖缺失，会明确报错并退出，不会伪造通过状态。

## 方法来源

格式参考 Agent Skills Specification；方法参考 AFP Fact Check、Crossref Crossmark、C2PA 和 OWASP 的相关一手说明。具体链接、参考范围和边界见 `references/methodology-sources.md`。本包不是这些机构的官方产品。
