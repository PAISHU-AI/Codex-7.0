# Example 02 · 直接模式 · 用户裸 brief 直送 Gamma

> **场景**:用户没走 ppt-master,直接给一段构思,要求落盘 Gamma。
> **演示重点**:E01 信息充分度门如何用 ≤2 问完成补齐,无主题映射时如何走文本兜底。

---

## 一、用户输入

> "帮我用 Gamma 做一份新员工 onboarding 介绍,大概 12 页,公司名 Pebble Labs,要现代极简感,导出 PDF"

## 二、E01 决策(静默执行)

**信息充分度门扫描**:
| 字段 | 状态 | 备注 |
|---|---|---|
| 主题/目标 | ✅ | 新员工 onboarding |
| 受众 | ✅ | 新员工(隐含) |
| 长度 | ✅ | 12 页 |
| 调性 | ✅ | 现代极简(隐含 modern/clean) |
| 语言 | ⚠️ | 未明确 |
| 内容来源 | ❌ | 缺核心要点 |
| 导出 | ✅ | PDF |

**触发追问(2 问上限)**:

> 两个细节确认下,然后开干:
> 1. **Onboarding 想覆盖哪些模块?**(任选/补充):公司故事 / 文化价值观 / 团队架构 / 工具与流程 / 第一周路径图 / 福利与制度
> 2. **中文还是英文?**

用户回:"公司故事 + 文化 + 团队架构 + 第一周路径,中文"

**E01 锁定契约**:

```yaml
source: "direct_brief"
ppt_master_version: null
stage_completed: null
text_mode: "generate"           # ← 无 ppt-master 脚本,Gamma 自己扩写

input_text: |
  为 Pebble Labs 新员工制作 onboarding 介绍,共 12 页:

  - 1-2 页:Pebble Labs 公司故事(成立背景、使命、当前阶段)
  - 3-4 页:文化与价值观(求实、共建、长期主义)
  - 5-7 页:团队架构(产品、工程、设计、运营、市场五大块)
  - 8-11 页:新员工第一周路径图(Day1 入职手续、Day2 系统配置、
            Day3 业务了解、Day4 团队融入、Day5 第一个小任务)
  - 12 页:欢迎语 + 联系人

  风格:现代极简,留白充足,少装饰,克制配色。

format: "presentation"
num_cards: 12
audience: "new hires"
tone: "warm, professional, modern"
language: "zh-cn"
export_target: ["gammaUrl", "pdf"]
dimensions: "16x9"               # 默认值,用户未指定
```

## 三、E02 主题映射

**用户表达**:"现代极简感" → 无 ppt-master paradigm 锚点 → 走 mapping-table 反查。

```yaml
查 mapping-table:
  "现代极简" → 候选 paradigm: T01 Apple / T03 Linear / T15 Editorial Mono

调 Gamma:get_themes() → 全量主题,扫描 keywords:
  匹配 "minimalist" / "modern" / "clean" → 候选 themeId 三个

裁决:
  优先 confidence "approximate" 的 "Linear-style" themeId
  无原生 themeId 高度吻合 → 降级为 text fallback

ThemeBinding:
  themeId: null                     # ← 不绑定具体 themeId
  confidence: "fallback"
  fallback_instructions: |
    [Aesthetic] modern minimalist · ample whitespace · grayscale primary +
    one restrained accent (deep blue or warm gray) · sans-serif typography ·
    no decorative elements · Linear/Notion-style cards · max 3 colors total.
  source_paradigm: "T03 Linear-style (text-only)"
  audit_note: "无 themeId 强匹配,走 additionalInstructions 文本兜底"
```

## 四、E03 编译参数

```json
{
  "inputText": "为 Pebble Labs 新员工制作 onboarding 介绍,共 12 页:\n\n- 1-2 页:Pebble Labs 公司故事...\n(完整 brief)",
  "textMode": "generate",
  "format": "presentation",
  "numCards": 12,
  "cardOptions": { "dimensions": "16x9" },
  "imageOptions": {
    "source": "noImages"
  },
  "textOptions": {
    "audience": "new hires at Pebble Labs",
    "tone": "warm, professional, modern",
    "language": "zh-cn",
    "amount": "medium"
  },
  "additionalInstructions": "[Aesthetic] modern minimalist, ample whitespace, grayscale primary + one restrained accent (deep blue or warm gray), sans-serif typography, no decorative elements, Linear/Notion-style cards, max 3 colors total. [Layout] Hero opening for company story, vertical timeline for first-week path, organizational chart for team structure. [Avoid] clip art, gradient overlays, decorative emojis, stock corporate imagery.",
  "exportAs": "pdf"
}
```

**协同校验**:
- ✅ generate + additionalInstructions 含完整美学指令(无 themeId 时这里负重)
- ✅ numCards=12,在 1-60 范围
- ✅ inputText ~400 字,极轻
- ✅ imageOptions.source=noImages,未启用 Gamma 生图;静态视觉另走 GPT-Image-2 体系
- ✅ language=zh-cn 与 audience 匹配

## 五、E04 调用与形态检测(v1.0.1)

```
[T=0]   告知用户:"已开始生成,通常 1-2 分钟,会消耗一定 credits"
        调 Gamma:generate(payload)
[T≈60s] 响应返回 → 检测形态
        ├─ 形态 A:响应直接含 gammaUrl → 进交付(常态)
        └─ 形态 B:仅含 generationId → 短轮询(本例未触发)

        响应中按 E04 §八优先级提取字段:
          gammaUrl  : "https://gamma.app/docs/Pebble-Labs-Onboarding-mno456"  ✓
          下载链接   : <按 exportUrl / exports[].url / downloadUrl 顺序试探>
          credits   : <若响应含字段则提取,否则告知用户以工作区为准>
```

## 六、E05 质检与交付

**Happy path 质检**:
- ✅ gammaUrl 完整
- ✅ 下载链接已按容错优先级提取
- ✅ credits 处置规范(有则报,无则不报)
- ⚠️ themeId fallback 已记录(用户首次预览时若不满意,可重新指定)

**最终交付文案**(v1.0.1 模板):

> ✅ 已为你生成完成
>
> 📎 **在线查看**:https://gamma.app/docs/Pebble-Labs-Onboarding-mno456
> ⬇️ **下载 PDF**:<响应中提取的下载链接>
> ⏱️ 下载链接是签名 URL,约 7 天后失效,请尽快保存
>
> 💳 本次消耗的 credits 以 Gamma 工作区显示为准
> 🎨 主题:文本兜底(Linear-style 极简)——Gamma 主题库无完美匹配
>   如果对视觉不满意,可在 Gamma 编辑器内一键换主题,或告诉我具体偏好(更冷/更暖/更深色)我重新生成
> 📄 生成 12 页,16:9

---

## 七、关键洞察

**这个范例展示了三件事**:

1. **直接模式 ≠ 信息可缺**——E01 仍走信息充分度门,**缺关键模块就追问**,但严守 ≤2 问上限。问题问得准比问得多重要。

2. **textMode = generate 是默认**——无 ppt-master 脚本时,inputText 只给纲要,Gamma 自己扩写每页。这是 Gamma 最被设计的工作方式。

3. **无 themeId 时,additionalInstructions 是唯一抓手**——把美学翻译成 Gamma 听得懂的英文设计指令(色彩/版式/避免项三段式),宁愿啰嗦也别空着。文本兜底不是降级,是另一条达到目的的路。

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName>
