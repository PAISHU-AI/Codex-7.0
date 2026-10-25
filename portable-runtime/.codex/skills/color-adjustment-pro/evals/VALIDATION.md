# 验收摘要 · 颜色调整 2.0.1

核查日期：2026-09-18。发行标识：`color-adjustment-pro`；版本：`2.0.1`；配方协议仍为 `2.0`。

本修正版分离安装资源与验收存档，不改变调色算法。安装包没有任何 PNG/JPEG 等图片、完整运行日志或历史图像作业；测试源图与全部渲染证据位于可选独立证据包。日常调色和安装包内回归测试不依赖该证据包。

## 打包前已执行的检查

| 层级 | 结果 | 实际范围 |
|---|---|---|
| A 格式与资源 | passed | UTF-8、frontmatter、目录标识、版本、Schema、配方、Python 语法与文档本地链接；发行边界检查不允许图片或内嵌验收存档 |
| B 内容审查 | passed（作者自审） | 素材/产物包外存放、主图路径示例、可选证据包、不覆盖源文件、兼容范围与缺素材分支；不是独立专家认证 |
| C 程序回归 | passed | 分组运行 126 项原调色回归与 18 项结构/发行回归，共 144 项，失败、错误、跳过均为 0 |
| C 实际图像作业 | passed | 14 项操作、9 份配方、5 项专项，共 28 个作业；使用从原包只读移出的相同合成输入 |
| C 与 2.0.0 比较 | passed | 28 张实际输出与原包保存结果 RGBA 逐像素一致；不以 PNG 编码字节代替像素比较 |
| D 独立模型行为 | not_run | 原 16 个行为场景保留为 not_run，不将程序测试冒充模型对照测试 |
| E 智能体宿主导入 | not_run | 未在第三方宿主实际导入、调用；不能宣称所有平台认证 |
| F 最终 ZIP | 见包外发行记录 | 最终归档的成员、CRC、独立解压、重新运行及 SHA-256 在冻结归档后核验；记录不写回归档，避免哈希自引用 |

28 个图像作业相对各自明确 baseline：保护区变化总数 0，Alpha 变化总数 0。最大测试图为 1536×1024；最大新增端点裁切比例为 0.00011218994778067886，约 0.01122%。这些不是色差测量、审美评分或性能认证。

数值核心 `color_core.py`、配方校验 `recipe.py`、原 `test_color.py` 与全部 12 份 assets JSON 均与 2.0.0 逐字节一致。`color_tool.py` 仅将报告的 skill_version 改为 2.0.1；完整验收器新增显式外部 `--fixtures` 参数和创建输出前的输入检查。

## 可重复运行

在 Skill 目录，依赖安装获得授权后，按本次实际分组运行：

```bash
python -m pytest tests/test_color.py -q -p no:cacheprovider
python -m pytest tests/test_distribution.py tests/test_package.py -q -p no:cacheprovider
```

上述测试仅在临时目录创建小样，不需要下载证据包。完整图像复验需要独立素材：

```bash
python scripts/run_acceptance.py --fixtures ../color-adjustment-pro-v2.0.1-evidence/fixtures --out ../color-acceptance-new
python scripts/color_tool.py verify-run ../color-acceptance-new/jobs/operation-curves
```

输出目录必须不存在，且位于 Skill 与 fixture 目录之外；详细说明见 [脚本说明](../scripts/README.md)。

## 证据与限制

完整证据另存 `color-adjustment-pro-v2.0.1-evidence.zip`。最终两个 ZIP 的字节大小、SHA-256 和独立解压结果见包外 `color-adjustment-pro-v2.0.1-RELEASE-VERIFICATION.json`；此文件不是安装前置条件，也不是数字签名。

本次环境：Python 3.13.5、Pillow 12.3.0、NumPy 2.3.5、SciPy 1.17.0、pytest 9.0.2、PyYAML 6.0.3、jsonschema 4.26.0。测试素材为合成卡，未新增真实照片审美或语义蒙版评估。独立模型行为、第三方宿主、RAW/HDR/16 位图、视频和印刷色准保持未验证；不能外推为已通过。
