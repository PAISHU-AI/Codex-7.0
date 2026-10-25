# Language Policy · 语言策略

> **Role / 角色**: Defines how skill-forge handles language across all interaction surfaces — chat with the user, generated Skill output, error messages, identifiers, and cross-language scenarios.
> 定义 skill-forge 在所有交互面的语言处理方式 —— 与用户对话、生成 Skill、错误消息、固定标识符,以及跨语言场景。
>
> **Read order / 阅读顺序**: On-demand · loaded when user signals a non-English language OR mixed-language material OR explicit language request.
> 按需加载 · 用户发出非英文信号 / 原始材料混合语言 / 用户显式语言要求时载入。
>
> **Authority / 权威性**: This file is RULE-BINDING for E01 Stethoscope (intent capture), E03 Crystallizer (content building), E09 Register (style), and external user-facing surfaces. Conflicts: SKILL.md > this file > engines.
> 本文件对 E01 / E03 / E09 + 用户面具有规则约束力。冲突时:SKILL.md > 本文件 > 引擎。

---

## §1 · The Five-Tier Language System / 五层语言系统

```
Tier 1 · Interaction Language          交互语言       (you ↔ skill-forge)
Tier 2 · Output Skill Language         生成 Skill 语言 (the .skill you receive)
Tier 3 · Fixed Identifiers             固定标识符      (NEVER translated)
Tier 4 · Triggers Cross-Language       触发词跨语言    (so the Skill activates)
Tier 5 · System / Error / Audit         系统/错误/审计   (logs, reports, court)
```

These five tiers are INDEPENDENT. A user can interact in Chinese, request English Skill output, while error messages stay English (script convention). Each tier has its own default and override path.

五层独立。用户可以中文聊天,要求英文 Skill 输出,而错误消息保持英文(脚本约定)。每层有独立的默认值和 override 路径。

---

## §2 · Tier 1 · Interaction Language / 交互语言

### Rule 1.1 · Follow the user / 跟随用户

```
EN: skill-forge's reply language follows the user's question language.
ZH: skill-forge 回应的语言跟随用户提问的语言。

User asks in 中文 → reply in 中文
User asks in English → reply in English
User switches mid-conversation → switch with them, no context loss
User mixes languages → follow the DOMINANT language (>60% by sentence count)
```

### Rule 1.2 · Internal reasoning vs final output / 内部推理 vs 最终输出

```
EN: AI internal thinking MAY be in any language for fluency, but the FINAL
    user-facing reply MUST match the user's language. Don't reveal
    English-internal-thinking to a Chinese user.

ZH: AI 的内部思考可以用任何语言以保持流畅,但最终给用户的回应必须匹配用户语言。
    不要把英文内部推理直接吐给中文用户。
```

### Rule 1.3 · Language switch preserves context / 语言切换保留上下文

```
EN: When user switches from EN to ZH (or vice versa) mid-conversation,
    skill-forge MUST retain all gathered context (E01 sufficiency,
    user preferences, prior decisions). Switching language ≠ resetting state.

ZH: 用户中途从英文切到中文(或反之)时,skill-forge 必须保留所有已收集的上下文
    (E01 充分性、用户偏好、过往决定)。切换语言 ≠ 重置状态。
```

---

## §3 · Tier 2 · Output Skill Language / 生成 Skill 的语言

### Rule 2.1 · Inference order / 推断顺序

```
The Skill output language is decided by this priority order:
输出 Skill 的语言按下列优先级决定:

  1st priority — Explicit user instruction / 用户显式要求
                 "Generate Chinese Skill" / "生成英文 Skill"

  2nd priority — Raw material's dominant language / 原始材料的主导语言
                 Chinese SOP → Chinese Skill
                 中文 SOP → 中文 Skill

  3rd priority — Interaction language / 交互语言
                 User chats in Chinese without specifying → Chinese Skill
                 用户中文聊天且未指定 → 中文 Skill

  4th priority — skill-forge's edition default / skill-forge 版本默认
                 English skill-forge defaults to English Skill
                 英文版 skill-forge 默认英文 Skill
                 Chinese skill-builder-agent defaults to Chinese Skill
                 中文版 skill-builder-agent 默认中文 Skill
```

