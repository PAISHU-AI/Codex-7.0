# PAISHU提示词工程痕迹守门员

PAISHU 当前全局安装按语义触发；具体 Host 适配与执行边界以 `references/PAISHU_RUNTIME_ADAPTER.md` 为准。

版本1.0.0。机器标识：`paishu-prompt-trace-guard`。

## 用途
在迭代内容时清理依赖制作过程或聊天历史的口吻，并检查有没有误删信息、改弱规则或扩大修改范围。支持自动进入检查；不要求每次实际改字。正式版本、来源、测试状态、教学例子、审计和迁移要求不因出现工程术语而被删除。

## 安装与常态触发
让宿主能够发现本目录的`SKILL.md`。目录放置、技能导入和常驻规则位置由宿主实际支持决定。本包不自动安装、不改用户账户配置。
将[宿主规则](assets/HOST_RULES.md)添加到宿主真正支持的系统/项目常驻指令中，保留已有规则；只安装Skill时由宿主按任务相关性决定加载，不能保证每次迭代都执行。需要不可绕过的交付门时，在宿主工作流的交付节点显式调用并检查结果，具体接入见[触发接入](references/trigger-integration.md)。

自然请求：“把这份规则更新一下，其他保持不变。”或“清理正式稿中的迭代痕迹，不要删减有效内容。”
仅审查请求：“检查是否有制作口吻和删多改多，只报告，不改文件。”

## 内容与文件支持
主协议可用于文本、提示词、Skill、代码注释、结构化配置、文档、表格、演示、PDF、图像文案和压缩包中的内容。不同格式需要对应真实工具；通用本地程序只对UTF-8的`.md/.txt/.rst/.adoc`执行精确字节补丁，对其他文件只做快照/保留比对，不声称能无损编辑任意二进制格式。

## 本地程序
Python 3.10+，仅标准库；不安装依赖、不调用模型或网络。无Python时仍可按协议审查，但不能声称完成脚本校验。完整参数和范围约束见[CLI契约](references/cli-contract.md)。

```bash
python /path/to/paishu-prompt-trace-guard/scripts/trace_guard.py snapshot --root /work/B1 --out /work/baseline.json
python /path/to/paishu-prompt-trace-guard/scripts/trace_guard.py scan --root /work/B1 --out /work/scan.json
python /path/to/paishu-prompt-trace-guard/scripts/trace_guard.py preview --root /work/B1 --baseline /work/baseline.json --scope /work/scope.json --plan /work/plan.json --out /work/preview.json
python /path/to/paishu-prompt-trace-guard/scripts/trace_guard.py apply --root /work/B1 --baseline /work/baseline.json --scope /work/scope.json --plan /work/plan.json --dest /work/B2 --out /work/apply.json
python /path/to/paishu-prompt-trace-guard/scripts/trace_guard.py verify --root /work/B1 --baseline /work/baseline.json --scope /work/scope.json --plan /work/plan.json --candidate /work/B2 --out /work/verification.json
```

`/path/to/...`和`/work/...`为用户实际路径；不要直接照抄。B1为清理前目录，B2必须尚不存在且处于B1之外。先锁定范围、审查计划并确认语义；扫描结果不是可直接应用的计划。报告路径必须在输入和候选目录之外，不覆盖现有文件。

[合成原稿](assets/example-b1/note.md)、[示例基线](assets/example-baseline.json)、[示例范围](assets/example-scope.json)和[示例计划](assets/example-plan.json)只用于学习格式；不能套到其他资料。示例计划默认语义复核未执行，`apply`会阻止写入；完成实际复核后才记录真实状态。权限位会影响快照，复制到不同环境时需要重新快照与绑定。

## 保证范围
程序核对精确补丁之外的文件字节、文件集合、空目录和普通权限位；不验证所有者、ACL、扩展属性、文件时间、Office语义、语义等价或授权者身份。非文本格式要原生检查。共享写入环境、超出资源上限、符号链接、硬链接或不支持的编码应阻断相应执行分支，而非绕过检查。

## 交付与验证
安装包只含运行协议、方法、合成示例与程序。测试、行为验收场景、日志和报告在独立验证包中。没有模型或宿主实测的项目保持`not_run`。版本信息和此类边界是必要说明，不是应删除的痕迹。
