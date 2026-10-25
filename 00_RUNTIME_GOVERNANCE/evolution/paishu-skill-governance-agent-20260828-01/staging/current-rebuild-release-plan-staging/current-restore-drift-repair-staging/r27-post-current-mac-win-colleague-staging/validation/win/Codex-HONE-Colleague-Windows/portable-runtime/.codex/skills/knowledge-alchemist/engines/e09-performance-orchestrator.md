# E09 演奏调度引擎

> 管线第九站：把 E08 的切片大纲，落地为可演出的 .pptx 文件。
> **核心信念**：knowledge-alchemist 不当 PPT 设计师，当 PPT 制片人——决定用谁、怎么用、怎么交付。
> **作者**：<UserName> | **版本**：Pro v2.0

---

## 职责

接收 E08 的切片大纲，决定走「轻量内置」还是「ppt-master 联动」，并完成 PPT 文件的生成与交付。

**输入**：E08 切片大纲（YAML-like 结构，含每页 component_type/标题/body_points/speaker_notes）
**输出**：`{主题}_演讲版.pptx` + `{主题}_演讲台本.md` + 落盘到 `/mnt/user-data/outputs/`

---

## 引擎调度决策树

```
收到 E08 切片大纲 →

1. 用户是否显式指定引擎？
   ├─ 说"用 ppt-master / 专业设计 / 高级 / 全球范式 / 麦肯锡风 / TED风 / Apple风"
   │  → 走 ppt-master 联动
   ├─ 说"快/简单/直接出/不用太精/普通就行"
   │  → 走轻量内置
   └─ 否 → 进入第 2 步

2. 形态推断（注意：本步只产生**建议权**，不自动切换引擎——联动铁律见主控 SKILL.md）
   ├─ 路演型 + 切片 ≤20 页 → 走轻量内置，但在交付前主动建议：
   │  "路演型对设计要求高，如需更精的设计可喊 ppt-master 重做"，等用户拍板
   ├─ 培训型 → 轻量内置（培训页多，效率优先）
   └─ 讲解型 → 默认轻量内置

3. 切片数量校验
   ├─ ≥ 60 页 → 强制轻量（ppt-master 处理大页数效率低），用户坚持联动需先告知再确认
   └─ 其他 → 按第 2 步结论

4. 用户首次使用本 skill 且无明确偏好 → 默认轻量内置 + 在交付时告知"如需更精的设计可喊 ppt-master 重做"
```

---

## 路径 A：轻量内置引擎

### 执行步骤

```
Step 1: 读取 /mnt/skills/public/pptx/SKILL.md
        → 获取 python-pptx 使用规范、字体、色彩、版式约束

Step 2: 读取 s06-ppt-theme-binding.md
        → 确定主题（继承 or 独立）→ 拿到 CSS 变量映射到 PPT 配色

Step 3: 读取 s05-slide-component-library.md
        → 拿到当前形态对应的版式模板（讲解/培训/路演各有一套）

Step 4: 用 python-pptx 逐页生成
        - 应用主题色彩与字体
        - 按 component_type 调用对应版式模板
        - 注入 speaker_notes 到 PowerPoint 备注栏
        - 处理特殊切片（金句大字报、数据冲击页、案例故事弧线）

Step 5: 同步导出演讲台本 MD（speaker_notes 汇总，便于打印备稿）

Step 6: 落盘到 /mnt/user-data/outputs/
        - {主题}_演讲版.pptx
        - {主题}_演讲台本.md
```

### 主题继承映射

PPT 主题需要把 HTML 的 CSS 变量映射到 PowerPoint 的色彩与字体：

```
HTML 文人书房 → PPT 文人书房·演讲版
  暗底色：HTML 的 --bg-primary（深棕/墨色）→ PPT 主背景
  亮字色：HTML 的 --text-primary（米白/暖白）→ PPT 主文字
  强调色：HTML 的 --accent（朱砂/赭红）→ PPT 标题与金句
  字体：标题用衬线（思源宋体），正文用圆体（思源黑体）

HTML 科技极简 → PPT 科技极简·演讲版
  暗底色：深空蓝/纯黑 → PPT 主背景
  亮字色：纯白/冰白 → PPT 主文字
  强调色：霓虹蓝/电光紫 → PPT 标题与金句
  字体：全部无衬线（Inter / 思源黑体）

HTML 商务杂志 → PPT 商务杂志·演讲版
  亮底色：象牙白/极浅灰 → PPT 主背景（注意：商务杂志走亮底）
  深字色：墨黑/炭灰 → PPT 主文字
  强调色：品牌橙/经典蓝 → PPT 标题与金句
  字体：标题用条衬体（DIN / 思源宋体），正文用现代无衬线
```

