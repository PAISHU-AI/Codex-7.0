# Agent Eyes｜Agent 的系统“眼睛”

版本 **1.0.0**。交付类型：**通用 Agent Skills 格式候选包**。这不是眼睛图片、截图驱动、监控服务或完整自主 Agent；它定义如何只读观察获准环境、提供来源证据、表达盲区并把结果交给上层规划器。

## 使用入口

解压后保留 `agent-eyes/SKILL.md` 与同级资源的相对结构。通过目标宿主实际支持的方式添加此目录。未指定平台，因此不提供未经核实的专有安装路径，也不声称上传 ZIP 后就自动生效。本包没有自动安装/发布脚本。

宿主已加载后可直接发出：

> 使用 agent-eyes，只读观察我提供的当前页面截图与可访问页面状态。确认可见的错误信息和任务状态，区分事实、推断与未知；每条事实给出证据定位。不要点击、输入、提交或修改任何内容。输出 observation JSON；没有可读材料或工具时明确报告 blocked。

真实任务应提供实际材料或授权目标。还可使用 [输入模板](assets/request-template.json)。模板中的示例目标须按实际场景替换；`_template_note` 仅供填写者理解，不是输出 Schema 的字段。

希望人读输出时加：“使用人读模式”。默认机器输出是 [本包 JSON Schema](assets/observation.schema.json)，不是 Agent Skills 标准强制输出格式。

## 五类输入，一种交接

可处理宿主真实提供的屏幕/图像、网页/DOM、文件、日志/工具回执、系统或服务状态。没有对应入口的类别就是盲区。内容/截图不自动带来实时性，工具目录不自动带来账户访问权限。

最终交接包括观察状态、范围、能力、来源、证据、事实、推断、未知、变化、风险和下一次观察建议。执行标志固定 `none`。上层要采取行动仍需独立授权与执行机制。

## 依赖和可复核命令

只使用说明协议：不需要 Python，只需要宿主能加载 Skill 并提供相应读取能力。

运行确定性校验器：Python 3.10+ 与 `jsonschema==4.26.0`。代码使用 3.10+ 语法，但本轮仅在 Python 3.13.5 / jsonschema 4.26.0 上实测；不宣称已覆盖所有版本或系统。安装依赖只能在用户许可的环境里进行；当前交付过程使用已安装依赖，未联网安装。

在解压后的 `agent-eyes` 目录中运行：

```bash
# 仅当依赖缺失，且宿主允许安装时运行：
python -m pip install -r requirements.txt

# 校验一个虚构完整快照：
python -B scripts/validate_observation.py assets/examples/observed.json

# 校验需要真实基线的变化快照：
python -B scripts/validate_observation.py assets/examples/changed.json --previous assets/examples/baseline.json

# 校验无工具与部分完成的降级结果：
python -B scripts/validate_observation.py assets/examples/blocked.json
python -B scripts/validate_observation.py assets/examples/partial.json

# 运行程序回归测试；测试写入自己的临时目录，不修改样例：
python -B -m unittest discover -s tests -v
```

程序默认只读取输入 JSON 与随包 Schema，结果打印到标准输出。不获取截图、不访问网络、不打开证据引用、不运行来源脚本、不读取环境变量，不写回目标 JSON。退出码 0=结构与部分一致性通过；1=观测契约无效；2=输入、依赖、Schema 或运行环境错误。CLI 参数错误遵循 argparse 的帮助与退出码行为。

输入是明确指定的 UTF-8 JSON 普通文件，最大 2 MiB、嵌套不超过 64 层；拒绝重复键、NaN、Infinity、数值溢出与直接输入符号链接。路径上级目录的信任与并发修改隔离由宿主负责，校验器不是任意不可信文件系统的安全沙箱。

## 校验能做和不能做什么

能检查：字段类型、必要字段、ID 唯一性、事实/证据/来源引用、状态与阻塞项一致性、受限时间格式及年龄窗口、图片框边界、基线 ID 和范围、列出变化的值与引用。

不能证明：截图是否识别正确、证据是否真实、调用是否真的发生、权限是否有效、语义与覆盖是否一致、完整秘密是否已脱敏、是否漏报所有差异、来源是否可信或业务是否成功。Schema 合格的虚构材料仍可能通过，所以所有演示都明确标为虚构。

16 个行为验收场景保存在 [evals/cases.json](evals/cases.json)，全部 `not_run`。程序测试不等于模型行为测试；没有进行宿主导入或上层 Agent 联调。具体证据见 [验证报告](VALIDATION_REPORT.md)。

## 包内主要文件

| 路径 | 职责 |
| --- | --- |
| [SKILL.md](SKILL.md) | 唯一技能入口、触发与边界、有限观测流程。 |
| [观测协议](references/perception-protocol.md) | 输出字段、证据、时间、坐标、对比、状态。 |
| [宿主接入](references/tool-adapters.md) | 映射真实工具与判断只读副作用。 |
| [安全边界](references/source-policy.md) | 最小权限、不可信内容、脱敏和冲突处理。 |
| [来源记录](references/sources.md) | 2026-09-12 核查的一手来源与工程假设。 |
| [输入模板](assets/request-template.json) | 可替换的虚构输入示例。 |
| [Schema](assets/observation.schema.json) | 本包 observation v1.0.0 数据契约。 |
| [示例快照](assets/examples/observed.json) | 五种完整/降级/比对样例之一；目录内另含基线、变化、partial、blocked 和日志。 |
| [校验器](scripts/validate_observation.py) | 只读 JSON 结构与语义一致性检查。 |
| [依赖](requirements.txt) | 校验器和测试的已测试依赖。 |
| [回归测试](tests/test_validator.py) | 可执行程序测试；不是模型测试。 |
| [测试日志](tests/results.txt) | 本轮真实程序测试结果。 |
| [行为场景](evals/cases.json) | 触发、非触发、缺失输入、权限与对抗场景。 |
| [行为验收方法](evals/README.md) | 独立模型对照评估方法及未运行声明。 |
| [验证报告](VALIDATION_REPORT.md) | 格式、内容、程序、模型、宿主与打包分层记录。 |

## 关键限制

本 Skill 不自动连接用户电脑、浏览器或账户，不申请新权限，不安装到用户账户，不发布仓库。实时观察依赖真实读取入口；长期监控依赖独立调度系统。提示文本与工具提示注解不能替代宿主的权限、沙箱、网络和数据安全控制。

所有样例 ID、任务状态、时间、日志和输出均人工编写，仅用于说明与程序回归，不是对用户系统的实际观测。未包含此前生成的图片，未复制原工厂完整包或无关原文。没有为第三方来源新增许可证。
