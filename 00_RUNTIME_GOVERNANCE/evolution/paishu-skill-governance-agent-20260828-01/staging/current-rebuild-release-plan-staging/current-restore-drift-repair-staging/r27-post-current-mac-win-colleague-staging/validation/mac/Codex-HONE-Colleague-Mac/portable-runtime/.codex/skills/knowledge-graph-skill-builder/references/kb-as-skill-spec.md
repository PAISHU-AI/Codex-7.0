# KB-as-Skill 产物规范 · 目录约定

> 本技能的**产物**长这样。目录约定 = 模型「怎么读」的契约,而读 = 查。约定违背即 AP-07。

---

## 标准目录

```text
{kb-name}-kb/
├── SKILL.md            主控:身份 + 主索引摘要 + 内联遍历协议 + 加载脊 + 点火
├── graph/
│   ├── nodes.jsonl     节点清单(每行一节点,schema 见 node-schema)
│   ├── edges.jsonl     类型化边清单(每行一边)
│   └── index.md        人可读主索引:实体索引 + 别名表 + 关键词倒排
├── entries/            节点正文载荷(每节点一文件,原子、自包含)
│   ├── {node-id}.md
│   └── ...
├── references/
│   └── traversal-protocol.md   完整遍历协议(SKILL.md 内联精简版)
├── scripts/
│   ├── validate_graph.py       图谱自检:断边 / 孤儿 / 巨石 / cross-ref / 溯源
│   ├── audit_next_read.py      链路自检:死链 / 孤儿 / 缺 footer / 缺重锚
│   └── check_length.py         字数铁律自检:各 prose 文档字符上下限
├── governance.md       版本 / 时效 / 密级 / 审核态 / 冲突去重日志
├── README.md
└── LICENSE
```

---

## 模型运行时怎么用(= 检索全流程)

```
1. 读 SKILL.md          → 拿到身份 + 主索引摘要 + 内联遍历协议
2. 收到用户查询          → 按内联协议 S1 解析
3. 查 graph/index.md     → S2 入口定位
4. 按需 load entries/{id}.md → S3 加载载荷(只读命中的,不读全库)
5. 查 graph/edges.jsonl  → S5/S6 选边遍历
6. 聚合 + 溯源作答        → S8/S9
```

> 全程零外部调用。库越大,渐进加载的价值越大:SKILL.md 常驻只占小预算,entries 按命中拉取。

---

## entries 条目正文模板(原子载荷)

```markdown
# {title}   <!-- id: {node-id} | type: {type} -->

**定义/要点**:一句话能独立看懂的核心(自包含,不依赖别的条目才能理解)。

**正文**:展开。控制单一职责——一个条目只讲一个实体/概念/流程。

**关联**(可选,人可读冗余,机读以 edges.jsonl 为准):
- part-of → {邻居 title}
- depends-on → {邻居 title}

---
source_ref: {来源} | source_tier: {1一手/2二手/3三手} | time_sensitive: {true/false} | last_verified: {YYYY-MM-DD} | 密级: {公开/内部/机密}
```

> 条目内的「关联」是给人看的冗余;机器遍历**只信 edges.jsonl**,两者由 E04 校验一致性。

---

## 产物必须继承的三条脊(skill-forge v1.3 标准 + 重锚强化)

1. **主索引点火**:SKILL.md 顶部常驻主索引摘要(或明确指向 index.md),作为检索起点。
2. **链式自导航**:SKILL.md 与每个 .md 文件末尾带 📍 下一步 面包屑(读一个 md = 读它的 📍 下一步 → 跳下一个)。
3. **重锚纪律(防遗忘)**:每个 footer 必含一条模型自判断指令——
   > 连续跳 ≥3 个文件 / 记不清当前模式 → 回主路由 SKILL.md 重新点火再继续。
   主路由只点一次会被遗忘,重锚让模型自己回锚,不靠外部提醒。

**外加内置自检(三脚本齐全)**:产物必须打包 `scripts/validate_graph.py` + `audit_next_read.py` + `check_length.py`(本构建器同款),使产物改动后能自验图谱、链路、字数。产物 README 注明:出库前 / 改动后跑
```
python3 scripts/validate_graph.py  --graph graph
python3 scripts/audit_next_read.py --skill-dir .
python3 scripts/check_length.py    --skill-dir .
```

> **字数铁律(产物同守)**:节点条目 150-1,200 字符(过长拆分=AP-05,过短补到自包含);产物 SKILL.md ≤13,000;主索引/必读文档从严。详见构建器 `references/length-discipline.md`。

> 产物若不继承三条脊 → 模型在大库里会迷路 / 忘记自己在查什么;缺自检脚本 → 链路腐烂无人察觉。

---

## 规模适配(防过度图谱化 AP-10)

| 库规模 | 建议形态 |
|--------|----------|
| < 30 条目 / 关系稀疏 | 扁平:entries + index.md 即可,edges 可省(纯 RAG 路径) |
| 30~300 条目 / 有明确关系 | 标准:全套图谱 + 多跳(本规范主场景) |
| > 300 条目 | 分域:按子领域拆 namespace,每域一套 index,SKILL.md 做域路由 |

---

## 📍 下一步

> 🧭 你在这:产物目录契约 · references/kb-as-skill-spec.md
> 契约回执:已锁定 目录结构 / 运行时读法 / 条目模板 / 继承脊 / 规模适配
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 要开始摄入原料 | → `engines/e01-ingest-atomize.md` |
| 要编译检索协议进产物 | → `engines/e03-retrieval-compiler.md` |
| 要看成品全貌 | → `examples/case-product-kb.md` |
| 要用骨架模板起步 | → `templates/kb-skill-skeleton.md` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