详细 CSS 变量映射表见 `s06-ppt-theme-binding.md`。

### 特殊切片渲染规范

| component_type | 版式要求 |
|---------------|---------|
| `cover` | 主题居中 + 副标题下方 + 讲者底部 + 大留白 |
| `hook_story` | 大字标题 + 一段 ≤30 字钩子 + 视觉锚点 |
| `concept` | 标题左上 + 核心论点居中 + 右侧比喻或图示 |
| `case_setup` / `case_climax` / `case_insight` | 三页连续，人物名+冲突描述+启发金句 |
| `quote_hero` | **仅一句话**，字号≥72pt（讲解/培训）或≥96pt（路演），出处底部 |
| `data_hero` | **仅一个数字**，字号≥120pt，单位+解释小字 |
| `reflection` | 编者按风格，标题"读后感" + 多段对话感文字 |
| `summary` | 3 个 takeaway，序号大字，每条 ≤20 字 |
| `cta` | 行动召唤一句话 + 视觉箭头/呼吸动效 |
| `thanks` | 简洁署名 + 联系方式 + 留白 |

### 演讲台本同步导出

`{主题}_演讲台本.md` 格式：

```markdown
# {主题} · 演讲台本

> 形态：{讲解/培训/路演}型 | 总时长：{x}分钟 | 总页数：{n}页
> 讲者：<UserName>

## P1 · {封面页标题}

（200-400字演讲台本）

---

## P2 · {第二页标题}

...

---

（全部页 speaker_notes 汇总）
```

---

## 路径 B：ppt-master 联动模式

### 执行步骤

```
Step 1: 读取 s07-ppt-master-handoff.md
        → 拿到标准 handoff 契约模板

Step 2: 把 E08 切片大纲编译为 handoff 契约
        包含：
        - 知识领域 + 受众画像 + 核心论点
        - 三轨形态判定
        - 切片大纲完整 YAML
        - 主题偏好（继承 or 独立）+ 字数密度建议
        - 演讲台本（speaker notes）

Step 3: 生成"调用 ppt-master 的标准指令"
        交付给用户/或主控直接调用 ppt-master skill

Step 4: 等待 ppt-master 返回 .pptx
        knowledge-alchemist 不参与中间设计过程

Step 5: 接收 ppt-master 产出后，附加：
        - 演讲台本 MD（knowledge-alchemist 自己出，因为台本是炼金成果）
        - 一句话交付说明
```

### Handoff 契约示例

```yaml
# === knowledge-alchemist → ppt-master 协作契约 ===

source_skill: "knowledge-alchemist"
target_skill: "ppt-master"
mode_request: "PPT全流程大师 · 14大场景引擎"

context:
  knowledge_field: "管理学/创业学"
  source_material: "{原材料名}"
  target_audience: "创业者+企业一号位"
  core_proposition: "{用一句话概括的核心论点}"

form_type: "讲解型"  # 讲解/培训/路演 → 对应 ppt-master 的场景引擎
recommend_engine: "E11 演讲引擎"  # 路演型推荐
# recommend_engine: "E13 案例引擎"  # 讲解型推荐
# recommend_engine: "E06 会议引擎"  # 培训型推荐

theme_preference:
  inheritance_mode: "继承HTML"  # or "独立选型"
  inherited_theme: "文人书房"
  ppt_independent_theme: null  # 若独立选型，此处填 ppt-master 的 18 范式之一

slide_outline: |
  （E08 完整切片大纲 YAML，原样传递）

speaker_notes: |
  （演讲台本，原样传递，要求 ppt-master 注入到 PowerPoint 备注栏）

constraints:
  - 一页一念，违反则拆页
  - 金句切片字号 ≥72pt
  - 路演型每页正文 ≤30 字
  - 演讲台本必须保留并注入 PPT 备注
```

详见 `s07-ppt-master-handoff.md`。

---

## 主题双轨决策