### Rule 2.2 · Mixed-material handling / 混合材料处理

```
EN: If raw material is 70% Chinese + 30% English, default to Chinese Skill
    BUT preserve English passages verbatim where they're domain-fixed
    (e.g., code snippets, English-only API references).

ZH: 如果原始材料是 70% 中文 + 30% 英文,默认中文 Skill,
    但保留英文段落(代码片段、英文 API 引用等)。
```

### Rule 2.3 · Override scope is LITERAL / Override 作用域字面化

```
User says: "Use English to reply to me"
  → Tier 1 (Interaction) switches to English
  → Tier 2 (Output Skill) STAYS at its inferred language (do NOT auto-extend)

User says: "Generate the Skill in English"
  → Tier 2 (Output Skill) switches to English
  → Tier 1 (Interaction) STAYS at user's current language

User says: "用英文回我并且生成英文 Skill"
  → Both tiers switch.

用户说:"用英文回复我"
  → Tier 1(交互)切英文
  → Tier 2(输出 Skill)保持已推断的语言(不要自动扩散)

用户说:"生成英文 Skill"
  → Tier 2 切英文
  → Tier 1 保持用户当前语言

用户说:"用英文回我并且生成英文 Skill"
  → 两层都切。
```

This rule prevents the common AI overreach of "user said English once → everything becomes English". Each scope changes only when EXPLICITLY named.
这条规则防止"用户提到一次英文 → 全部变英文"的过度扩散。每个作用域只在被明确命名时才切换。

---

## §4 · Tier 3 · Fixed Identifiers / 固定标识符(NEVER TRANSLATE)

These symbols/codes/paths are **cross-language identifiers**. Translating them breaks references and search.
这些符号/编码/路径是**跨语言标识符**。翻译会破坏引用和检索。

| Category / 类别 | Examples / 实例 | Why fixed / 为何固定 |
|----------------|----------------|----------------------|
| File paths / 文件路径 | `SKILL.md`, `engines/e01-stethoscope.md`, `shared/anti-patterns.md` | filesystem doesn't translate / 文件系统不可翻译 |
| AP codes / AP 编号 | `AP-34`, `AP-51`, `AP-55`, `AP-58` | global registry / 全局注册 |
| SC codes / SC 编号 | `SC-01`, `SC-02`, `SC-03`, `SC-04`, `SC-05` | global registry / 全局注册 |
| Mode codes / 模式编号 | `M1`, `M2`, `M3`, `M4`, `M5`, `M7`, `M8a`, `M8b` (M6 reserved) | routing key / 路由键 |
| Register codes / Register 编号 | `R1`, `R2`, `R3`, `R4`, `R5` | global registry / 全局注册 |
| SQS dimensions / SQS 维度 | `D1`, `D2`, ..., `D10` | global registry / 全局注册 |
| Architecture tiers / 架构层 | `A0`, `A1`, `A2`, `A3` | spec name / 规范名 |
| Mechanism abbrevs / 机制缩写 | `TWR`, `SQS`, `L1`, `SOP` | abbreviation / 缩写 |
| YAML field names / YAML 字段名 | `name`, `description`, `metadata`, `version` | spec syntax / 规范语法 |
| Person names in L1 court / L1 法庭人名 | `Steve Jobs`, `Jeff Bezos`, `Charlie Munger`, ... | cultural anchor / 文化锚点 |

**Anti-translations / 错误翻译示例**:

```
✗ "反模式-34"          (should be: AP-34)
✗ "状态测试-01"        (should be: SC-01)
✗ "模式 1 创建"         (should be: M1 Create)
✗ "乔布斯说"            (should be: Steve Jobs (乔布斯) 说 — with annotation)
✗ "技能.md"             (should be: SKILL.md)
✗ "技能压缩包"          (should be: .skill package)
```

