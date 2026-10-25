# knowledge-graph-skill-builder

自足的「知识库 Skill」锻造工厂:**从零到壹**,内置 KB 创建 + Skill 锻造双能力,以锻造 Skill 的视角打造知识库——产物是**开箱即用、模型读它即在查库**的 KG-as-Skill。**知识库即 Skill,Skill 即知识库。纯原生:运行时零外部基建**(无向量库 / 无图数据库 / 无 embedding)。

**覆盖全类型知识库**(按 genre 谱系选型):个人 / 企业 / 项目 / 产品 / 专业技术 / 研究学术 / 客户销售 / 法规合规 / 教学课程 / 案例复盘 等(包括但不限于)。

## 核心范式:SAG ⊇ RAG

图谱即索引,条目即节点载荷。RAG = 0 跳直取节点载荷;SAG = 沿类型化边多跳遍历聚合关联节点。扁平向量检索是图检索的退化特例——一套图谱同时承载两条检索路径。

## 怎么实现「无引擎检索」

| 取代 | 用 |
|------|-----|
| 向量近邻召回 | 主索引(实体 / 别名 / 关键词倒排),作者预编译,确定性 |
| 图数据库 | 显式 edges.jsonl,模型查表即得邻居 |
| 图查询引擎 | 遍历协议 SOP,模型运行时执行 BFS,可复现 |

## 导航机制

**主路由点火 + 内部链式自导航 + 重锚自判断**。读一个 md = 读它末尾的「下一步」面包屑,跳到下一个;主路由只点一次会遗忘,故每个 footer 带重锚行,模型连续跳 ≥3 文件或失忆时自判断回 SKILL.md 重新点火。产物内置 audit_next_read.py 自验链路无死链、无孤儿。

## 文件树

```
knowledge-graph-skill-builder/
├── SKILL.md                  主控 SST(身份/4模式/渐进加载/五引擎/SQS-KG/反模式/打包)
├── README.md / CHANGELOG.md / LICENSE
├── engines/                  E01 摄入原子化 / E02 图谱构建 / E03★检索编译 / E04 质量门 / E05 治理
├── references/               kb-genres / architecture-templates(8组结构模板) / source-recency-protocol(信源+时效) / sag-architecture / traversal-protocol / kb-as-skill-spec / anti-patterns
├── schemas/                  node-schema.json / edge-schema.json
├── templates/                kb-skill-skeleton.md(产物骨架)
├── examples/                 case-product-kb.md(端到端 + 双路径走查)
├── checklists/               pre-delivery-check.md
├── scripts/                  validate_graph.py / audit_next_read.py / check_length.py / package_skill.py
└── (方法论底座 references/kb-methodology.md · 字数铁律 references/length-discipline.md)
```

## 四模式

FORGE 零起锻造(genre 选型起步) · GRAPH 只建重建图谱层 · CONVERT 已有库升级 · DIAGNOSE 体检既有知识技能。

## 30 秒上手

1. 读 `SKILL.md` → 选模式
2. FORGE:E01 摄入 → E02 建图 → E03 编译检索 → E04 质量门 → E05 治理
3. 校验图谱:`python3 scripts/validate_graph.py --graph <产物>/graph`
4. 审计链路:`python3 scripts/audit_next_read.py --skill-dir <产物>`(死链/孤儿/缺重锚)
5. 字数铁律:`python3 scripts/check_length.py --skill-dir <产物>`(各角色字符上下限)
6. 打包:`python3 scripts/package_skill.py --skill-dir <产物> --output dist`(打包前自动复跑链路+字数门 L2.5/L2.6)

## 与现有技能分工

`knowledge-base-architect`(造库)→ 本技能(编译成可检索的图谱技能)→ `skill-forge`(可选:最终架构审计+打包)。本技能不重造 KBA 的原子化与治理,只叠加图谱层 + 检索协议 + 技能化打包。

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