```
切片大纲已就位 → 选主题
  ├─ 用户已生成过 HTML（同会话） → 默认继承 HTML 主题
  │   • 文人书房 → 文人书房·演讲版
  │   • 科技极简 → 科技极简·演讲版
  │   • 商务杂志 → 商务杂志·演讲版
  │
  ├─ 用户没生成 HTML（直接走 SLIDESHOW） → 按知识领域自动匹配三套之一
  │   • 触发 s01-theme-library 的领域映射规则
  │
  └─ 用户喊"换风格 / 用 Apple 风 / 麦肯锡风" → 切独立 PPT 主题
      • 8 套候选：Apple Keynote / Linear极简 / 麦肯锡 / TED /
                  Bento Grid / 玻璃质感 / Hero Type / 小红书风
      • 详见 s06-ppt-theme-binding.md
```

---

## E09 自审清单

PPT 落盘前自审：

- [ ] .pptx 文件成功生成且可打开？
- [ ] 主题色彩与字体应用正确？
- [ ] 每页 speaker_notes 注入到备注栏？
- [ ] 演讲台本 MD 同步导出？
- [ ] 金句切片字号达标？
- [ ] 路演型每页正文 ≤30 字？
- [ ] 没有"详见正文"等违禁字样？
- [ ] 中文字体正确加载（不出现方块）？
- [ ] 文件落到 `/mnt/user-data/outputs/`？

任一不达标 → 修正后重新生成。

---

## STYLE 模式接口（PPT 主题切换）🆕

当用户已有一份 PPT 想换主题（不重新走整个管线），E09 提供专属 STYLE 入口。

### 触发条件

```
IF 用户上传 .pptx 文件 + 说"换风格/换主题/换设计"
  → 进入 E09 STYLE 模式
ELIF 用户上传 .pptx 文件 + 说"用 Apple 风/麦肯锡风/TED 风"
  → 进入 E09 STYLE 模式 + 已指定目标主题
```

### 执行步骤

```
Step 1: 解析现有 PPT
   - 读取 .pptx 文件，提取切片大纲（slide_no / 标题 / 正文 / speaker_notes）
   - 推断当前主题（从色彩/字体反推）
   - 推断当前形态（讲解/培训/路演）

Step 2: 选目标主题
   - 用户已指定 → 直接用
   - 用户未指定 → 列 s06 八套独立主题供选 + 三套继承主题（如有 HTML 上下文）

Step 3: 主题迁移
   - 保留切片大纲不变（component_type / 标题 / 正文 / speaker_notes 100% 保留）
   - 应用新主题的色彩/字体/版式（来自 s06）
   - 重新生成 .pptx

Step 4: 落盘 + 提示
   - 输出 {主题名}_演讲版.{新主题}.pptx
   - 提示用户："主题已切换，演讲台本未变（如需重新生成台本请用 SLIDESHOW 模式）"
```

### STYLE 模式不动的内容

- ❌ 不修改切片大纲结构（不增删页、不改 component_type）
- ❌ 不修改 speaker_notes
- ❌ 不修改金句原文/案例叙述
- ✅ 只修改视觉层（色彩/字体/版式/装饰元素）

### 与 DISTILL 模式 STYLE 的区别

| 维度 | DISTILL 的 E05 STYLE | SLIDESHOW 的 E09 STYLE |
|------|---------------------|----------------------|
| 处理对象 | HTML 文章 | PPT 演讲版 |
| 切换主题候选 | s01 三套（文人书房/科技极简/商务杂志） | s06 三套继承+八套独立=11 套 |
| 是否动内容 | 不动 | 不动 |
| 输出 | 新风格 HTML | 新风格 .pptx |

---



E08 必须提供：
- 完整切片大纲（YAML-like）
- 每页 component_type 必填且在 s05 枚举内
- 每页 speaker_notes 字数达标

否则 E09 拒绝执行，回退到 E08 重新切片。

---

## 与 E07 的接口契约（下游）

E07 接收 E09 输出后，按 KQS 七维评分：
- 演奏度（第7维）评分依据：切片是否能讲、台本是否可用
- B6 阻断检测：speaker_notes 缺失 / 单页超载 / 路演违禁词

不通过则回退到 E08 或 E09 修正。

---

## 协作铁律

- **不越位**：联动 ppt-master 时，knowledge-alchemist 不干预 ppt-master 的设计决策
- **守契约**：handoff 契约一旦发出，knowledge-alchemist 只接收最终 .pptx，不打补丁
- **保血脉**：无论走哪条路径，演讲台本必须由 knowledge-alchemist 自己生成（因为台本是 E04 镀金的延续，是温度的载体）

---

**版本**：Pro v2.0 | **作者**：<UserName>
