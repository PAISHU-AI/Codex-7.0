# professional-cutout

中文专业抠图 Agent Skill：覆盖人物、复杂发丝／毛发／羽毛、透明材质、产品静物、复杂场景、手写文字和局部区域七类任务。

## 文件结构

```text
professional-cutout/
├── SKILL.md
├── README.md
├── requirements.txt
├── references/
│   ├── scenarios.md
│   ├── quality.md
│   └── sources.md
├── scripts/
│   └── validate_alpha.py
└── tests/
    ├── test_validate_alpha.py
    ├── behavior-cases.md
    └── validation-notes.md
```

## 使用

将完整 `professional-cutout` 目录放入支持 Agent Skills 的宿主所指定的技能目录，或按该宿主的导入方式加载。不同宿主的路径和启用方式以其实际要求为准。仅生成这些文件不等于已替你安装或启用 Skill。

在已加载此 Skill 的 Agent 中，上传原图并发出自然语言任务，例如：

```text
使用 professional-cutout，提取这张图左侧穿红衣服的人，保留背包和头发细节。
移除其他人物与背景，不补画出画部分。保持原画布，输出透明 PNG，另给黑底预览。
```

```text
使用 professional-cutout，提取这张手写稿的原笔迹，字形和位置不变。
文字改为白色，交付透明底主文件和独立黑底预览，不要 OCR 后重新排字。
```

```text
使用 professional-cutout，提取这只玻璃杯用于已提供的产品背景。
保留标签和可确认高光，阴影单独输出；说明哪些透射或折射只能近似。
```

真实处理需要宿主已提供可用的图像编辑、抠图或分割能力。Skill 本身不含抠图模型、模型权重、API 密钥，也不自动购买服务或授权外部上传。仅编写或讨论 Skill 不需要原图。

## 结构校验脚本

此脚本只检查 PNG 和 Alpha，**不执行抠图，也不判断发丝、白边或玻璃是否处理正确**。

在经允许的软件环境中安装依赖：

```bash
python -m pip install -r requirements.txt
```

从本目录执行：

```bash
python scripts/validate_alpha.py path/to/subject.png --require-rgba --require-clear
python scripts/validate_alpha.py path/to/subject.png --expect-size 3000 4000 --output path/to/new-qa.json
```

`path/to/...` 与尺寸须换成实际文件和任务数据。默认只读图片；指定 `--output` 时创建一个新 JSON，不覆盖图片或已有报告。

检查范围：静态、最高 8-bit PNG；支持识别 RGBA、LA、调色板与颜色键的实际透明。16-bit 和动画输入被明确拒绝，避免静默损失精度或只检查首帧。默认上限为 4000 万像素，保留 Pillow 的解压安全限制。

退出码 0：所选结构契约通过；1：契约失败；2：不支持的输入或运行错误。报告始终标记视觉质量为 `not_assessed`。缺少 Python 环境时，Agent 可使用真实可用的等效文件检查工具，但不得伪造检查结论。

## 测试

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

详见 `tests/validation-notes.md`。合成文件测试不代表真实图片抠图效果；行为用例已定义，但未执行独立 Agent 行为评估。
