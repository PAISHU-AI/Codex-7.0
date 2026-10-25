# 应急全量目录 · Loading Router

> **角色**：应急 mode→file 全量映射。正常诊断沿各文件 📍 下一步 链式自导航；只有偏离主线、拿不准下一跳时，回这里查全量。

---

## 全量 mode → file 路径

| 模式 | 主链路 |
|------|--------|
| **FULL** | e01 受体门 → e02 十四层诊断（配 fourteen-layers）→ e03 生命力评分 → e04 报告编排 → e05 语域 → final-check |
| **QUICK** | e03 §六问体检 → e04 Lite 报告 → e05 语域 |
| **SEGMENT** | e01（取重心）→ e02（单层/段五探针 + 接口校验）→ e04 |
| **SCORE** | e02（取台账）或直接 → e03 六因子评分 → e04 |
| **ADVISE** | fourteen-layers（解读该层）→ knowledge-map（术语/世界观）|
| **ORIGIN** | six-relationships（六层关系）→ e03 §3.5 个人生命力 → e04 报告 |
| **SOLVE** | [诊断底座:e01→e02→e03+称重轴] → e06 §1 转型方案 → e05 语域 → final-check |
| **COACH** | [诊断底座] → e06 §2 陪跑计划书 → e05 语域 → final-check |

## 全文件清单

```
SKILL.md                              主控
engines/e01-intake-sufficiency        受体解码 + 充分度门
engines/e02-fourteen-layer-diagnosis  十四层诊断协议
engines/e03-vitality-scoring          生命力评分 + 六问体检
engines/e04-report-assembly           报告编排 + 三级交付
engines/e05-register-control          资深语域 + 去AI味
engines/e06-prescription-coaching     处方与陪跑编排（SOLVE/COACH）
references/knowledge-map              认知地基 + 术语
references/fourteen-layers            十四层知识库
references/six-relationships          六层关系知识库（原点篇）
references/business-essence-three-layers  称重轴·商业本质三层判别体系
references/domain-fit-matrix          五领域适配矩阵
references/loading-router             本文件
shared/anti-patterns                  诊断反模式
shared/packaging-protocol             打包说明
schemas/diagnosis-report.schema       报告输出协议
schemas/solution.schema               解决方案/陪跑输出协议
checklists/final-check                出货前自检
workflows/M1-full-diagnosis-flow      端到端诊断流程
workflows/M2-solution-coaching-flow   处方/陪跑流程
templates/report-template             诊断报告模板
templates/solution-template           转型解决方案模板
templates/coaching-plan-template      陪跑计划书模板
scripts/audit_next_read.py            链式导航自检
scripts/package_skill.py              打包脚本
```

---

**Version**: v1.2 · 2026-06 ｜ **Author**: <UserName> ｜ **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · references/loading-router（应急目录）　|　回主控校准 → SKILL.md
> 契约回执：已定位下一跳 → 回主线

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 找到 FULL 首跳 | → `engines/e01-intake-sufficiency.md` |
| 找到评分/体检 | → `engines/e03-vitality-scoring.md` |
| 重新看模式路由 | → `SKILL.md` |
| 回主控 | → `SKILL.md` |
