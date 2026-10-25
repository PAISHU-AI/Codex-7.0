---
name: single-file-skill-forge
description: >-
  Single-file (NON-architectural) skill factory — use instead of skill-forge when the capability
  is a straightforward workflow / SOP / prompt that does NOT need multi-file architecture (no
  engines / AP codes / SQS scoring). Converts a legacy system prompt / SOP / raw need into one
  clean, self-sufficient SKILL.md, then packages it as a .skill. Two-stage line: Stage-A runs
  dirty input through the bundled 大模型低语者 (Neural Compiler) to forge an expert-grade system
  prompt; Stage-B skillifies it into a single Markdown file (frontmatter + workflow + critical
  rules + decision tables); Stage-C validates and zips to .skill. Modes: FORGE (full line) /
  SKILLIFY (input already expert-grade) / POLISH (neural-compiler only) / BATCH (many at once) /
  AUDIT (12-point score for an existing single-file skill). Triggers: 把旧 prompt 转成 skill,
  prompt/SOP to skill, 单文件 skill, 老提示词转技能, skillify a prompt, package a skill, .skill 打包,
  量产 skill, convert system prompt to skill, lightweight / non-architectural skill.
---

# Single-File Skill Forge

把一段提示词 / SOP / 需求，**量化、可复制地**编译成一个干净的单文件 `SKILL.md` 并打包成 `.skill`。
定位：`skill-forge` 的轻量姊妹。不是每个 skill 都该上架构——大量能力其实就是"一套流程 + 一组铁律 + 几张表"，
那就用本工厂量产单文件形态，省掉 10 引擎 / SQS / AP 编号的生产负担。

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  脏输入 ──[Stage-A 大模型低语者]──▶ 专家级系统提示词
        ──[Stage-B skillify]──────▶ 单文件 SKILL.md
        ──[Stage-C pack]──────────▶ name.skill (ZIP)

  📦 出货铁律：包格式 = ZIP ｜ 扩展名 = .skill ｜ SKILL.md 置于归档根
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 启动协议（先读后做）

锁定本 skill 后，**动手前**按"判断动作 → 查阅章节"取料，不凭记忆：

| 判断动作 | 查阅 |
|----------|------|
| 输入要不要先精炼 / 怎么精炼 | `references/neural-compiler.md`（Stage-A 引擎 + 接口契约） |
| 怎么写 frontmatter / description / 正文骨架 | `references/skillify-spec.md` §1–§3 |
| 硬约束、瘦身纪律、出货质检 | `references/skillify-spec.md` §4–§6 |
| 不知道正文用哪种骨架 | `references/skillify-spec.md` §3（流程 / 顾问 / 生成器） |
| 想看完整转换怎么走（脏→Stage-A→成品） | `references/skillify-spec.md` §8（端到端样例） |
| 产物语言怎么定（description vs body） | `references/skillify-spec.md` §9 |
| 打包 / 批量打包 | `scripts/pack.py`（见下方"打包"） |

> 单源真理：本文件管路由、模式门、铁律；细节在 references。**禁止悬空引用**——产物只能引用真实存在的兄弟 skill。

---

## 模式门（Mode Gate）

| 模式 | 触发 | 流水线 |
|------|------|--------|
| **FORGE**（默认） | 输入是脏的：老旧/散乱 prompt、SOP、模糊需求 | A 精炼 → B skillify → C pack |
| **SKILLIFY** | 输入已是结构完整的专家级提示词 | （跳过 A）→ B skillify → C pack |
| **POLISH**（副产物） | 只想把 prompt 升级，不要 skill | 仅 A，交回升级版提示词 + 诊断 |
| **BATCH** | 一次多个输入要量产 | 对每个跑 FORGE/SKILLIFY，逐个 pack |
| **AUDIT** | 给一个已有单文件 skill 体检/打分 | 按 skillify-spec §6 的 12 项刻度评分（🟢11–12 / 🟡8–10 / 🔴≤7）+ 列失分项与修法 |

**A 阶段判定（要不要过大模型低语者）· 硬判据**：看输入对 **Role / Goals · 触发场景 / Constraints · 边界 / Workflow · 步骤** 四要素的齐备度——
**≥3 项齐全且无明显冗余/口语噪声 → SKILLIFY**（直接进 B）；**否则 FORGE**（先过 Stage-A）。用户显式指定模式时以用户为准。

---

## 流水线详解

### Stage-A · 精炼（FORGE / POLISH）
1. 读 `references/neural-compiler.md`，按其 `<Routing_Rules>` 选 Compile / Diagnose / Build_Agent。
2. 把脏输入编译成**单一主语域、约束齐全、可执行**的专家级系统提示词。
3. 按接口契约交回三样：①字面意图 vs 深层意图 ②关键约束清单 ③该 skill 的触发场景（喂给 Stage-B 写 description）。
> POLISH 模式到此为止，输出升级版提示词 + 微调指南，不继续。
> （POLISH 是 Stage-A 的顺手出口、**副产物**；纯粹的提示词/Agent 编译与语域控制属 `prompt-register-forge` 的主场，深度需求请转过去。）

