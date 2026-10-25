# CPU 执行与复验

## 环境

本次实测 Python 3.13.5，库版本固定在 requirements.txt。CPU 渲染依赖 Pillow、NumPy、SciPy；无 ComfyUI、CUDA、GPU、模型账户或网络调用。使用带 Python 3.13 的隔离环境复现；其他 Python/系统组合需要重新验证，不宣称全部支持。

仅在用户授权的环境中安装依赖，脚本本身不自动安装：

```bash
python -m pip install -r requirements.txt
# 仅开发/复验时需要额外测试依赖
python -m pip install -r requirements-test.txt
```

## 命令入口

在解压后的 color-adjustment-pro 目录执行，或使用脚本的实际完整路径；脚本自身的资源定位不依赖作者机器。`../input/main.png`、`../input/background-mask.png`、`../input/protect-mask.png` 是用户素材路径示例，并非包内已有文件；执行前替换为实际存在并核验过的主图及蒙版。

```bash
python scripts/color_tool.py --help
python scripts/color_tool.py list
python scripts/color_tool.py inspect ../input/main.png
python scripts/color_tool.py validate assets/recipes/gentle-curve.json
python scripts/color_tool.py apply ../input/main.png --recipe assets/recipes/gentle-curve.json --input-color untagged-srgb --out ../curve-job-001
python scripts/color_tool.py verify-run ../curve-job-001
```

局部修改：

```bash
python scripts/color_tool.py apply ../input/main.png --recipe assets/recipes/cool-background.json --mask ../input/background-mask.png --input-color untagged-srgb --out ../background-job-001
```

全局调整但额外硬保护某区域：

```bash
python scripts/color_tool.py apply ../input/main.png --recipe assets/recipes/natural-warm.json --protect-mask ../input/protect-mask.png --input-color untagged-srgb --out ../protected-job-001
```

有真实嵌入 RGB ICC 的用户图片应在授权转换后选择 `--input-color icc-to-srgb`。无 ICC 才可明确采用 untagged-srgb 假设。独立证据包中的测试卡无 ICC，不能直接拿它跑 icc-to-srgb；完整验收器会在包外输出目录生成带 ICC 的测试输入。

## 输入与副作用

主图最多 50 MiB、8,000,000 像素、单边 16,384。JSON 最多 1 MiB、32 步；双边与旋转采样另有计算预算。超过限制直接失败，不自动缩小图像、改变色域或删除输入。

不接受路径中的符号链接、不下载远程素材、不执行用户 JSON/元数据中的代码、不读取环境密钥。编辑与保护蒙版必须是同尺寸的 8 位 L PNG，无 ICC、透明色或方向变换；不能自动旋转/缩放蒙版来“凑尺寸”。

输出必须是 Skill 源目录之外的全新目录，父目录已存在；既有文件和目录均不覆盖。校验和渲染完成前不创建输出。输出写入中发生错误，仅清理本次创建的未完整作业目录；不会删除原图。文件系统同时被恶意修改的环境不在安全认证范围内。

## 实际输出

baseline.png 是授权标准化后的比较基准；result.png 是实际处理结果；effective-mask.png 是真正使用的灰度权重；difference.png 是未拉伸的 RGB 最大绝对差图；recipe.json 保存补齐默认值后的配方；report.json 记录输入哈希、步骤、环境、保护统计、裁切风险及文件哈希。

channels 操作另外产生 channel-R.png、channel-G.png、channel-B.png、channel-A.png；它们为灰度诊断数据，不是四张带原透明度的彩色图片。主图仍保持正常图像。

apply 在保存后调用 verify-run 重读磁盘产物并复算；report.json 中 `saved_files_reverified=true` 表示这一实际复核完成。报告不包含自己的自引用哈希。哈希用于完整性检查，不是密码学签名。

## 退出码

0：该命令声明的操作完成；apply/verify-run 的技术断言通过，但视觉状态仍可能 not_run。

2：参数、配方、依赖、路径、读取、颜色管理或运行错误；命令没有被视为成功。

3：图片已渲染但技术 QA 失败；候选和失败报告保留，不是已批准的最终图。

验收器另外用 1 表示至少一个场景未达到预期。所有命令都会输出可读错误；不能吞掉退出码只看文件存在。

## 复验

安装包中的回归测试可独立运行，不需要下载证据包；小样只在 pytest 临时目录生成：

```bash
python -m pytest tests -q
```

完整图像复验另需外部素材。将可选 `color-adjustment-pro-v2.0.1-evidence.zip` 解压，使其中的 `color-adjustment-pro-v2.0.1-evidence` 目录与 Skill 目录并列。运行：

```bash
python scripts/run_acceptance.py --fixtures ../color-adjustment-pro-v2.0.1-evidence/fixtures --out ../color-acceptance-001
# 仅单操作冒烟，不替代完整验收
python scripts/run_acceptance.py --fixtures ../color-adjustment-pro-v2.0.1-evidence/fixtures --out ../curve-smoke-001 --only-operation curves
python scripts/color_tool.py verify-run ../color-acceptance-001/jobs/operation-curves
```

`--fixtures` 必须明确指向 Skill 之外的目录；完整验收要求包含 `test-card.png`、`background-mask.png` 与 `protect-mask.png`。也可使用独立审查过的同名合成素材，但结果不能再宣称与发行素材逐像素一致。验证器先检查主图和蒙版，再创建输出；缺素材、损坏蒙版、符号链接或试图写入素材目录时失败，不把不完整执行当成验收通过。

`--out` 必须是 Skill 目录和 fixture 目录之外的新目录。旧版不带 `--fixtures` 的命令现在明确报错；不会查找、下载或重建包内历史图片。输出目录中保留本轮输入派生件与完整作业证据，不写入安装目录。

完整验收仍为 14 项操作、9 个配方和保护蒙版、空间蒙版、ICC、JPEG、1536×1024 多步链路 5 个专项，共 28 个图片作业。测试是 CPU 程序验收，不是独立语言模型测试或宿主导入认证。结果摘要见 [验收摘要](../evals/VALIDATION.md)。
