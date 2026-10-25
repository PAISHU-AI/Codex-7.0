# Seedance 2.x Prompt Writing Skill / 即梦 Seedance 2.x 提示词技能

A **bilingual** Agent Skill for writing prompts for Jimeng/Dreamina (即梦) Seedance 2.x, including Seedance 2.0 and Seedance 2.5. It can also turn ideas, theme words, and story/novel excerpts into 20-30s cinematic multi-shot Seedance 2.5 prompts with asset-image T2I anchors, talking-head sound design, and strict on-screen text control: voiceover, sound effects, low-level BGM, and no generated Chinese unless a short label is necessary. A lean core (`SKILL.md`) loads every time; detailed material is split into on-demand modules by language, model version, and topic, so only what a task needs is ever read.

一个**双语** Agent Skill，为即梦/Dreamina Seedance 2.x 多模态视频模型撰写提示词，覆盖 Seedance 2.0 与 Seedance 2.5，也可以把想法、主题词、小说/故事片段变成 20-30 秒电影化多镜头提示词，并先生成资产图 T2I 锚点、口播型声音设计和严格画面文字控制：旁白、音效、低音量背景音乐，以及默认不生成中文，必要时只用不超过 4 个字的短标签。精简核心（`SKILL.md`）常驻加载，详细内容按语言、模型版本与主题拆成按需模块，用到才读。

## Layout / 结构

```
seedance-prompt/
├── SKILL.md                  # always-loaded core / 常驻核心
└── references/
    ├── source-attribution-lengyi-seedance25
    ├── en/  syntax · seedance-2-5 · cinematic-30s · patterns · templates · craft
    └── zh/  syntax · seedance-2-5 · cinematic-30s · patterns · templates · craft
```

## Install / 安装

Agent Skills are folder-based. Copy the whole `seedance-prompt` directory into your skills directory:

技能是目录式的。把整个 `seedance-prompt` 文件夹复制进技能目录：

```bash
mkdir -p ~/.claude/skills
cp -r seedance-prompt ~/.claude/skills/
```

Then ask your agent to write a Seedance prompt — it activates from the frontmatter description.

之后让代理写 Seedance 提示词即可——按 frontmatter 的 description 自动激活。

## Sources / 资料来源

Specifications reflect publicly documented Seedance 2.0 behavior and official Dreamina/CapCut Seedance 2.5 product guidance checked on 2026-07-31. The 2.5 material is product/UI prompt guidance; public BytePlus/ModelArk API docs checked for this update still center on Seedance 2.0 series, so do not invent 2.5 API model IDs or parameters. The 20-30s cinematic workflow selectively adapts mechanisms from the MIT-licensed `woyin2024/lengyi-seedance2.5-prompt` fixed snapshot recorded in `references/source-attribution-lengyi-seedance25.md`.

本技能中的参数来自公开记录的 Seedance 2.0 产品事实，以及 2026-07-31 核验的官方 Dreamina/CapCut Seedance 2.5 产品侧说明。2.5 内容用于 UI/产品侧提示词；本次核验的公开 BytePlus/ModelArk API 文档仍以 Seedance 2.0 系列为主，不得编造 2.5 API 模型 ID 或参数。20-30 秒电影化工作流选择性吸收自 MIT 授权的 `woyin2024/lengyi-seedance2.5-prompt` 固定快照，来源记录见 `references/source-attribution-lengyi-seedance25.md`。

## License / 许可证

[MIT](LICENSE). © 2026 **<UserName>**. Independent original work.
