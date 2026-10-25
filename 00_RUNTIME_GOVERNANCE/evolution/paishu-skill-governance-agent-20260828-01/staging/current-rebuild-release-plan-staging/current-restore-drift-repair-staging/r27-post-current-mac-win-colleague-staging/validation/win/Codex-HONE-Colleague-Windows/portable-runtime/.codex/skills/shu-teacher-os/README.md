# ShuTeacherOS · 舒老师超级个体内容引擎

> **用人格穿透注意力,用情绪驱动商业。**
> A2 架构型 Skill · 把舒老师的方法论编译为 AI 可执行的作战系统。

---

## 这是什么

一套把"超级个体内容创作方法论"落地为 AI Skill 的完整包。

不是模板库,不是 prompt 集合——是一个**带决策树、引擎调度、质量评分、反模式拦截**的完整内容操作系统。

**原方法论**:舒老师《超级个体内容引擎》
**编译人**:<UserName>
**编译框架**:skill-forge v1.0(架构型 Skill 编译器)
**版本**:v1.1 · 2026-06(M2 并入 copywriting-master 技法层)

---

## 解决什么问题

你在做内容,但你做出来的东西有"AI 味"——
通用、套路、好像谁说都行,
没有人格、没有情绪、没有"这就是我"的辨识度。

这套 Skill 解决的就是这件事:
- 写短视频文案,但不要"姐妹们炸裂家人们冲"
- 做个人 IP 定位,但不要"赛道选品流量打法"
- 写金句,但不要"在这个时代,我们不仅仅是..."
- 设计钩子,但不要"3 秒决定你的下一个 10 万+"

它教 AI 像**一个克制、温柔、有洞察的真实创作者**那样写东西。

---

## 文件结构

```
shu-teacher-os/
├── SKILL.md                      ← 主控,先读这个
├── README.md                     ← 你正在看的
├── LICENSE                       ← MIT 协议
│
├── engines/                      ← 五大引擎(按需加载)
│   ├── e01-intent-emotion-router.md    意图与情绪路由器
│   ├── e02-ip-positioning.md            超级个体 IP 定位
│   ├── e03-content-forge.md             内容锻造(五步法)
│   ├── e04-attention-engine.md          注意力机制嵌入
│   └── e05-persona-register.md          人格语域控制
│
├── references/                   ← 理论参考(理解用,非执行)
│   ├── worldview-and-business.md        世界观与商业观
│   ├── super-individual-theory.md       超级个体理论
│   └── ai-era-ip.md                     AI 时代的人格放大
│
├── playbooks/                    ← 作战手册(可直接用)
│   ├── hook-library.md                  8 类钩子模型
│   ├── quote-formulas.md                6 大金句公式
│   ├── viral-sop.md                     爆款生成 SOP
│   ├── copy-craft-library.md            微观技法库(动词/情绪词/缺陷炼金/画面感/数字/规格)
│   └── short-video-script.md            短视频脚本范式
│
├── shared/                       ← 共享底层
│   ├── anti-patterns.md                 34 项三级反模式阻断
│   ├── cqs-scoring.md                   CQS 五维 25 分制
│   ├── delivery-protocol.md             三级交付协议
│   └── persona-tone.md                  人格语气库
│
└── examples/
    └── case-01-short-video-walkthrough.md   端到端走查样本
```

---

## 怎么用

### 方式一:扔给 Claude / GPT / Gemini 当 system prompt

把 `SKILL.md` 的内容粘贴为 system prompt,AI 就会按 5 引擎 + 5 模式工作。
需要哪个引擎/手册时,把对应文件喂进上下文。

### 方式二:Claude Code / Cursor / Dify / Coze

把整个 `shu-teacher-os/` 文件夹加载为 Agent 的知识库,
Agent 会按 SKILL.md 的路由表自己读对应模块。

### 方式三:Claude 桌面端 + skill 协议

直接把 `.skill` 包(本目录打包后)放进 Claude 的 skill 目录,启用即可。

---

## 5 大模式硬路由

| 模式 | 触发词 | 输出 |
|------|--------|------|
| M1 CONTENT | 写文案/脚本/笔记/口播 | 完整可发布的内容 |
| M2 HOOK | 写钩子/开头/3 秒留人 | 3 条候选钩子 + 模型说明 |
| M3 QUOTE | 写金句/slogan/标语 | 5 条候选 + 公式标注 |
| M4 IP | 做 IP 定位/人设/赛道 | 完整定位文档 |
| M5 DIAGNOSE | 这条文案问题在哪 | CQS 评分 + 反模式扫描 + 改写建议 |

---

## CQS 内容质量评分(五维 25 分制)

```
人格度  ___/5  ← 是不是只有"你"能写出来
情绪度  ___/5  ← 有没有击中情绪母题
洞察度  ___/5  ← 有没有新的认知
商业度  ___/5  ← 能不能形成信任→复购
传播度  ___/5  ← 有没有转发动机
─────────────
总分    ___/25  → 20+ 可发布
```

---

## 致谢与版权

- **原方法论**:舒老师(《超级个体内容引擎》系列)
- **A2 架构编译**:<UserName> · 2026
- **编译框架**:skill-forge v1.0
- **协议**:MIT(见 LICENSE)

> 方法论来自舒老师,工程化来自 <UserName>。
> 你可以自由使用、修改、二次分发,但请保留原作者与编译人的署名。

---

Copyright © 2026 by <UserName>. All rights reserved.