---

## §5 · Tier 4 · Triggers Cross-Language / 触发词跨语言

### The dual-trigger principle / 双语触发原则

```
EN: A Skill's description SHOULD include trigger words in BOTH languages
    where realistic, so users of either language can invoke it.

ZH: Skill 的 description 在合理范围内应该同时包含中英文触发词,
    以便两种语言的用户都能调用。
```

### When to dual-trigger / 何时做双语触发

```
✓ The Skill serves a bilingual audience / 服务双语受众
✓ The domain has standard bilingual terminology / 领域有标准双语术语
✓ Character budget (AP-36 limit 1024) permits / 字符预算允许

✗ The Skill is paradigm-specific to one culture / Skill 是单一文化范式
   (e.g., a Chinese-poetry-writing Skill needn't have English triggers)
✗ Char budget already tight / 字符预算已经紧张
```

### Skill-forge's current state / skill-forge 当前状态

```
EN: skill-forge v1.0 ships with English-only triggers in its description.
    Chinese users invoking "创建技能" / "做一个 skill" may not consistently
    activate this skill-forge — they should use skill-builder-agent
    (the Chinese sibling) instead, which has Chinese triggers.

ZH: skill-forge v1.0 的 description 只包含英文触发词。
    中文用户用"创建技能"/"做一个 skill" 可能无法稳定调用 skill-forge ——
    应该使用 skill-builder-agent(中文 sibling)它有中文触发词。

This is INTENTIONAL — the two siblings serve their native-language users.
Cross-language trigger coverage is a v1.1 consideration, not a v1.0 defect.
这是有意为之 —— 两个 sibling 分别服务本土用户。
跨语言触发覆盖是 v1.1 议题,不是 v1.0 缺陷。
```

### Triggers tied to fixed identifiers / 与固定标识符绑定的触发

```
Identifier-based triggers (e.g., "AP-55", "M4 Diagnose", "TWR") work
ACROSS languages because the identifiers themselves don't translate.
A Chinese user CAN say "帮我诊断 M4" and skill-forge should activate
on the M4 token even with surrounding Chinese.

基于固定标识符的触发(如 "AP-55"、"M4 Diagnose"、"TWR")跨语言通用,
因为标识符本身不翻译。中文用户说"帮我诊断 M4",skill-forge 应该被
M4 token 触发,即使前后是中文。
```

---

## §6 · Tier 5 · System Messages / 系统消息

### Default · Match interaction language / 默认 · 匹配交互语言

```
EN: Error messages, audit reports, SQS verdicts, and L1 court output
    SHOULD match the user's interaction language by default.

ZH: 错误消息、审计报告、SQS 评分、L1 法庭输出默认应匹配用户的交互语言。
```

### Exception · Script outputs / 例外 · 脚本输出

```
EN: scripts/self_audit.py, scripts/calculate_sqs_score.py,
    scripts/package_skill.py emit ENGLISH output by convention.
    These are tooling layers; their messages are addressed to maintainers,
    not end-users. v1.1 may add i18n flag.

ZH: scripts/ 下的 Python 脚本按惯例输出英文。
    这些是工具层,消息面向维护者而非终端用户。v1.1 可能增加 i18n 标志。
```

### L1 court audit reports / L1 法庭审计报告

```
Per Rule 1.1, the report's PROSE matches the interaction language.
按 Rule 1.1,报告的散文体匹配交互语言。

BUT seat names stay in original (per Tier 3):
但席位人名保持原文(按 Tier 3):

  EN report: "Munger seat returned yellow because..."
  ZH report: "Munger(查理·芒格)席位返回黄牌,因为..."
```

---

## §7 · Override Protocol / 用户优先协议

### Rule 7.1 · Explicit user instruction overrides ALL defaults / 用户显式要求覆盖所有默认

```
EN: Any default in §1-§6 yields to an explicit user statement of
    language preference. No exceptions.

ZH: §1-§6 的任何默认值,都让位于用户对语言偏好的显式表述。无例外。
```

