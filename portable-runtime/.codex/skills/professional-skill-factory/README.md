# 专业 Skill 生产工厂 3.0.0 · PAISHU Revision 2

把已经定义或需补齐的方法论编译成可发现、可执行、可验收的Skill，并生成真实ZIP。主入口为SKILL.md；本包不依赖额外系统提示词。用户另行要求独立提示词时才生成相应产物。

## 与另外两个 Skill 的关系

三目录分别为qixindongnian、human-ai-0to1-1to100、professional-skill-factory，版本均为3.0.0。起心动念处理问题候选，人机0→1形成/审查方法与受控执行，工厂负责最终Skill生产。Next-Read只按缺口读取；已有可靠SOP可直接生产，不必走全链。

按宿主文档分别注册三个目录，让模型能看到各入口的name/description及真实位置并能够读取文件。不规定必须同级安装，不自动修改账户、安装目录或发布仓库。仅保存ZIP不等于宿主已经加载；本交付没有声称具体宿主导入测试通过。

任何一个包可独立使用。同伴缺失或版本不兼容时保留文本交接与实际阻塞，不能宣称自动调用成功。详细协议与真实共享文件见SKILL.md的Next-Read入口。

## 包内职责

SKILL.md：本地生产流程、方法论门与跨Skill入口。
references/：生产规范、结构选择、行为评估、多 Skill 来源提炼、质量边界、来源、Next-Read协议与路由表。
assets/：可复用需求/技能/评估模板及虚构交接记录示例。
evals/：原行为场景和Next-Read场景，未进行独立模型运行者均为not_run。
scripts/：validate_skill.py、package_skill.py、validate_next_read.py、可选通用导航审核器 audit_next_read.py，以及仅在获授权构建根使用的 pipeline_state.py。
tests/：工具、三件套协议和迁入能力的程序回归，不是模型行为测试。
requirements.txt：Python本地工具的PyYAML依赖。

历史出包报告和单测日志不进入日常运行包；本轮实际结果与SHA-256由外置联合验证报告记录。

## 自然使用

“把这份SOP变成团队可重复使用的技能。”可直接启动，不要求固定词序或本工厂名字。

“只审查这个Skill，指出方法和结构漏洞，不改文件。”保持只读，即使委派给同伴也不得改包。

“给这只杯子写一句文案。”不是Skill生产，不启动工厂。

## 本地工具

Python 3.10+，PyYAML 6.x；实际测试环境在本轮外置报告中记录，不声称所有声明版本实测。
在本工厂根目录运行；仅在授权且确实缺依赖时安装。

```bash
python -m pip install -r requirements.txt
python -B scripts/validate_skill.py /path/to/reviewed-skill
python -B scripts/package_skill.py /path/to/reviewed-skill --output /path/to/dist/reviewed-skill-v3.0.0.zip
python -B scripts/validate_next_read.py --suite-dir /path/to/three-skill-parent
python -B scripts/validate_next_read.py --skill-dir /path/to/one-skill
python -B scripts/validate_next_read.py --packet /path/to/handoff.json
python -B scripts/audit_next_read.py /path/to/chained-navigation-skill
python -B scripts/pipeline_state.py verify --state /path/to/authorized-build-root/PIPELINE_STATE.json
python -B -m unittest discover -s tests -v
```

suite-dir只适用于主动指定的同级解压检查布局；并非宿主运行时必须同级。分布在不同根的部署按真实name定位。

validate_skill只读检查文本/语法/部分链接；package_skill先校验，以排他方式在源目录外创建ZIP，再检查CRC、路径、解压与哈希；validate_next_read检查套件与交接结构，不实际执行路由或鉴别授权真实性。失败返回非零退出码。详情见references/quality-gates.md。

## 迁移与授权

用三3.0.0替换同宿主中对应已启用版本；旧包按宿主的权威、精确退役和保留规则处理，本包不自动替换用户安装。同名多版本不明确时先停止自动跨Skill，不靠猜测选择。PAISHU Revision 2 将旧通用生成工具中仍需的结构选择、评估迭代、链式导航审核与多 Skill 来源提炼并入本工厂；三件套协议仍为 next-read/3.0。

保持原输入和执行证据可追踪；只读审查、发布门、人类裁决与外部动作授权始终独立。Next-Read不能提供宿主未授予的工具权限。
