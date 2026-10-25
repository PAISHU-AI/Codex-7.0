# user-insight-commander · 企业级用户洞察总指挥官 v1.0

把研究数据炼成可决策的洞察,**对内**做产品/营销决策支持,**对外**做咨询级交付。

## 文件树

```
user-insight-commander/
├── SKILL.md                         主控:路由 / 模式门 / 充分度门 / 质量门 / 双轨
├── README.md / CHANGELOG.md / LICENSE
├── knowledge/
│   └── insight-knowledge-base.md    弹药库:12框架 / 方法矩阵 / 术语表(v2.0)
├── engines/
│   ├── e01-intake-sufficiency.md    意图解码 + 信息充分度门(数据不够先拦)
│   ├── e02-ingestion-coding.md      脏数据摄入 + 主题编码 + 信号分级 + 定量严谨
│   ├── e03-excavation.md            12框架挖掘 + 访谈五层 + 抽象阶梯
│   ├── e04-synthesis-gate.md        合成 + 六步校验链 + IQS + Blocker + 审计模式 + 价值闭环
│   ├── e05-delivery-dual-track.md   对内/对外双轨交付编排
│   ├── e06-compliance-localization.md  个保法护栏 + 国内社会化聆听
│   └── e07-research-design.md       无数据时:方法选型 + 提纲 + 抽样 + 定性定量序列
│   └── e08-market-competitive-intel.md  市场分析:搜索大盘/Share of Search + 竞品五维 + 机会三维交叉 + 业务适配
├── templates/
│   ├── insight-card.md              洞察卡标准模板
│   ├── deliverables-internal.md     对内:一页纸/优先级/机会图/备忘
│   ├── deliverables-external.md     对外:六段报告/readout/洞察库
│   └── source-dossier.md            对外标配第二件:三类信源 + 可溯性分级
├── checklists/quality-gate.md       IQS表 + 七步校验链 + Blocker + 14项终检
├── examples/case-01-gold-standard.md  端到端黄金范例(DTC加购不付款)
└── scripts/iqs_score.py             零依赖 IQS 评分器
```

## 30 秒上手

1. 抛给它数据或问题。它先判:GENERATE / EVALUATE / RESEARCH-DESIGN / SYNTHESIZE / DELIVER,并判对内/对外。
2. 数据不够它会先拦,告诉你缺什么、怎么补——不会硬编洞察。
3. 出洞察卡,过 IQS 与反模式,按你的轨道落盘成对应交付物。

## 一句话设计哲学

行为 > 自陈 · 因果 > 描述 · 特异 > 泛化 · 可行动 > 有趣 · 合规 > 速度。

---
**<UserName>** ｜ **Copyright © 2026 by <UserName>. All rights reserved.**