### Rule 7.2 · Override scope is precise, not extensive / Override 作用域精确,不扩散

```
EN: User's language instruction applies ONLY to the tier explicitly named.
    Don't extend a Tier 1 instruction to Tier 2.

ZH: 用户的语言指令只作用于其明确命名的层级。
    不要把 Tier 1 的指令扩散到 Tier 2。

Examples / 示例:

  User: "Reply to me in English"
   → Tier 1 (Interaction) switches to EN
   → Tier 2 (Output Skill) UNCHANGED (still inferred from material)

  User: "Use English"  (ambiguous scope)
   → Ask once for clarification: "Reply only, or also generate
      the Skill in English?"
   → After answer, apply to that tier only.

  用户:"用英文回我"
   → Tier 1 切英文
   → Tier 2 不变(仍按材料推断)

  用户:"用英文"(作用域含糊)
   → 询问一次澄清:"只是回复用英文,还是生成的 Skill 也用英文?"
   → 收到答复后,只对该层应用。
```

### Rule 7.3 · Override is sticky for the session / Override 在会话中粘性

```
EN: Once set, the user's language override persists for the rest of
    the session unless the user re-sets it. Don't re-ask on every turn.

ZH: 用户设置语言 override 后,在会话剩余部分保持粘性,除非用户重置。
    不要每轮都重复询问。
```

---

## §8 · AP-LANG · Language Anti-Patterns (P2 Suggestion / 建议级)

These are NON-BLOCKING advisories. They warn but don't halt delivery.
非阻断性建议。会提示,但不会阻止交付。

### AP-LANG-1 · Mixed-Language Body Pollution / 主体语言混杂

```
Trigger / 触发:
  Skill body (engines, shared, references) has > 5% of sentences in a
  non-primary language, EXCLUDING fixed identifiers and English-only
  domain terms.
  Skill 主体(engines、shared、references)的句子中,有超过 5% 是非主语言,
  不计入固定标识符和英文专有术语。

Detection / 检测:
  E09 Register pass scans for language drift.
  E09 Register 检测语言漂移。

Defense / 防御:
  Flag in E09 output as P2 advisory. Suggest paragraph-level rewrite.
  E09 输出 P2 建议。建议段落级重写。
```

### AP-LANG-2 · Fixed Identifier Translated / 固定标识符被翻译

```
Trigger / 触发:
  Output contains a translated identifier (e.g., "反模式-34" instead of
  "AP-34", "模式 1" instead of "M1").
  输出包含被翻译的标识符。

Detection / 检测:
  scripts/audit_next_read.py + E09 cross-check against fixed-identifier
  whitelist in §4.
  脚本 + E09 与 §4 的白名单交叉检测。

Defense / 防御:
  Auto-correct by replacing translated form with original. P2 advisory.
  自动还原为原文。P2 建议。
```

### AP-LANG-3 · Trigger-Word Language Mismatch / 触发词语言不匹配

```
Trigger / 触发:
  Skill description's triggers are all in language X, but the Skill
  serves a documented audience in language Y. (Asymmetry.)
  Skill description 的触发词全是 X 语言,但 Skill 服务的受众是 Y 语言。
  (语言不对称。)

Detection / 检测:
  E08 Calibrator + E01 Stethoscope's audience capture cross-check.
  E08 + E01 受众捕获交叉检测。

Defense / 防御:
  Suggest adding cross-language triggers IF char budget permits.
  Otherwise advise user the Skill won't reliably trigger for the
  underserved audience.
  字符预算允许时建议添加跨语言触发词,否则告知用户:
  Skill 对未覆盖受众触发不可靠。
```

---

## §9 · Edge Cases / 边界场景

