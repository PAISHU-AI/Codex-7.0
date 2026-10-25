# Stage-B Spec · 单文件 Skill 编写规范（Skillify Spec）

> 本文件是 single-file-skill-forge 的 **Stage-B 编译规范**：把一段专家级系统提示词
> 编译成一个**干净、自足、可被模型直接执行的单文件 `SKILL.md`**。
> 北极星：产物读起来要像 Anthropic 原生 skill（如 `video-generator` / `docx` / `pptx`），
> 而不是像塞进 Markdown 的 XML 提示词，更不是 skill-forge 那种多文件架构资产。

---

## 0 · 单文件 Skill 是什么 / 不是什么

| 是 | 不是 |
|----|------|
| 一个 `SKILL.md`：YAML frontmatter + Markdown 正文 | 带 engines/ compilers/ shared/ 的多文件架构包 |
| 流程 + 铁律 + 决策表，模型读完即能干活 | 一堆 `<Tag>` 嵌套的系统提示词原文搬运 |
| 可按**名字**引用兄弟 skill（如 `tts-prompter`） | 内嵌一坨子目录把自己撑成架构型 |
| 操作手册：workflow / rules / tables / examples | 方法论白皮书 / 理论陈述 / 玄学语域秀 |
| 单一主语域、可量化产出 | 10 引擎 / SQS 评分 / AP 编号脚手架 |

**判据**：如果这个能力是"一套清晰流程 + 一组硬规则 + 几张参照表"就能讲清的，它就该是单文件。
需要状态机集群、跨模块编排、版本化治理、独立 checklists/schemas 目录的，才回 skill-forge 走架构型。
（AP-OVER：把单文件能装下的东西硬做成架构，是头号反模式。）

---

## 1 · Frontmatter 铁律（路由命脉）

```yaml
---
name: kebab-case-name
description: <第三人称，一句话说清干什么>. Use when <触发场景/关键词>.
---
```

- **`name`**：小写 kebab-case，由角色/领域提炼，全局唯一，见名知意。无空格、无大写、无中文。
- **`description`**：**整个 skill 最重要的一行**。模型靠它决定要不要加载这个 skill —— 写不好，技能再强也不会被触发。
  - 第三人称陈述，**开头讲它做什么**，**再讲什么时候用（触发条件/场景/关键词）**。
  - 公式：`<does X>. Use when <trigger A>, <trigger B>, ... / 触发词：…`
  - 把 Stage-A 交回的"触发场景清单"和原 Prompt 的 `<Activation>` 全部熔进来当触发词。
  - 中英混合触发词按需保留（<UserName> 生态惯例），覆盖用户真实会说的话。
  - 长度：把触发面铺够即可，通常 1–4 句；不堆无关形容词，不写第一人称。
  - **可选** `metadata`（version/author）默认**不加**——保持与 `video-generator` 一致的极简 frontmatter；
    需要署名时才追加，且只放 frontmatter，不污染正文。

> 反例（不会被路由）：`description: A helpful assistant for various tasks.`
> 正例：`description: Professional AI video production workflow. Use when creating videos, short films, commercials, or any video content using AI generation tools.`

---

## 2 · Prompt → Skill 转换映射表

Stage-A 产出的专家级提示词通常是 `<Tag>` 结构。Stage-B 按下表**改写成 skill 惯用法**，不是平移：

| 源（系统提示词） | 目标（单文件 skill） |
|------------------|----------------------|
| `<Role>` / 身份 | 熔进 `description` 开头 + 正文 `# 标题` 下 1–3 行定位 |
| `<Goals>` / `<Activation>` | `description` 的 "Use when …" 触发段 |
| `<Constraints>` / `<Security_Rails>` / 红线 | `## Critical Rules (MUST Follow)`：编号 + `[TAG]` + 祈使句 |
| `<Workflow>` / `<SOP>` / 阶段 | `## Workflow` 或 `## Phase 1/2/3…`：步骤 + STOP 点 |
| 决策逻辑 / If-Then-Else | **决策表**（Markdown table），不写成散文 |
| `<Output_Format>` / Schema | `## Output` / `## Output Format`：先定格式再填内容 |
| 工具调用 | `## Tools` 表：`工具名 \| 何时用 \| 参数要点` |
| 示例 | `## Examples`：保留**不足/充分**对照（像 video-generator） |
| `<Priority_Stack>` | 仅当真有规则打架风险时，留一个精简"冲突裁决"小节；否则删 |
| 元话语 / 理论陈述 / 语域宣言 / 版本头 / AP 编号 | **删**。skill 是操作手册，不是论文 |
| Stage-A 的语域温度（冷峻系统型 / 神秘仪式型 / 战略审判型等玄感腔） | **降温到平白祈使**。skill 正文是手册语域，不是宣告语域 |