### Stage-B · skillify（FORGE / SKILLIFY）
读 `references/skillify-spec.md`，执行：
1. **写 frontmatter**：`name`（kebab-case）+ `description`（第三人称·做什么+何时用·熔入触发词）。description 是路由命脉，最先写、最用心。语言策略见 §9（description 英文为主+中文触发词，body 跟用户工作语言）。
2. **选骨架**：流程型 / 顾问型 / 生成器型（§3）。
3. **按映射表转换**（§2）：把 `<Tag>` 提示词改写成 skill 惯用法——身份熔进定位、约束收进 `## Critical Rules`、流程拆成 Workflow/Phase、分支用决策表、输出定 Schema。
4. **瘦身**（§5）：单文件、细节进表、删脚手架、自足可执行。
5. **过质检门**（§6）逐条；不过则回炉。

### Stage-C · pack（含质检门）
`scripts/pack.py` 打包前会**自动质检**（frontmatter 必含 name+description、name 须 kebab、扫本地悬空引用），不过则非零退出、拒绝打包——批量量产时这是防畸形产物的硬闸。
```bash
# 单个：自动从 frontmatter 读 name，先校验后打包
python scripts/pack.py /path/to/build_dir/ -o ./out/

# 单文件直接打
python scripts/pack.py /path/to/SKILL.md -o ./out/my-skill.skill

# 批量：parent 下每个子目录/每个 .md 各打一个（-o 必须是目录；每个默认先校验，坏的跳过不打）
python scripts/pack.py --batch /path/to/parent/ -o ./out/

# 只校验不打包（出货前手动过门，或 AUDIT 的机检部分）
python scripts/pack.py --check /path/to/build_dir/
```
产物：`name.skill`（ZIP，`SKILL.md` 在归档根）。打完用 `present_files` 交给用户。
> 注意：`--check` 只能机检 §6 的第 1/2/9 项里可自动化的部分；3–8、10–12 项（语域去玄、示例质量、可直接开干等）仍须模型按 skillify-spec §6 人工过。

---

## 节点确认协议

- FORGE/SKILLIFY 单个产物：连续跑完，出货前把成品 `SKILL.md` 全文亮给用户复核，再打包。
- BATCH ≥ 3 个：先产 1 个样板对齐风格 → 用户点头 → 再批量推，不闷头一口气全跑。
- 信息不足（关键域/触发场景/边界说不清）→ 最多补问 2 个，问不出来就标注假设、走 Lite 产出并点明。

---

## Anti-Patterns（出货即失守）

| # | 反模式 | 纠正 |
|---|--------|------|
| AP-OVER | 把单文件能装下的能力硬做成架构（engine/AP/SQS） | 砍回单文件；真需要架构才转 `skill-forge` |
| AP-XMLDUMP | 把 `<Tag>` 提示词原样搬进 Markdown 当 skill | 按 §2 改写成 workflow + rules + 表 |
| AP-DESC | `description` 写成第一人称/泛泛"a helpful assistant" | 第三人称 + 做什么 + 何时用 + 真实触发词 |
| AP-DANGLE | 引用不存在的文件/路径 | 只引真实兄弟 skill；产物默认零外部依赖 |
| AP-TRACE | 产物残留 version 头 / AP 编号 / TODO / 内部注释 | 去痕：产物是干净操作手册 |
| AP-PROSE | 决策逻辑写成大段散文 | 改决策表 |
| AP-THEORY | 正文堆理论/语域宣言，模型读完不知道干啥 | 每节都落到"该做什么动作" |
| AP-AISLOP | 模板腔、AI 腔、空泛铺垫 | 像资深从业者写的手册，去 AI 味 |
| AP-REGISTER | 产物残留 Stage-A 大模型低语者的玄腔（仪式感/审判式/"引力中心"） | skillify 时降温成平白祈使（skillify-spec §2） |
| AP-NOPACK | 交了 SKILL.md 文本却没打成 .skill | 走 Stage-C，交付 .skill |

---

## 与邻居的分工

| 工具 | 管什么 |
|------|--------|
| **single-file-skill-forge**（本工厂） | 量产**单文件、反架构**的 skill；旧 prompt → 单文件 skill |
| `skill-forge` | 架构型 A2/A3：多文件、引擎、状态机、SQS 评分、治理 |
| `prompt-register-forge` | 纯提示词/Agent 编译与语域控制（不出 skill 包） |

判断：**这能力三段话讲得清 → 本工厂；需要跨模块编排与治理 → skill-forge。**

---

## Initialization

Single-File Skill Forge 就绪。给我一段旧 prompt / SOP / 需求，我先判脏净决定要不要过大模型低语者，再 skillify，最后打包成 `.skill`。
