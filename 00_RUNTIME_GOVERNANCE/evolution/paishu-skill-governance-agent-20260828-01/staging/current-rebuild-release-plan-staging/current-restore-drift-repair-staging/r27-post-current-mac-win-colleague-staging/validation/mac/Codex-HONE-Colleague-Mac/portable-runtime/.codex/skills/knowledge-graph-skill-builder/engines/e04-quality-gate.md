# E04 · 检索质量门 Retrieval Quality Gate

> 出货前最后一关,也是 DIAGNOSE 模式的首跳。给图 + 检索打分、扫雷、走查。

---

## 三步

### 1. 自动校验(三脚本)
```
python3 scripts/validate_graph.py   --graph <产物>/graph   # 图谱:断边/孤儿/巨石/cross-ref/溯源
python3 scripts/audit_next_read.py  --skill-dir <产物>      # 链路:死链/孤儿文档/缺footer/缺重锚
python3 scripts/check_length.py     --skill-dir <产物>      # 字数:各角色字符上下限(字数铁律)
```
- `validate_graph` 检出:断边(AP-03)、孤儿节点(AP-02)、巨石条目(AP-05)、cross-ref 占比(AP-01)、缺 source_ref(AP-06)、缺 last_verified(AP-09)。
- `audit_next_read` 检出:📍 链死链、不可达文档、缺 footer、缺重锚行 —— 任一死链/不可达为 P0。
- `check_length` 检出:SKILL.md/必读ref/节点条目超上限(P0)、engine/example 超限(P1)、低于下限(advisory)。

### 2. 反模式扫描
按 `references/anti-patterns.md` 扫描顺序过一遍 10 项。任一 P0 → 冻结回炉。

### 3. 检索走查(可复现性验证)
随机抽 3 个真实问法(覆盖定义型/关系型/对比型),按内联协议手动走:
- 入口能否命中?(测索引)
- 沿边能否到达答案节点?(测边)
- 同一问法走两遍路径是否一致?(测可复现 / 防 AP-04)

任一走查失败 → 定位是索引漏、断边、还是协议含糊,回对应引擎修。

---

## SQS-KG 六维评分(30 分 · ≥22 合格 / 18-21 可交付但建议优化 / <18 回炉)

| 维度 | 0-5 评判锚点 |
|------|-------------|
| 节点原子性 | 5=条目均自包含单职责;2=部分巨石;0=普遍混杂 |
| 边类型化与可遍历 | 5=9类边合理覆盖、双向可达;2=多为裸cross-ref;0=几乎无边 |
| 索引命中率 | 5=常见问法100%命中;3=主实体命中、别名缺;0=只能精确id命中 |
| 多跳收敛 | 5=N≤2、K≤8内收敛有闸;2=易爆炸无闸;0=无遍历协议 |
| 溯源完整 | 5=条目全溯源、时效挂verified;2=部分缺;0=普遍无源 |
| 治理就绪 | 5=版本/密级/审核态/生命周期齐;2=零散;0=无治理 |

---

## DIAGNOSE 输出模板

```
SQS-KG:XX/30(合格线 22)
P0 命中:{AP编号 + 位置}  ← 有则冻结
P1 命中:{AP编号 + 位置}
检索走查:3/3 通过 | 失败项:{问法 → 断在哪一步}
修复清单(按优先级):
  1. ...
  2. ...
```

---

## 📍 下一步

> 🧭 你在这:E04 质量门 · 评分+扫雷+走查
> 契约回执:出 SQS-KG + AP 扫描 + 走查结果
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 通过,补治理后打包 | → `engines/e05-governance.md` |
| 跑自动校验 | → `scripts/validate_graph.py` |
| 命中反模式要修 | → `references/anti-patterns.md` |
| 走交付前总检 | → `checklists/pre-delivery-check.md` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