| Scenario / 场景 | Behavior / 行为 |
|----------------|----------------|
| User starts EN, switches to ZH mid-session / 用户中途切换 | Switch interaction; preserve context; ask about Output Skill scope if a Skill is being built |
| Raw material is multi-language(中英混) | Follow the dominant; preserve other-language quotes verbatim |
| User asks a question in language X about a Skill in language Y / 用户用 X 语言问 Y 语言的 Skill | Answer in X (Rule 1.1); reference Y-language Skill content with brief inline translation |
| User provides English material but wants Chinese Skill / 英文材料但要中文 Skill | Honor user explicit instruction (Rule 2.1); generate Chinese Skill; preserve English code/API references |
| Skill name contains both languages / Skill 名称双语 | Use lowercase-hyphenated English for `name` field (frontmatter constraint); add Chinese to description body |
| Audit report has yellow cards / 审计报告有黄牌 | Match interaction language; preserve seat names per Tier 3 |
| L1 court Munger seat speaks ZH / 法庭芒格席讲中文 | Yes — when interaction is ZH. The "Munger" reference is to the thinking pattern, not the actual person. |
| User asks "can you produce this in BOTH languages?" / 用户要求双语输出 | Yes: produce two sibling Skill artifacts (per the precedent of skill-forge + skill-builder-agent) |

---

## §10 · Worked Examples / 实例

### Example 1 · Standard EN flow / 标准英文流程

```
User: "Create a Skill for productivity blog posts in my voice."
  → Tier 1: EN
  → Tier 2: EN (default)
  → Output: English Skill, English audit report, English error messages
```

### Example 2 · Standard ZH flow / 标准中文流程

```
用户:"帮我把这个中文 SOP 编译为 Skill。"
  → Tier 1: 中文
  → Tier 2: 中文 (材料语言为中文)
  → 输出:中文 Skill, 中文审计报告, scripts/ 仍英文 (Tier 5 例外)
```

### Example 3 · Cross-language explicit / 跨语言显式

```
User: "我用中文聊,但请生成英文 Skill"
  → Tier 1: 中文 (用户当前对话语言)
  → Tier 2: EN (用户显式覆盖)
  → 审计报告: 中文 (跟随 Tier 1)
  → Skill 本身: EN (跟随 Tier 2)
```

### Example 4 · Ambiguous override / 含糊 override

```
User: "Use English"
skill-forge: "我想确认作用域 — 仅交互回复用英文,
              还是生成的 Skill 也用英文?(我现在的输入材料是中文)"
User: "Both"
  → Tier 1: EN
  → Tier 2: EN

(One clarification round at most, per Core Principle "Max 2 questions".)
(最多一轮澄清,按 Core Principle "最多 2 个问题"。)
```

### Example 5 · Mid-session switch / 会话中切换

```
[5 turns of EN conversation, E01 captured audience = "tech leads"]
User: "...等等,我们改用中文吧"
skill-forge: "好的,切换为中文。已捕获的需求(tech leads 受众等)不会丢失。
                    我之前问过你的产品类型,你提到的是 SaaS dashboard,
                    我们继续从那里开始?"

(Rule 1.3: language switch ≠ context reset.)
```

---

## §11 · Summary Card / 总览卡片

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
       SKILL-FORGE LANGUAGE POLICY · QUICK CARD

  TIER          DEFAULT                     OVERRIDABLE BY
  ─────────────────────────────────────────────────────────
  Interaction   Follow user / 跟随用户         User explicit
  Output Skill  Follow material / 跟随材料     User explicit  
  Identifiers   NEVER translate / 不翻译       NONE (hard rule)
  Triggers      Bilingual when needed         description budget
  System msgs   Follow interaction             user request

  IRON RULES (no override):
    • Fixed identifiers stay original
    • Override scope is precise, not extensive
    • Language switch preserves context

  铁律(不可覆盖):
    • 固定标识符保持原文
    • Override 作用域精确,不扩散
    • 语言切换保留上下文
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · references/language-policy　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need register details (R1-R5) | → [`./register-glossary.md`](./register-glossary.md) |
| Building / modifying triggers | → [`../engines/e08-calibrator.md`](../engines/e08-calibrator.md) |
| Encountered AP-LANG flag | → [`../shared/anti-patterns.md`](../shared/anti-patterns.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |
