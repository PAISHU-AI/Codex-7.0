# 颜色调整 · 通用执行版 2.0.1

将真实主图、目标与保护范围转换为可执行、可验收的颜色调整任务。入口是 [SKILL.md](SKILL.md)。保留 14 类能力、CPU 参考执行器与 2.0 配方，不依赖 ComfyUI、GPU 或验收证据包。

## 安装什么

日常使用只加载 **color-adjustment-pro** 目录。安装包没有测试卡、蒙版 PNG、渲染结果、效果对照图或完整运行日志；保留运行所需的代码、参数注册表、JSON Schema、9 份配方、参考规则、测试源码和验收摘要。

`color-adjustment-pro-v2.0.1-evidence.zip` 是单独的可选验收存档。不要把它安装为 Skill，不要合并到 Skill 目录。没有该证据包，日常调色与本包回归测试仍可运行；只有使用原发行素材复跑完整图像验收时才需要其中的 fixtures。

在宿主中按其真实导入方式加载整个 Skill 目录；未实际测试的宿主不宣称认证。Skill 文本不能凭空获得看图、编辑、文件或执行权限。

## 智能体调用

```text
使用颜色调整 Skill 处理我本轮上传的主图。
只把背景调得略冷，保留主体、文字、构图和透明度；不要换背景内容，
不要加辉光、颗粒或模糊。先核验主图、真实蒙版和工作基准，
选择实际可用且满足保护要求的执行器，处理后检查保护区并交付真实图片。
缺素材、工具或蒙版时不要假装已完成；结果写到 Skill 目录之外。
```

## 本地 CPU 执行

依赖仅在用户授权时安装：

```bash
python -m pip install -r requirements.txt
python scripts/color_tool.py validate assets/recipes/cool-background.json
```

下列 `../input/main.png`、`../input/background-mask.png` 是用户素材路径示例，**不是包内已有文件**。运行前替换为真实主图与同尺寸 L 模式蒙版，并核验颜色策略：

```bash
python scripts/color_tool.py apply ../input/main.png --recipe assets/recipes/cool-background.json --mask ../input/background-mask.png --input-color untagged-srgb --out ../color-job-001
python scripts/color_tool.py verify-run ../color-job-001
```

输出目录必须不存在；PNG/JPEG 输入范围和 ICC 处理见 [脚本说明](scripts/README.md)。实际处理用户图片仍然会生成 result.png、基准图、差分图和报告，但它们属于包外作业，不属于安装资源。

## 文件职责

| 文件/目录 | 职责 |
|---|---|
| SKILL.md、references/ | 工作合同、14 项操作、保护、接入、质量、示例及来源 |
| assets/ | 参数注册表、2.0 Schema、9 份配方、历史迁移记录；全部为文本 |
| scripts/ | 配方校验、CPU 调色、图片读写和可选完整验收器 |
| tests/ | 回归测试源码；小样在临时目录生成，不需要外部证据包 |
| evals/behavior-cases.json | 未运行的独立模型行为验收场景 |
| evals/VALIDATION.md | 本发行验收摘要，不附历史或当前渲染图片 |
| MANIFEST.sha256 | 安装成员哈希，排除自身；不是数字签名 |

## 验证与限制

结果见 [验收摘要](evals/VALIDATION.md)；完整复验命令见 [脚本说明](scripts/README.md)。2.0.1 修正发行结构与验收素材路径；2.0 配方和调色算法不变，正常 apply 命令不变。旧版完整验收命令新增必填 `--fixtures`。详见 [迁移说明](references/migration.md)。

CPU 支持声明范围内的 8 位 PNG/JPEG 静态图，输出带 sRGB ICC 的 RGBA PNG；RAW、HDR、16 位图、视频、印刷色准及第三方智能体宿主不属于本次已验证范围。验收图片来自合成素材，不能替代真实照片和具体视觉目标的验收。