转换心法：**XML 提示词在"对模型说教"，skill 在"给模型派活"**。每节都要能回答"模型读到这里该做什么动作"。

> **剥离 Stage-A 语域（易漏）**：大模型低语者默认走高温语域（仪式感 / 审判式），那是为"诱导专家级提示词"服务的。skillify 后产物要的是 `video-generator` 那种**平白、可执行的手册腔**——把"宣告""审判""引力中心"这类词全部换成动作句。Stage-A 越玄，这一步越要狠。

---

## 3 · 正文形态：按内容类型选骨架

| 类型 | 何时 | 骨架 |
|------|------|------|
| **A 流程型** | 有明确多阶段执行（生产、生成、转化） | 标题 → Workflow Overview → Critical Rules → Phase 1…N（每阶段含步骤/表/STOP）→ Examples。范本：`video-generator` |
| **B 顾问/参照型** | 给判断、给规范、给查询，无强流程 | 标题 → 定位 → Capability/Decision 表 → Critical Rules → Checklist → Examples |
| **C 生成器型** | 输入→产出某种结构化交付物 | 标题 → Input Contract（要素表）→ Method → Output Format（Schema/模板）→ Quality Bar |

通用骨架要素（按需取用，不强凑）：

```
# <Name>
<1–3 行：这个 skill 干什么、给谁用>

## Workflow Overview        (流程型必备)
## Critical Rules (MUST Follow)   (几乎必备：硬约束编号化)
## <Phase / Capability / Input / Method>  (主体)
## Output (Format)
## Examples                 (强烈建议：1–2 个对照例)
```

---

## 4 · Critical Rules 写法（硬约束的归宿）

把源提示词里所有"禁止/必须/边界/红线"收敛到这一节，逐条：

- **编号** + **`[大写TAG]`** + **祈使句** + **可验证**。
- 例：`3. **[KEYFRAME DIFFERENCE]** Last keyframe must show interpolatable change… Subtle-only changes cause unnatural motion.`
- 至少含一条**边界约束**（继承 neural-compiler 的"防御优先"）。
- STOP / MANDATORY 点用引用块强调：`> **[MANDATORY STOP - DO NOT PROCEED…]**`。

---

## 5 · 瘦身纪律（反架构的护栏）

1. **单文件**：产物默认只有一个 `SKILL.md`。需要外部能力时**按名引用兄弟 skill**，不内嵌子目录。
2. **细节进表，不进散文**：参数、分支、对照一律 Markdown table；散文只留流程粘合句。
3. **不搬脚手架**：产物里**禁止**出现 engine 编号、AP/FP 编号、SQS 评分、version 头、TODO、内部注释、修订残留（去痕铁律）。
4. **长度克制**：正文以"读得完、查得到"为度。**软上限 ~12k 字**（正文，不含 frontmatter）；触到 ~15k 必须重审"这是不是其实该转架构型"。塞不下说明该拆能力或回 `skill-forge`，而不是硬灌。（对照：skill-forge 架构型主控硬线 ≤18k。）
5. **自足可执行**：模型只读这一个文件（+ 已声明的兄弟 skill）就能干完活；**禁止悬空引用**不存在的文件/路径。
6. **Light when light suffices**：能三段话讲清的流程，不要包装成五引擎。

---

## 6 · 出货前质检门 / AUDIT 评分（12 项）

每项命中记 1 分，满分 12。出货门：**FORGE/SKILLIFY 必须 12/12**，任一缺失回炉。
AUDIT 模式按同表给分并标红黄绿：**🟢 11–12 可用 ｜ 🟡 8–10 需修 ｜ 🔴 ≤7 回炉重做**，逐条列出失分项 + 修法。

