# Example 01 · 联动模式 · 从 ppt-master 接力到 Gamma

> **场景**:用户已用 ppt-master 完成 AI 客服 SaaS 路演 BP(走完 S1-S4),现要落盘 Gamma 并导出 PPTX。
> **演示重点**:握手协议如何让 ppt-master 的精细构思**完整传递**到 Gamma,不被覆盖。

---

## 一、上游产物(ppt-master 输出节选)

```yaml
# ppt-master S4 完成时的产物
scenario_engine: "E01 路演引擎"
target_audience: "种子轮投资人"
core_goal: "说服"
length_minutes: 8
narrative_framework: "SCQA"
core_message: "我们让中小企业用 1/10 成本拥有银行级别的 AI 客服"

theme_ref:
  ppt_master_theme: "红杉风"
  paradigm: "T05 Sequoia"
  color_dna:
    bg: "#FFFFFF"
    surface: "#F5F1E8"
    brand: "#8B0000"
    accent: "#0F0F0F"
    fg: "#1A1A1A"

slides_content:
  - page: 1
    full_script: "AI 客服赛道:已被验证的千亿市场。中小企业占 70% 客服支出,但只能用 5% 的预算。"
    layout_hint: "Hero Type"
  - page: 2
    full_script: "传统方案三难:贵(20 万/年起)、慢(部署 3 个月)、不准(意图识别 < 60%)"
    layout_hint: "对比矩阵"
  # ... 共 10 页
```

## 二、用户输入

> "把刚才那份 BP 用 Gamma 落盘,16:9,导出 PPTX 给我"

## 三、E01 决策(静默执行)

```yaml
source: "ppt-master"
ppt_master_version: "v3.2"
stage_completed: "S4"          # ← 已完成 S4 美学层
text_mode: "preserve"          # ← S3+ 强制 preserve(AP-02)

input_text: |
  ## Page 1: AI 客服赛道
  AI 客服赛道:已被验证的千亿市场。中小企业占 70% 客服支出,但只能用 5% 的预算。

  ## Page 2: 传统方案三难
  传统方案三难:贵(20 万/年起)、慢(部署 3 个月)、不准(意图识别 < 60%)

  # ... 共 10 页拼接

format: "presentation"
num_cards: 10
audience: "investors"
tone: "professional"
language: "en"
export_target: ["gammaUrl", "pptx"]
dimensions: "16x9"
```

**信息充分度门**:全过(用户已通过 ppt-master 给完信息)。
**询问次数**:0(无需追问)。

## 四、E02 主题映射

```yaml
查 mapping-table → "红杉风" → Gamma themeId 候选 "Sequoia"
调 Gamma:get_themes(query="Sequoia") → 返回 [{id: "theme_sequoia_xxx", name: "Sequoia"}]

ThemeBinding:
  themeId: "theme_sequoia_xxx"
  confidence: "exact"
  fallback_instructions: null
  source_paradigm: "T05"
  audit_note: "mapping-table 命中 + get_themes 验证"
```

## 五、E03 编译参数

```json
{
  "inputText": "## Page 1: AI 客服赛道\n...(10 页拼接)",
  "textMode": "preserve",
  "format": "presentation",
  "themeId": "theme_sequoia_xxx",
  "numCards": 10,
  "cardOptions": { "dimensions": "16x9" },
  "imageOptions": {
    "source": "noImages"
  },
  "textOptions": {
    "audience": "investors",
    "tone": "professional",
    "language": "en"
  },
  "additionalInstructions": "[Layout] Hero Type for opening, comparison matrix for slide 2, data-driven layouts for traction slides. [Color] deep red brand accent + cream surface + black text. [Avoid] no clip art, no rainbow gradients, no decorative emojis.",
  "exportAs": "pptx"
}
```

**协同校验**:
- ✅ preserve + additionalInstructions 不含"扩写/重写"指令
- ✅ numCards=10,在 1-60 范围
- ✅ inputText ~1.5K token,远低于 100K
- ✅ imageOptions.source=noImages,未启用 Gamma 生图;静态视觉另走 GPT-Image-2 体系
- ✅ dimensions=16x9 与 presentation 兼容

## 六、E04 调用与形态检测(v1.0.1)

```
[T=0]   告知用户:"Gamma 已开始生成,通常 30-90 秒,会消耗一定 credits"
        调 Gamma:generate(payload)
[T≈30s] 响应返回 → 检测形态
        ├─ 形态 A:响应直接含 gammaUrl → 进交付(常态)
        └─ 形态 B:仅含 generationId → 短轮询(本例未触发)

        响应中按 E04 §八优先级提取字段:
          gammaUrl: "https://gamma.app/docs/AI-Customer-Service-Pitch-xyz789"  ✓
          exportUrl: <按响应实际字段名提取>  ✓
          credits  : <若响应含该字段则提取,否则不显示具体数字>
```

## 七、E05 质检与交付

**Happy path 质检**:
- ✅ gammaUrl 完整
- ✅ exportUrl 已提取(若响应未含,改提示用户工作区手动导出)
- ✅ credits 字段处置已规范(有则报,无则不报)

**最终交付文案**(v1.0.1 模板,credits 部分条件化):

> ✅ 已为你生成完成
>
> 📎 **在线查看**:https://gamma.app/docs/AI-Customer-Service-Pitch-xyz789
> ⬇️ **下载 PPTX**:<响应中提取的下载链接>
> ⏱️ 下载链接是签名 URL,**约 7 天后失效**,请尽快下载
>
> 💳 本次消耗的 credits 以 Gamma 工作区显示为准(响应字段以平台实际返回为准)
> 🎨 实际使用主题:Sequoia
> 📄 生成 10 页,16:9
>
> ppt-master 的逐页脚本已被 preserve 完整保留,Gamma 仅做了版式分配与配图。

---

## 八、关键洞察

**这个范例展示了三件事**:

1. **textMode = preserve 是命门**——ppt-master 的 SCQA 故事线、核心金句、对比矩阵都被原文保留,Gamma 没有用自己的"思考"覆盖。这是**联动模式**的核心价值。

2. **theme 映射 + paradigm 协同**——Sequoia themeId(色板 DNA)+ T05 范式(版式骨架)双绑定,additionalInstructions 把范式语义翻译给 Gamma 听懂。

3. **零追问完成**——上下文已含完整 ppt-master 产物,E01 直接提取契约,无追问开销。这是握手协议的设计目的。

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName>
