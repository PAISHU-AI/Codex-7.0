# 工具无关的任务与配方协议

## 三层不要混用

“任务合同”记录用户目标和保护边界；“2.0 配方”是本包可校验、可执行的数学操作协议；“执行器调用”是目标工具当前真实 schema。前两者不授予权限，配方也不会自动变成任何应用的原生文件。

本包不是新发明的跨平台色彩标准。统一的是语义与交付合同，非所有工具的参数数值、算法与保存格式。适配器未验证的操作标记 unsupported / not_run，不猜接口。

## 任务合同字段

| 字段 | 要求 |
|---|---|
| mode | edit / recipe / prompt / diagnose / verify；按用户意图选择 |
| source | 当前真实文件或图片对象；记录本轮绑定，不用别名假装文件 |
| goal | 可观察变化；例如“背景相对偏冷，保留原有明暗关系” |
| scope | global 或实际对象/区域；有对象要求时需要蒙版能力 |
| preserve | 形状、文字结构、主体身份；严格色值或像素区域另列 |
| reference | 可选，仅授权的冷暖、层次、色域等，不迁移场景内容 |
| output | 实际可交付格式、尺寸、Alpha、工作/输出色域 |
| assumptions | 与已确认事实分开，不能把未知 ICC 推定为准确色域 |
| executor | 已发现的执行器、能力和验证状态 |
| acceptance | 处理前确定的保护基准、裁切容限与视觉目标 |

这是任务记录建议，不是发给外部工具的强制 JSON 字段。

## 可执行配方

```json
{
  "schema_version": "2.0",
  "name": "背景轻微偏冷",
  "scope": "mask",
  "steps": [
    {
      "operation": "color_adjustment",
      "parameters": {"temperature": -0.2}
    }
  ],
  "checks": {
    "max_new_clipped_fraction": 0.01,
    "require_change": true
  }
}
```

`schema_version` 必须是字符串 `2.0`；`name` 为 1–120 个非空字符；步骤数 1–32。`scope=mask` 必须同时提供编辑蒙版，global 模式不得夹带编辑蒙版；两种模式均可另给硬保护蒙版。原图和蒙版通过实际命令行文件参数传入，不在配方中嵌入路径、命令或远程下载地址。

未写出的参数补齐注册表中性默认值，而非旧软件预设。无效果基线不是推荐最终参数；例如 saturation=1 表示不变，temperature=0 表示不偏暖冷，gamma=1 表示不改变中间调。通道诊断不修改彩色主图。

验证器拒绝未知字段、未知操作、重复 JSON 键、布尔冒充数值、字符串数值、非有限数值、超范围参数以及不合法的曲线和色阶。不会执行配方文字或解释 Python、GLSL、shell。

`recipe.schema.json` 描述结构；黑白点顺序、曲线横坐标单调、非单调曲线授权、奇数旋转采样以及 channels-last 等跨字段规则由 `scripts/recipe.py` 继续验证。只通过 JSON Schema 不是完整语义验收。

## 蒙版与分支规则

编辑蒙版 M 为 0–255 的灰度；转换为 0–1 权重。硬保护蒙版中任何非零值令 M=0；Alpha=0 的位置也令 M=0。所有步骤在调整分支执行，最终只进行一次 `out = original + M × (adjusted - original)`，不在每一步重复羽化。

空间邻域操作以 Alpha×M 为采样权重；不将无效采样位置用黑色填补，而使用有效归一化或原位置回退。该策略改变了蒙版边缘附近的滤波结果，是本协议的保护语义；不宣称与某软件“先整图滤波再套蒙版”逐像素等价。

蒙版是数值遮罩，不是对象识别模型。灰色边缘会部分修改；要求绝对冻结的位置必须为有效蒙版 0，或被硬保护蒙版覆盖。不得把羽化区域称为完全不变。

## 输出与状态

CPU job 固定输出：baseline.png、result.png、effective-mask.png、difference.png、recipe.json、report.json；通道模式另有 channel-R/G/B/A.png。difference 为 RGB 最大绝对差的灰度原始数值，不是经过拉亮的宣传图。

`rendered=true` 仅说明生成了实际图片。`technical_status` 为 passed 或 failed；`visual_status=not_run` 默认保持，脚本不自动推断审美。人工/智能体真的看过输出时，在独立视觉记录中说明观察范围，不篡改机器报告假装机器具有视觉识别。

完整任务验收可以记录 approved / needs_review / blocked；只有目标效果和硬约束均满足才用 approved。文件哈希是完整性校验，不是数字签名，也不证明未被恶意重新签写。