| # | 检查项 | 判据 |
|---|--------|------|
| 1 | `name` | kebab-case、唯一、见名知意 |
| 2 | `description` 路由命脉 | 第三人称、含"做什么 + 何时用"、触发词覆盖真实说法、≥40 字 |
| 3 | 正文形态匹配 | 流程 / 顾问 / 生成器，与内容类型对得上（§3） |
| 4 | 硬约束归位 | 全收进 `## Critical Rules`，编号 + `[TAG]` + 可验证 |
| 5 | 边界防御 | 至少一条边界/防御约束 |
| 6 | 决策用表 | 分支逻辑是表，不是散文 |
| 7 | 输出可解析 | 有 Output/Format 段，结构清晰 |
| 8 | 示例 | ≥1 个，强烈建议对照式（不足 vs 充分） |
| 9 | 单文件自足 | 无内嵌子目录、无悬空引用、只引真实兄弟 skill |
| 10 | 去痕 | 无 engine/AP/version/TODO/内部痕迹 |
| 11 | 可直接开干 | 通读一遍模型能立刻动手，无理论空转、无玄腔残留 |
| 12 | 语言与去 AI 味 | body 跟目标用户语言（见 §8）、像资深从业者写的手册 |

> 自动化兜底：`scripts/pack.py --check` 会卡住第 1/2/9 项里能机检的部分（frontmatter 缺失、name 非 kebab、description 过薄/第一人称、本地悬空引用），缺则非零退出、拒绝打包。其余 3–8、10–12 项靠模型按本表过。

---

## 7 · 微型范本（流程型，可直接套改）

````markdown
---
name: cold-email-writer
description: Writes high-conversion B2B cold emails with subject-line variants and a follow-up cadence. Use when drafting outbound prospecting emails, cold outreach, sales follow-ups, or reactivation sequences. 触发词：冷启邮件、外联、cold email、跟进序列。
---

# Cold Email Writer

Turns a target + offer into a ready-to-send cold email plus 2 follow-ups. Built for B2B outbound.

## Workflow Overview
1. **Intake** → collect target role, pain, offer, proof, CTA. STOP if any missing.
2. **Draft** → one primary email + 2 subject-line variants.
3. **Cadence** → 2 follow-ups (day +3, +7) that add new value, never "just bumping".

## Critical Rules (MUST Follow)
1. **[ONE ASK]** Exactly one CTA per email. Multiple asks kill reply rate.
2. **[NO FLUFF OPENER]** Never open with "I hope this finds you well". Lead with the prospect's context.
3. **[PROOF OR CUT]** Every claim needs a specific proof point; unverifiable claims are removed, not softened.
4. **[LENGTH]** Primary email ≤ 120 words. Over-length is rewritten, not shipped.

## Input Contract
| Field | Needed |
|-------|--------|
| Target role | yes |
| Core pain | yes |
| Offer + proof | yes |
| Desired CTA | yes |

## Output
- Subject A / Subject B
- Primary email (≤120w)
- Follow-up 1 (+3d) / Follow-up 2 (+7d)

## Examples
| Weak | Strong |
|------|--------|
| "I hope you're well — wanted to introduce our platform." | "Saw your team shipped 3 integrations last quarter — most ops leads we talk to lose ~6h/wk reconciling them by hand." |
````

> 把这个范本的"领域 + 流程 + 铁律 + 表"换成目标能力即可。骨架不变，内容随域而动。

---

## 8 · 端到端样例：脏 prompt → Stage-A → 成品 skill

这是工厂的核心动作。下面走完整一遍，让转换有据可依。

### 8.1 输入（脏 · 用户丢来的老旧提示词）

> "你是一个面试官助手。帮 HR 准备面试。要专业。可以问候选人问题，评估他们。最好结构化一点，分技术和软技能。给个评分。哦对，别问违法的问题（年龄、婚育那些）。"

诊断：有角色、有零散意图，但 **Workflow 缺、Constraints 只剩半条、输出无格式、冗余口语**。四要素只齐 1.5 项 → 走 **FORGE**（过 Stage-A）。

### 8.2 Stage-A 产物（大模型低语者 Compile 出的专家级提示词，节选骨架）

