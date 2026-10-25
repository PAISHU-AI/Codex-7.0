# Handshake Protocol · 与 ppt-master 的联动握手协议

> **本文件定位**:定义 ppt-master(上游)与 gamma-deck-builder(下游)之间的标准化数据契约。无契约则无协同,无协同则两个 Skill 各干各的。

---

## 一、契约的存在理由

ppt-master 是构思引擎,gamma-deck-builder 是落盘引擎。两者必须用**同一种语言**对话——否则上游产出的精细构思,会在下游的接口翻译中流失。

> **设计哲学**:契约是预先做的妥协。不预定义,临时翻译;临时翻译,信息折损。

---

## 二、握手时序

```
T0  用户触发 → 总参谋路由层判断"做 PPT" → 调 ppt-master
T1  ppt-master 走 S1 诊断(7 要素询问)
T2  ppt-master 走 S2 构思(故事线 + 大纲)
T3  ppt-master 走 S3 内容(逐页脚本)              ← 重要里程碑
T4  ppt-master 走 S4 设计(范式 + 主题 + 美学四件套)
T5  ppt-master 提示"是否落盘 Gamma?"或用户主动召唤
T6  → 路由切换到 gamma-deck-builder
T7  本 Skill 提取 ppt-master 输出 → 编入 BriefManifest
T8  E01 → E02 → E03 → E04 → E05
T9  返回 gammaUrl(必)+ exportUrl(可选)
```

---

## 三、契约结构(BriefManifest)

```yaml
# === 元数据 ===
source: "ppt-master"               # 或 "direct-brief" / "template-clone"
ppt_master_version: "v3.2"         # 标记版本,用于兼容性判断
stage_completed: "S1" | "S2" | "S3" | "S4"   # 重要:决定 textMode

# === 诊断信息(来自 ppt-master S1) ===
scenario_engine: "E01" | "E02" | ... | "E14"  # ppt-master 14 引擎之一
target_audience: "<string>"         # 投资人 / 老板 / 客户 / 学员 / 评委 / 政府
core_goal: "说服" | "汇报" | "教学" | "感染" | "庆祝" | "决策"
length_minutes: <int>
style_preference: "<string>"        # 商务 / 科技 / 极简 / 文艺 / 盛典 / 政企

# === 故事线(来自 ppt-master S2) ===
narrative_framework: "SCQA" | "时间线" | "对比" | "问题解决" | "Sparkline"
core_message: "<one_line>"          # 一句话核心信息
emotional_arc: "<string>"           # 起→承→转→合的描述

# === 内容(来自 ppt-master S3) ===
outline:                            # S2+ 必有
  - page: 1
    title: "<string>"
    core_point: "<string>"
    support_method: "数据 | 案例 | 故事 | 类比 | 引言"
slides_content:                     # S3+ 才有 → 触发 textMode = preserve
  - page: 1
    full_script: "<string>"         # 完整页面文字
    speaker_note: "<string>"        # 演讲备注
    layout_hint: "Bento | Hero | Dashboard | Editorial | Two-column | ..."
    visual_hint: "<string>"         # 配图描述

# === 视觉规范(来自 ppt-master S4) ===
theme_ref:
  ppt_master_theme: "<102 主题之一>"   # Aurora / Aurum / Editoria / 麦肯锡风 / ...
  paradigm: "T01" | "T02" | ... | "T18"  # 18 范式之一
  color_dna:                            # 主题色板 5 token
    bg: "#..."
    surface: "#..."
    brand: "#..."
    accent: "#..."
    fg: "#..."
  typography:
    headline_font: "<string>"
    body_font: "<string>"

# === 输出请求 ===
export_target: ["gammaUrl"] | ["gammaUrl", "pptx"] | ["gammaUrl", "pdf"]
dimensions: "16x9" | "4x3" | "fluid"   # 默认 16x9
folder_id: "<string|null>"             # Gamma workspace 文件夹

# === 元约束 ===
language: "zh-cn" | "en" | "..."
inputText_token_estimate: <int>        # E01 估算
predicted_credits: <int|"unknown">
```

---

## 四、关键字段映射(契约 → Gamma payload)

| BriefManifest 字段 | Gamma 字段 | 转换规则 |
|-------------------|-----------|---------|
| `slides_content[*].full_script` | `inputText`(preserve 模式) | 拼接所有页,用 `## Page N: title` 分隔 |
| `outline[*]` | `inputText`(generate 模式) | 转结构化 markdown 大纲 |
| `target_audience` | `textOptions.audience` | 直接传(英文 audience 关键词更佳) |
| `style_preference` | `textOptions.tone` | 商务 → professional / 极简 → minimal / ... |
| `length_minutes` | `numCards`(估算) | 5min→5-7;15min→10-15;30min→15-25;60min→30-40 |
| `core_message` | `additionalInstructions` | "Core message: <...>" 强化 |
| `theme_ref.ppt_master_theme` | `themeId`(查 mapping)+ `additionalInstructions`(fallback) | E02 处理 |
| `theme_ref.paradigm` | `additionalInstructions` 版式描述 | T01-T18 → 视觉风格语句 |
| `theme_ref.color_dna` | `additionalInstructions` 颜色描述 | "Color palette: bg <hex>, brand <hex>, accent <hex>" |
| `slides_content[*].layout_hint` | `additionalInstructions` 版式提示 | 整体合并成"Layout preferences" 段 |
| `dimensions` | `cardOptions.dimensions` | 直接传 |
| `export_target` | `exportAs` | 取 ["pptx", "pdf"] 中第一个非 gammaUrl |
| `folder_id` | `folderIds` | 包成数组 |
| `language` | `textOptions.language` | 直接传 ISO code |

---

## 五、向上兼容(无 ppt-master 时的 direct-brief)

如果用户没经过 ppt-master 直接召唤本 Skill,允许 BriefManifest 字段大量为空。最小可用配置:

```yaml
source: "direct-brief"
stage_completed: "direct"
text_mode: "generate"               # E01 决定
input_text: "<用户给的 brief 原文>"
target_audience: "<用户提到的或推断>"
length_minutes: <推断或问>
language: "<推断或问>"
export_target: ["gammaUrl"]
```

E01 会用询问协议补齐其余必填字段。

---

## 六、向下兼容(template-clone 模式)

用户给定 templateId(即 gammaId)从模板复刻时:

```yaml
source: "template-clone"
template_gamma_id: "<gamma_id>"
stage_completed: "template"
text_mode: null                     # generate_from_template 不用 textMode
prompt: "<改造指令,如 '改造为非技术受众的版本,聚焦 ROI'>"
# theme_ref / outline / slides_content 都可不填
# Gamma 会保留模板结构,按 prompt 改内容
```

E03 切换到 `Gamma:generate_from_template` 通道。

---

## 七、握手 Final Check

- [ ] BriefManifest.source 字段就位
- [ ] stage_completed 已写明(决定 textMode)
- [ ] 必填字段(input_text/audience/tone/language/format/numCards/export_target)全就位
- [ ] 上下文中 ppt-master 输出已被准确捕获(若 source="ppt-master")
- [ ] direct-brief 模式已征求过用户"是否先调 ppt-master"

---

## 八、反模式

| AP | 触发 | 处置 |
|----|-----|------|
| AP-19 | 上下文有 ppt-master 输出但本 Skill 当 direct-brief 处理 | 回退,提取契约 |
| AP-20 | stage_completed=S3 但 textMode 写成 generate | **AP-02 P0 阻断** |
| AP-21 | template-clone 模式但缺 prompt 字段 | 阻断,询问用户改造指令 |

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.
