# S07 与 ppt-master 协作契约

> knowledge-alchemist 与 ppt-master 双 skill 联动的标准 handoff 协议。
> **核心信念**：好的 Skill 协作不是替代，是分工——炼金的归炼金，演奏的归演奏。
> **作者**：<UserName> | **版本**：Pro v2.0

---

## 协作哲学

knowledge-alchemist 与 ppt-master 是**互补关系**，不是替代关系：

| 能力 | knowledge-alchemist | ppt-master |
|------|--------------------| ----------- |
| 知识炼金（蒸馏/转码/案例/金句/温度） | ✅ 核心 | ❌ 不是它的事 |
| 切片大纲（一页一念/三轨形态/速记结构） | ✅ 核心 | ❌ 不是它的事 |
| 演讲台本（speaker notes） | ✅ 核心 | ❌ 不是它的事 |
| 视觉范式（18 套全球设计语言） | ❌ 不是它的事 | ✅ 核心 |
| 14 大场景版式系统 | ❌ 不是它的事 | ✅ 核心 |
| 美学四件套（color/typography/design-system/template） | ❌ 不是它的事 | ✅ 核心 |

**协作模式核心规则**：
1. knowledge-alchemist 负责"知识到大纲"的全部炼金工作
2. ppt-master 负责"大纲到设计落盘"的全部美学工作
3. 演讲台本永远归 knowledge-alchemist（因为台本是 E04 镀金的延续，是温度的载体）

---

## 触发联动的条件

E09 在以下条件下触发 ppt-master 联动：

| 条件 | 触发 |
|------|------|
| 用户显式说"用 ppt-master / 专业设计 / 全球范式 / 麦肯锡风 / TED风 / Apple风" | ✅ 强制联动 |
| 形态=路演型 + 切片数 ≤20 页 | ⚠️ 主动建议联动，等用户拍板（默认仍轻量） |
| 用户说"重做/精修PPT" | ✅ 强制联动 |
| 切片数 ≥60 页（处理效率原因） | ❌ 拒绝联动，强制走轻量 |
| 默认 / 用户说"快/简单/直接出" | ❌ 走轻量内置 |

---

## Handoff 契约标准模板

E09 决定联动后，按以下模板生成 handoff 契约，然后调用 ppt-master skill：

```yaml
# ============================================
# knowledge-alchemist → ppt-master 协作契约
# Handoff Protocol v1.0
# ============================================

source_skill: "knowledge-alchemist"
source_version: "Pro v2.0"
target_skill: "ppt-master"
target_version_required: "≥3.0"
mode_request: "PPT全流程大师 · 14 大场景引擎"
handoff_timestamp: "{ISO时间戳}"

# === 知识上下文 ===
context:
  knowledge_field: "{领域}"
  source_material: "{原材料名}"
  target_audience:
    profile: "{受众画像}"
    size: "{受众规模}"
    expertise: "{专业度水平}"
  core_proposition: "{用一句话概括的核心论点}"
  estimated_duration: "{演讲时长}分钟"

# === 形态判定（三选一） ===
form_type: "讲解型"  # 讲解型 | 培训型 | 路演型
recommend_engine: "E13"  # 见下方"14引擎对应映射表"
recommend_paradigm: "Apple Keynote"  # 见 ppt-master 的 18 范式

# === 主题偏好 ===
theme_preference:
  inheritance_mode: "继承HTML"  # 继承HTML | 独立选型
  inherited_theme: "文人书房"   # 仅继承模式必填
  inherited_color_palette:       # 仅继承模式必填，提供给 ppt-master 复用
    bg_primary: "#0f0a07"
    text_primary: "#faf2e0"
    accent: "#d96944"
  ppt_independent_theme: null    # 仅独立选型必填，s06 八套之一

# === 切片大纲（E08 输出原样传递） ===
slide_outline: |
  deck_meta:
    title: "{主题}"
    subtitle: "{副标题}"
    speaker: "<UserName>"
    form_type: "讲解型"
    total_slides: 32

  slides:
    - slide_no: 1
      section: "封面"
      component_type: "cover"
      title: "..."
      subtitle: "..."
      visual_hint: "..."
      speaker_notes: |
        ...

    - slide_no: 2
      section: "开场"
      component_type: "hook_story"
      title: "..."
      body_points: ["..."]
      speaker_notes: |
        ...

    # （所有切片完整传递）

# === 约束条件（ppt-master 必须遵守） ===
constraints:
  hard_rules:
    - "一页一念，违反则拆页"
    - "金句切片字号 ≥72pt（讲解/培训），≥96pt（路演）"
    - "路演型每页正文 ≤30 字"
    - "演讲台本必须保留并注入 PowerPoint 备注栏"
    - "component_type 必须在 s05 切片组件库 25 类枚举内"
    - "禁止出现'详见正文/参考链接/详细资料'等字样"
  soft_preferences:
    - "讲解型留白比例 ≥40%"
    - "路演型留白比例 ≥60%"
    - "数据切片 data_hero 字号 ≥120pt"

# === 期望产出 ===
expected_deliverables:
  primary:
    - "{主题}_演讲版.pptx"
  secondary:
    - "（演讲台本由 knowledge-alchemist 自行生成，无需 ppt-master 输出）"
  落盘路径: "/mnt/user-data/outputs/"

# === 协作边界 ===
boundary:
  ppt_master_owns:
    - "视觉范式选择与应用（在用户偏好框架内）"
    - "版式细节（色彩、字体、构图、装饰元素）"
    - "ppt-master 14 引擎与 18 范式的组合决策"
    - "美学四件套的应用"
  knowledge_alchemist_owns:
    - "切片大纲（不可修改 component_type，可微调装饰）"
    - "演讲台本（speaker_notes 内容不可修改，但可调整格式）"
    - "金句原文（不可修改）"
    - "案例故事（铺垫→冲突→启发的三段结构不可改）"
  shared:
    - "页数微调（ppt-master 可建议拆页/合页，但需 knowledge-alchemist 确认）"

# === 回执要求 ===
return_protocol:
  format: ".pptx 文件 + 一份执行说明（哪些范式/引擎被采用、有何调整）"
  on_conflict: "若 ppt-master 发现 knowledge-alchemist 输出违反铁律，应在执行说明中标注，但不擅自修改 speaker_notes"
```

---

## 14 引擎对应映射表

knowledge-alchemist 三轨形态 ↔ ppt-master 14 引擎的推荐映射：

| knowledge-alchemist 形态 | ppt-master 推荐引擎 | 备注 |
|------------------------|------------------|------|
| 讲解型（小型分享会/读书会） | **E13 案例引擎** / E11 演讲引擎 | 案例驱动型选 E13；金句驱动型选 E11 |
| 讲解型（学术 talk） | **E07 学术引擎** | 论文/研究分享 |
| 讲解型（项目复盘分享） | **E05 复盘引擎** | 复盘性质 |
| 培训型（企业内训） | **E04 培训课件** | 标配引擎 |
| 培训型（工作坊） | **E06 会议引擎** | 议程驱动+互动 |
| 路演型（融资/BP） | **E01 路演引擎** | 经典 BP 结构 |
| 路演型（TED 风/年度演讲） | **E11 演讲引擎** | TED 三幕结构 |
| 路演型（产品发布会） | **E03 产品提案** | 产品发布专用 |
| 路演型（品牌发布） | **E08 品牌引擎** | 品牌主张 |
| 路演型（IR/财报） | **E10 数据引擎** | 数据冲击 |
| 路演型（庆典/年会） | **E14 庆典引擎** | 仪式感 |
| 路演型（政企汇报） | **E12 政企引擎** | 政府/央企汇报 |
| 路演型（行业研究/白皮书） | **E09 研究引擎** | 趋势报告 |
| 培训型（销售培训/Sales Kit） | **E13 案例引擎** | 客户案例驱动 |

---

## 18 范式优先级建议

ppt-master 自带 18 套全球范式。knowledge-alchemist 不强制指定范式（让 ppt-master 自主判断），但可在 handoff 契约的 `recommend_paradigm` 字段给出建议：

| 形态 + 主题继承 | 推荐范式（按优先级） |
|----------------|------------------|
| 讲解型 + 文人书房 | 文人书房·演讲版（继承）/ 麦肯锡风（独立） |
| 讲解型 + 科技极简 | 科技极简·演讲版（继承）/ Linear 风（独立）/ 飞书风（独立） |
| 讲解型 + 商务杂志 | 商务杂志·演讲版（继承）/ Bento Grid（独立） |
| 培训型 | 麦肯锡风 / 飞书风 / 阿里风 / Bento Grid |
| 路演型（融资） | 红杉风 / Apple 风 / Linear 风 |
| 路演型（TED） | TED 风 / Hero Type / Apple 风 |
| 路演型（品牌） | Apple 风 / Hero Type / 玻璃质感 |
| 路演型（庆典/政企） | 政企汇报 / 玻璃质感 / 红杉风 |

---

## 协作执行流程

```
E09 决定走联动 →

Step 1: knowledge-alchemist 生成完整 handoff 契约（YAML 格式）
        - 填充 context / form_type / theme / slide_outline / constraints

Step 2: knowledge-alchemist 输出"调用 ppt-master 的指令块"
        指令格式：
        ─────────────────────────────────────
        【调用 ppt-master】
        模式：PPT全流程大师 · 14 大场景引擎
        推荐引擎：E13 案例引擎
        推荐范式：Apple Keynote
        Handoff 契约见下方 YAML：
        {完整 YAML}
        ─────────────────────────────────────

Step 3: ppt-master 接管，按契约执行
        - 读取 ppt-master 自身 SKILL.md 与对应引擎/范式
        - 应用美学四件套
        - 用 pptx 公共技能落盘 .pptx

Step 4: ppt-master 返回 .pptx + 执行说明

Step 5: knowledge-alchemist 接收成果，附加：
        - 演讲台本 MD（自己生成，speaker_notes 汇总）
        - 一句话交付说明
        - 通过 present_files 统一交付
```

---

## 协作铁律

1. **不越位**：knowledge-alchemist 不干预 ppt-master 的设计决策；反之，ppt-master 不修改 speaker_notes
2. **守契约**：handoff 契约一旦发出，knowledge-alchemist 只接收最终 .pptx，不打补丁
3. **保血脉**：演讲台本永远由 knowledge-alchemist 自己生成
4. **冲突标记**：若 ppt-master 发现 knowledge-alchemist 输出违反其铁律，标注在执行说明中，由用户裁决，不擅自修改
5. **版本兼容**：要求 ppt-master ≥3.0；若用户环境 ppt-master 版本过低，E09 自动回退到轻量内置

---

## 用户视角的协作体验

> **场景**：用户上传课程纪要，喊"做成 TED 风的路演 PPT"
>
> **执行**：
> 1. knowledge-alchemist 走 SLIDESHOW 模式
> 2. E01-E04 完成知识炼金
> 3. E08 判定形态=路演型，切片 18 页
> 4. E09 触发联动条件（用户喊"TED 风"），决定调用 ppt-master
> 5. 生成 handoff 契约（推荐 E11 演讲引擎 + TED 范式）
> 6. ppt-master 执行，返回 .pptx
> 7. knowledge-alchemist 附加演讲台本 MD
> 8. 统一通过 present_files 交付
>
> **用户看到的**：两份文件（.pptx + 演讲台本.md），一句话说明"TED 风路演版已就绪，演讲台本可打印备稿"。
> **用户看不到的**：背后两个 skill 的协作细节（这是好事，协作要静默）

---

## 退化策略（联动失败时）

| 失败情形 | 退化处理 |
|---------|---------|
| ppt-master 不可用 / 未安装 | 自动退回轻量内置，告知用户"已用内置引擎生成，如需 ppt-master 精修请确认其已安装" |
| ppt-master 版本 <3.0 | 同上 |
| ppt-master 拒绝执行（契约不符） | 报告冲突点，让用户选择：调整契约 or 退回轻量 |
| ppt-master 执行超时（>5min） | 中断并退回轻量内置 |

---

**版本**：Pro v2.0 | **作者**：<UserName>