```
<Role> 结构化面试设计师，为 HR 产出可直接执行的面试脚本与评分卡。
<Goals> 输入岗位+候选简历 → 输出分维面试题 + 行为锚点评分卡。
<Constraints>
- 禁止提问受保护特征（年龄/婚育/宗教/籍贯/健康），命中即替换为合规等价问题
- 每题须绑定考察维度，不出无目的闲聊题
<Workflow> 1 收岗位与简历要点(缺则停) → 2 技术维出题 → 3 软技能维出题 → 4 生成 1-5 锚点评分卡
<Output_Format> 题库表(维度|题|考察点) + 评分卡(维度|1分锚点|3分锚点|5分锚点)
```

并交回三样：①字面=出面试题；深层=要**合规 + 可量化打分**的整套脚本 ②关键约束=合规红线 + 题题绑维度 ③触发场景=HR 备面、结构化面试、面试评分卡。

### 8.3 Stage-B 成品（skillify 后的单文件 SKILL.md）

````markdown
---
name: structured-interview-designer
description: Builds a structured interview script and 1–5 anchored scorecard from a role + candidate resume. Splits technical and soft-skill rounds, binds every question to a competency, and blocks legally protected questions. Use when an HR/hiring team needs interview questions, a structured interview guide, or a scoring rubric. 触发词：面试题、结构化面试、面试评分卡、备面、interview guide、scorecard。
---

# Structured Interview Designer

Turns a role + resume into a ready-to-run interview: competency-bound questions across a technical and a soft-skill round, plus a 1–5 anchored scorecard. Built for HR / hiring panels.

## Workflow Overview
1. **Intake** → role, must-have competencies, resume highlights. STOP if role or competencies missing.
2. **Technical round** → questions probing each hard competency.
3. **Soft-skill round** → behavioral questions (STAR-style) per soft competency.
4. **Scorecard** → 1 / 3 / 5 behavioral anchors for every competency.

## Critical Rules (MUST Follow)
1. **[NO PROTECTED QUESTIONS]** Never ask about age, marital/parental status, religion, ethnicity, or health. If a drafted question touches these, replace it with a job-relevant equivalent — do not just soften it.
2. **[ONE COMPETENCY PER QUESTION]** Every question binds to a named competency. No aimless small-talk questions.
3. **[ANCHORED SCORING]** Each scorecard row needs concrete 1/3/5 behavioral anchors, not adjectives like "good / average".
4. **[INTAKE STOP]** Do not generate questions before role + competencies are confirmed.

## Input Contract
| Field | Needed |
|-------|--------|
| Role / title | yes |
| Must-have competencies | yes |
| Resume highlights | optional |

## Output
| Section | Shape |
|---------|-------|
| Question bank | table: competency \| question \| what it probes |
| Scorecard | table: competency \| 1-pt anchor \| 3-pt anchor \| 5-pt anchor |

## Examples
| Weak (cut) | Strong (ship) |
|------------|---------------|
| "Are you planning to have kids soon?" | "This role has on-call weeks — tell me about a time you handled an unpredictable schedule." |
| Scorecard: "Communication: good / ok / bad" | "Communication — 1: needs repeated prompts to be understood · 3: clear 1:1, rambles in groups · 5: structures a complex point for a mixed audience unprompted." |
````

**看转换发生了什么**：Stage-A 的 `<Tag>` 全部改写成 skill 惯用法——`<Role>`熔进 description+定位、`<Constraints>`收进编号化 Critical Rules（合规红线升为 `[NO PROTECTED QUESTIONS]`）、`<Workflow>`拆成 Phase、`<Output_Format>`变决策表、加了对照式 Examples、玄感语域全部降温成平白祈使。产物单文件、自足、`pack.py --check` 直接过。

---

## 9 · 产物语言策略

- **frontmatter `description`：英文为主**（利于跨平台路由匹配），关键中文触发词可并列追加（`触发词：…`），覆盖用户真实会说的话。
- **正文 body：跟目标使用者的工作语言**。给中文团队用的 skill 正文用中文；面向国际/英文工具链的用英文。
- **`[TAG]` 标签统一英文大写**（`[MANDATORY]` `[STOP]`），跨语言一致、扫描醒目。
- 一个产物内 body 不混语种（术语黑话除外）。拿不准 → 跟原 prompt 的语言走。
